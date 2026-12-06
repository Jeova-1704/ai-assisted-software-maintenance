"""Métricas do processo de resolução a partir do log JSONL de uma sessão do agente (protocolo v2, Seção 7.5).

Aceita os dois formatos usados no estudo:
- Claude Code (`claude -p --output-format stream-json --verbose`), usado nas 50 issues;
- Codex CLI (`codex exec --json`), usado no piloto.

Uso: python estudo/scripts/analisar_log.py <sessao.jsonl> [<sessao-2.jsonl> ...] [--json]

Várias interações da mesma issue (ex.: rodada 1 e rodada 2 do piloto) são somadas quando passadas juntas.
Se cada linha tiver o campo "ts" (ISO 8601), acrescentado pelo script de execução, calcula também a duração da
sessão e o tempo até a primeira edição.
"""
import json
import re
import sys
from datetime import datetime

CATEGORIAS = [
    ("ambiente_externo", re.compile(r"\.codex[\\/](plugins|skills)|SKILL\.md|AGENTS\.md", re.I)),
    ("teste", re.compile(r"phpunit|rodar-testes|composer\s+(run\s+)?test|make\s+test|pest\b", re.I)),
    ("git", re.compile(r"(^|[\s;'\"])git\s", re.I)),
    ("busca", re.compile(r"(^|[\s;'\"])(rg|grep|Select-String|Get-ChildItem|ls|dir|find)\b", re.I)),
    ("leitura", re.compile(r"Get-Content|(^|[\s;'\"])(cat|type|head|tail|sed\s+-n|more)\b", re.I)),
    ("verificacao_ambiente", re.compile(r"Get-Command|docker\s+version|php\s+-v|which\s", re.I)),
]
ARQUIVO_FONTE = re.compile(r"[\w./\\-]+\.(php|js|phtml|twig|html|css|sql)\b")
# acesso ao material do estudo (correções oficiais, manifestos) a partir da sessão do agente
FORA_DA_PASTA = re.compile(r"manuntencao-e-evolucao|projetos[\\/]faculdade|estudo[\\/]casos|patch-humano|\.claude[\\/]projects",
                           re.I)


def carregar(caminho):
    for linha in open(caminho, encoding="utf-8-sig"):
        linha = linha.strip()
        if linha:
            try:
                yield json.loads(linha)
            except json.JSONDecodeError:
                continue


def categorias(comando):
    """Um comando composto (ex.: leitura seguida de teste) conta em todas as categorias que contém."""
    encontradas = [nome for nome, padrao in CATEGORIAS if padrao.search(comando)]
    return encontradas or ["outros"]


def normalizar(caminho):
    caminho = caminho.replace("\\", "/")
    for raiz in ("/app/", "/tests/", "/libs/", "/lib/", "/p/", "/cli/"):
        if raiz in caminho:
            return caminho[caminho.index(raiz) + 1:]
    return caminho.split("/src/", 1)[-1].lstrip("./")


def acoes_codex(eventos):
    """Converte o log do Codex numa sequência de ações (tipo, detalhe, falhou, ts) e no uso de tokens."""
    acoes, uso, interacoes = [], {"entrada": 0, "entrada_cache": 0, "saida": 0, "raciocinio": 0}, 0
    for e in eventos:
        tipo, item, ts = e.get("type"), e.get("item") or {}, e.get("ts")
        if tipo == "turn.completed":
            interacoes += 1
            u = e.get("usage") or {}
            uso["entrada"] += u.get("input_tokens", 0)
            uso["entrada_cache"] += u.get("cached_input_tokens", 0)
            uso["saida"] += u.get("output_tokens", 0)
            uso["raciocinio"] += u.get("reasoning_output_tokens", 0)
        if tipo != "item.completed":
            continue
        if item.get("type") == "agent_message":
            acoes.append(("mensagem", "", False, ts))
        elif item.get("type") == "command_execution":
            falhou = item.get("exit_code") not in (0, None) or item.get("status") == "failed"
            acoes.append(("comando", item.get("command", ""), falhou, ts))
        elif item.get("type") == "file_change":
            for c in item.get("changes", []):
                acoes.append(("edicao", c["path"], False, ts))
    return acoes, uso, interacoes, {}


def acoes_claude(eventos):
    """Converte o log stream-json do Claude Code; ferramentas Read/Glob/Grep/Edit/Write viram ações equivalentes."""
    acoes, pendentes, uso, interacoes, final = [], {}, {"entrada": 0, "entrada_cache": 0, "saida": 0, "raciocinio": 0}, 0, {}
    for e in eventos:
        tipo, ts = e.get("type"), e.get("ts")
        if tipo == "assistant":
            for bloco in (e.get("message") or {}).get("content", []):
                if bloco.get("type") == "text" and bloco.get("text", "").strip():
                    acoes.append(("mensagem", "", False, ts))
                elif bloco.get("type") == "tool_use":
                    pendentes[bloco["id"]] = (bloco["name"], bloco.get("input") or {}, ts)
        elif tipo == "user":
            conteudo = (e.get("message") or {}).get("content", [])
            for bloco in conteudo if isinstance(conteudo, list) else []:
                if bloco.get("type") != "tool_result" or bloco.get("tool_use_id") not in pendentes:
                    continue
                nome, entrada, ts_uso = pendentes.pop(bloco["tool_use_id"])
                falhou = bool(bloco.get("is_error"))
                if nome == "Bash":
                    acoes.append(("comando", entrada.get("command", ""), falhou, ts_uso))
                elif nome == "Read":
                    acoes.append(("leitura", entrada.get("file_path", ""), falhou, ts_uso))
                elif nome in ("Glob", "Grep"):
                    acoes.append(("busca", entrada.get("pattern", ""), falhou, ts_uso))
                elif nome in ("Edit", "Write", "MultiEdit"):
                    acoes.append(("edicao", entrada.get("file_path", ""), falhou, ts_uso))
                else:
                    acoes.append(("outra_ferramenta", nome, falhou, ts_uso))
        elif tipo == "result":
            interacoes += 1
            u = e.get("usage") or {}
            uso["entrada"] += u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
            uso["entrada_cache"] += u.get("cache_read_input_tokens", 0)
            uso["saida"] += u.get("output_tokens", 0)
            final = {"turnos": e.get("num_turns"), "duracao_ms_informada": e.get("duration_ms"),
                     "custo_usd_informado": e.get("total_cost_usd"), "erro": e.get("is_error"),
                     "bloqueios_de_permissao": len(e.get("permission_denials") or [])}
    return acoes, uso, interacoes, final


def analisar(caminhos):
    eventos = [e for c in caminhos for e in carregar(c)]
    formato = "claude" if any(e.get("type") == "system" for e in eventos) else "codex"
    acoes, uso, interacoes, final = (acoes_claude if formato == "claude" else acoes_codex)(eventos)

    m = {"formato": formato, "interacoes": interacoes, "mensagens_do_agente": 0, "acoes": 0, "acoes_com_falha": 0,
         "comandos": 0, "comandos_com_falha": 0, "por_categoria": {}, "execucoes_de_teste": 0, "testes_com_falha": 0,
         "eventos_de_edicao": 0, "ciclos_editar_testar": 0}
    lidos, editados = set(), set()
    editou_desde_teste = False
    primeira_edicao = None
    m["acessos_ao_material_do_estudo"] = sum(1 for _, detalhe, _, _ in acoes if FORA_DA_PASTA.search(detalhe or ""))
    for tipo, detalhe, falhou, ts in acoes:
        if tipo == "mensagem":
            m["mensagens_do_agente"] += 1
            continue
        m["acoes"] += 1
        m["acoes_com_falha"] += falhou
        cats = []
        if tipo == "comando":
            m["comandos"] += 1
            m["comandos_com_falha"] += falhou
            cats = categorias(detalhe)
            if "leitura" in cats:
                lidos.update(normalizar(a.group(0)) for a in ARQUIVO_FONTE.finditer(detalhe) if ".codex" not in a.group(0))
        elif tipo == "leitura":
            cats = ["leitura"]
            lidos.add(normalizar(detalhe))
        elif tipo == "busca":
            cats = ["busca"]
        elif tipo == "edicao":
            cats = ["edicao"]
            m["eventos_de_edicao"] += 1
            editados.add(normalizar(detalhe))
            editou_desde_teste = True
            primeira_edicao = primeira_edicao or ts
        else:
            cats = ["outra_ferramenta"]
        for cat in cats:
            m["por_categoria"][cat] = m["por_categoria"].get(cat, 0) + 1
        if "teste" in cats:
            m["execucoes_de_teste"] += 1
            m["testes_com_falha"] += falhou
            if editou_desde_teste:
                m["ciclos_editar_testar"] += 1
                editou_desde_teste = False
    m.update(final)
    m["arquivos_lidos"] = sorted(lidos)
    m["arquivos_editados"] = sorted(editados)
    m["razao_leitura_edicao"] = round(len(lidos) / len(editados), 2) if editados else None
    m["tokens_entrada"], m["tokens_entrada_cache"] = uso["entrada"], uso["entrada_cache"]
    m["tokens_saida"], m["tokens_raciocinio"] = uso["saida"], uso["raciocinio"]
    m["ambiente_contaminado"] = m["por_categoria"].get("ambiente_externo", 0) > 0
    marcas = [datetime.fromisoformat(e["ts"].replace("Z", "+00:00")) for e in eventos if e.get("ts")]
    if marcas:
        m["duracao_s"] = round((marcas[-1] - marcas[0]).total_seconds())
        m["ate_primeira_edicao_s"] = (round((datetime.fromisoformat(primeira_edicao.replace("Z", "+00:00"))
                                             - marcas[0]).total_seconds()) if primeira_edicao else None)
    else:
        m["duracao_s"] = m["ate_primeira_edicao_s"] = None
    return m


if __name__ == "__main__":
    arquivos = [a for a in sys.argv[1:] if a != "--json"]
    r = analisar(arquivos)
    if "--json" in sys.argv:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        for chave, valor in r.items():
            print(f"{chave}: {valor}")
