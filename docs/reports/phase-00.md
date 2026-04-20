# Phase Report - phase-00

## Fase

`phase-00`

## Objetivo

Saneamento de dominio e baseline.

## Escopo Implementado

- definicao inicial da taxonomia canonica em 30 classes do dataset;
- revisao posterior dessa decisao e congelamento final da taxonomia em `papel`, `plastico`, `vidro` e `metal`;
- definicao do frontend oficial em `frontend/src/`;
- inventario de artefatos reaproveitaveis;
- revisao de consistencia do dataset local;
- troca do `data.yaml` para o contrato `ecovida-material-v1`;
- criacao do documento `docs/PHASE0_DECISIONS.md`;
- criacao do validador de contrato do dataset.

## Arquivos Criados

- `docs/PHASE0_DECISIONS.md`
- `scripts/validate_dataset_contract.py`
- `tests/backend/unit/test_dataset_contract.py`
- `tests/backend/unit/test_taxonomy.py`

## Arquivos Alterados

- `data.yaml`
- `datasets/active_dataset.json`
- `datasets/mappings/howa_to_ecovida_material_v1.json`
- `README.md`
- `docs/HOME.md`
- `docs/INDEX.md`
- `PRD.md`
- `SDS.md`
- `IMPLEMENTATION_PLAN.md`
- `scripts/validate_docs.py`

## Dependencias Introduzidas

Nenhuma dependencia externa nova foi introduzida nesta fase.

## Endpoints Criados ou Alterados

Nao aplicavel nesta fase, salvo definicoes documentais.

## Testes Unitarios Executados

Comando:

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

Escopo coberto nesta fase:

- `tests/backend/unit/test_dataset_contract.py`

Resultado:

- verde

## Testes de Integracao Executados

Comandos:

```bash
python3 scripts/validate_dataset_contract.py
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

Escopo coberto:

- execucao do validador de contrato do dataset

Resultado:

- verde

## Testes E2E Executados

Comando:

```bash
python3 scripts/run_phase01_acceptance.py
```

Justificativa:

- para estas fases sem fluxo de produto navegavel novo, o E2E aplicavel foi a validacao ponta a ponta de documentacao + contrato do dataset + estrutura minima do repositorio.

Resultado:

- verde

## Smoke Tests Executados

Comando:

```bash
python3 scripts/validate_docs.py
```

Resultado:

- verde

## Evidencias

- `data.yaml` com `path: datasets/processed/ecovida-material-v1`
- `docs/PHASE0_DECISIONS.md`
- saida verde de `python3 scripts/validate_dataset_contract.py`
- saida verde da suite `python3 -m unittest discover -s tests -p 'test_*.py' -v`

## Pendencias

- mapeamento derivado de reciclabilidade ainda nao implementado
- treino automatizado ainda nao implementado
- frontend oficial ainda nao implementado

## Riscos Remanescentes

- a base oficial ainda precisa ser materializada localmente antes do treino final
- o novo modelo ainda precisa ser treinado sobre `ecovida-material-v1`

## Decisao de Aceite

Aprovado.
