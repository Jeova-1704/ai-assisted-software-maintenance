# Imagem do estudo principal (protocolo v2, Seção 5): a mesma para Kanboard e FreshRSS, para os três estados de cada
# issue (partida, humano e IA) e para o comando `rodar-testes` oferecido ao agente.
# Não substitui a imagem do piloto (../Dockerfile), que continua fixa.
FROM php:8.3.14-cli-bookworm

RUN apt-get update \
    && apt-get install -y --no-install-recommends git unzip libpng-dev libzip-dev libldap2-dev libicu-dev libgmp-dev \
    && docker-php-ext-install gd zip ldap bcmath sockets intl gmp opcache \
    && pecl install pcov-1.0.12 xdebug-3.3.2 \
    && docker-php-ext-enable pcov xdebug \
    && rm -rf /var/lib/apt/lists/*

# Xdebug só é ligado na coleta de cobertura de ramos (XDEBUG_MODE=coverage); PCOV, só na de linhas.
ENV XDEBUG_MODE=off
RUN echo "memory_limit=1G" > /usr/local/etc/php/conf.d/estudo.ini

COPY --from=composer:2.8.3 /usr/bin/composer /usr/bin/composer

# Ferramentas de análise estática fora dos projetos, nas mesmas versões do piloto
RUN mkdir /tools && cd /tools \
    && composer require --no-interaction --no-progress \
        phpmd/phpmd:2.15.0 \
        phpstan/phpstan:2.1.6 \
        phpmetrics/phpmetrics:2.8.2

ENV PATH="/tools/vendor/bin:${PATH}"
RUN git config --global --add safe.directory '*'
WORKDIR /work
