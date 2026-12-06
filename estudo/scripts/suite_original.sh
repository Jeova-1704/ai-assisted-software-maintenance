#!/usr/bin/env bash
# Revisão (dez/2026): roda a suíte ORIGINAL do commit de partida sobre o código de produção do agente.
# Aplica só a parte de produção de patch-ia.diff (exclui tests/), para verificar que alterações do agente em
# arquivos de teste existentes não esconderam regressões. Mesmas montagens e variáveis de medir_caso.sh.
set -uo pipefail
export GIT_INDEX_FILE=/tmp/idx
OUT=/caso/medicoes
if [ "$PROJETO" = kanboard ]; then
    PHPUNIT="vendor/bin/phpunit -c tests/units.estudo.xml"; SUITE=""
else
    PHPUNIT="vendor/bin/phpunit --bootstrap ./tests/bootstrap.php"; SUITE="./tests"
fi
rm -f "$GIT_INDEX_FILE"
git --git-dir=/repo/.git read-tree "$PARTIDA" && git --git-dir=/repo/.git checkout-index -a -f --prefix=/w/ia/
(cd /w/ia && composer install -q --no-interaction --no-progress --ignore-platform-req=php >/dev/null 2>&1)
[ "$PROJETO" = kanboard ] && (cd /w/ia && sed -e 's/stopOnError="true"/stopOnError="false"/' -e 's/stopOnFailure="true"/stopOnFailure="false"/' tests/units.sqlite.xml > tests/units.estudo.xml)
(cd /w/ia && git apply --whitespace=nowarn --exclude='tests/*' "/caso/$PATCH") || echo "PATCH NAO APLICOU" > "$OUT/ia-suite-original-erro.txt"
(cd /w/ia && $PHPUNIT $SUITE > "$OUT/ia-suite-original.txt" 2>&1; echo "EXIT=$?" >> "$OUT/ia-suite-original.txt")
