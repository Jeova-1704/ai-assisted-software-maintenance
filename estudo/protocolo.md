# Protocolo do estudo de caso — Kanboard

> **Estudo piloto.** Desde 10/11/2026 o estudo segue o [protocolo-v2.md](protocolo-v2.md). Este documento registra a preparação do piloto (três issues do Kanboard), cujas intervenções foram feitas pela equipe com o Codex CLI; a comparação com a dupla manual foi abandonada.

Documento de protocolo previsto nas Seções 3.1 e 3.2 do artigo *Manutenção de software assistida por IA: efeitos de intervenções com LLMs na qualidade interna do Kanboard* (numeração da versão resumida, de 02/11/2026). Registra as decisões tomadas **antes** da divisão das duplas.

| Etapa (seção do artigo) | Situação |
|---|---|
| 3.1 Levantamento e seleção da issue fácil (#4322) | Concluída (27/10/2026) |
| 3.1 Segunda rodada: issues média (#4103) e difícil (#3922) | Concluída (02/11/2026) |
| 3.1 Classificação ISO/IEC/IEEE 14764 das três issues | Concluída |
| 3.4 Critérios de aceitação das três issues | Redigidos |
| 3.6 Baseline (tag, ambiente, testes, métricas) | Concluída (28/10/2026, UTC) |
| 3.1 Questionário de caracterização e formação das duplas | **Pendente** |
| 3.3 Escolha e registro do LLM da Dupla B | **Pendente** |
| 3.2 Fork no GitHub e publicação da tag `baseline` | **Pendente** |
| 3.3 a 3.5 Intervenções, testes e análise | Não iniciadas |

---

## 1. Levantamento das candidatas (Seção 3.1)

### 1.1 Primeira rodada: issue fácil (27/10/2026)

Fonte: registro de issues do repositório oficial `kanboard/kanboard`, consultado em 27/10/2026, com 154 issues abertas. Foram descartadas de saída as issues de segurança, porque descrevê-las num trabalho público equivaleria a divulgar vulnerabilidades ainda não corrigidas, e as solicitações de funcionalidade de grande porte, que contrariam o modo de manutenção do projeto.

Critérios do artigo:

- **C1**: o comportamento é observável e reproduzível na versão da baseline.
- **C2**: a solução provável envolve poucos arquivos e cabe em uma ou duas sessões de trabalho.
- **C3**: o comportamento esperado pode ser verificado por um teste PHPUnit.
- **C4**: a reprodução não depende de serviços externos.

| Issue | Título (resumido) | C1 | C2 | C3 | C4 | Decisão |
|---|---|---|---|---|---|---|
| [#4322](https://github.com/kanboard/kanboard/issues/4322) | Ação automática não move tarefa **fechada** de coluna ao mudar a categoria | Sim, reproduzida na baseline (Seção 4) | Sim | Sim, já existe `tests/units/Action/TaskMoveColumnCategoryChangeTest.php` | Sim | **Selecionada** |
| [#4702](https://github.com/kanboard/kanboard/issues/4702) | Adicionar comentário não atualiza a data de modificação da tarefa | Sim | Sim | Sim | Sim | Descartada: a issue original (#2978) foi encerrada pelos mantenedores, o que torna a mudança uma escolha de projeto discutível e o critério de aceitação ambíguo (comentário? link? arquivo? subtarefa?) |
| [#5286](https://github.com/kanboard/kanboard/issues/5286) | "Tempo gasto" exibido sem arredondamento | Parcial: o autor não reproduz de forma consistente | Sim | Fraco: o defeito é de apresentação (template), difícil de cobrir pelo padrão de testes do projeto | Sim | Descartada (C1 e C3) |
| [#5154](https://github.com/kanboard/kanboard/issues/5154) | API `searchTasks` não retorna o campo `url` | Sim | Sim | Sim | Sim | Descartada: é perfectiva de API e pequena demais para gerar diferença mensurável entre as duas intervenções |
| [#4949](https://github.com/kanboard/kanboard/issues/4949) | Busca não ignora maiúsculas em caracteres acentuados (Ä, Ö, Ü) | Sim, no SQLite | Incerta: depende do comportamento de `LIKE`/`LOWER` em cada banco | Sim | Sim | Descartada (C2): a solução tende a envolver a camada de banco e diferir entre SQLite, MySQL e PostgreSQL |

**Justificativa da escolha.** A #4322 é a única candidata que atende plenamente aos quatro critérios e tem critério de aceitação inequívoco. A issue continua aberta e **não há correção oficial no repositório**, então a baseline é o commit mais recente da branch principal e não existe patch oficial que possa ser copiado ou que o LLM possa ter memorizado (ameaça discutida na Seção 3.5 do artigo).

### 1.2 Segunda rodada: issues de dificuldade média e difícil (02/11/2026)

A #4322 tem dificuldade **fácil** na escala abaixo. Para observar se o efeito do LLM muda com a dificuldade da tarefa, o estudo passou a incluir mais duas issues, uma **média** e uma **difícil**, escolhidas com os mesmos critérios C1 a C4 e as mesmas exclusões. Fonte: nova consulta ao registro de issues em 02/11/2026, com 150 issues abertas. A baseline não muda: as três issues partem do mesmo commit `19c65283`, e foi verificado que nenhum commit posterior do repositório oficial alterou o código relacionado às duas novas issues.

**Escala de dificuldade, definida antes das intervenções.** A dificuldade é uma estimativa prévia dos autores, a ser confrontada depois com o esforço medido (QP4). Ela considera cinco dimensões: escopo provável da mudança, compreensão necessária do sistema, ambiguidade da especificação, testabilidade com a infraestrutura existente e risco de regressão.

| Nível | Caracterização |
|---|---|
| Fácil | Comportamento localizado, especificação inequívoca, há teste análogo no projeto que serve de modelo. |
| Média | Comportamento localizado, mas com casos-limite que precisam ser definidos e testados um a um. |
| Difícil | A mudança atravessa várias camadas da aplicação (interface, controle e modelo), depende de outro subsistema e tem mais pontos de regressão. |

| Issue | Título (resumido) | C1 | C2 | C3 | C4 | Decisão |
|---|---|---|---|---|---|---|
| [#4103](https://github.com/kanboard/kanboard/issues/4103) | Recorrência mensal gera data de vencimento errada a partir do fim do mês | Sim, reproduzida na baseline (Seção 4) | Sim | Sim, já existe `tests/units/Model/TaskRecurrenceModelTest.php` | Sim | **Selecionada (média)** |
| [#3922](https://github.com/kanboard/kanboard/issues/3922) | Fechar todas as tarefas de uma coluna ignora o filtro ativo no quadro | Sim, reproduzida na baseline (Seção 4) | Sim, no limite superior do critério | Sim | Sim | **Selecionada (difícil)** |
| [#4117](https://github.com/kanboard/kanboard/issues/4117) | Ações automáticas não disparam ao mover tarefa para outro projeto | Não verificado | Incerto | Sim | Sim | Descartada: o próprio autor apresenta o caso como inconsistência geral; quais ações do projeto de destino devem disparar é decisão de projeto, e o critério de aceitação ficaria ambíguo |
| [#4407](https://github.com/kanboard/kanboard/issues/4407) | Duplicar tarefa para outro projeto descarta comentários e anexos | Não verificado | Incerto | Sim | Sim | Descartada: o comportamento atual parece intencional, e copiar anexos envolve o armazenamento de arquivos, o que amplia o escopo |
| [#3998](https://github.com/kanboard/kanboard/issues/3998) | Tempo gasto em subtarefa sobrescreve o tempo da tarefa | Não verificado | Não: exige definir um novo modelo de contabilização do tempo | Sim | Sim | Descartada: marcada pelos mantenedores como *insufficient information* e com especificação em aberto |
| [#3280](https://github.com/kanboard/kanboard/issues/3280) | Erro "too many SQL variables" ao listar tarefas fechadas | Incerto: depende do limite de variáveis da versão do SQLite | Incerto | Fraco | Sim | Descartada (C1) |
| [#4389](https://github.com/kanboard/kanboard/issues/4389) | Quadro lento por excesso de consultas SQL | Sim, apenas com grande volume de dados | Não | Fraco: desempenho é difícil de verificar por teste unitário | Sim | Descartada (C2 e C3) |
| [#5352](https://github.com/kanboard/kanboard/issues/5352) | Restrições de papel personalizado não valem na visão em lista | Não verificado | Sim | Sim | Sim | Descartada: trata de controle de acesso; pelo mesmo critério ético da primeira rodada, foi tratada como questão de segurança |

**Justificativa da escolha.** As duas selecionadas continuam abertas, sem correção oficial, atendem aos quatro critérios e admitem critério de aceitação inequívoco depois de definidos os casos-limite (Seção 3).

- **#4103, média.** O comportamento observável é localizado e já existe teste do mesmo módulo, mas a especificação depende de uma definição de "mês" (um comentário na própria issue lista três definições possíveis), e a solução precisa tratar fim de mês, ano bissexto e fatores negativos sem alterar os períodos em dias e anos.
- **#3922, difícil.** A mudança envolve a interface do quadro, a confirmação e a operação de fechamento, precisa respeitar a linguagem de filtros do Kanboard e não pode alterar o comportamento do quadro sem filtro. Há mais pontos de regressão e não há teste análogo pronto.

Resumo das três issues do estudo:

| Ordem | Issue | Classificação | Dificuldade |
|---|---|---|---|
| 1 | #4322 | Corretiva | Fácil |
| 2 | #4103 | Corretiva | Média |
| 3 | #3922 | Perfectiva | Difícil |

## 2. Classificação ISO/IEC/IEEE 14764:2022

### #4322: corretiva

A ação automática "Move the task to another column when the category is changed" (`TaskMoveColumnCategoryChange`) não impõe, na descrição nem nos parâmetros que o usuário configura, qualquer restrição quanto ao status da tarefa. Quando a tarefa está fechada, a categoria é alterada mas a tarefa não é movida, e nenhum aviso é exibido. O comportamento contraria o que a própria ação declara fazer, o que caracteriza um defeito descoberto após a entrega (definição de manutenção corretiva). Pela regra do estudo, o teste de regressão de cada dupla **deve falhar na baseline por causa do defeito** e passar na branch corrigida.

### #4103: corretiva

Com o período "Mês(es)", a nova data de vencimento de uma tarefa recorrente que vence em 31/01/2019 é 03/03/2019: fevereiro é pulado. O sistema contraria o significado do próprio parâmetro escolhido pelo usuário, que é um intervalo em meses, e isso caracteriza um defeito descoberto após a entrega. Pela mesma regra, o teste de regressão de cada dupla deve falhar na baseline e passar na branch corrigida.

### #3922: perfectiva

O fechamento em massa faz o que o rótulo do menu declara, "fechar todas as tarefas desta coluna", inclusive com filtro ativo; o autor da issue a marcou como *Improvement*. A mudança acrescenta um comportamento que torna a operação coerente com o que o usuário vê no quadro filtrado, o que corresponde à manutenção perfectiva (melhoria de usabilidade e valor para o usuário). O teste de regressão deve falhar na baseline, onde todas as tarefas da coluna são fechadas, e passar na branch alterada.

## 3. Critérios de aceitação (Seção 3.4, definidos antes das intervenções)

Os itens são numerados por issue (CA1.x para #4322, CA2.x para #4103 e CA3.x para #3922). O último item de cada issue garante que a suíte pré-existente continue passando.

### #4322

Dado um projeto com uma ação automática "mover a tarefa para outra coluna quando a categoria é alterada", configurada com a categoria *X* e a coluna de destino *D*:

1. **CA1.1, o defeito.** Ao alterar para *X* a categoria de uma tarefa **fechada** que está em uma coluna diferente de *D*, a tarefa passa a estar na coluna *D* e **continua fechada**.
2. **CA1.2, sem regressão no caso aberto.** O mesmo procedimento com uma tarefa **aberta** continua movendo a tarefa para *D*.
3. **CA1.3, sem efeito colateral.** Alterar a categoria para uma categoria diferente de *X*, aberta ou fechada, não move a tarefa.
4. **CA1.4.** A suíte unitária pré-existente continua com 1226 testes aprovados (Seção 5) e nenhum teste novo falha.

### #4103

Dada uma tarefa recorrente com fator *N* diferente de zero e período "Mês(es)", com qualquer base de cálculo (data de vencimento existente ou data do gatilho):

1. **CA2.1, fim de mês.** Se a data de partida é o último dia do mês, a nova data é o último dia do mês *N* meses depois. Ex. com *N* = 1: 31/01/2019 → 28/02/2019; 31/01/2020 → 29/02/2020; 28/02/2019 → 31/03/2019; 31/03/2019 → 30/04/2019.
2. **CA2.2, dia inexistente.** Se o dia da data de partida não existe no mês de destino, a nova data é o último dia desse mês. Ex.: 30/01/2019 → 28/02/2019.
3. **CA2.3, dia existente.** Nos demais casos, a nova data tem o mesmo dia do mês e o mesmo horário da data de partida. Ex.: 15/01/2019 → 15/02/2019.
4. **CA2.4, fator negativo.** Com *N* negativo, as mesmas regras valem no sentido inverso. Ex.: 31/03/2019 com *N* = −1 → 28/02/2019.
5. **CA2.5.** Os períodos "Dia(s)" e "Ano(s)" mantêm o comportamento atual, e a suíte unitária pré-existente continua com 1226 testes aprovados.

### #3922

Dado um quadro com tarefas abertas em uma coluna e uma raia, e com um filtro de busca ativo diferente do padrão (`status:open`):

1. **CA3.1, confirmação.** A confirmação de "fechar todas as tarefas desta coluna e desta raia" informa o número de tarefas abertas dessa coluna e dessa raia que atendem ao filtro ativo.
2. **CA3.2, fechamento.** Ao confirmar, apenas essas tarefas são fechadas; as demais tarefas abertas da mesma coluna e raia continuam abertas.
3. **CA3.3, sem filtro.** Sem filtro além do padrão, a contagem e o fechamento continuam como na baseline: todas as tarefas abertas da coluna e da raia.
4. **CA3.4, isolamento.** Tarefas de outras colunas, raias ou projetos nunca são fechadas, ainda que atendam ao filtro.
5. **CA3.5.** A suíte unitária pré-existente continua com 1226 testes aprovados.

A verificação dos itens de comportamento na aplicação em execução é feita de forma cruzada: cada dupla avalia a solução da outra (Seção 3.5 do artigo).

## 4. Reprodução na baseline

### #4322

Reprodução na aplicação em execução, a ser repetida pelos quatro autores em conjunto antes da divisão das duplas (os comandos estão na Seção 6):

1. Criar um projeto e uma categoria "Done".
2. Em *Ações automáticas*, adicionar "Move the task to another column when the category is changed", com categoria "Done" e coluna de destino "Done".
3. Criar a tarefa A (aberta, coluna "Backlog") e a tarefa B (coluna "Backlog") e **fechar** a tarefa B.
4. Mudar a categoria de A e de B para "Done".
5. **Observado:** A vai para a coluna "Done"; B fica em "Backlog", com a categoria "Done".

Confirmação automatizada (27/10/2026, imagem `kanboard-estudo:1.0`, commit da baseline), pelo fluxo real de eventos (`ActionModel` → `TaskModificationModel::update`):

```
[aberta]  category_id=1 column_id=4 is_active=1   -> movida (esperado)
[fechada] category_id=1 column_id=1 is_active=0   -> NÃO movida (defeito)
```

### #4103

Na aplicação em execução:

1. Criar um projeto e uma tarefa com data de vencimento 31/01/2019, fora da última coluna.
2. Em *Editar recorrência*: gerar tarefa recorrente "Sim", gatilho "Quando a tarefa é movida para a última coluna", fator 1, período "Mês(es)", base "Data de vencimento existente".
3. Mover a tarefa para a última coluna.
4. **Observado:** a nova tarefa, criada na primeira coluna, vence em 03/03/2019, e não em 28/02/2019.

Confirmação automatizada (02/11/2026, mesma imagem, commit da baseline), pelo fluxo real de duplicação da tarefa recorrente, com fator 1 e período "Mês(es)":

```
[2019-01-31 +1 mês] nova data_due=2019-03-03   (esperado 2019-02-28)
[2020-01-31 +1 mês] nova data_due=2020-03-02   (esperado 2020-02-29)
[2019-02-28 +1 mês] nova data_due=2019-03-28   (esperado 2019-03-31)
[2019-03-31 +1 mês] nova data_due=2019-05-01   (esperado 2019-04-30)
[2019-01-15 +1 mês] nova data_due=2019-02-15   (correto)
```

### #3922

Na aplicação em execução:

1. Criar um projeto com as tarefas "alpha", "beta" e "gamma", abertas, na coluna "Backlog" da raia padrão.
2. No quadro, filtrar por `title:beta`. Só "beta" aparece.
3. No menu da coluna "Backlog", escolher "Fechar todas as tarefas desta coluna e desta raia".
4. **Observado:** a confirmação anuncia 3 tarefas e, ao confirmar, as três são fechadas, inclusive as que não apareciam no quadro filtrado.

Confirmação automatizada (02/11/2026, mesma imagem, commit da baseline), usando o mesmo filtro do quadro e as mesmas operações da confirmação e do fechamento:

```
[quadro filtrado por title:beta] tarefas visíveis na coluna=1
[confirmação] tarefas a fechar=3
[depois] alpha is_active=0 | beta is_active=0 | gamma is_active=0
```

Os scripts dessas confirmações **não** foram incluídos no repositório nem nesta pasta, para não servirem de teste de regressão pronto a nenhuma das duplas.

## 5. Baseline (Seção 3.2)

| Item | Valor |
|---|---|
| Repositório | `https://github.com/kanboard/kanboard` (a ser copiado para o fork da equipe) |
| Commit | `19c65283083e6e675040b1f6ab325972b6492201` (23/10/2026, "fix(docker): disable PHP session upload progress") |
| Última versão publicada | v1.2.56 |
| Tag | `baseline` (anotada, local; **falta publicar no fork**) |
| Imagem Docker | `kanboard-estudo:1.0`, definida em [docker/Dockerfile](docker/Dockerfile) (reconstruída em 02/11/2026 a partir do mesmo Dockerfile; versões conferidas: PHP 8.3.14, PCOV 1.0.12, Composer 2.8.3, PHPMD 2.15.0, PHPStan 2.1.6, PhpMetrics 2.8.2) |
| PHP | 8.3.14 (CLI), extensões gd, zip, ldap, bcmath, sockets, pcov 1.0.12 |
| Composer | 2.8.3; dependências instaladas a partir do `composer.lock` do Kanboard |
| PHPUnit | 12.5.23 (versão travada no `composer.lock`) |
| PHPMD / PHPStan / PhpMetrics | 2.15.0 / 2.1.6 (nível 5) / 2.8.2 |
| Banco nos testes | SQLite em memória |
| Máquina hospedeira | Windows 11 Pro 10.0.26300, Docker 28.3.0 |

### Resultados da baseline

O resumo completo está em [resultados/baseline/resumo.md](resultados/baseline/resumo.md), e os relatórios brutos ficam na mesma pasta.

| Métrica | Valor |
|---|---|
| Testes unitários | 1226 total: 1226 passaram, 0 falharam, 0 erros, 0 ignorados (181.010 asserções) |
| Ocorrência pré-existente | 1 *warning* de PHP: `Undefined array key "role"` em `app/Core/User/UserSession.php:108`, disparado por `CommentCreationMoveTaskColumnTest::testSuccess`. **Não deve ser atribuído a nenhuma intervenção.** |
| Cobertura de linhas / métodos (projeto) | 79,67% / 46,89% |
| Classes medidas (PhpMetrics) | 613; MI médio 94,30; CC média por classe 5,37; 24.537 LLOC |
| Alertas PHPMD | 103 |
| Erros PHPStan (nível 5) | 264 |

### Decisões e desvios registrados

- **PHP 8.3 em vez de 8.5.** O Dockerfile oficial usa PHP 8.5 (Alpine). O estudo usa 8.3.14 (Debian), que atende ao requisito do projeto (`>= 8.1`) e ao do PHPUnit 12 (`>= 8.3`) e tem a extensão PCOV estável. As extensões foram alinhadas às do Dockerfile oficial depois que a primeira execução mostrou 2 erros e 35 testes ignorados por falta da extensão `ldap`. Esses números vinham do ambiente, não do código, e foram eliminados antes de registrar a baseline.
- **Apenas a suíte unitária.** Os testes de integração (`tests/integration*.xml`) exigem um servidor HTTP e um banco em execução e não fazem parte da medição.
- **Configuração do PHPUnit para medição** ([config/phpunit.sqlite.xml](config/phpunit.sqlite.xml)): é idêntica à `tests/units.sqlite.xml` do projeto, exceto por `stopOnFailure`/`stopOnError=false`, para contar todos os resultados, e por `<source>`, exigido pelo relatório de cobertura.
- **PHPStan exclui `app/Template`.** Os templates recebem variáveis em tempo de execução e geravam 4.915 falsos `variable.undefined` (5.185 erros no total, contra 264 sem os templates). PHPMD e PhpMetrics continuam cobrindo esses arquivos.
- **Uma baseline para as três issues.** A segunda rodada de seleção não alterou a baseline: as três issues partem do commit `19c65283`, e as métricas da Seção 5 valem para todas.
- **CC e NPath por método.** Com os limiares padrão, o PHPMD só lista os métodos acima do limiar. Para a QP3, os arquivos alterados são medidos também com [config/phpmd-unidades.xml](config/phpmd-unidades.xml), que tem limiar 1 e reporta todos os métodos.

## 6. Comandos do ambiente

Todos os comandos rodam a partir da raiz do workspace (`manuntencao-e-evolucao/`), no Git Bash. No PowerShell, troque `$(pwd -W)` por `${PWD}` e omita `MSYS_NO_PATHCONV=1`.

```bash
# Construir a imagem (uma vez; as duas duplas usam a mesma)
docker build -t kanboard-estudo:1.0 estudo/docker

# Rodar a suíte no checkout atual, sem sujar o repositório (vendor/ fica num volume Docker)
MSYS_NO_PATHCONV=1 docker run --rm -v "$(pwd -W)/kanboard:/app" -v kanboard-estudo-vendor:/app/vendor kanboard-estudo:1.0 bash -c "composer install -q && vendor/bin/phpunit -c tests/units.sqlite.xml"

# Rodar um único arquivo de teste
MSYS_NO_PATHCONV=1 docker run --rm -v "$(pwd -W)/kanboard:/app" -v kanboard-estudo-vendor:/app/vendor kanboard-estudo:1.0 bash -c "composer install -q && vendor/bin/phpunit -c tests/units.sqlite.xml tests/units/Action/TaskMoveColumnCategoryChangeTest.php"

# Subir a aplicação em http://localhost:8080 (usuário inicial admin/admin), para reproduzir e validar
MSYS_NO_PATHCONV=1 docker run --rm -p 8080:8080 -v "$(pwd -W)/kanboard:/app" -v kanboard-estudo-vendor:/app/vendor kanboard-estudo:1.0 bash -c "composer install -q && php -S 0.0.0.0:8080"

# Medir um estado completo (testes + cobertura + PHPMD + PHPStan + PhpMetrics) a partir de uma ref git.
# Um estado por dupla e por issue: manual-4322, assistida-4322, manual-4103, assistida-4103, manual-3922, assistida-3922
MSYS_NO_PATHCONV=1 docker run --rm -v "$(pwd -W)/kanboard:/repo:ro" -v "$(pwd -W)/estudo:/estudo" kanboard-estudo:1.0 bash /estudo/scripts/medir.sh feature/manual-fix-4322 manual-4322
python estudo/scripts/resumir.py manual-4322

# Comparação dos três estados de uma issue (depois de medir baseline, manual-<issue> e assistida-<issue>)
python estudo/scripts/comparar.py 4322
```

## 7. Regras para as intervenções (Seção 3.3)

### Comuns às duas duplas

- Cada dupla faz as três issues, na mesma ordem: #4322 (fácil), #4103 (média) e #3922 (difícil). A ordem é igual para as duas duplas, para que o aprendizado sobre o Kanboard ao longo das issues afete as duas da mesma forma.
- Há uma branch por dupla e por issue, criada **exclusivamente** a partir da tag: `git switch -c feature/manual-fix-<issue> baseline` (Dupla A) ou `git switch -c feature/ai-fix-<issue> baseline` (Dupla B). Ex.: `feature/manual-fix-4103`.
- As duplas não trocam informações sobre a solução até que ambas concluam.
- Os commits são pequenos e têm mensagens descritivas.
- O teste de regressão segue as convenções do módulo afetado (`tests/units/...`).
- O diário de atividades é preenchido em [diario-atividades.csv](diario-atividades.csv) (uma cópia por dupla, com a coluna `issue` em cada linha), sempre com uma das categorias: `compreensao`, `implementacao`, `testes`, `revisao`, `prompts` (só Dupla B) ou `leitura-respostas` (só Dupla B).
- Ao final de cada issue, a dupla roda a suíte completa.

### Dupla A — manual

- Nenhum apoio de IA: desativar o autocompletar inteligente (Copilot, IntelliCode, Codeium e similares) e não usar respostas geradas por buscadores.
- Pode consultar a documentação do PHP, do PHPUnit e do Kanboard, o histórico do repositório e fóruns.

### Dupla B — assistida por LLM

- O modelo é fixado antes do início. Registrar na tabela abaixo.
- A interação é **apenas por chat**: nada de agentes que leem ou alteram o repositório sozinhos.
- Há uma conversa nova por issue, e o prompt inicial de cada uma segue o [modelo de prompt](modelo-prompt-dupla-b.md).
- São admitidas até **5 rodadas** de feedback por issue (erro ou falha devolvidos ao modelo). Esgotado o limite, a dupla conclui manualmente e registra esse fato como resultado.
- O código do modelo é aplicado **exatamente como veio**, num commit próprio (`llm: ...`), e cada ajuste humano vai num commit separado (`ajuste: ...`). A mesma regra vale para o teste gerado.
- As conversas são exportadas na íntegra, com data e hora, para `estudo/transcricoes/`.

| Campo | Valor |
|---|---|
| Modelo (nome e versão) | *a preencher* |
| Interface de acesso | *a preencher* |
| Datas de uso | *a preencher* |

## 8. Ameaças à validade registradas nesta etapa

- **Etapa preparatória assistida por IA.** O levantamento das candidatas, a verificação dos critérios, a montagem do ambiente, a coleta das métricas da baseline e a confirmação automatizada do defeito foram feitos com um agente de IA (Claude Code, modelo Claude Opus 5.5), sob supervisão dos autores, em 27/10/2026. Isso deve ser declarado no artigo. As intervenções, que são o objeto da comparação, **não** foram tocadas pelo agente.
- **Segunda rodada também assistida.** A segunda rodada de seleção (#4103 e #3922), a escala de dificuldade, as classificações, os critérios de aceitação e as reproduções automatizadas foram feitos pelo mesmo agente, sob supervisão dos autores, em 02/11/2026.
- **Dificuldade estimada.** A classificação em fácil, média e difícil é uma estimativa prévia. O esforço medido (QP4) pode contradizê-la, e essa diferença deve ser relatada.
- **Exposição prévia ao código.** Para confirmar o critério C1 das três issues, o agente inspecionou a região do código ligada a cada uma. Nenhuma indicação de solução foi registrada neste protocolo, e o script de reprodução não foi compartilhado. As duplas não devem pedir esse tipo de informação ao agente antes de concluir as intervenções.

## 9. Próximos passos

1. Fazer o fork de `kanboard/kanboard` na conta da equipe, apontar o remoto deste clone para ele e publicar a tag: `git push origin baseline`.
2. Os quatro autores reproduzem juntos as três issues na aplicação em execução (Seção 4).
3. Aplicar o questionário de caracterização ([questionario-caracterizacao.md](questionario-caracterizacao.md)) e formar as duplas equilibradas.
4. Escolher e registrar o LLM da Dupla B.
5. Iniciar as intervenções em paralelo, na ordem #4322, #4103 e #3922.
