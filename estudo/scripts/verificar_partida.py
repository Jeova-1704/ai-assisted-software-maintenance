"""Verificação executável dos casos no commit de partida (protocolo v2, Seção 5).

Para cada caso de estudo/casos/:
1. roda a suíte unitária no commit de partida (referência para "sem regressões" na QP1);
2. se o PR humano trouxe testes unitários, aplica esses arquivos de teste sobre a partida (devem falhar, confirmando
   C1) e roda os mesmos arquivos no commit de merge (devem passar): o par fail-to-pass usado na QP1.

Tudo roda na imagem estudo-php:2.0, sem alterar os clones (a árvore do commit é extraída dentro do contêiner).
Saídas em estudo/casos/<caso>/medicoes/ e resumo no manifesto.json.

Uso: python estudo/scripts/verificar_partida.py [caso ...]   (sem argumentos, todos os casos)
     python estudo/scripts/verificar_partida.py --reanalisar  (só relê as saídas gravadas)
"""
import json
import pathlib
import re
import subprocess
import sys

RAIZ = pathlib.Path(__file__).resolve().parents[2]
CASOS = RAIZ / "estudo" / "casos"
IMAGEM = "estudo-php:2.0"
SUITE = {
    # cópia da configuração do projeto sem parar no primeiro erro, para contar todos os resultados (como no piloto)
    "kanboard": "sed -e 's/stopOnError=\"true\"/stopOnError=\"false\"/' -e 's/stopOnFailure=\"true\"/stopOnFailure=\"false\"/' tests/units.sqlite.xml > tests/units.estudo.xml && vendor/bin/phpunit -c tests/units.estudo.xml",
    "freshrss": "vendor/bin/phpunit --bootstrap ./tests/bootstrap.php",
}
ALVO_SUITE = {"kanboard": "", "freshrss": "./tests"}
UNITARIO = {"kanboard": re.compile(r"^tests/units/.+Test\.php$"), "freshrss": re.compile(r"^tests/.+Test\.php$")}


def extrair(commit, destino="/work/src"):
    return (f"export GIT_INDEX_FILE=/tmp/idx-$$ && git --git-dir=/repo/.git read-tree {commit} && "
            f"git --git-dir=/repo/.git checkout-index -a -f --prefix={destino}/ && cd {destino} && "
            "composer install -q --no-interaction --no-progress --ignore-platform-req=php 2>&1 | tail -3")


def rodar(projeto, script, timeout=1800):
    repo = RAIZ / projeto
    cmd = ["docker", "run", "--rm", "--network", "bridge", "-v", f"{repo}:/repo:ro",
           "-v", "estudo-composer-cache:/root/.composer/cache", IMAGEM, "bash", "-c", script]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    return r.returncode, r.stdout + r.stderr


def contagem(saida):
    saida = re.sub(r"\x1b\[[0-9;]*m", "", saida)  # o PHPUnit 10+ colore o resumo
    m = re.search(r"Tests: (\d+), Assertions: (\d+)(.*)", saida)
    if m:
        resto = m.group(3)
        def n(rotulo):
            achado = re.search(rf"{rotulo}: (\d+)", resto)
            return int(achado.group(1)) if achado else 0
        return {"testes": int(m.group(1)), "assercoes": int(m.group(2)), "falhas": n("Failures"), "erros": n("Errors"),
                "ignorados": n("Skipped"), "avisos": n("Warnings")}
    m = re.search(r"OK \((\d+) tests?, (\d+) assertions?\)", saida)
    if m:
        return {"testes": int(m.group(1)), "assercoes": int(m.group(2)), "falhas": 0, "erros": 0, "ignorados": 0,
                "avisos": 0}
    return None


def verificar(pasta):
    manifesto = json.loads((pasta / "manifesto.json").read_text(encoding="utf-8"))
    projeto, partida, merge = manifesto["projeto"], manifesto["commit_partida"], manifesto["commit_merge"]
    medicoes = pasta / "medicoes"
    medicoes.mkdir(exist_ok=True)

    codigo, saida = rodar(projeto, f"{extrair(partida)} && {SUITE[projeto]} {ALVO_SUITE[projeto]} 2>&1 | tail -40")
    (medicoes / "partida-suite.txt").write_text(saida, encoding="utf-8")
    manifesto["suite_partida"] = contagem(saida)

    testes = [t for t in manifesto["testes_humanos"] if UNITARIO[projeto].match(t)]
    manifesto["testes_humanos_unitarios"] = testes
    if testes:
        lista = " ".join(testes)
        copia = " && ".join(f"mkdir -p $(dirname /work/src/{t}) && cp /work/merge/{t} /work/src/{t}" for t in testes)
        script = (f"{extrair(merge, '/work/merge')} >/dev/null && {extrair(partida)} && {copia} && "
                  + " ; ".join(f"echo '### {t}' && {SUITE[projeto]} {t} 2>&1 | tail -15" for t in testes))
        _, antes = rodar(projeto, script)
        script = f"{extrair(merge)} && " + " ; ".join(f"echo '### {t}' && {SUITE[projeto]} {t} 2>&1 | tail -15" for t in testes)
        _, depois = rodar(projeto, script)
        (medicoes / "f2p-partida.txt").write_text(antes, encoding="utf-8")
        (medicoes / "f2p-merge.txt").write_text(depois, encoding="utf-8")
        falha_antes = bool(re.search(r"FAILURES!|ERRORS!|Fatal error|Error:", antes))
        passa_depois = "FAILURES!" not in depois and "ERRORS!" not in depois and bool(re.search(r"OK \(", depois))
        manifesto["fail_to_pass"] = {"falha_na_partida": falha_antes, "passa_no_merge": passa_depois}
        manifesto["c1_confirmado"] = falha_antes and passa_depois
    else:
        manifesto["fail_to_pass"] = None
    (pasta / "manifesto.json").write_text(json.dumps(manifesto, ensure_ascii=False, indent=1) + "\n", encoding="utf-8",
                                          newline="\n")
    return manifesto


def reanalisar(pasta):
    """Relê as saídas já gravadas em medicoes/ e atualiza o manifesto, sem rodar contêineres."""
    caminho = pasta / "manifesto.json"
    manifesto = json.loads(caminho.read_text(encoding="utf-8"))
    manifesto["suite_partida"] = contagem((pasta / "medicoes" / "partida-suite.txt").read_text(encoding="utf-8"))
    caminho.write_text(json.dumps(manifesto, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return manifesto


def main():
    if sys.argv[1:2] == ["--reanalisar"]:
        for pasta in sorted(p for p in CASOS.iterdir() if (p / "medicoes" / "partida-suite.txt").exists()):
            print(f"{pasta.name}: suíte={reanalisar(pasta)['suite_partida']}")
        return
    nomes = sys.argv[1:] or sorted(p.name for p in CASOS.iterdir() if p.is_dir())
    for nome in nomes:
        m = verificar(CASOS / nome)
        print(f"{nome}: suíte={m['suite_partida']} f2p={m['fail_to_pass']}", flush=True)


if __name__ == "__main__":
    main()
