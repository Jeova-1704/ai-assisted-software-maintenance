# Imagem única do estudo (Seção 3.6): mesma para Dupla A, Dupla B e para as medições.
# Todas as versões ficam fixadas aqui e são registradas no protocolo.
FROM php:8.3.14-cli-bookworm

RUN apt-get update \
    && apt-get install -y --no-install-recommends git unzip libpng-dev libzip-dev libldap2-dev \
    && docker-php-ext-install gd zip ldap bcmath sockets \
    && pecl install pcov-1.0.12 \
    && docker-php-ext-enable pcov \
    && rm -rf /var/lib/apt/lists/*

COPY --from=composer:2.8.3 /usr/bin/composer /usr/bin/composer

# Ferramentas de análise estática instaladas fora do projeto, para não alterar o composer.lock do Kanboard
RUN mkdir /tools && cd /tools \
    && composer require --no-interaction --no-progress \
        phpmd/phpmd:2.15.0 \
        phpstan/phpstan:2.1.6 \
        phpmetrics/phpmetrics:2.8.2

ENV PATH="/tools/vendor/bin:${PATH}"
WORKDIR /app
