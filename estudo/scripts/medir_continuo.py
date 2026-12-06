"""Mede os casos à medida que as sessões terminam (paralelo à execução), até não restar sessão pendente.

Um caso entra na fila quando o manifesto tem a sessão registrada (sessoes["0"], ou a repetição pedida) e ainda não
há medicoes/resultado[-rN].json. Termina quando todos os casos com sessão estão medidos e o arquivo de controle
estudo/casos/.sessoes-em-andamento não existe mais.

Uso: python estudo/scripts/medir_continuo.py [--paralelo K]
"""
import concurrent.futures
import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import executar_sessao  # noqa: E402
import medir_caso  # noqa: E402

CASOS = medir_caso.CASOS
CONTROLE = CASOS / ".sessoes-em-andamento"


def registrar_concluidas():
    """Registra no manifesto as sessões que gravaram patch e log com evento final, mas não foram registradas."""
    for pasta in sorted(CASOS.iterdir()):
        m = pasta / "manifesto.json"
        if not m.exists() or pasta.name.startswith("piloto"):
            continue
        sessoes = json.loads(m.read_text(encoding="utf-8")).get("sessoes", {})
        for patch in pasta.glob("patch-ia*.diff"):
            sufixo = patch.stem[len("patch-ia"):]
            rep = sufixo[2:] if sufixo else "0"
            log = pasta / f"sessao{sufixo}.jsonl"
            if rep not in sessoes and log.exists():
                try:
                    executar_sessao.registrar(pasta.name, int(rep))
                    print(f"{pasta.name} r{rep}: sessão registrada a partir do log", flush=True)
                except Exception as erro:
                    print(f"{pasta.name} r{rep}: registro falhou {erro!r}", flush=True)


def pendentes(feitos):
    registrar_concluidas()
    fila = []
    for pasta in sorted(CASOS.iterdir()):
        m = pasta / "manifesto.json"
        if not m.exists() or pasta.name.startswith("piloto"):
            continue
        sessoes = json.loads(m.read_text(encoding="utf-8")).get("sessoes", {})
        for rep in sessoes:
            sufixo = f"-r{rep}" if rep != "0" else ""
            chave = (pasta.name, int(rep))
            if chave not in feitos and not (pasta / "medicoes" / f"resultado{sufixo}.json").exists():
                fila.append(chave)
    return fila


def main():
    paralelo = int(sys.argv[sys.argv.index("--paralelo") + 1]) if "--paralelo" in sys.argv else 3
    feitos, em_curso = set(), {}
    with concurrent.futures.ThreadPoolExecutor(paralelo) as pool:
        while True:
            for chave in pendentes(feitos):
                if chave not in em_curso and len(em_curso) < paralelo:
                    em_curso[chave] = pool.submit(medir_caso.medir, chave[0], chave[1])
            for chave, futuro in list(em_curso.items()):
                if futuro.done():
                    del em_curso[chave]
                    feitos.add(chave)
                    try:
                        r = futuro.result()
                        q = r["qualidade"]["agente"]
                        print(f"{chave[0]} r{chave[1]}: {r['corretude']} teste_valido={r['testes']['teste_agente_valido']} "
                              f"ΔNPath={q['soma_delta_npath']} ΔMI={q['media_delta_mi']}", flush=True)
                    except Exception as erro:  # registra e segue com os demais casos
                        print(f"{chave[0]} r{chave[1]}: ERRO {erro!r}", flush=True)
            if not em_curso and not pendentes(feitos) and not CONTROLE.exists():
                break
            time.sleep(20)


if __name__ == "__main__":
    main()
