"""Elegibilidade, estrato de dificuldade e ordem aleatória reprodutível das issues de um projeto.

Uso: python estudo/scripts/amostrar.py estudo/amostra/pool_<projeto>.json <projeto> 20261110 estudo/amostra/ordem_<projeto>.csv
Período: issues fechadas entre 2023-01-01 e 2026-10-31 por um PR mesclado.
"""
import csv
import json
import random
import re
import sys

POOL, PROJETO, SEMENTE, SAIDA = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
INICIO, FIM = "2023-01-01", "2026-10-31"
# 25 issues por projeto, estratificadas pela dificuldade do patch humano; reservas substituem descartes na triagem
META = {"facil": 9, "media": 9, "dificil": 7}
RESERVAS = 5

TESTE = re.compile(r"(^|/)(tests?|Tests?)/|Test\.php$|_test\.php$|\.test\.(js|ts)$")
NAO_CODIGO = re.compile(r"\.(md|txt|rst|po|pot|json|lock|yml|yaml|xml|neon|dist|svg|png|jpg|gif|ico|css|scss|less|sh|ini|htaccess)$"
                        r"|^docs?/|^\.github/|(^|/)i18n/|(^|/)Locale/|(^|/)locale/|CHANGELOG|CREDITS|README")
# Exclusão ética: vulnerabilidades e controle de acesso (mesmo critério da primeira rodada do estudo)
SEGURANCA = re.compile(r"secur|vulnerab|\bcve\b|xss|csrf|ssrf|sqli|injection|disclos|leak|bypass|authoriz|"
                       r"permission|privilege|\bacl\b|password|bcrypt|hash|session|token|revoked|brute|"
                       r"neutrali[sz]|exfiltrat|sanitiz|escap|hijack|ownership|expos|private|probing|restriction|not permitted|2fa|recaptcha|ldap", re.I)


def arquivos(it):
    testes = [a for a in it["arquivos"] if TESTE.search(a)]
    producao = [a for a in it["arquivos"] if a not in testes and not NAO_CODIGO.search(a)]
    return testes, producao


def estrato(it, producao):
    """Dificuldade aproximada pelo patch humano: arquivos de produção e linhas alteradas no PR."""
    linhas = it["adicoes"] + it["remocoes"]
    if len(producao) == 1 and linhas <= 30:
        return "facil"
    if len(producao) <= 2 and linhas <= 120:
        return "media"
    return "dificil"


itens = json.load(open(POOL, encoding="utf-8"))
elegiveis = []
for it in itens:
    testes, producao = arquivos(it)
    if not (INICIO <= it["fechada"][:10] <= FIM) or it["motivo"] != "COMPLETED":
        continue
    if any(SEGURANCA.search(x) for x in it["rotulos"] + [it["titulo"]]):
        continue
    if not 1 <= len(producao) <= 5 or not it["base"] or not it["merge"]:
        continue
    # a medição (PHPUnit, PHPMD, PHPStan, PhpMetrics) só cobre PHP: o patch humano não pode depender de JS, CSS ou templates
    if not all(f.endswith(".php") for f in producao):
        continue
    it["estrato"] = estrato(it, producao)
    it["tem_teste_humano"] = bool(testes)
    it["producao"] = producao
    elegiveis.append(it)

elegiveis.sort(key=lambda it: it["issue"])
random.Random(SEMENTE).shuffle(elegiveis)
# um PR que fecha várias issues entra uma única vez (a primeira na ordem aleatória), para não repetir o patch humano
vistos = set()
elegiveis = [it for it in elegiveis if not (it["pr"] in vistos or vistos.add(it["pr"]))]

with open(SAIDA, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["ordem", "projeto", "issue", "pr", "estrato", "papel", "tem_teste_humano", "arquivos_producao", "linhas",
                "commit_base", "commit_merge", "fechada", "titulo"])
    # se um estrato tem menos issues que a meta, ele entra inteiro e a diferença passa para o estrato médio
    disponivel = {e: sum(1 for it in elegiveis if it["estrato"] == e) for e in META}
    meta = dict(META)
    for e in ("facil", "dificil"):
        if disponivel[e] < meta[e]:
            meta["media"] += meta[e] - disponivel[e]
            meta[e] = disponivel[e]
    posicao = {e: 0 for e in META}
    for i, it in enumerate(elegiveis, 1):
        posicao[it["estrato"]] += 1
        k = posicao[it["estrato"]]
        papel = "titular" if k <= meta[it["estrato"]] else ("reserva" if k <= meta[it["estrato"]] + RESERVAS else "")
        w.writerow([i, PROJETO, it["issue"], it["pr"], it["estrato"], papel, "sim" if it["tem_teste_humano"] else "nao",
                    len(it["producao"]), it["adicoes"] + it["remocoes"], it["base"], it["merge"], it["fechada"][:10],
                    it["titulo"]])

contagem = {e: sum(1 for it in elegiveis if it["estrato"] == e) for e in ("facil", "media", "dificil")}
print(PROJETO, "elegíveis:", len(elegiveis), contagem, "meta:", meta, "com teste humano:", sum(it["tem_teste_humano"] for it in elegiveis))
