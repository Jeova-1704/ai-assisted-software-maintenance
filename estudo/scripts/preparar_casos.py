"""Prepara estudo/casos/<projeto>-<issue>/ para cada issue da amostra final (protocolo v2, Seção 5).

Para cada caso: commit de partida (primeiro pai do merge humano), patch humano e lista dos testes humanos,
enunciado (título e descrição da issue) e manifesto.json.
Não apaga campos do manifesto preenchidos pelas etapas seguintes.

Uso: python estudo/scripts/preparar_casos.py   (requer gh autenticado e os clones kanboard/ e freshrss/ atualizados)
"""
import csv
import json
import pathlib
import re
import subprocess

RAIZ = pathlib.Path(__file__).resolve().parents[2]
ESTUDO = RAIZ / "estudo"
REPOS = {"kanboard": ("kanboard/kanboard", RAIZ / "kanboard"), "freshrss": ("FreshRSS/FreshRSS", RAIZ / "freshrss")}
TESTE = re.compile(r"(^|/)(tests?|Tests?)/|Test\.php$")


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8",
                          check=True).stdout


def gh_issue(nome, numero):
    consulta = ("query($o:String!,$n:String!,$i:Int!){repository(owner:$o,name:$n){issue(number:$i){"
                "title body createdAt lastEditedAt author{login} url}}}")
    dono, repo = nome.split("/")
    saida = subprocess.run(["gh", "api", "graphql", "-f", f"query={consulta}", "-F", f"o={dono}", "-F", f"n={repo}",
                            "-F", f"i={numero}"], capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(saida.stdout)["data"]["repository"]["issue"]


ARQUIVOS_PR = {
    projeto: {it["issue"]: set(it["arquivos"]) for it in
              json.load(open(ESTUDO / "amostra" / f"pool_{projeto}.json", encoding="utf-8"))}
    for projeto in REPOS
}


def commit_partida(repo, nome, pr, merge, arquivos_pr):
    """Primeiro pai do primeiro commit do PR na branch principal.

    Em merges por squash ou merge commit, é merge^1. Em rebase merge, o commit registrado é só o último do PR, e é
    preciso recuar: escolhe-se o menor recuo k (até o número de commits do PR) em que os arquivos de
    git diff merge~k..merge coincidem com os do PR.
    """
    n_commits = json.loads(subprocess.run(["gh", "api", f"repos/{nome}/pulls/{pr}"], capture_output=True, text=True,
                                          encoding="utf-8", check=True).stdout)["commits"]
    for k in range(1, n_commits + 1):
        candidato = git(repo, "rev-parse", f"{merge}~{k}").strip()
        if set(git(repo, "diff", "--no-renames", "--name-only", candidato, merge).split()) == arquivos_pr:
            return candidato, k
    raise RuntimeError(f"{nome}#{pr}: nenhum recuo até {n_commits} reproduz os arquivos do PR")


def main():
    resumo = []
    for x in csv.DictReader(open(ESTUDO / "amostra" / "amostra_final.csv", encoding="utf-8")):
        nome, repo = REPOS[x["projeto"]]
        pasta = ESTUDO / "casos" / f"{x['projeto']}-{x['issue']}"
        pasta.mkdir(parents=True, exist_ok=True)

        merge = x["commit_merge"]
        partida, recuo = commit_partida(repo, nome, x["pr"], merge, ARQUIVOS_PR[x["projeto"]][int(x["issue"])])
        diff = git(repo, "diff", "--no-renames", partida, merge)
        (pasta / "patch-humano.diff").write_text(diff, encoding="utf-8", newline="\n")
        alterados = git(repo, "diff", "--no-renames", "--name-only", partida, merge).split()
        testes = [a for a in alterados if TESTE.search(a)]

        issue = gh_issue(nome, int(x["issue"]))
        enunciado = f"{issue['title']}\n\n{(issue['body'] or '').strip()}\n"
        (pasta / "issue.md").write_text(enunciado, encoding="utf-8", newline="\n")

        caminho_manifesto = pasta / "manifesto.json"
        manifesto = json.loads(caminho_manifesto.read_text(encoding="utf-8")) if caminho_manifesto.exists() else {}
        manifesto.update({
            "projeto": x["projeto"], "repositorio": nome, "issue": int(x["issue"]), "url_issue": issue["url"],
            "titulo": issue["title"], "issue_criada": issue["createdAt"], "issue_editada": issue["lastEditedAt"],
            "pr_humano": int(x["pr"]), "commit_merge": merge, "commit_partida": partida, "recuo_ate_partida": recuo,
            "estrato": x["estrato"], "classificacao": x["classificacao"],
            "arquivos_alterados_humano": alterados, "testes_humanos": testes,
        })
        for campo in ("c1_confirmado", "sessao", "resultado"):
            manifesto.setdefault(campo, None)
        caminho_manifesto.write_text(json.dumps(manifesto, ensure_ascii=False, indent=1) + "\n", encoding="utf-8",
                                     newline="\n")
        resumo.append((x["projeto"], x["issue"], partida[:10], len(testes), bool(issue["lastEditedAt"])))
        print(f"{x['projeto']}-{x['issue']}: partida {partida[:10]} (recuo {recuo}), {len(alterados)} arquivos, {len(testes)} de teste")

    editadas = sum(1 for r in resumo if r[4])
    print(f"{len(resumo)} casos; {editadas} issues com descrição editada depois de abertas")


if __name__ == "__main__":
    main()
