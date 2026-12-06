"""Baixa, para as titulares e reservas, o texto original da issue e a lista de arquivos do PR humano (para a triagem).

Uso: python estudo/scripts/baixar_casos.py <owner/repo> estudo/amostra/ordem_<projeto>.csv estudo/amostra/casos_<projeto>.json
Requer gh autenticado. Não baixa comentários da issue: o enunciado do estudo é só o título e a descrição originais.
"""
import csv
import json
import subprocess
import sys

REPO, ORDEM, SAIDA = sys.argv[1:4]


def api(caminho):
    saida = subprocess.run(["gh", "api", caminho, "--paginate"], capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(saida.stdout)


casos = []
for linha in csv.DictReader(open(ORDEM, encoding="utf-8")):
    if not linha["papel"]:
        continue
    issue = api(f"repos/{REPO}/issues/{linha['issue']}")
    try:
        arquivos = api(f"repos/{REPO}/pulls/{linha['pr']}/files")
    except subprocess.CalledProcessError:
        arquivos = None  # o PR que fechou a issue pertence a outro repositório: descarte na triagem
    casos.append({
        **linha,
        "corpo": issue.get("body") or "",
        "rotulos_issue": [r["name"] for r in issue.get("labels", [])],
        "autor_issue": issue["user"]["login"],
        "arquivos_pr": None if arquivos is None else [
            {"arquivo": a["filename"], "status": a["status"], "mais": a["additions"], "menos": a["deletions"]}
            for a in arquivos],
    })
    print(linha["papel"], linha["estrato"], "#" + linha["issue"], file=sys.stderr)

json.dump(casos, open(SAIDA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(casos), "casos gravados em", SAIDA)
