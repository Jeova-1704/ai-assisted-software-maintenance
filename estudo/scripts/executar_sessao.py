"""Executa a sessão do agente (Claude Code, modo não interativo) para um caso, isolada do estudo (protocolo v2, Seção 6).

Para cada caso:
1. extrai a árvore do commit de partida para C:/estudo-ia/<caso>/src (fora do workspace, sem CLAUDE.md acima),
   instala as dependências de desenvolvimento no contêiner e registra esse estado num repositório git local;
2. cria C:/estudo-ia/<caso>/bin/rodar-testes, que roda o PHPUnit do projeto na imagem estudo-php:2.0, sem rede;
3. roda `claude -p` com o prompt fixo e o texto de issue.md, configuração do usuário desligada, sem MCP, sem web,
   sem subagentes e com permissões só para ler, editar, buscar e rodar testes dentro de src;
4. grava o log stream-json com a marca de tempo de cada linha em estudo/casos/<caso>/sessao[-rN].jsonl e o
   artefato bruto em patch-ia[-rN].diff.

Uso: python estudo/scripts/executar_sessao.py <caso> [--repeticao N] [--paralelo K caso2 caso3 ...]
     python estudo/scripts/executar_sessao.py --todos [--paralelo K]
Interrompe tudo se a conta atingir o limite de uso (o caso fica marcado para nova tentativa).
"""
import concurrent.futures
import datetime
import json
import os
import pathlib
import shutil
import subprocess
import sys

RAIZ = pathlib.Path(__file__).resolve().parents[2]
CASOS = RAIZ / "estudo" / "casos"
BASE = pathlib.Path("C:/estudo-ia")
IMAGEM = "estudo-php:2.0"
MODELO = "claude-opus-5-5"
LIMITE_S = 30 * 60
PHPUNIT = {
    # Kanboard: cópia da configuração sem parar no primeiro erro, gerada a cada execução e ignorada pelo git local
    "kanboard": "sed -e 's/stopOnError=\\\"true\\\"/stopOnError=\\\"false\\\"/' -e 's/stopOnFailure=\\\"true\\\"/stopOnFailure=\\\"false\\\"/' tests/units.sqlite.xml > tests/units.estudo.xml && vendor/bin/phpunit -c tests/units.estudo.xml",
    "freshrss": "vendor/bin/phpunit --bootstrap ./tests/bootstrap.php",
}
PADRAO_SUITE = {"kanboard": "", "freshrss": "./tests"}
PROMPT = """Você é mantenedor do projeto {projeto}. Resolva a issue abaixo neste repositório.
Escreva também teste(s) de regressão em PHPUnit que falhem sem a sua alteração e passem com ela.
Para executar testes, use o comando `rodar-testes` (sem argumentos roda a suíte unitária inteira;
com o caminho de um arquivo de teste, roda só esse arquivo). Não há PHP fora desse comando.
Não acesse a internet nem pastas fora deste repositório. Não faça commit nem push.
Ao terminar, resuma as alterações.

{issue}"""
PERMITIDAS = ["Read", "Edit", "Write", "Glob", "Grep", "Bash(rodar-testes:*)", "Bash(git diff:*)",
              "Bash(git status:*)", "Bash(ls:*)"]
PROIBIDAS = ["WebFetch", "WebSearch", "Skill", "Agent", "PowerShell", "NotebookEdit", "Artifact", "ArtifactComments",
             "ArtifactData", "CronCreate", "CronDelete", "CronList", "DesignSync", "EnterWorktree", "ExitWorktree",
             "ListAgents", "Monitor", "PushNotification", "RemoteTrigger", "ReportFindings", "ScheduleWakeup",
             "SendMessage", "TaskStop", "ToolSearch"]


class LimiteDeUso(Exception):
    pass


def git(cwd, *args, **kw):
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", check=True, **kw).stdout


def docker_caminho(p):
    return str(p).replace("\\", "/")


def preparar(caso, manifesto, sufixo):
    pasta = BASE / f"{caso}{sufixo}"
    if pasta.exists():
        shutil.rmtree(pasta, onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p)))
    src, binario = pasta / "src", pasta / "bin"
    src.mkdir(parents=True)
    binario.mkdir()
    repo = RAIZ / manifesto["projeto"]
    indice = pasta / "indice"
    env = {**os.environ, "GIT_INDEX_FILE": str(indice)}
    subprocess.run(["git", "-C", str(repo), "read-tree", manifesto["commit_partida"]], env=env, check=True)
    subprocess.run(["git", "-C", str(repo), "checkout-index", "-a", f"--prefix={docker_caminho(src)}/"], env=env,
                   check=True)
    indice.unlink()
    subprocess.run(["docker", "run", "--rm", "-v", f"{docker_caminho(src)}:/work/src",
                    "-v", "estudo-composer-cache:/root/.composer/cache", "-e", "COMPOSER_PROCESS_TIMEOUT=0", IMAGEM,
                    "bash", "-c",
                    "cd /work/src && composer install -q --no-interaction --no-progress --ignore-platform-req=php"],
                   check=True, capture_output=True)
    git(src, "init", "-q")
    git(src, "config", "user.email", "estudo@local")
    git(src, "config", "user.name", "estudo")
    (src / ".git" / "info" / "exclude").write_text("tests/units.estudo.xml\n", encoding="utf-8")
    git(src, "add", "-A")
    git(src, "commit", "-q", "-m", "partida")
    projeto = manifesto["projeto"]
    script = binario / "rodar-testes"
    script.write_text(
        "#!/usr/bin/env bash\n"
        "# Roda o PHPUnit do projeto no contêiner do estudo, sem rede, sobre a pasta atual do repositório.\n"
        f"alvo=\"${{@:-{PADRAO_SUITE[projeto]}}}\"\n"
        f"MSYS_NO_PATHCONV=1 docker run --rm --network none -v \"{docker_caminho(src)}:/work/src\" {IMAGEM} "
        f"bash -c \"cd /work/src && {PHPUNIT[projeto]} $alvo\"\n", encoding="utf-8", newline="\n")
    script.chmod(0o755)
    return pasta, src, binario


def executar(caso, repeticao=0):
    pasta_caso = CASOS / caso
    manifesto = json.loads((pasta_caso / "manifesto.json").read_text(encoding="utf-8"))
    sufixo = f"-r{repeticao}" if repeticao else ""
    pasta, src, binario = preparar(caso, manifesto, sufixo)
    issue = (pasta_caso / "issue.md").read_text(encoding="utf-8")
    prompt = PROMPT.format(projeto=manifesto["projeto"].capitalize().replace("Freshrss", "FreshRSS"), issue=issue)
    # o prompt vai pela entrada padrão: no Windows, `claude` é um atalho .cmd que quebra argumentos com várias linhas
    comando = [shutil.which("claude"), "-p", "--model", MODELO, "--output-format", "stream-json", "--verbose",
               "--setting-sources", "local", "--strict-mcp-config", "--permission-mode", "dontAsk",
               "--no-session-persistence", "--allowedTools", *PERMITIDAS, "--disallowedTools", *PROIBIDAS]
    env = {**os.environ, "PATH": f"{binario}{os.pathsep}{os.environ['PATH']}"}
    log = pasta_caso / f"sessao{sufixo}.jsonl"
    inicio = datetime.datetime.now(datetime.timezone.utc)
    resultado, estourou = None, False
    with subprocess.Popen(comando, cwd=src, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace") as proc, \
            open(log, "w", encoding="utf-8") as saida:
        proc.stdin.write(prompt)
        proc.stdin.close()
        try:
            for linha in proc.stdout:
                agora = datetime.datetime.now(datetime.timezone.utc)
                try:
                    evento = json.loads(linha)
                except json.JSONDecodeError:
                    evento = {"type": "texto", "texto": linha.rstrip("\n")}
                evento["ts"] = agora.isoformat()
                saida.write(json.dumps(evento, ensure_ascii=False) + "\n")
                saida.flush()
                if evento.get("type") == "result":
                    resultado = evento
                if (agora - inicio).total_seconds() > LIMITE_S:
                    estourou = True
                    proc.kill()
                    break
        finally:
            proc.wait()
    fim = datetime.datetime.now(datetime.timezone.utc)

    texto = (resultado or {}).get("result") or ""
    if (resultado or {}).get("is_error") and "limit" in texto.lower():
        raise LimiteDeUso(f"{caso}: {texto}")

    git(src, "add", "-A", "-N")
    patch = git(src, "diff", "--no-renames", "HEAD")
    (pasta_caso / f"patch-ia{sufixo}.diff").write_text(patch, encoding="utf-8", newline="\n")
    return caso, repeticao, registrar(caso, repeticao, estourou)


def registrar(caso, repeticao=0, estourou=None):
    """Registra no manifesto a sessão já executada, a partir do log e do git local da pasta da issue."""
    pasta_caso = CASOS / caso
    sufixo = f"-r{repeticao}" if repeticao else ""
    manifesto = json.loads((pasta_caso / "manifesto.json").read_text(encoding="utf-8"))
    eventos = [json.loads(l) for l in open(pasta_caso / f"sessao{sufixo}.jsonl", encoding="utf-8") if l.strip()]
    resultado = next((e for e in reversed(eventos) if e.get("type") == "result"), {})
    inicio, fim = eventos[0]["ts"], eventos[-1]["ts"]
    if estourou is None:
        duracao = (datetime.datetime.fromisoformat(fim) - datetime.datetime.fromisoformat(inicio)).total_seconds()
        estourou = not resultado and duracao >= LIMITE_S
    src = BASE / f"{caso}{sufixo}" / "src"
    registro = {
        "agente": "Claude Code (claude -p)",
        "versao_cli": subprocess.run([shutil.which("claude"), "--version"], capture_output=True, text=True).stdout.strip(),
        "modelo": MODELO, "inicio": inicio, "fim": fim, "limite_s": LIMITE_S, "estourou_limite": estourou,
        "erro": bool(resultado.get("is_error")), "num_turns": resultado.get("num_turns"),
        "custo_usd_informado": resultado.get("total_cost_usd"),
        "arquivos_alterados": git(src, "diff", "--name-only", "HEAD").split(),
        "log": f"sessao{sufixo}.jsonl", "patch": f"patch-ia{sufixo}.diff",
    }
    manifesto.setdefault("sessoes", {})[str(repeticao)] = registro
    (pasta_caso / "manifesto.json").write_text(json.dumps(manifesto, ensure_ascii=False, indent=1) + "\n",
                                               encoding="utf-8", newline="\n")
    return registro


def main():
    args = sys.argv[1:]
    paralelo = 1
    if "--paralelo" in args:
        i = args.index("--paralelo")
        paralelo = int(args[i + 1])
        del args[i:i + 2]
    repeticao = 0
    if "--repeticao" in args:
        i = args.index("--repeticao")
        repeticao = int(args[i + 1])
        del args[i:i + 2]
    if args == ["--todos"]:
        args = []
        for p in sorted(CASOS.iterdir()):
            m = p / "manifesto.json"
            if m.exists() and str(repeticao) not in json.loads(m.read_text(encoding="utf-8")).get("sessoes", {}):
                args.append(p.name)
    with concurrent.futures.ThreadPoolExecutor(paralelo) as pool:
        futuros = {pool.submit(executar, caso, repeticao): caso for caso in args}
        for futuro in concurrent.futures.as_completed(futuros):
            try:
                caso, rep, reg = futuro.result()
                print(f"{caso} r{rep}: {reg['num_turns']} turnos, {len(reg['arquivos_alterados'])} arquivos, "
                      f"erro={reg['erro']} estourou={reg['estourou_limite']}", flush=True)
            except LimiteDeUso as e:
                print(f"LIMITE DE USO: {e}. Interrompendo; rode de novo depois da renovação.", flush=True)
                pool.shutdown(cancel_futures=True)
                sys.exit(2)


if __name__ == "__main__":
    main()
