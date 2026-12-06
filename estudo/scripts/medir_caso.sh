#!/usr/bin/env bash
# Coleta bruta dos três estados de um caso (protocolo v2, Seção 7), dentro da imagem estudo-php:2.0.
# Montagens: /repo (clone, só leitura), /caso (estudo/casos/<caso>), /config (estudo/config, só leitura).
# Variáveis: PROJETO, PARTIDA, MERGE (vazio no piloto), PATCH (nome do arquivo do artefato em /caso), SUFIXO.
# Saídas em /caso/medicoes/<estado>-*.{txt,json}; a interpretação é feita por medir_caso.py.
set -uo pipefail
export GIT_INDEX_FILE=/tmp/idx
OUT=/caso/medicoes
mkdir -p "$OUT"
if [ "$PROJETO" = kanboard ]; then
    PHPUNIT="vendor/bin/phpunit -c tests/units.estudo.xml"; SUITE=""; FONTES="app"
else
    PHPUNIT="vendor/bin/phpunit --bootstrap ./tests/bootstrap.php"; SUITE="./tests"; FONTES="app lib"
fi

extrair() {  # extrair <commit> <destino>
    rm -f "$GIT_INDEX_FILE"
    git --git-dir=/repo/.git read-tree "$1" && git --git-dir=/repo/.git checkout-index -a -f --prefix="$2/"
    (cd "$2" && composer install -q --no-interaction --no-progress --ignore-platform-req=php >/dev/null 2>&1)
    # Kanboard: cópia da configuração do projeto sem parar no primeiro erro (como no piloto)
    [ "$PROJETO" = kanboard ] && (cd "$2" && sed -e 's/stopOnError="true"/stopOnError="false"/' -e 's/stopOnFailure="true"/stopOnFailure="false"/' tests/units.sqlite.xml > tests/units.estudo.xml)
}

extrair "$PARTIDA" /w/partida
cp -a /w/partida /w/ia
(cd /w/ia && git apply --whitespace=nowarn "/caso/$PATCH") || echo "PATCH NAO APLICOU" > "$OUT/ia$SUFIXO-patch-erro.txt"
ESTADOS="partida ia"
if [ -n "$MERGE" ]; then extrair "$MERGE" /w/oficial; ESTADOS="partida ia oficial"; fi

# arquivos alterados (produção .php fora de tests/) e testes do agente e oficiais
grep -E '^\+\+\+ b/' "/caso/$PATCH" | sed 's|^+++ b/||' | sort -u > /tmp/ia-arquivos
TESTES_IA=$(grep -E '^tests/.*Test\.php$' /tmp/ia-arquivos | tr '\n' ' ')
PROD_IA=$(grep -E '\.php$' /tmp/ia-arquivos | grep -vE '^tests/' | tr '\n' ' ')
PROD_OF=""; TESTES_OF=""
if [ -n "$MERGE" ]; then
    git --git-dir=/repo/.git diff --name-only "$PARTIDA" "$MERGE" > /tmp/of-arquivos
    PROD_OF=$(grep -E '\.php$' /tmp/of-arquivos | grep -vE '^tests/' | tr '\n' ' ')
    TESTES_OF=$(grep -E '^tests/units?/.*Test\.php$|^tests/(app|lib|cli)/.*Test\.php$' /tmp/of-arquivos | tr '\n' ' ')
fi
PROD=$(echo $PROD_IA $PROD_OF | tr ' ' '\n' | grep -v '^$' | sort -u | tr '\n' ' ')
printf '%s\n' "testes_ia: $TESTES_IA" "prod_ia: $PROD_IA" "prod_oficial: $PROD_OF" "testes_oficiais: $TESTES_OF" > "$OUT/ia$SUFIXO-arquivos.txt"

rodar() {  # rodar <dir> <saida> <alvo>
    (cd "$1" && $PHPUNIT $3 > "$2" 2>&1; echo "EXIT=$?" >> "$2")
}

# 1. suíte completa no artefato (a da partida está em partida-suite.txt) e na correção oficial
rodar /w/ia "$OUT/ia$SUFIXO-suite.txt" "$SUITE"
[ -n "$MERGE" ] && [ ! -f "$OUT/oficial-suite.txt" ] && rodar /w/oficial "$OUT/oficial-suite.txt" "$SUITE"

# 2. testes oficiais (fail-to-pass) sobre o artefato
if [ -n "$TESTES_OF" ]; then
    cp -a /w/ia /w/ia-of
    # os testes oficiais e os arquivos de apoio que o PR também alterou em tests/ (ex.: tests/units/Base.php)
    APOIO_OF=$(grep -E '^tests/.*\.php$' /tmp/of-arquivos | grep -vE 'Test\.php$' | tr '\n' ' ')
    for t in $TESTES_OF $APOIO_OF; do [ -f "/w/oficial/$t" ] || continue; mkdir -p "$(dirname /w/ia-of/$t)"; cp "/w/oficial/$t" "/w/ia-of/$t"; done
    : > "$OUT/ia$SUFIXO-testes-oficiais.txt"
    for t in $TESTES_OF; do echo "### $t" >> "$OUT/ia$SUFIXO-testes-oficiais.txt"; rodar /w/ia-of /tmp/r "$t"; cat /tmp/r >> "$OUT/ia$SUFIXO-testes-oficiais.txt"; done
fi

# 3. testes do agente na partida, no artefato e na correção oficial
if [ -n "$TESTES_IA" ]; then
    for estado in $ESTADOS; do
        destino=/w/$estado-at
        cp -a /w/$estado $destino
        [ "$estado" != ia ] && for t in $TESTES_IA; do mkdir -p "$(dirname $destino/$t)"; cp "/w/ia/$t" "$destino/$t"; done
        : > "$OUT/ia$SUFIXO-testes-agente-$estado.txt"
        for t in $TESTES_IA; do echo "### $t" >> "$OUT/ia$SUFIXO-testes-agente-$estado.txt"; rodar $destino /tmp/r "$t"; cat /tmp/r >> "$OUT/ia$SUFIXO-testes-agente-$estado.txt"; done
    done
    # 4. cobertura de linhas e ramos das unidades alteradas pelos testes do agente (Xdebug, path coverage)
    if [ -n "$PROD_IA" ]; then
        # o PHPUnit 10+ só aceita pastas como filtro; a classe alterada é separada depois, em medir_caso.py
        filtros=$(for f in $PROD_IA; do dirname "$f"; done | sort -u | sed 's|^| --coverage-filter |' | tr -d '\n')
        (cd /w/ia && XDEBUG_MODE=coverage $PHPUNIT --path-coverage $filtros --coverage-text --colors=never $TESTES_IA > "$OUT/ia$SUFIXO-cobertura.txt" 2>&1)
    fi
fi

# 5. análise estática por estado, nos arquivos de produção alterados (união agente + oficial)
for estado in $ESTADOS; do
    [ "$estado" = partida ] && [ -f "$OUT/partida-phpmetrics.json" ] && [ "$SUFIXO" != "" ] && continue
    existentes=$(cd /w/$estado && for f in $PROD; do [ -f "$f" ] && echo -n "$f,"; done)
    existentes=${existentes%,}
    pref=$estado; [ "$estado" = ia ] && pref="ia$SUFIXO"
    if [ -n "$existentes" ]; then
        (cd /w/$estado && phpmd "$existentes" json /config/phpmd-unidades.xml > "$OUT/$pref-phpmd-unidades.json" 2>/dev/null)
        (cd /w/$estado && phpmd "$existentes" json cleancode,codesize,design,naming,unusedcode > "$OUT/$pref-phpmd-regras.json" 2>/dev/null)
        (cd /w/$estado && phpstan analyse --level 5 --no-progress --error-format=json --memory-limit=1G \
            --autoload-file vendor/autoload.php $(echo $existentes | tr ',' ' ') > "$OUT/$pref-phpstan.json" 2>/dev/null)
    fi
    # um arquivo por vez: o PhpMetrics 2.8.2 abandona a análise inteira ao achar sintaxe que não reconhece
    rm -f "$OUT/$pref-phpmetrics.json" "$OUT/$pref"-phpmetrics-*.json
    i=0
    for f in $(echo $existentes | tr "," " "); do
        i=$((i + 1))
        (cd /w/$estado && phpmetrics --report-json="$OUT/$pref-phpmetrics-$i.json" "$f" > /dev/null 2>&1)
    done
done
echo ok > "$OUT/ia$SUFIXO-coleta-ok.txt"
