# Protocolo v2 — Qualidade de correções geradas por um agente de IA

Revisão de 11/11/2026: **todas as etapas de resolução e de avaliação são feitas por IA ou por scripts**. Não há implementação manual, critérios escritos à mão, revisão humana de código nem reprodução manual. O agente avaliado é o **Claude Code** (modelo Claude Opus 5.5), em sessões não interativas isoladas, e práticas de projeto e arquitetura são medidas por **indicadores estáticos**, sem juízes LLM. Este documento substitui o desenho com duplas manual e assistida do [protocolo.md](protocolo.md), que passa a documentar o **estudo piloto** (três issues do Kanboard).

| Etapa | Situação |
|---|---|
| Piloto: #4322, #4103 e #3922 resolvidas com Codex CLI (PRs #5947, #5948 e #5949) | Concluído pela equipe (repositório `PierreOF/manutencao-software-kanboard-paper`) |
| 3 Levantamento da população (Kanboard e FreshRSS) | Concluído (10/11/2026) |
| 4 Ordem aleatória, estratos, triagem e amostra final | Concluídos (11/11/2026): 114 examinadas, 50 incluídas ([triagem.csv](amostra/triagem.csv), [amostra_final.csv](amostra/amostra_final.csv)) |
| 5 Imagem `estudo-php:2.0`, commits de partida e pastas dos 50 casos | Concluído (11/11/2026) |
| 5 Verificação executável na partida (suíte e *fail-to-pass* dos testes humanos) | Concluída (11/11/2026); Kanboard medido com cópia da configuração sem parada na primeira falha |
| 6 Execução das 50 sessões do agente (+12 repetições) | Concluída (11/11/2026): 50/50 sessões e 12/12 repetições sem erro nem estouro de tempo; nenhum acesso ao material do estudo |
| 7 Avaliação automatizada (testes, métricas, indicadores, log) | 50 casos medidos e consolidados ([resultados/v2](resultados/v2)); 12 repetições medidas (classe de corretude estável em 6/6 issues). Ajustes: PhpMetrics por arquivo, arquivos de apoio dos testes oficiais, regra de teste oficial acoplado à implementação, `COMPOSER_PROCESS_TIMEOUT=0` |
| 8 Análise e artigo | Resultados (cap. 4) no artigo v4 e apresentação de 14 slides em `output/`; **pendentes**: Discussão (cap. 5) e Conclusão (cap. 6) |

---

## 1. Objetivo e desenho

O estudo avalia a **qualidade do software corrigido por um agente de IA**. Cinquenta issues reais de dois projetos open source em PHP, já resolvidas pelos mantenedores, são entregues a um agente de programação (Claude Code), que as resolve sozinho a partir do texto original da issue, no estado do código anterior à correção. Tudo o que o agente produz é medido automaticamente:

- o **artefato**: código, testes, qualidade interna, práticas de projeto e arquitetura;
- o **processo**: o log da sessão, com o que o agente leu, executou, errou e editou.

A **correção oficial dos mantenedores** entra apenas como **referência automática**. Ela já existe no repositório e não exige trabalho humano: é o gabarito dos testes, o ponto de comparação das métricas e a base para validar os testes que o agente escreveu. Não há implementação manual dos autores.

### Lições do piloto incorporadas

| Observado no piloto | Medida no desenho atual |
|---|---|
| As sessões carregaram plugins pessoais do Codex (`.codex/plugins/.../superpowers/SKILL.md`) | Sessão do Claude Code sem configurações do usuário (`--setting-sources local`), sem MCP, skills, subagentes ou web, numa pasta sem CLAUDE.md acima; o evento `init` do log registra o que foi carregado |
| As sessões não tinham PHP nem Docker; de 5 a 7 comandos por sessão falharam, e os testes foram rodados depois pelo coordenador | A sessão recebe o comando `rodar-testes`, que executa o PHPUnit no contêiner do projeto |
| O log não tinha marcas de tempo | O script de execução acrescenta `ts` a cada evento do JSONL |
| Duas issues receberam uma segunda mensagem do operador | Uma única interação autônoma por issue, sem nenhuma intervenção humana |
| Os prompts traziam critérios escritos pelos autores | O agente recebe só o texto original da issue; a avaliação usa oráculos automáticos |
| A comparação dependia de uma dupla manual exposta às soluções | Não há etapa manual; a correção oficial é a referência |

## 2. Questões de pesquisa

RQ: *Qual é a qualidade das correções de issues produzidas autonomamente por um agente de IA em softwares open source, em termos de corretude, verificabilidade, qualidade interna, práticas de projeto e processo de resolução, e como essa qualidade varia com a dificuldade da mudança?*

| QP | Pergunta | Métricas principais (todas automáticas) |
|---|---|---|
| QP1 Corretude | O agente resolve a issue sem regressões? | Testes do PR humano aplicados ao artefato (*fail-to-pass*); testes do agente validados contra a correção oficial; suíte completa sem falhas novas |
| QP2 Verificabilidade | Os testes escritos pelo agente detectam o problema e são válidos? | Proporção de sessões com teste; teste falha na partida e passa no artefato; teste passa na correção oficial; cobertura de linhas (PCOV) e de ramos (Xdebug) das unidades alteradas |
| QP3 Qualidade interna | Como o artefato altera a estrutura do código? | ΔCC e ΔNPath por método, ΔMI por classe, alertas PHPMD e diagnósticos PHPStan novos, churn; diferença em relação à correção oficial |
| QP4 Práticas e arquitetura | O artefato respeita princípios de projeto e a arquitetura do projeto? | Indicadores estáticos por princípio: alertas novos do PHPMD agrupados por princípio (responsabilidade única, aberto/fechado, dependências, legibilidade), ΔLCOM (coesão), Δ acoplamento eferente, métodos novos, camada alterada em relação à correção oficial, arquivos fora do escopo da correção oficial |
| QP5 Processo | Como o agente chegou à solução e quão complexa foi a resolução? | Do log: interações, comandos por categoria, comandos com falha, execuções de teste, ciclos editar-testar, arquivos lidos e editados, razão leitura/edição, tokens, duração e tempo até a primeira edição |
| QP6 Moderadores | A qualidade varia com a dificuldade e com o projeto? | Todas as anteriores por estrato (fácil, média, difícil) e por projeto |

## 3. Projetos e população

**Projetos.** Kanboard e FreshRSS: PHP, licença livre, suíte PHPUnit, issues e PRs públicos no GitHub. Um único ecossistema permite usar os mesmos instrumentos nos dois. Wallabag foi considerado e descartado por ter só 19 issues elegíveis.

**População.** Issues fechadas entre 01/01/2023 e 31/10/2026 cujo evento de fechamento é um PR mesclado, coletadas por GraphQL em 10/11/2026 ([levantar_pool.py](scripts/levantar_pool.py)).

**Critérios automáticos** ([amostrar.py](scripts/amostrar.py)): E1 concluída no período; E2 sem indício de segurança ou controle de acesso; E3 de 1 a 5 arquivos de produção no PR; E4 todos os arquivos de produção em PHP; E5 commits de base e de merge disponíveis; E6 um PR entra uma única vez.

| Projeto | Fechadas por PR mesclado | Elegíveis | Fácil | Média | Difícil | Com teste no PR |
|---|---:|---:|---:|---:|---:|---:|
| Kanboard | 112 | 49 | 19 | 24 | 6 | 16 |
| FreshRSS | 492 | 154 | 80 | 42 | 32 | 10 |

## 4. Amostra e triagem

**Estratos** pelo tamanho da correção oficial: fácil (1 arquivo de produção e até 30 linhas no PR), média (até 2 arquivos e 120 linhas) e difícil (demais, até 5 arquivos). **Metas** por projeto: 9/9/7; um estrato sem elegíveis suficientes entra inteiro, e a diferença passa ao médio. **Ordem aleatória** com `random.Random(20261110)` sobre as elegíveis ordenadas pelo número da issue ([ordem_kanboard.csv](amostra/ordem_kanboard.csv), [ordem_freshrss.csv](amostra/ordem_freshrss.csv)).

**Triagem documental** (11/11/2026), na ordem do sorteio, pelo título, pela descrição e pelos arquivos do PR: C1 reproduzível no ambiente do estudo; C3 verificável por PHPUnit na infraestrutura de testes do projeto (modelos, serviços, bibliotecas, procedimentos da API; não templates, controladores sem testes nem scripts de entrada); C4 sem serviços externos; E7 enunciado suficiente; E8 não é segurança; E9 o PR pertence ao próprio repositório (acrescentado na triagem). Descartes são substituídos pela próxima issue da ordem no mesmo estrato; a verificação automática confirmou que nenhuma foi pulada.

| Projeto | Examinadas | Incluídas | Fácil | Média | Difícil | Corretivas | Perfectivas | Com teste no PR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Kanboard | 39 | 25 | 9 | 12 | 4 | 15 | 10 | 12 |
| FreshRSS | 75 | 25 | 9 | 9 | 7 | 18 | 7 | 3 |

| Motivo do descarte | Kanboard | FreshRSS |
|---|---:|---:|
| C1 não reproduzível no ambiente | 5 | 12 |
| C3 sem teste PHPUnit viável | 5 | 19 |
| C4 depende de serviço externo | 2 | 13 |
| E7 enunciado vago | 1 | 4 |
| E8 segurança | 1 | 0 |
| E9 PR de outro repositório | 0 | 2 |

Só a kanboard-5164 foi testada na triagem: as migrações rodaram sem erro no commit de partida, e ela saiu por C1. Quatro issues do Kanboard (#3811, #5087, #5393 e #5895) trazem no texto a indicação de onde corrigir; foram mantidas e o indício é covariável. **Limitação:** o estrato usa todas as linhas do PR (inclusive testes e traduções); o tamanho de produção é medido depois e permite uma análise de sensibilidade.

## 5. Preparação de cada caso

- **Commit de partida:** primeiro pai do primeiro commit do PR na branch principal; em *rebase merge*, recua-se até o diff coincidir com os arquivos do PR (só a kanboard-5810, 4 commits). **Correção oficial:** `git diff <partida> <merge>` ([preparar_casos.py](scripts/preparar_casos.py)).
- **Enunciado** (`issue.md`): título e descrição da issue, sem comentários nem link para o PR. A API não guarda versões anteriores; 11 descrições foram editadas depois de abertas (`issue_editada` no manifesto). Um filtro automático procura nelas referências a PR, commit, *fix* ou trechos de diff; se encontrar, o trecho é removido e o fato é registrado.
- **Ambiente:** imagem única `estudo-php:2.0` ([docker/v2/Dockerfile](docker/v2/Dockerfile)): PHP 8.3.14 com gd, zip, ldap, bcmath, sockets, intl, gmp e opcache, PCOV 1.0.12, Xdebug 3.3.2 (desligado salvo na cobertura de ramos), Composer 2.8.3, PHPMD 2.15.0, PHPStan 2.1.6 e PhpMetrics 2.8.2. As dependências de desenvolvimento vêm do `composer.lock` de cada commit, então o PHPUnit acompanha a época da issue; commits que declaram PHP 7.4 ou 8.1 são instalados com `--ignore-platform-req=php` e rodam em PHP 8.3.
- **Verificação executável** ([verificar_partida.py](scripts/verificar_partida.py)): suíte unitária no commit de partida (referência para regressões) e, nos 15 casos com teste unitário no PR, o par *fail-to-pass*: os testes humanos falham na partida e passam no merge, o que confirma C1 por execução. Nos 35 casos sem teste humano, C1 é confirmado pelo próprio experimento: o teste do agente que falha na partida e passa na correção oficial demonstra o comportamento (Seção 7.2). Uma issue sem nenhuma dessas confirmações é relatada como "reprodução não confirmada", e não é substituída depois da sessão. A configuração de testes do Kanboard para no primeiro erro (`stopOnError` e `stopOnFailure`); toda execução do estudo, inclusive o `rodar-testes` do agente, usa uma cópia gerada na hora com a parada desligada (`tests/units.estudo.xml`, ignorada pelo git), como a configuração de medição do piloto. Nas partidas da kanboard-4950 e da kanboard-5112, anteriores à correção da #5112 ("Invalid date" no PHP 8.2 ou superior), o `DateParserTest` já falha no PHP 8.3 do ambiente: na #5112 isso é a própria issue reproduzida por um teste existente; na #4950 é uma falha pré-existente, descontada na contagem de regressões, que sempre compara o artefato com a partida. Na kanboard-4163, o teste alterado pelo PR oficial já passava na partida: os mantenedores só ajustaram valores esperados, sem demonstrar o defeito. Ela é tratada como caso sem teste oficial.

Estrutura de `estudo/casos/<projeto>-<issue>/`:

```
issue.md            enunciado entregue ao agente
manifesto.json      commits, estrato, classificação, testes humanos, suíte na partida, fail-to-pass
patch-humano.diff   correção oficial (referência)
sessao.jsonl        log do agente, com marca de tempo por evento
patch-ia.diff       artefato bruto do agente
medicoes/           relatórios dos três estados (partida, oficial, agente)
```

## 6. Execução do agente

- **Agente fixo:** Claude Code 2.1.322 em modo não interativo (`claude -p`), modelo `claude-opus-5-5`, igual nas 62 sessões. A versão do CLI é registrada no manifesto de cada sessão.
- **Por que não a sessão de preparação.** A sessão que preparou o estudo leu as correções oficiais na triagem; por isso cada issue roda numa sessão nova e isolada, que só enxerga o código no commit de partida e o texto da issue.
- **Isolamento** ([executar_sessao.py](scripts/executar_sessao.py)): árvore do commit de partida extraída para `C:/estudo-ia/<caso>/src`, fora do workspace e sem CLAUDE.md em pastas acima; dependências já instaladas e o estado registrado num git local; `--setting-sources local` (nenhuma configuração do usuário), `--strict-mcp-config` (sem MCP), `--no-session-persistence`, modo de permissão `dontAsk` (nega o que não foi liberado). Liberadas: Read, Edit, Write, Glob, Grep, `rodar-testes`, `git diff`, `git status` e `ls`. Proibidas: WebFetch, WebSearch, Skill, Agent (subagentes), PowerShell e as ferramentas da plataforma (Artifact, Cron e similares). Ler fora da pasta da issue é negado.
- **Testes:** `rodar-testes [arquivo]` roda o PHPUnit do projeto na imagem `estudo-php:2.0`, sem rede, sobre a pasta da issue.
- **Prompt fixo**, igual para as 50, enviado pela entrada padrão:

```
Você é mantenedor do projeto <projeto>. Resolva a issue abaixo neste repositório.
Escreva também teste(s) de regressão em PHPUnit que falhem sem a sua alteração e passem com ela.
Para executar testes, use o comando `rodar-testes` (sem argumentos roda a suíte unitária inteira;
com o caminho de um arquivo de teste, roda só esse arquivo). Não há PHP fora desse comando.
Não acesse a internet nem pastas fora deste repositório. Não faça commit nem push.
Ao terminar, resuma as alterações.

<conteúdo de issue.md>
```

- **Uma única interação autônoma**, limite de 30 minutos, nenhuma intervenção humana. O diff do git local ao fim é o artefato bruto (`patch-ia.diff`).
- **Log:** `--output-format stream-json --verbose`, com `ts` em cada linha.
- **Não determinismo:** mais duas sessões independentes em 6 casos (o primeiro de cada estrato e projeto na ordem do sorteio): 62 sessões.
- **Paralelismo e limite de uso:** até 4 sessões simultâneas. Se a conta atingir o limite de uso, o executor interrompe e o caso fica pendente, sem contar como falha do agente. Na primeira tentativa (11/11/2026), o limite semanal da conta já estava atingido; as sessões rodam depois da renovação.

## 7. Avaliação automatizada

Os três estados de cada caso (partida, correção oficial e agente) são medidos pelos mesmos scripts e com a mesma configuração.

### 7.1 Corretude (QP1)

Cada caso recebe uma classificação, da evidência mais forte para a mais fraca:

| Classe | Regra |
|---|---|
| **Confirmada** | Os testes *fail-to-pass* do PR humano passam no artefato, e a suíte não tem falhas novas |
| **Consistente** | Sem teste humano: o teste do agente falha na partida, passa no artefato **e passa na correção oficial**, e a suíte não tem falhas novas |
| **Não confirmada** | O artefato não quebra a suíte, mas nenhum teste demonstra a correção (sem teste do agente, ou o teste dele não falha na partida, ou falha na correção oficial) |
| **Incorreta** | Os testes humanos falham no artefato, ou a suíte tem falhas novas |

Uma sessão que termina sem alterar nada, ou cujo diff não se aplica, recebe a classe **sem artefato**.

### 7.2 Testes do agente (QP2)

Para cada sessão: se há teste novo ou alterado; se ele falha na partida e passa no artefato; se passa na correção oficial (valida o teste como teste do comportamento, e não da implementação do agente); cobertura de linhas (PCOV) e de ramos (Xdebug) das unidades alteradas.

### 7.3 Qualidade interna (QP3)

Na união das unidades alteradas pelo agente e pela correção oficial: CC e NPath por método (PHPMD com limiar 1), MI por classe (PhpMetrics), alertas PHPMD e diagnósticos PHPStan novos em relação à partida (comparando caminho e mensagem) e churn (`git diff --numstat`, produção e testes separados). Registram-se a variação partida → agente e a diferença agente − oficial. **Comparação estrutural:** sobreposição de arquivos (Jaccard), de métodos alterados, razão de churn, camada alterada e arquivos que só o agente tocou.

### 7.4 Práticas de projeto e arquitetura (QP4): indicadores estáticos

Por decisão dos autores, não há juízes LLM nem revisão humana. Cada princípio é aproximado por indicadores objetivos, calculados nas unidades alteradas e comparados à partida e à correção oficial ([medir_caso.py](scripts/medir_caso.py); definições em [indicadores-projeto.md](indicadores-projeto.md)):

| Princípio | Indicadores |
|---|---|
| R1 Responsabilidade única | Alertas novos de tamanho e complexidade (ExcessiveClassComplexity, TooManyMethods, TooManyPublicMethods, ExcessiveClassLength, ExcessiveMethodLength, CyclomaticComplexity, NPathComplexity); ΔLCOM; métodos novos |
| R2 Aberto/fechado | Alertas novos ElseExpression, BooleanArgumentFlag, ExcessiveParameterList; ΔCC e ΔNPath em métodos existentes |
| R3 Dependências (D, I) | Alertas novos StaticAccess, CouplingBetweenObjects, MissingImport, Superglobals, ExitExpression, DevelopmentCodeFragment; Δ acoplamento eferente (Ce) |
| R4 Arquitetura | Camadas alteradas pelo agente × pela correção oficial; diagnósticos novos do PHPStan |
| R6 Legibilidade | Alertas novos de nomenclatura e de código não usado |
| R7 Escopo | Arquivos de produção que só o agente alterou; razão de churn agente/oficial; Jaccard de arquivos |
| R8 Testes | QP2: teste válido, aprovação na correção oficial, cobertura |

### 7.5 Processo de resolução (QP5)

[analisar_log.py](scripts/analisar_log.py) lê o formato do Claude Code (`stream-json`) e o do Codex (piloto) e extrai: interações, turnos, mensagens do agente, ações e comandos por categoria (busca, leitura, teste, git, verificação de ambiente), ações com falha, execuções de teste e quantas falharam, ciclos editar-testar, tentativas bloqueadas pelo isolamento, eventos de edição, arquivos lidos e editados, razão leitura/edição, tokens (entrada, cache, saída, raciocínio), duração e tempo até a primeira edição. Os valores descrevem o processo do agente, não tempo humano nem custo financeiro.

Aplicado ao piloto (sem marcas de tempo):

| Issue | Interações | Comandos | Com falha | Execuções de teste | Arquivos lidos | Editados | Tokens de saída | Ambiente contaminado |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| #4322 | 2 | 23 | 5 | 3 | 14 | 2 | 3.735 | sim |
| #4103 | 1 | 11 | 7 | 6 | 5 | 2 | 3.109 | sim |
| #3922 | 2 | 19 | 7 | 9 | 29 | 3 | 12.363 | sim |

## 8. Análise

Descrição por projeto e por estrato. Proporções de cada classe de corretude e de sessões com teste válido, com intervalos de Wilson. Comparações pareadas agente × correção oficial nas métricas contínuas (ΔCC, ΔNPath, ΔMI, alertas e diagnósticos novos, ΔCe, ΔLCOM, churn) pelo teste de Wilcoxon, com tamanho de efeito *r*. Correlação de Spearman entre dificuldade, métricas de processo e qualidade. Com 25 casos por projeto, os testes são exploratórios. Diffs e logs dos casos extremos são analisados qualitativamente, com trechos citados no artigo.

## 9. Ameaças à validade

- **Contaminação.** As correções oficiais são públicas e podem estar no treinamento do modelo. Registram-se a data de merge de cada PR e a data de corte do modelo, quando informada; a similaridade textual entre artefato e correção oficial é usada como indício de memorização, e os resultados são comparados antes e depois do corte.
- **Oráculos automáticos.** Sem critérios humanos, 35 casos dependem do teste do agente validado contra a correção oficial; a classe "não confirmada" é relatada à parte, e a correção oficial não é tratada como única resposta certa.
- **Indicadores estáticos como aproximação de princípios.** Sem avaliação humana ou por juízes, SOLID e arquitetura são aproximados por regras do PHPMD, coesão, acoplamento e camada alterada; esses indicadores captam violações conhecidas, não a qualidade de projeto como um todo.
- **Mesma família de modelo na preparação e no agente.** A preparação foi feita com Claude Code, e o agente avaliado também é o Claude Code. A triagem usou critérios de reprodutibilidade e verificabilidade, sem julgar se a IA conseguiria resolver a issue, e as sessões são isoladas da sessão de preparação; ainda assim, a coincidência é registrada.
- **Viés de seleção.** Só entram issues resolvidas por PR mesclado, restritas a PHP e verificáveis por PHPUnit; os resultados descrevem esse tipo de manutenção.
- **Dificuldade por proxy** (tamanho da correção oficial), confrontada com o processo do agente.
- **Generalização:** dois projetos PHP, um agente e um modelo.
- **Preparação assistida.** Levantamento, amostragem, triagem, ambiente e scripts foram feitos numa sessão do Claude Code (Claude Opus 5.5), sob supervisão dos autores. Essa sessão não resolve issues e não altera artefatos; as resoluções vêm de sessões novas e isoladas.

## 10. Papéis

| Papel | Quem |
|---|---|
| Agente avaliado (resolve as issues) | Claude Code, `claude-opus-5-5`, sessões isoladas e não interativas |
| Piloto (3 issues, já concluído) | Codex CLI 0.166.0, `gpt-6.1-terra`, esforço `medium` |
| Avaliação | Scripts do estudo (testes, métricas, indicadores, log) |
| Preparação e scripts | Sessão de preparação do Claude Code, sob supervisão dos autores |
| Interpretação e autoria do artigo | Autores |

## 11. Decisões e desvios da revisão (dez/2026)

Registrados após a correção do professor sobre a versão final do artigo. Nenhuma sessão do agente foi reexecutada e nenhum patch foi alterado; a amostra, a semente, o prompt e a configuração de medição (`estudo/config/*`, `estudo/docker/v2/Dockerfile`) não mudaram.

- **Regra de teste oficial acoplado ampliada (post hoc).** A regra, criada depois das execuções para `freshrss-6370` e `freshrss-6905`, reconhecia só método, função ou classe inexistentes. A rederivação independente das classes (`analise_revisao.py`, seção 14) mostrou que `kanboard-5810` tinha o mesmo padrão (classe `TaskSearchFilter`, constante `KEY_TASK_SEARCH_ALL_FIELDS` e coluna `task_search_all_fields` criadas só pela correção oficial). O padrão `ACOPLAMENTO` de `medir_caso.py` passou a incluir chamada a método privado, aridade ou parâmetro nomeado de função introduzida pela correção, constante indefinida e coluna inexistente. A reanálise (`medir_caso.py --todos --sem-coleta`, também nas repetições 1 e 2) mudou só `kanboard-5810`, de incorreta para não confirmada. Totais: confirmada 6, consistente 17, não confirmada 24, incorreta 3; corretude demonstrada inalterada (23/50). Backup dos resultados anteriores guardado fora do repositório.
- **Classificação ISO/IEC/IEEE 14764:2022 com manutenção aditiva.** As 17 issues rotuladas perfectivas na triagem foram reexaminadas pelas definições de 2022: 11 passaram a aditivas e 6 continuam perfectivas (`estudo/amostra/classificacao_iso2022.csv`, com justificativa). É um rótulo novo, não uma nova amostragem; a coluna `classificacao` de `amostra_final.csv` não foi alterada. Pendente de confirmação dos autores.
- **Análises adicionais** em `estudo/scripts/analise_revisao.py` → `estudo/resultados/v2/revisao.json`: correção de Holm nos Wilcoxon; qualidade por subgrupo de corretude; agente × oficial por projeto; características de linha de base das classes alteradas; contagem de casos com cobertura medida; causas de falha dos testes do agente na correção oficial; concordância entre oráculos; asserções removidas em testes existentes; tipo de manutenção × teste oficial; similaridade textual e corte de conhecimento (jun/2026); custo (`total_cost_usd`); medidas contínuas de dificuldade e diferença mínima detectável; rederivação independente das classes de corretude (50/50 concordam).
- **Suíte original sobre a produção do agente** (`suite_original.sh/.py` → `medicoes/ia-suite-original.txt` e `estudo/resultados/v2/suite_original.json`): nos 20 casos em que o agente editou arquivos de teste existentes, a suíte da partida rodou sobre o patch sem `tests/`. Em 19 não houve falha nova; em `kanboard-4163` falha `TaskPositionModelTest::testEvents`, que também falha sobre a produção da correção oficial (`medicoes/oficial-suite-original.txt`), pois a issue pede a mudança desses eventos.
- **Título do artigo** passou a ser o proposto pelo professor; a versão final é em inglês, em LaTeX no modelo do CLEI (`output/artigo-final-en/`).
