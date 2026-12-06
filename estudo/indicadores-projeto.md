# Indicadores de práticas de projeto e arquitetura (QP4)

Sem juízes LLM e sem revisão humana, os princípios de projeto são aproximados por indicadores objetivos (protocolo v2, Seção 7.4). Todos são calculados por [scripts/medir_caso.py](scripts/medir_caso.py) a partir da coleta de [scripts/medir_caso.sh](scripts/medir_caso.sh), nas unidades de produção alteradas pelo agente ou pela correção oficial, em três estados: partida, artefato do agente e correção oficial. "Novo" significa presente no estado avaliado e ausente na partida, comparando arquivo, regra, classe e método (PHPMD) ou arquivo e mensagem com números normalizados (PHPStan).

## Indicadores por princípio

| Código | Princípio | Indicador | Fonte |
|---|---|---|---|
| R1 | Responsabilidade única (S) | Alertas novos das regras ExcessiveClassComplexity, TooManyMethods, TooManyPublicMethods, ExcessiveClassLength, ExcessiveMethodLength, CyclomaticComplexity e NPathComplexity (`ind_R1`) | PHPMD `codesize`, `design` |
| R1 | Coesão | ΔLCOM das classes alteradas (falta de coesão; aumento indica mais responsabilidades) | PhpMetrics |
| R1 | Crescimento | Métodos novos | PHPMD (limiar 1) |
| R2 | Aberto/fechado | Alertas novos ElseExpression, BooleanArgumentFlag, ExcessiveParameterList (`ind_R2`); ΔCC e ΔNPath em métodos que já existiam | PHPMD `cleancode`, `codesize` |
| R3 | Inversão e segregação de dependências | Alertas novos StaticAccess, CouplingBetweenObjects, MissingImport, Superglobals, ExitExpression, DevelopmentCodeFragment (`ind_R3`) | PHPMD `cleancode`, `design` |
| R3 | Acoplamento | Δ acoplamento eferente (Ce) das classes alteradas | PhpMetrics |
| R4 | Arquitetura | Camadas alteradas pelo agente e pela correção oficial (controlador, API, modelo, filtro, ação, helper, serviço, template, biblioteca, núcleo) e se coincidem; diagnósticos novos do PHPStan nível 5 | caminho dos arquivos; PHPStan |
| R6 | Legibilidade | Alertas novos de nomenclatura e de código não usado (`ind_R6`) | PHPMD `naming`, `unusedcode` |
| R7 | Escopo mínimo | Arquivos de produção que só o agente alterou; razão de churn de produção agente/oficial; Jaccard dos arquivos de produção | diff |
| R8 | Testes | Teste válido (falha na partida e passa no artefato), aprovação na correção oficial, cobertura de linhas e ramos | PHPUnit, Xdebug |

## Leitura

- Nenhum indicador isolado prova uma violação de princípio: um alerta novo de StaticAccess pode ser o padrão do projeto. Por isso cada indicador é comparado com o mesmo indicador da correção oficial, que reflete as práticas aceitas pelos mantenedores.
- Os indicadores são somados por caso e analisados por projeto e estrato; a comparação agente × oficial usa o teste de Wilcoxon pareado.
- Casos em que o agente tem indicadores muito acima da correção oficial são lidos no diff e citados no artigo como exemplos.
