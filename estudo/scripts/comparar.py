"""Comparação dos três estados de uma issue (Seções 3.4 e 3.5).

Pré-requisito: medir.sh já executado para baseline, manual-<issue> e assistida-<issue>.
Calcula a união dos arquivos alterados nas duas branches, mede CC/NPath por método desses
arquivos nos três estados, junta o MI por classe (PhpMetrics), o churn (git diff --stat)
e os totais de testes, PHPMD e PHPStan, e grava resultados/comparacao-<issue>.md.

Uso: python estudo/scripts/comparar.py <issue>   (ex.: 4322, 4103 ou 3922)
"""
import json
import pathlib
import subprocess
import sys

import resumir

RAIZ = pathlib.Path(__file__).resolve().parents[2]
ESTUDO = RAIZ / "estudo"
REPO = RAIZ / "kanboard"
ISSUE = sys.argv[1]
MANUAL, ASSISTIDA = f"manual-{ISSUE}", f"assistida-{ISSUE}"
ESTADOS = {"baseline": "baseline", MANUAL: f"feature/manual-fix-{ISSUE}", ASSISTIDA: f"feature/ai-fix-{ISSUE}"}


def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, check=True).stdout


def arquivos_alterados(ref):
    return {f for f in git("diff", "--name-only", f"baseline...{ref}").split() if f.endswith(".php")}


def medir_unidades(estado, ref, arquivos):
    subprocess.run([
        "docker", "run", "--rm",
        "-v", f"{REPO}:/repo:ro", "-v", f"{ESTUDO}:/estudo",
        "kanboard-estudo:1.0", "bash", "/estudo/scripts/medir.sh", ref, estado, *arquivos,
    ], check=True)
    dados = json.loads((ESTUDO / "resultados" / estado / "phpmd-unidades.json").read_text(encoding="utf-8"))
    metodos = {}
    for f in dados["files"]:
        for v in f["violations"]:
            chave = f"{v['class']}::{v['method']}"
            valor = int(v["description"].split("of ")[1].split(".")[0].replace(",", ""))
            metodos.setdefault(chave, {})[v["rule"]] = valor
    return metodos


def mi_por_classe(estado, arquivos):
    dados = json.loads((ESTUDO / "resultados" / estado / "phpmetrics.json").read_text(encoding="utf-8"))
    resultado = {}
    for f in arquivos:
        if f.startswith("app/"):
            classe = "Kanboard\\" + f[4:-4].replace("/", "\\")
            if classe in dados:
                resultado[classe] = dados[classe]["mi"]
    return resultado


def delta(valor, base):
    if valor is None or base is None:
        return "—"
    return f"{valor - base:+.2f}" if isinstance(valor, float) else f"{valor - base:+d}"


def linha(nome, valores):
    base = valores[0]
    celulas = []
    for v in valores:
        texto = "—" if v is None else (f"{v:.2f}" if isinstance(v, float) else str(v))
        celulas.append(texto)
    return f"| {nome} | {celulas[0]} | {celulas[1]} ({delta(valores[1], base)}) | {celulas[2]} ({delta(valores[2], base)}) |"


def main():
    uniao = sorted(arquivos_alterados(ESTADOS[MANUAL]) | arquivos_alterados(ESTADOS[ASSISTIDA]))
    metodos = {e: medir_unidades(e, r, uniao) for e, r in ESTADOS.items()}
    mi = {e: mi_por_classe(e, uniao) for e in ESTADOS}
    testes = {e: resumir.testes(ESTUDO / "resultados" / e) for e in ESTADOS}
    phpmd = {e: resumir.phpmd(ESTUDO / "resultados" / e)[0] for e in ESTADOS}
    phpstan = {e: resumir.phpstan(ESTUDO / "resultados" / e)[0] for e in ESTADOS}

    cab = ["| Métrica | Baseline | Manual (Δ) | Assistida (Δ) |", "|---|---|---|---|"]
    saida = [f"# Comparação dos três estados — issue #{ISSUE}", "", "Arquivos medidos (união das duas branches):", ""]
    saida += [f"- `{f}`" for f in uniao] + ["", "## Testes e análise estática (projeto inteiro)", ""] + cab
    for chave in ("total", "passaram", "falharam", "erros", "ignorados"):
        saida.append(linha(f"Testes: {chave}", [testes[e][chave] for e in ESTADOS]))
    saida.append(linha("Alertas PHPMD", [phpmd[e] for e in ESTADOS]))
    saida.append(linha("Erros PHPStan", [phpstan[e] for e in ESTADOS]))

    saida += ["", "## Complexidade por método (PHPMD)", ""] + cab
    for m in sorted(set().union(*metodos.values())):
        for regra, rotulo in (("CyclomaticComplexity", "CC"), ("NPathComplexity", "NPath")):
            saida.append(linha(f"`{m}` {rotulo}", [metodos[e].get(m, {}).get(regra) for e in ESTADOS]))

    saida += ["", "## Índice de manutenibilidade por classe (PhpMetrics)", ""] + cab
    for c in sorted(set().union(*mi.values())):
        saida.append(linha(f"`{c}`", [mi[e].get(c) for e in ESTADOS]))

    saida += ["", "## Churn em relação à baseline (git diff --stat)", ""]
    for e in (MANUAL, ASSISTIDA):
        saida += [f"### {e}", "", "```", git("diff", "--stat", f"baseline...{ESTADOS[e]}").rstrip(), "```", ""]

    destino = ESTUDO / "resultados" / f"comparacao-{ISSUE}.md"
    destino.write_text("\n".join(saida), encoding="utf-8")
    print(f"gravado em {destino}")


if __name__ == "__main__":
    main()
