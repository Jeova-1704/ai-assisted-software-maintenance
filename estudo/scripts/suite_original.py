"""Revisão (dez/2026): suíte original da partida sobre a produção do agente, nos casos em que o agente alterou
arquivos de teste existentes. Grava medicoes/ia-suite-original.txt e estudo/resultados/v2/suite_original.json.

Uso: PYTHONIOENCODING=utf-8 python estudo/scripts/suite_original.py [--paralelo 3]
"""
import concurrent.futures as cf
import json
import pathlib
import re
import subprocess
import sys

RAIZ = pathlib.Path(__file__).resolve().parents[2]
CASOS = RAIZ / "estudo" / "casos"
SAIDA = RAIZ / "estudo" / "resultados" / "v2" / "suite_original.json"
IMAGEM = "estudo-php:2.0"
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from medir_caso import ANSI, resumo_phpunit  # noqa: E402


def casos_alvo():
    alvo = []
    for d in sorted(CASOS.glob("*-*")):
        if d.name.startswith("piloto") or not (d / "patch-ia.diff").exists():
            continue
        patch = (d / "patch-ia.diff").read_text(encoding="utf-8", errors="replace")
        arqs = re.findall(r"^diff --git a/(tests/\S+) b/\S+\n(?!new file)", patch, re.M)
        if arqs:
            alvo.append((d.name, arqs))
    return alvo


def rodar(caso):
    m = json.load(open(CASOS / caso / "manifesto.json", encoding="utf-8"))
    cmd = ["docker", "run", "--rm", "-v", f"{RAIZ / m['projeto']}:/repo:ro", "-v", f"{CASOS / caso}:/caso",
           "-v", f"{RAIZ / 'estudo' / 'scripts'}:/scripts:ro", "-v", "estudo-composer-cache:/root/.composer/cache",
           "-e", f"PROJETO={m['projeto']}", "-e", f"PARTIDA={m['commit_partida']}", "-e", "PATCH=patch-ia.diff",
           IMAGEM, "bash", "/scripts/suite_original.sh"]
    subprocess.run(cmd, capture_output=True, timeout=5400)
    return caso, resumir(caso)


def resumir(caso):
    def ler(n):
        f = CASOS / caso / "medicoes" / n
        return ANSI.sub("", f.read_text(encoding="utf-8", errors="replace")) if f.exists() else None
    return {"partida": resumo_phpunit(ler("partida-suite.txt")), "original_no_agente": resumo_phpunit(ler("ia-suite-original.txt")),
            "suite_do_agente": resumo_phpunit(ler("ia-suite.txt"))}


def completo(caso):
    f = CASOS / caso / "medicoes" / "ia-suite-original.txt"
    return f.exists() and "EXIT=" in f.read_text(encoding="utf-8", errors="replace")


if __name__ == "__main__":
    par = int(sys.argv[sys.argv.index("--paralelo") + 1]) if "--paralelo" in sys.argv else 3
    alvo = casos_alvo()
    if "--so-faltantes" in sys.argv:  # roda só os casos sem saída completa; reaproveita as demais
        alvo = [c for c in alvo if not completo(c[0])]
    print(len(alvo), "casos com arquivos de teste existentes alterados", flush=True)
    res = {c: resumir(c) for c, _ in casos_alvo()}
    with cf.ThreadPoolExecutor(par) as ex:
        for caso, r in ex.map(lambda c: rodar(c[0]), alvo):
            res[caso] = r
            print(caso, json.dumps(r, ensure_ascii=False), flush=True)
    SAIDA.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
