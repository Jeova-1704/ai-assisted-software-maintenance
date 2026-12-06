# Resumo das métricas: baseline

## Ambiente

```
estado: baseline
ref: baseline
commit: 19c65283083e6e675040b1f6ab325972b6492201
data_utc: 2026-10-28T01:22:21Z
PHP 8.3.14 (cli) (built: Dec  3 2024 02:22:41) (NTS)
pcov: 1.0.12
Composer version 2.8.3 2024-11-17 13:13:04
PHPMD 2.15.0
PHPStan - PHP Static Analysis Tool 2.1.6

PhpMetrics v2.8.2 <http://www.phpmetrics.org>
by Jean-François Lépine <https://twitter.com/Halleck45>
```

## Suíte de testes (PHPUnit, unitários, SQLite em memória)

| Total | Passaram | Falharam | Erros | Ignorados | Asserções |
|---|---|---|---|---|---|
| 1226 | 1226 | 0 | 0 | 0 | 181010 |

## Cobertura (PCOV, projeto inteiro)

- Linhas (statements): 79.67%
- Métodos: 46.89%

## PhpMetrics (classes de app/)

- Classes: 613
- Índice de manutenibilidade (MI) médio: 94.30
- Complexidade ciclomática média por classe: 5.37
- Linhas lógicas (LLOC) totais: 24537

## PHPMD: 103 alertas

| Regra | Alertas |
|---|---|
| UnusedFormalParameter | 31 |
| CyclomaticComplexity | 16 |
| TooManyPublicMethods | 10 |
| NumberOfChildren | 8 |
| ExcessiveClassComplexity | 7 |
| NPathComplexity | 7 |
| ExcessiveParameterList | 6 |
| CouplingBetweenObjects | 5 |
| ExcessiveMethodLength | 5 |
| UnusedLocalVariable | 4 |
| ExitExpression | 3 |
| UnusedPrivateMethod | 1 |

## PHPStan (nível 5): 264 erros

| Identificador | Erros |
|---|---|
| return.type | 91 |
| argument.type | 62 |
| notIdentical.alwaysTrue | 18 |
| identical.alwaysFalse | 12 |
| new.static | 10 |
| if.alwaysTrue | 9 |
| function.alreadyNarrowedType | 7 |
| method.childReturnType | 7 |
| method.notFound | 6 |
| booleanNot.alwaysFalse | 6 |
| return.missing | 6 |
| assign.propertyType | 5 |
| isset.offset | 3 |
| booleanAnd.leftAlwaysTrue | 3 |
| function.uselessReturnValue | 2 |
