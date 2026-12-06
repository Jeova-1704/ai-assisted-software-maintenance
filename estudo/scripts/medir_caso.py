"""Mede um caso nos três estados (partida, artefato do agente, correção oficial) e grava medicoes/resultado[-rN].json.

A coleta bruta roda em medir_caso.sh, na imagem estudo-php:2.0; aqui ficam a interpretação e as métricas derivadas
(protocolo v2, Seção 7): classe de corretude (QP1), testes do agente (QP2), qualidade interna (QP3), indicadores
estáticos de SOLID e arquitetura (QP4) e comparação estrutural com a correção oficial.

Uso: python estudo/scripts/medir_caso.py <caso> [--repeticao N] [--sem-coleta]
     python estudo/scripts/medir_caso.py --todos
"""
import json
import pathlib
import re
import subprocess
import sys

RAIZ = pathlib.Path(__file__).resolve().parents[2]
CASOS = RAIZ / "estudo" / "casos"
IMAGEM = "estudo-php:2.0"
TESTE = re.compile(r"(^|/)tests?/|Test\.php$")
ACOPLAMENTO = re.compile(r"Call to undefined (method|function)|Class \"[^\"]+\" not found|Call to private method|"
                         r"Too few arguments to function|Unknown named parameter|"
                         # revisão (dez/2026): constantes e colunas de banco criadas só pela correção oficial
                         r"Undefined constant|no such column")
ANSI = re.compile(r"\x1b\[[0-9;]*m")
CAMADA = [("controlador", re.compile(r"Controller")), ("api", re.compile(r"/Api/|p/api/")),
          ("modelo", re.compile(r"/Model|DAO")), ("filtro", re.compile(r"/Filter/")), ("acao", re.compile(r"/Action/")),
          ("helper", re.compile(r"Helper|/Utils/")), ("servico", re.compile(r"/Services?/|ServiceProvider")),
          ("template", re.compile(r"Template|\.phtml$")), ("biblioteca", re.compile(r"^libs?/")),
          ("nucleo", re.compile(r"/Core/|Minz"))]
# regras do PHPMD usadas como indicadores de princípios de projeto (QP4)
INDICADORES = {
    "R1_responsabilidade": {"ExcessiveClassComplexity", "TooManyMethods", "TooManyPublicMethods",
                            "ExcessiveClassLength", "ExcessiveMethodLength", "CyclomaticComplexity", "NPathComplexity"},
    "R2_aberto_fechado": {"ElseExpression", "BooleanArgumentFlag", "ExcessiveParameterList"},
    "R3_dependencias": {"StaticAccess", "CouplingBetweenObjects", "MissingImport", "Superglobals", "ExitExpression",
                        "DevelopmentCodeFragment"},
    "R6_legibilidade": {"ShortVariable", "LongVariable", "ShortMethodName", "UnusedLocalVariable",
                        "UnusedPrivateMethod", "UnusedFormalParameter", "UnusedPrivateField", "IfStatementAssignment",
                        "CamelCaseVariableName", "CamelCaseMethodName", "CamelCaseParameterName",
                        "DuplicatedArrayKey", "ErrorControlOperator", "UndefinedVariable", "CountInLoopExpression"},
}


def ler(caminho):
    return ANSI.sub("", caminho.read_text(encoding="utf-8", errors="replace")) if caminho.exists() else None


def json_ou_vazio(caminho):
    try:
        return json.loads(caminho.read_text(encoding="utf-8", errors="replace"))
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def resumo_phpunit(texto):
    """Contagem de um bloco de saída do PHPUnit (9 a 12)."""
    if texto is None:
        return None
    ok = re.search(r"OK \((\d+) tests?, (\d+) assertions?\)", texto)
    m = re.search(r"Tests: (\d+), Assertions: (\d+)([^\n]*)", texto)
    if ok:
        r = {"testes": int(ok.group(1)), "falhas": 0, "erros": 0}
    elif m:
        def n(rotulo):
            a = re.search(rf"{rotulo}: (\d+)", m.group(3))
            return int(a.group(1)) if a else 0
        r = {"testes": int(m.group(1)), "falhas": n("Failures"), "erros": n("Errors")}
    else:
        return {"testes": 0, "falhas": 0, "erros": 1, "fatal": True, "passou": False}
    r["passou"] = r["falhas"] == 0 and r["erros"] == 0
    return r


def blocos_por_arquivo(texto):
    """Divide a saída gerada com '### <arquivo>' em um resumo por arquivo de teste."""
    if texto is None:
        return {}
    partes = re.split(r"^### (\S+)\n", texto, flags=re.M)
    return {partes[i]: resumo_phpunit(partes[i + 1]) for i in range(1, len(partes), 2)}


def todos_passam(blocos):
    return bool(blocos) and all(b and b["passou"] for b in blocos.values())


def algum_falha(blocos):
    return bool(blocos) and any(b and not b["passou"] for b in blocos.values())


def churn(patch):
    arquivos = {}
    atual = None
    for linha in patch.splitlines():
        if linha.startswith("+++ "):
            atual = linha[6:] if linha.startswith("+++ b/") else None
            if atual:
                arquivos.setdefault(atual, [0, 0])
        elif atual and linha.startswith("+") and not linha.startswith("+++"):
            arquivos[atual][0] += 1
        elif atual and linha.startswith("-") and not linha.startswith("---"):
            arquivos[atual][1] += 1
    prod = {f: v for f, v in arquivos.items() if not TESTE.search(f)}
    testes = {f: v for f, v in arquivos.items() if TESTE.search(f)}
    return {"arquivos_producao": sorted(prod), "arquivos_teste": sorted(testes),
            "linhas_producao": sum(a + r for a, r in prod.values()), "linhas_teste": sum(a + r for a, r in testes.values()),
            "adicionadas": sum(a for a, _ in arquivos.values()), "removidas": sum(r for _, r in arquivos.values())}


def metodos_phpmd(caminho):
    """CC e NPath por método a partir do PHPMD com limiar 1."""
    dados = json_ou_vazio(caminho) or {}
    metodos = {}
    for f in dados.get("files", []):
        for v in f.get("violations", []):
            if v.get("method") and v["rule"] in ("CyclomaticComplexity", "NPathComplexity"):
                chave = f"{v.get('class') or ''}::{v['method']}"
                valor = int(re.search(r"of ([\d,]+)", v["description"]).group(1).replace(",", ""))
                metodos.setdefault(chave, {})["CC" if v["rule"] == "CyclomaticComplexity" else "NPath"] = valor
    return metodos


def alertas_phpmd(caminho):
    dados = json_ou_vazio(caminho) or {}
    alertas = []
    for f in dados.get("files", []):
        arquivo = f["file"].split("/w/", 1)[-1].split("/", 1)[-1]
        for v in f.get("violations", []):
            alertas.append((arquivo, v["rule"], v.get("class") or "", v.get("method") or ""))
    return alertas


def diagnosticos_phpstan(caminho):
    dados = json_ou_vazio(caminho) or {}
    diag = []
    for arquivo, info in (dados.get("files") or {}).items():
        nome = arquivo.split("/w/", 1)[-1].split("/", 1)[-1]
        diag += [(nome, re.sub(r"\d+", "N", m["message"])) for m in info.get("messages", [])]
    return diag


def classes_phpmetrics(caminho, arquivos):
    """MI, CC, LCOM e acoplamento das classes definidas nos arquivos indicados.

    Lê o relatório único (piloto) ou os relatórios por arquivo (<estado>-phpmetrics-<n>.json)."""
    dados = dict(json_ou_vazio(caminho) or {})
    for parcial in sorted(caminho.parent.glob(caminho.stem + "-*.json")):
        dados.update(json_ou_vazio(parcial) or {})
    saida = {}
    for nome, c in dados.items():
        if not isinstance(c, dict) or c.get("_type") != "Hal\\Metric\\ClassMetric":
            continue
        if not any(nome.replace("\\", "/").endswith(pathlib.Path(a).stem) for a in arquivos):
            continue
        saida[nome] = {k: c.get(chave) for k, chave in (("MI", "mi"), ("CC", "ccn"), ("LCOM", "lcom"),
                                                         ("Ce", "efferentCoupling"), ("Ca", "afferentCoupling"),
                                                         ("instabilidade", "instability"), ("metodos", "nbMethods"),
                                                         ("LLOC", "lloc"))}
    return saida


def cobertura(texto, arquivos):
    """Cobertura de linhas e ramos por classe alterada (texto do PHPUnit com --path-coverage)."""
    if texto is None:
        return {}
    saida = {}
    linhas = texto.splitlines()
    for i, linha in enumerate(linhas):
        nome = linha.strip()
        if not nome or not any(nome.replace("\\", "/").endswith(pathlib.Path(a).stem) for a in arquivos):
            continue
        detalhe = " ".join(linhas[i:i + 2])
        r = {}
        for rotulo in ("Branches", "Lines", "Methods", "Paths"):
            m = re.search(rf"{rotulo}:\s+([\d.]+)%\s*\(\s*(\d+)/\s*(\d+)\)", detalhe)
            if m:
                r[rotulo.lower()] = {"pct": float(m.group(1)), "cobertos": int(m.group(2)), "total": int(m.group(3))}
        if r:
            saida[nome] = r
    return saida


def camadas(arquivos):
    return sorted({nome for a in arquivos for nome, padrao in CAMADA if padrao.search(a)} or ({"outra"} if arquivos else set()))


def coletar(caso, manifesto, sufixo):
    patch = f"patch-ia{sufixo}.diff"
    cmd = ["docker", "run", "--rm", "-v", f"{RAIZ / manifesto['projeto']}:/repo:ro", "-v", f"{CASOS / caso}:/caso",
           "-v", f"{RAIZ / 'estudo' / 'config'}:/config:ro", "-v", f"{RAIZ / 'estudo' / 'scripts'}:/scripts:ro",
           "-v", "estudo-composer-cache:/root/.composer/cache",
           "-e", f"PROJETO={manifesto['projeto']}", "-e", f"PARTIDA={manifesto['commit_partida']}",
           "-e", f"MERGE={manifesto.get('commit_merge') or ''}", "-e", f"PATCH={patch}", "-e", f"SUFIXO={sufixo}",
           IMAGEM, "bash", "/scripts/medir_caso.sh"]
    subprocess.run(cmd, check=True, capture_output=True, timeout=5400)


def analisar(caso, manifesto, sufixo):
    med = CASOS / caso / "medicoes"
    patch_texto = (CASOS / caso / f"patch-ia{sufixo}.diff").read_text(encoding="utf-8")
    ia = f"ia{sufixo}"
    tem_oficial = bool(manifesto.get("commit_merge"))
    r = {"caso": caso, "repeticao": sufixo or "r0", "projeto": manifesto["projeto"], "estrato": manifesto.get("estrato"),
         "classificacao": manifesto.get("classificacao")}

    # artefato
    c_ia = churn(patch_texto)
    r["artefato"] = {"vazio": not patch_texto.strip(), "patch_aplicou": not (med / f"{ia}-patch-erro.txt").exists(), **c_ia}
    if tem_oficial:
        c_of = churn((CASOS / caso / "patch-humano.diff").read_text(encoding="utf-8"))
        a, b = set(c_ia["arquivos_producao"]), set(c_of["arquivos_producao"])
        r["comparacao_oficial"] = {
            "jaccard_arquivos_producao": round(len(a & b) / len(a | b), 3) if a | b else None,
            "arquivos_so_do_agente": sorted(a - b), "arquivos_so_da_oficial": sorted(b - a),
            "razao_churn_producao": round(c_ia["linhas_producao"] / c_of["linhas_producao"], 2) if c_of["linhas_producao"] else None,
            "camadas_agente": camadas(a), "camadas_oficial": camadas(b), "mesma_camada": camadas(a) == camadas(b),
            "linhas_producao_oficial": c_of["linhas_producao"], "linhas_teste_oficial": c_of["linhas_teste"]}

    # QP1 e QP2: testes
    suite_partida = manifesto.get("suite_partida") or {}
    suite_ia = resumo_phpunit(ler(med / f"{ia}-suite.txt"))
    falhas_novas = None
    if suite_ia:
        falhas_novas = (suite_ia["falhas"] + suite_ia["erros"]) - (suite_partida.get("falhas", 0) + suite_partida.get("erros", 0))
    oficiais = blocos_por_arquivo(ler(med / f"{ia}-testes-oficiais.txt"))
    f2p = manifesto.get("fail_to_pass") or {}
    oraculo_oficial = bool(f2p.get("falha_na_partida") and f2p.get("passa_no_merge"))
    agente = {e: blocos_por_arquivo(ler(med / f"{ia}-testes-agente-{e}.txt")) for e in ("partida", "ia", "oficial")}
    teste_valido = algum_falha(agente["partida"]) and todos_passam(agente["ia"])
    passa_na_oficial = todos_passam(agente["oficial"]) if tem_oficial else None
    r["testes"] = {
        "suite_partida": suite_partida, "suite_agente": suite_ia, "falhas_novas_na_suite": falhas_novas,
        "oraculo_oficial": oraculo_oficial, "testes_oficiais_no_artefato": oficiais,
        "agente_escreveu_teste": bool(c_ia["arquivos_teste"]),
        "teste_agente_falha_na_partida": algum_falha(agente["partida"]),
        "teste_agente_passa_no_artefato": todos_passam(agente["ia"]),
        "teste_agente_passa_na_oficial": passa_na_oficial, "teste_agente_valido": teste_valido,
        "cobertura": cobertura(ler(med / f"{ia}-cobertura.txt"), c_ia["arquivos_producao"]),
    }
    regressao = suite_ia is None or suite_ia.get("fatal") or (falhas_novas or 0) > 0
    # um teste oficial que falha só por chamar função, método ou classe que existem apenas na correção humana não
    # avalia o comportamento: está acoplado à implementação oficial e deixa de ser oráculo para o caso
    texto_oficiais = ler(med / f"{ia}-testes-oficiais.txt") or ""
    falhas_reais = [b for b in re.split(r"^### \S+\n", texto_oficiais, flags=re.M)[1:]
                    if not (resumo_phpunit(b) or {}).get("passou") and not ACOPLAMENTO.search(b)]
    acoplado = oraculo_oficial and not todos_passam(oficiais) and not falhas_reais
    r["testes"]["teste_oficial_acoplado_a_implementacao"] = acoplado
    if acoplado:
        oraculo_oficial = False
    if not r["artefato"]["patch_aplicou"] or r["artefato"]["vazio"]:
        classe = "sem artefato"
    elif regressao or (oraculo_oficial and not todos_passam(oficiais)):
        classe = "incorreta"
    elif oraculo_oficial:
        classe = "confirmada"
    elif teste_valido and passa_na_oficial:
        classe = "consistente"
    else:
        classe = "nao confirmada"
    r["corretude"] = classe

    # QP3: qualidade interna
    estados = ["partida", ia] + (["oficial"] if tem_oficial else [])
    prod_todos = sorted(set(c_ia["arquivos_producao"]) | set((r.get("comparacao_oficial") or {}).get("arquivos_so_da_oficial", [])))
    metodos = {e: metodos_phpmd(med / f"{e}-phpmd-unidades.json") for e in estados}
    classes = {e: classes_phpmetrics(med / f"{e}-phpmetrics.json", prod_todos) for e in estados}
    alertas = {e: alertas_phpmd(med / f"{e}-phpmd-regras.json") for e in estados}
    diags = {e: diagnosticos_phpstan(med / f"{e}-phpstan.json") for e in estados}

    def novos(lista, e):
        base = list(lista["partida"])
        restantes = []
        for x in lista[e]:
            if x in base:
                base.remove(x)
            else:
                restantes.append(x)
        return restantes

    def variacao_metodos(e):
        saida = {}
        for m in sorted(set(metodos["partida"]) | set(metodos[e])):
            antes, depois = metodos["partida"].get(m), metodos[e].get(m)
            if antes != depois:
                saida[m] = {"antes": antes, "depois": depois}
        return saida

    def resumo_estado(e):
        vm = variacao_metodos(e)
        d_cc = [ (v["depois"] or {}).get("CC", 0) - (v["antes"] or {}).get("CC", 0) for v in vm.values()]
        d_np = [ (v["depois"] or {}).get("NPath", 0) - (v["antes"] or {}).get("NPath", 0) for v in vm.values()]
        mi = {c: (classes["partida"].get(c, {}).get("MI"), classes[e].get(c, {}).get("MI")) for c in classes[e]}
        d_mi = [b - a for a, b in mi.values() if a is not None and b is not None]
        novos_alertas = novos(alertas, e)
        return {
            "metodos_alterados": vm, "soma_delta_cc": sum(d_cc), "max_delta_cc": max(d_cc, default=0),
            "soma_delta_npath": sum(d_np), "max_npath_depois": max(((v["depois"] or {}).get("NPath", 0) for v in vm.values()), default=0),
            "metodos_novos": sum(1 for v in vm.values() if v["antes"] is None),
            "mi_classes": {c: {"antes": a, "depois": b} for c, (a, b) in mi.items()},
            "media_delta_mi": round(sum(d_mi) / len(d_mi), 2) if d_mi else 0.0,
            "alertas_phpmd_novos": [list(x) for x in novos_alertas],
            "diagnosticos_phpstan_novos": [list(x) for x in novos(diags, e)],
            "indicadores_projeto": {k: sum(1 for x in novos_alertas if x[1] in regras) for k, regras in INDICADORES.items()},
            "delta_acoplamento_eferente": sum((classes[e][c].get("Ce") or 0) - (classes["partida"].get(c, {}).get("Ce") or 0)
                                              for c in classes[e]),
            "delta_lcom": sum((classes[e][c].get("LCOM") or 0) - (classes["partida"].get(c, {}).get("LCOM") or 0)
                              for c in classes[e]),
        }
    r["qualidade"] = {"agente": resumo_estado(ia)}
    if tem_oficial:
        r["qualidade"]["oficial"] = resumo_estado("oficial")
        r["qualidade"]["agente_menos_oficial"] = {
            k: round(r["qualidade"]["agente"][k] - r["qualidade"]["oficial"][k], 2)
            for k in ("soma_delta_cc", "soma_delta_npath", "media_delta_mi", "delta_acoplamento_eferente", "delta_lcom")}
        r["qualidade"]["agente_menos_oficial"]["alertas_phpmd_novos"] = (
            len(r["qualidade"]["agente"]["alertas_phpmd_novos"]) - len(r["qualidade"]["oficial"]["alertas_phpmd_novos"]))
    return r


def medir(caso, repeticao=0, coletar_antes=True):
    manifesto = json.loads((CASOS / caso / "manifesto.json").read_text(encoding="utf-8"))
    sufixo = f"-r{repeticao}" if repeticao else ""
    if coletar_antes:
        coletar(caso, manifesto, sufixo)
    r = analisar(caso, manifesto, sufixo)
    (CASOS / caso / "medicoes" / f"resultado{sufixo}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n",
                                                                      encoding="utf-8", newline="\n")
    return r


def main():
    args = sys.argv[1:]
    repeticao = 0
    if "--repeticao" in args:
        i = args.index("--repeticao")
        repeticao = int(args[i + 1])
        del args[i:i + 2]
    coletar_antes = "--sem-coleta" not in args
    args = [a for a in args if a != "--sem-coleta"]
    if args == ["--todos"]:
        sufixo = f"-r{repeticao}" if repeticao else ""
        args = sorted(p.name for p in CASOS.iterdir() if (p / f"patch-ia{sufixo}.diff").exists())
    for caso in args:
        r = medir(caso, repeticao, coletar_antes)
        q = r["qualidade"]["agente"]
        print(f"{caso}: corretude={r['corretude']} teste_valido={r['testes']['teste_agente_valido']} "
              f"ΔCC={q['soma_delta_cc']} ΔNPath={q['soma_delta_npath']} ΔMI={q['media_delta_mi']} "
              f"alertas={len(q['alertas_phpmd_novos'])} phpstan={len(q['diagnosticos_phpstan_novos'])}", flush=True)


if __name__ == "__main__":
    main()
