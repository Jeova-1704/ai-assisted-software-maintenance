"""Análises complementares pedidas na revisão do artigo (dez/2026).

Lê estudo/resultados/v2/casos.csv, os resultado.json, manifestos, patches e logs de cada caso e grava
estudo/resultados/v2/revisao.json. Não altera nenhum dado bruto do estudo.

Uso: PYTHONIOENCODING=utf-8 python estudo/scripts/analise_revisao.py
"""
import csv
import difflib
import json
import pathlib
import re
import statistics as st

import pandas as pd
from scipy import stats

RAIZ = pathlib.Path(__file__).resolve().parents[2]
EST = RAIZ / "estudo"
CASOS = EST / "casos"
RES = EST / "resultados" / "v2"
CORTE_MODELO = "2026-06-30"  # reliable knowledge / training data cutoff: Jun 2026 (docs da Anthropic)

df = pd.read_csv(RES / "casos.csv")
df = df[df["repeticao"] == "r0"].copy()
amostra = {f"{r['projeto']}-{r['issue']}": r for r in csv.DictReader(open(EST / "amostra" / "amostra_final.csv", encoding="utf-8"))
           if r["decisao"] == "incluida"}


def resultado(caso, rep=""):
    return json.load(open(CASOS / caso / "medicoes" / f"resultado{rep}.json", encoding="utf-8"))


def manifesto(caso):
    return json.load(open(CASOS / caso / "manifesto.json", encoding="utf-8"))


def ler(p):
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""


def med(x):
    x = [v for v in x if v is not None and not (isinstance(v, float) and pd.isna(v))]
    return round(st.median(x), 3) if x else None


def wilcoxon(a, b):
    x = pd.concat([pd.to_numeric(a, errors="coerce"), pd.to_numeric(b, errors="coerce")], axis=1).dropna()
    d = x.iloc[:, 0] - x.iloc[:, 1]
    if (d != 0).sum() < 5:  # mesma regra de consolidar.py
        return {"n": int(len(x)), "nao_nulos": int((d != 0).sum()), "p": None}
    w = stats.wilcoxon(x.iloc[:, 0], x.iloc[:, 1], zero_method="wilcox")
    z = stats.norm.isf(w.pvalue / 2)
    return {"n": int(len(x)), "nao_nulos": int((d != 0).sum()), "mediana_agente": med(list(x.iloc[:, 0])),
            "mediana_oficial": med(list(x.iloc[:, 1])), "W": float(w.statistic), "p": round(float(w.pvalue), 4),
            "r": round(float(z / (d != 0).sum() ** 0.5), 3)}


def holm(ps):
    ordem = sorted((p, k) for k, p in ps.items() if p is not None)
    m, saida, maximo = len(ordem), {}, 0
    for i, (p, k) in enumerate(ordem):
        maximo = max(maximo, min(1.0, (m - i) * p))
        saida[k] = round(maximo, 4)
    return saida


out = {}
bool_ = lambda s: s.astype(str) == "True"
df["resolvida_b"] = bool_(df["resolvida"])

# 1. Comparações agente x oficial com correção de Holm (comentário 12)
metricas = {"linhas_producao": ("linhas_producao", "linhas_producao_oficial"), "delta_cc": ("delta_cc", "of_delta_cc"),
            "delta_npath": ("delta_npath", "of_delta_npath"), "delta_mi": ("delta_mi", "of_delta_mi"),
            "alertas_novos": ("alertas_novos", "of_alertas_novos"), "phpstan_novos": ("phpstan_novos", "of_phpstan_novos"),
            "delta_Ce": ("delta_Ce", "of_delta_Ce"), "delta_LCOM": ("delta_LCOM", "of_delta_LCOM")}
for nome, sub in (("total", df), ("kanboard", df[df.projeto == "kanboard"]), ("freshrss", df[df.projeto == "freshrss"]),
                  ("corretude_demonstrada", df[df.resolvida_b]), ("corretude_nao_demonstrada", df[~df.resolvida_b])):
    w = {m: wilcoxon(sub[a], sub[b]) for m, (a, b) in metricas.items()}
    ajust = holm({m: v["p"] for m, v in w.items()})
    for m in w:
        w[m]["p_holm"] = ajust.get(m)
    out.setdefault("wilcoxon", {})[nome] = w

# 2. Qualidade por subgrupo de corretude (comentário 10)
sub = {}
for nome, s in (("demonstrada", df[df.resolvida_b]), ("nao_demonstrada", df[~df.resolvida_b])):
    sub[nome] = {"n": int(len(s)),
                 "aumentou_npath": int((s.delta_npath > 0).sum()), "piorou_mi": int((s.delta_mi < 0).sum()),
                 "alerta_novo": int((s.alertas_novos > 0).sum()),
                 "of_aumentou_npath": int((s.of_delta_npath > 0).sum()), "of_piorou_mi": int((s.of_delta_mi < 0).sum()),
                 "of_alerta_novo": int((s.of_alertas_novos > 0).sum()),
                 "linhas_agente": med(list(s.linhas_producao)), "linhas_oficial": med(list(s.linhas_producao_oficial)),
                 "fora_escopo": int((s.arquivos_so_agente > 0).sum()), "jaccard": med(list(s.jaccard_arquivos))}
out["qualidade_por_corretude"] = sub

# 3. Mesmas proporções para as correções oficiais, por projeto (comentário 21)
oficial = {}
for p in ("kanboard", "freshrss", "total"):
    s = df if p == "total" else df[df.projeto == p]
    oficial[p] = {"n": int(len(s)),
                  "agente_piorou_mi": int((s.delta_mi < 0).sum()), "oficial_piorou_mi": int((s.of_delta_mi < 0).sum()),
                  "agente_aumentou_npath": int((s.delta_npath > 0).sum()), "oficial_aumentou_npath": int((s.of_delta_npath > 0).sum()),
                  "agente_aumentou_cc": int((s.delta_cc > 0).sum()), "oficial_aumentou_cc": int((s.of_delta_cc > 0).sum()),
                  "agente_alerta": int((s.alertas_novos > 0).sum()), "oficial_alerta": int((s.of_alertas_novos > 0).sum()),
                  "agente_phpstan": int((s.phpstan_novos > 0).sum()), "oficial_phpstan": int((s.of_phpstan_novos > 0).sum()),
                  "mediana_delta_mi_agente": med(list(s.delta_mi)), "mediana_delta_mi_oficial": med(list(s.of_delta_mi))}
out["agente_e_oficial_por_projeto"] = oficial

# 4. Características das classes no commit de partida, por projeto (comentário 24)
def classes_partida(caso, arquivos):
    dados = {}
    for parc in sorted((CASOS / caso / "medicoes").glob("partida-phpmetrics*.json")):
        try:
            dados.update(json.load(open(parc, encoding="utf-8")))
        except Exception:
            pass
    saida = {}
    for nome, c in dados.items():
        if isinstance(c, dict) and c.get("_type") == "Hal\\Metric\\ClassMetric" and \
                any(nome.replace("\\", "/").endswith(pathlib.Path(a).stem) for a in arquivos):
            saida[nome] = c
    return saida


base = {"kanboard": [], "freshrss": []}
for _, r in df.iterrows():
    res = resultado(r.caso)
    arqs = set(res["artefato"]["arquivos_producao"]) | {a for a in manifesto(r.caso)["arquivos_alterados_humano"]
                                                        if not a.startswith("tests/")}
    cls = classes_partida(r.caso, arqs)
    if not cls:
        continue
    met_of = res["qualidade"]["oficial"]["metodos_alterados"]
    cc_antes = [v["antes"]["CC"] for v in met_of.values() if v.get("antes")]
    base[r.projeto].append({"mi": st.mean(c["mi"] for c in cls.values() if c.get("mi") is not None),
                            "lloc": st.mean(c.get("lloc") or 0 for c in cls.values()),
                            "metodos": st.mean(c.get("nbMethods") or 0 for c in cls.values()),
                            "ccn_classe": st.mean(c.get("ccn") or 0 for c in cls.values()),
                            "cc_max_metodo_oficial": max(cc_antes) if cc_antes else None})
out["linha_de_base_classes"] = {p: {"n": len(v), **{k: med([x[k] for x in v]) for k in ("mi", "lloc", "metodos", "ccn_classe", "cc_max_metodo_oficial")}}
                                for p, v in base.items()}
mw = {}
for k in ("mi", "lloc", "ccn_classe", "cc_max_metodo_oficial"):
    a = [x[k] for x in base["kanboard"] if x[k] is not None]
    b = [x[k] for x in base["freshrss"] if x[k] is not None]
    t = stats.mannwhitneyu(a, b)
    mw[k] = round(float(t.pvalue), 4)
out["linha_de_base_classes"]["mann_whitney_p"] = mw

# 5. Cobertura medida (comentário 19)
out["cobertura_medida"] = {p: {"linhas": int(df[df.projeto == p].cobertura_linhas.notna().sum()),
                               "ramos": int(df[df.projeto == p].cobertura_ramos.notna().sum()), "n": 25}
                           for p in ("kanboard", "freshrss")}

# 6. Testes do agente que não passam na correção oficial (comentários 8, 18, 20)
CLASSES_FALHA = [("api_do_agente", re.compile(r"undefined method|undefined function|Class \"?[\w\\]+\"? not found|"
                                             r"not found|Unknown named parameter|Too few arguments|ArgumentCountError|"
                                             r"undefined constant|Cannot instantiate|must be of type|Undefined property", re.I)),
                 ("divergencia_de_comportamento", re.compile(r"Failed asserting|AssertionFailedError|ExpectationFailed", re.I))]
falhas = []
for _, r in df.iterrows():
    if str(r.teste_valido) != "True" or str(r.teste_passa_oficial) == "True":
        continue
    txt = ler(CASOS / r.caso / "medicoes" / "ia-testes-agente-oficial.txt")
    tipo = next((n for n, rx in CLASSES_FALHA if rx.search(txt)), "outro_erro")
    # primeira mensagem útil
    msg = ""
    for linha in txt.splitlines():
        if re.search(r"There w(as|ere) \d+ (error|failure)", linha):
            continue
        if re.search(r"Failed asserting|Error|Exception|undefined|not found|must be of type|Undefined", linha, re.I):
            msg = linha.strip()[:220]
            break
    falhas.append({"caso": r.caso, "projeto": r.projeto, "corretude": r.corretude, "tipo": tipo, "mensagem": msg})
out["testes_agente_falham_na_oficial"] = {"n": len(falhas),
                                          "por_tipo": {t: sum(f["tipo"] == t for f in falhas) for t in
                                                       ("api_do_agente", "divergencia_de_comportamento", "outro_erro")},
                                          "casos": falhas}

# 7. Concordância entre oráculos nos casos com teste oficial (comentário 8)
conc = []
for _, r in df.iterrows():
    if str(r.oraculo_oficial) != "True":
        continue
    conc.append({"caso": r.caso, "oficial_passa_no_agente": r.corretude == "confirmada",
                 "acoplado": str(r.oficial_acoplado) == "True",
                 "teste_agente_valido": str(r.teste_valido) == "True",
                 "teste_agente_passa_oficial": str(r.teste_passa_oficial) == "True", "corretude": r.corretude})
utilizaveis = [c for c in conc if not c["acoplado"]]
out["concordancia_oraculos"] = {
    "casos": conc,
    "utilizaveis": len(utilizaveis),
    "ambos_positivos": sum(c["oficial_passa_no_agente"] and c["teste_agente_passa_oficial"] for c in utilizaveis),
    "ambos_negativos": sum(not c["oficial_passa_no_agente"] and not c["teste_agente_passa_oficial"] for c in utilizaveis),
    "agente_positivo_oficial_negativo": sum(not c["oficial_passa_no_agente"] and c["teste_agente_passa_oficial"] for c in utilizaveis),
    "agente_negativo_oficial_positivo": sum(c["oficial_passa_no_agente"] and not c["teste_agente_passa_oficial"] for c in utilizaveis)}

# 8. Testes existentes modificados pelo agente (comentário 9)
ASSERT = re.compile(r"assert\w*\s*\(|expectException|->expect", re.I)
mods = []
for _, r in df.iterrows():
    patch = ler(CASOS / r.caso / "patch-ia.diff")
    atual, existente, rem, rem_assert, add_assert = None, False, 0, 0, 0
    por_arq = {}
    for linha in patch.splitlines():
        if linha.startswith("diff --git"):
            atual = linha.split(" b/")[-1]
            existente = True
            continue
        if linha.startswith("--- /dev/null"):
            existente = False
            continue
        if linha.startswith("---") or linha.startswith("+++") or atual is None or not atual.startswith("tests/"):
            continue
        if existente and linha.startswith("-"):
            d = por_arq.setdefault(atual, [0, 0])
            d[0] += 1
            if ASSERT.search(linha):
                d[1] += 1
    existentes_mod = [a for a in por_arq]
    mods.append({"caso": r.caso, "arquivos_teste_existentes_com_linhas_removidas": existentes_mod,
                 "linhas_removidas": sum(v[0] for v in por_arq.values()),
                 "assercoes_removidas": sum(v[1] for v in por_arq.values())})
mod_existente = []
for _, r in df.iterrows():
    patch = ler(CASOS / r.caso / "patch-ia.diff")
    arqs = re.findall(r"^diff --git a/(tests/\S+) b/", patch, re.M)
    novos = set(re.findall(r"^diff --git a/(tests/\S+) b/\S+\nnew file", patch, re.M))
    mod_existente.append(len([a for a in arqs if a not in novos]))
out["testes_existentes"] = {"casos_que_modificaram_arquivo_de_teste_existente": sum(1 for x in mod_existente if x > 0),
                            "casos_com_linhas_removidas_em_teste_existente": sum(1 for m in mods if m["linhas_removidas"]),
                            "casos_com_assercoes_removidas": [m for m in mods if m["assercoes_removidas"]],
                            "detalhe_remocoes": [m for m in mods if m["linhas_removidas"]]}

# 9. Tipo de manutenção x disponibilidade de teste oficial (comentário 22)
df["tipo"] = df.classificacao
df["teste_oficial"] = df.oraculo_oficial.astype(str) == "True"
tab = {}
for t in sorted(df.tipo.unique()):
    s = df[df.tipo == t]
    sem = s[~s.teste_oficial]
    tab[t] = {"n": int(len(s)), "com_teste_oficial": int(s.teste_oficial.sum()), "demonstrada": int(s.resolvida_b.sum()),
              "incorretas": int((s.corretude == "incorreta").sum()),
              "sem_teste_oficial_n": int(len(sem)), "sem_teste_oficial_demonstrada": int(sem.resolvida_b.sum())}
out["tipo_manutencao"] = tab
ct = pd.crosstab(df.tipo, df.resolvida_b)
out["tipo_manutencao_fisher_p"] = round(float(stats.fisher_exact(ct.values)[1]), 4) if ct.shape == (2, 2) else None

# 10. Similaridade textual agente x oficial e corte de conhecimento (comentário 28)
def linhas_adicionadas_producao(patch):
    atual, saida = None, []
    for linha in patch.splitlines():
        if linha.startswith("diff --git"):
            atual = linha.split(" b/")[-1]
        elif linha.startswith("+") and not linha.startswith("+++") and atual and not atual.startswith("tests/") \
                and atual.endswith(".php"):
            t = " ".join(linha[1:].split())
            if t and not t.startswith(("//", "*", "/*")):
                saida.append(t)
    return saida


TOK = re.compile(r"[A-Za-z_]\w+")
sim = []
for _, r in df.iterrows():
    a = linhas_adicionadas_producao(ler(CASOS / r.caso / "patch-ia.diff"))
    o = linhas_adicionadas_producao(ler(CASOS / r.caso / "patch-humano.diff"))
    ta, to = set(TOK.findall(" ".join(a))), set(TOK.findall(" ".join(o)))
    jac = len(ta & to) / len(ta | to) if ta | to else None
    ratio = difflib.SequenceMatcher(None, "\n".join(a), "\n".join(o), autojunk=False).ratio() if a and o else 0.0
    iguais = len(set(o) & set(a)) / len(set(o)) if o else None
    merge = amostra[r.caso]["fechada"]
    sim.append({"caso": r.caso, "projeto": r.projeto, "data_merge": merge, "apos_corte": merge > CORTE_MODELO,
                "jaccard_tokens": round(jac, 3) if jac is not None else None, "ratio_texto": round(ratio, 3),
                "linhas_oficiais_identicas": round(iguais, 3) if iguais is not None else None,
                "resolvida": bool(r.resolvida_b)})
s = pd.DataFrame(sim)
out["similaridade"] = {
    "corte_conhecimento_modelo": "Jun 2026",
    "merges_antes_do_corte": int((~s.apos_corte).sum()), "merges_apos_o_corte": int(s.apos_corte.sum()),
    "casos_apos_corte": s[s.apos_corte].caso.tolist(),
    "mediana_ratio_texto": med(list(s.ratio_texto)), "q1_q3_ratio": [round(float(s.ratio_texto.quantile(q)), 3) for q in (.25, .75)],
    "mediana_jaccard_tokens": med(list(s.jaccard_tokens)),
    "mediana_linhas_identicas": med(list(s.linhas_oficiais_identicas)),
    "casos_ratio_acima_0_9": s[s.ratio_texto >= 0.9].caso.tolist(),
    "ratio_demonstrada": med(list(s[s.resolvida].ratio_texto)), "ratio_nao_demonstrada": med(list(s[~s.resolvida].ratio_texto)),
    "ratio_antes_corte": med(list(s[~s.apos_corte].ratio_texto)), "ratio_apos_corte": med(list(s[s.apos_corte].ratio_texto)),
    "por_caso": sim}

# 11. Custo e tokens (comentário 26)
def custo(arq):
    for linha in reversed(ler(arq).splitlines()):
        if '"type": "result"' in linha or '"type":"result"' in linha:
            d = json.loads(linha)
            u = d.get("usage", {})
            return {"usd": d.get("total_cost_usd"), "entrada": u.get("input_tokens", 0),
                    "cache_escrita": u.get("cache_creation_input_tokens", 0), "cache_leitura": u.get("cache_read_input_tokens", 0),
                    "saida": u.get("output_tokens", 0), "duracao_ms": d.get("duration_ms")}
    return None


custos = [c for c in (custo(p) for p in sorted(CASOS.glob("*-*/sessao*.jsonl")) if "piloto" not in str(p)) if c]
principais = [c for c in (custo(CASOS / x / "sessao.jsonl") for x in df.caso) if c]
out["custo"] = {"sessoes": len(custos), "usd_total": round(sum(c["usd"] for c in custos), 2),
                "usd_50_principais": round(sum(c["usd"] for c in principais), 2),
                "usd_mediana_por_sessao": med([c["usd"] for c in principais]),
                "usd_q1_q3": [round(float(pd.Series([c["usd"] for c in principais]).quantile(q)), 3) for q in (.25, .75)],
                "usd_max": round(max(c["usd"] for c in principais), 2),
                "tokens_saida_total": sum(c["saida"] for c in custos),
                "tokens_cache_leitura_total": sum(c["cache_leitura"] for c in custos),
                "tokens_cache_escrita_total": sum(c["cache_escrita"] for c in custos),
                "tokens_entrada_total": sum(c["entrada"] for c in custos),
                "horas_totais": round(sum(c["duracao_ms"] or 0 for c in custos) / 3.6e6, 2),
                "precos_usd_por_milhao": {"entrada": 4.0, "saida": 20.0, "cache_leitura": 0.20}}

# 12. Dificuldade: medidas contínuas e pista de localização (comentários 5, 6, 31)
def pista(caso):
    texto = ler(CASOS / caso / "issue.md").lower()
    m = manifesto(caso)
    alvos = {pathlib.Path(a).stem.lower() for a in m["arquivos_alterados_humano"] if not a.startswith("tests/")}
    res = resultado(caso)
    metodos = {k.split("::")[-1].lower() for k in res["qualidade"]["oficial"]["metodos_alterados"]}
    return any(a and len(a) > 4 and a in texto for a in alvos) or any(mt and len(mt) > 5 and mt in texto for mt in metodos)


df["pista_local"] = [pista(c) for c in df.caso]
df["linhas_of"] = pd.to_numeric(df.linhas_producao_oficial)
df["arquivos_of"] = [len([a for a in manifesto(c)["arquivos_alterados_humano"] if not a.startswith("tests/")]) for c in df.caso]
dif = {}
for nome, col in (("nivel", "nivel"), ("linhas_oficial", "linhas_of"), ("arquivos_oficial", "arquivos_of")):
    rho, p = stats.spearmanr(df[col], df.resolvida_b.astype(int))
    dif[nome] = {"rho": round(float(rho), 3), "p": round(float(p), 3)}
dif["pista_local"] = {"casos": df[df.pista_local].caso.tolist(),
                      "demonstrada_com_pista": int(df[df.pista_local].resolvida_b.sum()), "n_com_pista": int(df.pista_local.sum()),
                      "demonstrada_sem_pista": int(df[~df.pista_local].resolvida_b.sum()), "n_sem_pista": int((~df.pista_local).sum())}
# poder: diferença mínima detectável entre fácil (18) e difícil (11) com 80% de poder, alfa 5% (aproximação normal)
p0 = 0.46
ep = (p0 * (1 - p0) * (1 / 18 + 1 / 11)) ** 0.5
dif["diferenca_minima_detectavel_facil_x_dificil"] = round((1.96 + 0.84) * ep, 2)
out["dificuldade"] = dif

# 13. Por que 10 e não 12 issues do Kanboard com teste unitário (comentário 15)
kb = []
for _, r in df[df.projeto == "kanboard"].iterrows():
    m = manifesto(r.caso)
    if m["testes_humanos"]:
        kb.append({"caso": r.caso, "testes_humanos": m["testes_humanos"], "unitarios": m.get("testes_humanos_unitarios"),
                   "fail_to_pass": m.get("fail_to_pass")})
out["kanboard_testes_oficiais"] = kb

(RES / "revisao.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
print(json.dumps({k: v for k, v in out.items() if k not in ("similaridade", "testes_agente_falham_na_oficial", "kanboard_testes_oficiais", "concordancia_oraculos", "testes_existentes")},
                 ensure_ascii=False, indent=1, default=str)[:9000])

# 14. Rederivação independente das classes de corretude a partir dos códigos de saída brutos (comentário 13)
def saidas(arq):
    """Lista de (arquivo, exit, texto) por bloco '### <arquivo>' (ou um bloco único)."""
    t = ler(arq)
    if not t:
        return []
    blocos = re.split(r"^### ", t, flags=re.M)
    res = []
    for b in blocos:
        if not b.strip():
            continue
        m = re.search(r"EXIT=(\d+)", b)
        res.append((b.splitlines()[0], int(m.group(1)) if m else None, b))
    return res


def falhas_suite(arq):
    t = ler(arq)
    f = re.search(r"Failures: (\d+)", t)
    e = re.search(r"Errors: (\d+)", t)
    return (int(f.group(1)) if f else 0) + (int(e.group(1)) if e else 0)


ACOPLAMENTO = re.compile(r"undefined (method|function)|Class \"?[\w\\\\]+\"? not found", re.I)
divergencias = []
for _, r in df.iterrows():
    md = CASOS / r.caso / "medicoes"
    nova_falha = falhas_suite(md / "ia-suite.txt") > falhas_suite(md / "partida-suite.txt")
    of = saidas(md / "ia-testes-oficiais.txt")
    ag_p, ag_i, ag_o = (saidas(md / f"ia-testes-agente-{e}.txt") for e in ("partida", "ia", "oficial"))
    ag_falha_partida = any(x[1] for x in ag_p)
    ag_passa_ia = bool(ag_i) and all(x[1] == 0 for x in ag_i)
    ag_passa_of = bool(ag_o) and all(x[1] == 0 for x in ag_o)
    oraculo = str(r.oraculo_oficial) == "True"
    if oraculo and of:
        textos = "\n".join(x[2] for x in of)
        if all(x[1] == 0 for x in of) and not nova_falha:
            classe = "confirmada"
        elif ACOPLAMENTO.search(textos) and not re.search(r"Failed asserting", textos):
            classe = "consistente" if (ag_falha_partida and ag_passa_ia and ag_passa_of and not nova_falha) else "nao confirmada"
        else:
            classe = "incorreta"
    elif nova_falha:
        classe = "incorreta"
    elif ag_falha_partida and ag_passa_ia and ag_passa_of:
        classe = "consistente"
    else:
        classe = "nao confirmada"
    if classe != r.corretude:
        divergencias.append({"caso": r.caso, "pipeline": r.corretude, "rederivada": classe})
out["rederivacao_corretude"] = {"casos": int(len(df)), "concordam": int(len(df) - len(divergencias)), "divergencias": divergencias}
(RES / "revisao.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
print("rederivacao", out["rederivacao_corretude"])

# 15. Classificação ISO/IEC/IEEE 14764:2022 com manutenção aditiva (comentários 3 e 22)
iso = {r["caso"]: r["classificacao_iso2022"] for r in csv.DictReader(open(EST / "amostra" / "classificacao_iso2022.csv", encoding="utf-8"))}
df["tipo2022"] = [iso.get(c, t) for c, t in zip(df.caso, df.classificacao)]
t22 = {}
for t in ("corretiva", "perfectiva", "aditiva"):
    s = df[df.tipo2022 == t]
    sem = s[~s.teste_oficial]
    t22[t] = {"n": int(len(s)), "kanboard": int((s.projeto == "kanboard").sum()), "freshrss": int((s.projeto == "freshrss").sum()),
              "com_teste_oficial": int(s.teste_oficial.sum()), "demonstrada": int(s.resolvida_b.sum()),
              "confirmada": int((s.corretude == "confirmada").sum()), "consistente": int((s.corretude == "consistente").sum()),
              "nao_confirmada": int((s.corretude == "nao confirmada").sum()), "incorreta": int((s.corretude == "incorreta").sum()),
              "sem_teste_oficial_n": int(len(sem)), "sem_teste_oficial_demonstrada": int(sem.resolvida_b.sum()),
              "fora_escopo": int((s.arquivos_so_agente > 0).sum())}
ct = pd.crosstab(df.tipo2022, df.resolvida_b)
out["tipo_manutencao_2022"] = t22
out["tipo_manutencao_2022_qui2_p"] = round(float(stats.chi2_contingency(ct.values)[1]), 4)
(RES / "revisao.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
print("iso2022", t22, out["tipo_manutencao_2022_qui2_p"])
