"""Resume os relatórios brutos de um estado do estudo em resultados/<estado>/resumo.md.

Uso: python estudo/scripts/resumir.py baseline
"""
import collections
import json
import pathlib
import sys
import xml.etree.ElementTree as ET

ESTUDO = pathlib.Path(__file__).resolve().parents[1]


def testes(pasta):
    raiz = ET.parse(pasta / "phpunit-junit.xml").getroot()
    suite = raiz if raiz.tag == "testsuite" else raiz.find("testsuite")
    total = int(suite.get("tests"))
    falhas = int(suite.get("failures"))
    erros = int(suite.get("errors"))
    ignorados = int(suite.get("skipped"))
    return {
        "total": total,
        "passaram": total - falhas - erros - ignorados,
        "falharam": falhas,
        "erros": erros,
        "ignorados": ignorados,
        "assercoes": int(suite.get("assertions")),
    }


def cobertura(pasta):
    projeto = ET.parse(pasta / "cobertura-clover.xml").getroot().find("project/metrics")
    linhas = int(projeto.get("coveredstatements")) / int(projeto.get("statements"))
    metodos = int(projeto.get("coveredmethods")) / int(projeto.get("methods"))
    return {"linhas": linhas, "metodos": metodos}


def phpmd(pasta):
    dados = json.loads((pasta / "phpmd.json").read_text(encoding="utf-8"))
    regras = collections.Counter(v["rule"] for f in dados["files"] for v in f["violations"])
    return sum(regras.values()), regras


def phpstan(pasta):
    dados = json.loads((pasta / "phpstan.json").read_text(encoding="utf-8"))
    ids = collections.Counter(
        m.get("identifier", "?") for f in dados["files"].values() for m in f["messages"]
    )
    return dados["totals"]["file_errors"], ids


def phpmetrics(pasta):
    dados = json.loads((pasta / "phpmetrics.json").read_text(encoding="utf-8"))
    classes = [c for c in dados.values() if c.get("_type") == "Hal\\Metric\\ClassMetric"]
    media = lambda chave: sum(c[chave] for c in classes) / len(classes)
    return {
        "classes": len(classes),
        "mi_medio": media("mi"),
        "ccn_medio": media("ccn"),
        "lloc_total": sum(c["lloc"] for c in classes),
    }


def main(estado):
    pasta = ESTUDO / "resultados" / estado
    t = testes(pasta)
    c = cobertura(pasta)
    md_total, md_regras = phpmd(pasta)
    st_total, st_ids = phpstan(pasta)
    pm = phpmetrics(pasta)
    ambiente = (pasta / "ambiente.txt").read_text(encoding="utf-8").strip()

    linhas = [
        f"# Resumo das métricas: {estado}",
        "",
        "## Ambiente",
        "",
        "```",
        ambiente,
        "```",
        "",
        "## Suíte de testes (PHPUnit, unitários, SQLite em memória)",
        "",
        "| Total | Passaram | Falharam | Erros | Ignorados | Asserções |",
        "|---|---|---|---|---|---|",
        f"| {t['total']} | {t['passaram']} | {t['falharam']} | {t['erros']} | {t['ignorados']} | {t['assercoes']} |",
        "",
        "## Cobertura (PCOV, projeto inteiro)",
        "",
        f"- Linhas (statements): {c['linhas']:.2%}",
        f"- Métodos: {c['metodos']:.2%}",
        "",
        "## PhpMetrics (classes de app/)",
        "",
        f"- Classes: {pm['classes']}",
        f"- Índice de manutenibilidade (MI) médio: {pm['mi_medio']:.2f}",
        f"- Complexidade ciclomática média por classe: {pm['ccn_medio']:.2f}",
        f"- Linhas lógicas (LLOC) totais: {pm['lloc_total']}",
        "",
        f"## PHPMD: {md_total} alertas",
        "",
        "| Regra | Alertas |",
        "|---|---|",
        *[f"| {r} | {n} |" for r, n in md_regras.most_common()],
        "",
        f"## PHPStan (nível 5): {st_total} erros",
        "",
        "| Identificador | Erros |",
        "|---|---|",
        *[f"| {i} | {n} |" for i, n in st_ids.most_common(15)],
        "",
    ]
    (pasta / "resumo.md").write_text("\n".join(linhas), encoding="utf-8")
    print("\n".join(linhas))


if __name__ == "__main__":
    main(sys.argv[1])
