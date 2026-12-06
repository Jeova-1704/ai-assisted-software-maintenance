#!/usr/bin/env bash
# Coleta das métricas de um estado do estudo (Seções 3.2, 3.4 e 3.5).
# Executado dentro da imagem kanboard-estudo, com o repositório em /repo e a pasta estudo em /estudo.
#
# Uso: medir.sh <ref-git> <nome-do-estado> [arquivos...]
#   ex.: medir.sh baseline baseline
#        medir.sh feature/manual-fix-4322 manual-4322
#        medir.sh feature/ai-fix-4322 assistida-4322
# Com [arquivos...] (a união dos arquivos alterados nas duas branches), mede apenas CC e NPath
# por método desses arquivos (QP3) e encerra; o arquivo ausente no estado é ignorado.
set -uo pipefail

REF="$1"
ESTADO="$2"
shift 2
ARQUIVOS=("$@")
OUT="/estudo/resultados/$ESTADO"
WORK="/tmp/work-$ESTADO"

mkdir -p "$OUT"
rm -rf "$WORK" && mkdir -p "$WORK"

git config --global --add safe.directory /repo
COMMIT=$(git -C /repo rev-parse "$REF^{commit}")
# Extrai a árvore completa do commit (git archive omitiria tests/ por causa do export-ignore)
export GIT_INDEX_FILE="/tmp/index-$ESTADO"
git --git-dir=/repo/.git --work-tree="$WORK" read-tree "$COMMIT"
git --git-dir=/repo/.git --work-tree="$WORK" checkout-index -a -f
unset GIT_INDEX_FILE
cd "$WORK"

if [ ${#ARQUIVOS[@]} -gt 0 ]; then
    EXISTENTES=()
    for f in "${ARQUIVOS[@]}"; do
        [ -f "$f" ] && EXISTENTES+=("$f")
    done
    LISTA=$(IFS=,; echo "${EXISTENTES[*]}")
    echo ">> PHPMD por unidade: $LISTA"
    phpmd "$LISTA" json /estudo/config/phpmd-unidades.xml > "$OUT/phpmd-unidades.json"
    exit 0
fi

{
    echo "estado: $ESTADO"
    echo "ref: $REF"
    echo "commit: $COMMIT"
    echo "data_utc: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    php -v | head -1
    php -r 'echo "pcov: ".phpversion("pcov").PHP_EOL;'
    composer --version 2>/dev/null
    phpmd --version
    phpstan --version
    phpmetrics --version
} > "$OUT/ambiente.txt"

echo ">> composer install (dependências de desenvolvimento do lockfile)"
composer install --no-interaction --no-progress --quiet

echo ">> PHPUnit (suíte unitária SQLite) com cobertura PCOV"
cp /estudo/config/phpunit.sqlite.xml tests/estudo.sqlite.xml
php -d memory_limit=-1 -d pcov.enabled=1 -d pcov.directory="$WORK/app" vendor/bin/phpunit \
    -c tests/estudo.sqlite.xml \
    --display-warnings --display-skipped \
    --log-junit "$OUT/phpunit-junit.xml" \
    --coverage-clover "$OUT/cobertura-clover.xml" \
    > "$OUT/phpunit.txt" 2>&1
echo "exit_code: $?" >> "$OUT/phpunit.txt"

echo ">> PHPMD"
phpmd app json /estudo/config/phpmd.xml > "$OUT/phpmd.json" 2> "$OUT/phpmd.stderr"

echo ">> PHPStan"
mkdir -p /tmp/phpstan
sed "s#/app/app#$WORK/app#" /estudo/config/phpstan.neon > /tmp/phpstan.neon
phpstan analyse -c /tmp/phpstan.neon --error-format=json --no-progress --memory-limit=2G \
    > "$OUT/phpstan.json" 2> "$OUT/phpstan.stderr"

echo ">> PhpMetrics"
phpmetrics --report-json="$OUT/phpmetrics.json" app > "$OUT/phpmetrics.txt" 2>&1

echo ">> fim: resultados em $OUT"
