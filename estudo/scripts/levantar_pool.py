"""Levanta, via GraphQL do GitHub, as issues fechadas por um PR mesclado em um repositório.

Uso: python estudo/scripts/levantar_pool.py <owner/repo> 2023-01-01 estudo/amostra/pool_<projeto>.json  (requer gh autenticado)
"""
import json
import subprocess
import sys

REPO, DESDE, SAIDA = sys.argv[1:4]
DONO, NOME = REPO.split("/")

CONSULTA = """
query($dono: String!, $nome: String!, $cursor: String, $desde: DateTime!) {
  repository(owner: $dono, name: $nome) {
    issues(first: 50, after: $cursor, states: CLOSED, filterBy: {since: $desde}, orderBy: {field: CREATED_AT, direction: DESC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        number title createdAt closedAt stateReason
        labels(first: 15) { nodes { name } }
        timelineItems(itemTypes: [CLOSED_EVENT], last: 1) {
          nodes { ... on ClosedEvent { closer { __typename ... on PullRequest { number merged mergedAt baseRefOid
            mergeCommit { oid } additions deletions changedFiles
            files(first: 60) { nodes { path additions deletions } } } } } }
        }
      }
    }
  }
}
"""

itens, cursor = [], None
while True:
    args = ["gh", "api", "graphql", "-f", f"query={CONSULTA}", "-F", f"dono={DONO}", "-F", f"nome={NOME}",
            "-F", f"desde={DESDE}T00:00:00Z"]
    if cursor:
        args += ["-F", f"cursor={cursor}"]
    dados = json.loads(subprocess.run(args, capture_output=True, text=True, encoding="utf-8", check=True).stdout)
    pagina = dados["data"]["repository"]["issues"]
    for n in pagina["nodes"]:
        eventos = n["timelineItems"]["nodes"]
        closer = eventos[0]["closer"] if eventos and eventos[0] else None
        if not closer or closer.get("__typename") != "PullRequest" or not closer.get("merged"):
            continue
        itens.append({
            "issue": n["number"], "titulo": n["title"], "criada": n["createdAt"], "fechada": n["closedAt"],
            "motivo": n["stateReason"], "rotulos": [l["name"] for l in n["labels"]["nodes"]],
            "pr": closer["number"], "mesclado": closer["mergedAt"], "base": closer["baseRefOid"],
            "merge": (closer.get("mergeCommit") or {}).get("oid"),
            "adicoes": closer["additions"], "remocoes": closer["deletions"], "arquivos_total": closer["changedFiles"],
            "arquivos": [f["path"] for f in closer["files"]["nodes"]],
        })
    if not pagina["pageInfo"]["hasNextPage"]:
        break
    cursor = pagina["pageInfo"]["endCursor"]

json.dump(itens, open(SAIDA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(REPO, "issues fechadas por PR mesclado:", len(itens))
