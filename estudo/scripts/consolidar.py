"""Consolida os resultados das sessões (protocolo v2, Seção 8): uma linha por caso e estatísticas por projeto e estrato.

Lê estudo/casos/<caso>/medicoes/resultado.json e o log da sessão (analisar_log.py) e grava em estudo/resultados/v2/:
- casos.csv            uma linha por caso, com todas as métricas;
- resumo.json          proporções com intervalos de Wilson, medianas, testes de Wilcoxon (agente × oficial) e
                       correlações de Spearman (dificuldade × processo × qualidade), por projeto e no total;
- repeticoes.csv       variação entre as sessões repetidas (não determinismo), quando houver.

Uso: python estudo/scripts/consolidar.py [--incluir-piloto]
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import analisar_log  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parents[2]
CASOS = RAIZ / "estudo" / "casos"
SAIDA = RAIZ / "estudo" / "resultados" / "v2"
ORDEM_ESTRATO = {"facil": 1, "media": 2, "dificil": 3}
CLASSES = ["confirmada", "consistente", "nao confirmada", "incorreta", "sem artefato"]


def linha(pasta, sufixo=""):
    resultado = pasta / "medicoes" / f"resultado{sufixo}.json"
    if not resultado.exists():
        return None
    r = json.loads(resultado.read_text(encoding="utf-8"))
    log = pasta / f"sessao{sufixo}.jsonl"
    p = analisar_log.analisar([log]) if log.exists() else {}
    t, q = r["testes"], r["qualidade"]["agente"]
    of = r["qualidade"].get("oficial") or {}
    comp = r.get("comparacao_oficial") or {}
    cob = list(t.get("cobertura", {}).values())
    return {
        "caso": r["caso"], "repeticao": r["repeticao"], "projeto": r["projeto"], "estrato": r["estrato"],
        "nivel": ORDEM_ESTRATO.get(r["estrato"]), "classificacao": r["classificacao"], "corretude": r["corretude"],
        "resolvida": r["corretude"] in ("confirmada", "consistente"), "oraculo_oficial": t["oraculo_oficial"],
        "oficial_acoplado": t.get("teste_oficial_acoplado_a_implementacao", False),
        "falhas_novas_suite": t["falhas_novas_na_suite"],
        "escreveu_teste": t["agente_escreveu_teste"], "teste_falha_partida": t["teste_agente_falha_na_partida"],
        "teste_passa_artefato": t["teste_agente_passa_no_artefato"], "teste_passa_oficial": t["teste_agente_passa_na_oficial"],
        "teste_valido": t["teste_agente_valido"],
        "cobertura_linhas": np.mean([c["lines"]["pct"] for c in cob if "lines" in c]) if cob else np.nan,
        "cobertura_ramos": np.mean([c["branches"]["pct"] for c in cob if "branches" in c]) if any("branches" in c for c in cob) else np.nan,
        "arquivos_producao": len(r["artefato"]["arquivos_producao"]), "linhas_producao": r["artefato"]["linhas_producao"],
        "linhas_teste": r["artefato"]["linhas_teste"],
        "linhas_producao_oficial": comp.get("linhas_producao_oficial", np.nan),
        "jaccard_arquivos": comp.get("jaccard_arquivos_producao", np.nan), "mesma_camada": comp.get("mesma_camada"),
        "arquivos_so_agente": len(comp.get("arquivos_so_do_agente", [])),
        "razao_churn": comp.get("razao_churn_producao", np.nan),
        "delta_cc": q["soma_delta_cc"], "max_delta_cc": q["max_delta_cc"], "delta_npath": q["soma_delta_npath"],
        "max_npath": q["max_npath_depois"], "metodos_novos": q["metodos_novos"], "delta_mi": q["media_delta_mi"],
        "alertas_novos": len(q["alertas_phpmd_novos"]), "phpstan_novos": len(q["diagnosticos_phpstan_novos"]),
        "ind_R1": q["indicadores_projeto"]["R1_responsabilidade"], "ind_R2": q["indicadores_projeto"]["R2_aberto_fechado"],
        "ind_R3": q["indicadores_projeto"]["R3_dependencias"], "ind_R6": q["indicadores_projeto"]["R6_legibilidade"],
        "delta_Ce": q["delta_acoplamento_eferente"], "delta_LCOM": q["delta_lcom"],
        "of_delta_cc": of.get("soma_delta_cc", np.nan), "of_delta_npath": of.get("soma_delta_npath", np.nan),
        "of_delta_mi": of.get("media_delta_mi", np.nan),
        "of_alertas_novos": len(of["alertas_phpmd_novos"]) if of else np.nan,
        "of_phpstan_novos": len(of["diagnosticos_phpstan_novos"]) if of else np.nan,
        "of_delta_Ce": of.get("delta_acoplamento_eferente", np.nan), "of_delta_LCOM": of.get("delta_lcom", np.nan),
        "comandos": p.get("comandos"), "comandos_falha": p.get("comandos_com_falha"), "acoes": p.get("acoes"),
        "execucoes_teste": p.get("execucoes_de_teste"), "ciclos_editar_testar": p.get("ciclos_editar_testar"),
        "arquivos_lidos": len(p.get("arquivos_lidos", [])), "arquivos_editados": len(p.get("arquivos_editados", [])),
        "razao_leitura_edicao": p.get("razao_leitura_edicao"), "turnos": p.get("turnos"),
        "tokens_entrada": p.get("tokens_entrada"), "tokens_cache": p.get("tokens_entrada_cache"),
        "tokens_saida": p.get("tokens_saida"), "duracao_s": p.get("duracao_s"),
        "ate_primeira_edicao_s": p.get("ate_primeira_edicao_s"), "bloqueios": p.get("bloqueios_de_permissao"),
        "acessos_material_estudo": p.get("acessos_ao_material_do_estudo"),
    }


def wilson(sucessos, n, z=1.96):
    if n == 0:
        return None
    p = sucessos / n
    centro = (p + z * z / (2 * n)) / (1 + z * z / n)
    margem = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return {"k": int(sucessos), "n": int(n), "p": round(p, 3), "ic95": [round(centro - margem, 3), round(centro + margem, 3)]}


def wilcoxon(a, b):
    x = pd.concat([a, b], axis=1).dropna()
    d = x.iloc[:, 0] - x.iloc[:, 1]
    if (d != 0).sum() < 5:
        return {"n": int(len(x)), "nao_nulos": int((d != 0).sum()), "teste": "insuficiente"}
    w = stats.wilcoxon(x.iloc[:, 0], x.iloc[:, 1], zero_method="wilcox")
    z = stats.norm.isf(w.pvalue / 2)
    return {"n": int(len(x)), "mediana_agente": float(x.iloc[:, 0].median()), "mediana_oficial": float(x.iloc[:, 1].median()),
            "W": float(w.statistic), "p": round(float(w.pvalue), 4), "r": round(float(z / np.sqrt((d != 0).sum())), 3)}


def resumir(df):
    out = {"n": int(len(df))}
    out["corretude"] = {c: wilson((df["corretude"] == c).sum(), len(df)) for c in CLASSES}
    out["resolvida"] = wilson(df["resolvida"].sum(), len(df))
    out["escreveu_teste"] = wilson(df["escreveu_teste"].sum(), len(df))
    com_teste = df[df["escreveu_teste"]]
    out["teste_valido_entre_os_que_escreveram"] = wilson(com_teste["teste_valido"].sum(), len(com_teste))
    validos = com_teste[com_teste["teste_passa_oficial"].notna()]
    out["teste_passa_oficial_entre_os_que_escreveram"] = wilson((validos["teste_passa_oficial"] == True).sum(), len(validos))  # noqa: E712
    out["regressao"] = wilson((df["falhas_novas_suite"].fillna(1) > 0).sum(), len(df))
    com_oraculo = df[df["oraculo_oficial"] | df["oficial_acoplado"]]
    out["oraculo_oficial"] = {"casos_com_teste_oficial": int(len(com_oraculo)), "acoplados": int(df["oficial_acoplado"].sum()),
                              "passam_no_artefato": int((df["corretude"] == "confirmada").sum()),
                              "falham_no_artefato": int(((df["corretude"] == "incorreta") & df["oraculo_oficial"]).sum())}
    numericas = ["linhas_producao", "linhas_teste", "delta_cc", "delta_npath", "max_npath", "delta_mi", "alertas_novos",
                 "phpstan_novos", "delta_Ce", "delta_LCOM", "jaccard_arquivos", "razao_churn", "cobertura_linhas",
                 "cobertura_ramos", "comandos", "comandos_falha", "execucoes_teste", "ciclos_editar_testar",
                 "arquivos_lidos", "arquivos_editados", "tokens_saida", "duracao_s", "ate_primeira_edicao_s", "bloqueios", "turnos",
                 "ind_R1", "ind_R2", "ind_R3", "ind_R6"]
    out["descritivas"] = {c: {"mediana": float(df[c].median()), "media": round(float(df[c].mean()), 2),
                              "q1": float(df[c].quantile(.25)), "q3": float(df[c].quantile(.75)), "max": float(df[c].max())}
                          for c in numericas if df[c].notna().any()}
    out["proporcoes"] = {"com_alerta_novo": wilson((df["alertas_novos"] > 0).sum(), len(df)),
                         "com_phpstan_novo": wilson((df["phpstan_novos"] > 0).sum(), len(df)),
                         "piorou_mi": wilson((df["delta_mi"] < 0).sum(), len(df)),
                         "aumentou_npath": wilson((df["delta_npath"] > 0).sum(), len(df)),
                         "tocou_arquivo_fora_da_oficial": wilson((df["arquivos_so_agente"] > 0).sum(), len(df)),
                         "mesma_camada_da_oficial": wilson((df["mesma_camada"] == True).sum(), int(df["mesma_camada"].notna().sum()))}  # noqa: E712
    out["agente_x_oficial"] = {m: wilcoxon(df[m], df[f"of_{m}"]) for m in
                               ("delta_cc", "delta_npath", "delta_mi", "alertas_novos", "phpstan_novos", "delta_Ce", "delta_LCOM")}
    out["agente_x_oficial"]["linhas_producao"] = wilcoxon(df["linhas_producao"], df["linhas_producao_oficial"])
    corr = {}
    for a in ("nivel",):
        for b in ("comandos", "execucoes_teste", "arquivos_lidos", "tokens_saida", "duracao_s", "delta_npath",
                  "delta_mi", "alertas_novos", "resolvida"):
            x = df[[a, b]].dropna()
            if len(x) >= 8 and x[b].nunique() > 1:
                rho, p = stats.spearmanr(x[a], x[b].astype(float))
                corr[f"{a}~{b}"] = {"rho": round(float(rho), 3), "p": round(float(p), 4), "n": int(len(x))}
    out["spearman"] = corr
    return out


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    incluir_piloto = "--incluir-piloto" in sys.argv
    linhas, repeticoes = [], []
    for pasta in sorted(CASOS.iterdir()):
        if not pasta.is_dir() or (pasta.name.startswith("piloto") and not incluir_piloto):
            continue
        base = linha(pasta)
        if base:
            linhas.append(base)
        for k in (1, 2):
            rep = linha(pasta, f"-r{k}")
            if rep:
                repeticoes.append(rep)
    df = pd.DataFrame(linhas)
    df.to_csv(SAIDA / "casos.csv", index=False, encoding="utf-8")
    resumo = {"total": resumir(df)}
    for projeto, sub in df.groupby("projeto"):
        resumo[projeto] = resumir(sub)
    for estrato, sub in df.groupby("estrato"):
        resumo[f"estrato_{estrato}"] = {"n": int(len(sub)), "resolvida": wilson(sub["resolvida"].sum(), len(sub)),
                                        "teste_valido": wilson(sub["teste_valido"].sum(), len(sub)),
                                        "mediana_delta_npath": float(sub["delta_npath"].median()),
                                        "mediana_delta_mi": float(sub["delta_mi"].median()),
                                        "mediana_comandos": float(sub["comandos"].median()) if sub["comandos"].notna().any() else None,
                                        "mediana_duracao_s": float(sub["duracao_s"].median()) if sub["duracao_s"].notna().any() else None}
    if repeticoes:
        rep = pd.DataFrame(repeticoes)
        todas = pd.concat([df[df["caso"].isin(rep["caso"])], rep])
        todas.to_csv(SAIDA / "repeticoes.csv", index=False, encoding="utf-8")
        resumo["nao_determinismo"] = {
            caso: {"corretude": sorted(sub["corretude"].tolist()), "linhas_producao": sub["linhas_producao"].tolist(),
                   "delta_npath": sub["delta_npath"].tolist(), "teste_valido": sub["teste_valido"].tolist()}
            for caso, sub in todas.groupby("caso")}
    (SAIDA / "resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=1, default=lambda o: None if o != o else o)
                                       + "\n", encoding="utf-8")
    print(f"{len(df)} casos consolidados em {SAIDA}")


if __name__ == "__main__":
    main()
