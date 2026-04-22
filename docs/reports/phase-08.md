# Phase Report - phase-08

## Fase

`phase-08`

## Objetivo

Treino inicial automatizado.

## Escopo Implementado

- downloads oficiais de `TACO.zip`, `zerowaste-f-final.zip` e `zerowaste-w.zip` em `datasets/raw/`;
- materializacao do dataset curado `ecovida-material-v1` via `scripts/prepare_material_dataset.py`;
- ampliacao da taxonomia do produto com `lixo_geral` para cobrir lixo misto e descarte urbano;
- worker de treino em `backend/app/workers/training.py` e entrypoint em `infra/scripts/train_model.py`;
- treino inicial controlado em CPU gerando `storage/models/ecovida-material-v1/weights/best.pt`.

## Arquivos Criados

- `backend/app/workers/training.py`
- `infra/scripts/train_model.py`
- `scripts/prepare_material_dataset.py`
- `scripts/prepare_street_finetune_dataset.py`
- `scripts/validate_phase08_training.py`
- `scripts/run_phase08_acceptance.py`
- `tests/backend/unit/test_prepare_material_dataset.py`
- `tests/backend/unit/test_prepare_street_finetune_dataset.py`
- `tests/backend/unit/test_training_gate.py`
- `tests/backend/integration/test_phase08_training.py`
- `tests/e2e/test_phase08_acceptance.py`
- `tests/smoke/test_phase08_smoke.py`

## Arquivos Alterados

- `data.yaml`
- `datasets/active_dataset.json`
- `datasets/data.street.yaml`
- `backend/app/main.py`
- `backend/app/utils.py`
- `scripts/validate_dataset_contract.py`
- `tests/backend/unit/test_dataset_contract.py`

## Dependencias Introduzidas

- ambiente Python local em `.venv`;
- dependencias instaladas a partir de `backend/requirements.txt` e `pyyaml`.

## Endpoints Criados ou Alterados

Nao aplicavel diretamente, salvo impacto operacional.

## Testes Unitarios Executados

- `python3 -m unittest tests/backend/unit/test_prepare_material_dataset.py tests/backend/unit/test_training_gate.py -v`

## Testes de Integracao Executados

- `python3 scripts/validate_dataset_contract.py`
- `python3 scripts/validate_phase08_training.py`

## Testes E2E Executados

- `python3 scripts/run_phase08_acceptance.py`

## Smoke Tests Executados

- `python3 -m unittest tests/smoke/test_phase08_smoke.py -v`

## Evidencias

- `datasets/active_dataset.json` em estado `prepared=true`;
- `TACO.zip` validado com md5 `5c674548402b142d5a27a1f7b6a653f3`;
- `zerowaste-f-final.zip` validado com md5 `e26e31a58080bca6782dca0e56074c5d`;
- `zerowaste-w.zip` validado com md5 `7c4d3f5c875a1f25e252b0d81f3b6c1b`;
- `storage/models/ecovida-material-v1/weights/best.pt` gerado com sucesso.
- `datasets/processed/ecovida-street-v1/` gerado com sucesso para iteracao de rua.

## Pendencias

- ZeroWaste foi baixado, mas nao incorporado ao pipeline curado desta rodada;
- pLitterStreet e StreetView-Waste foram pesquisados e registrados como candidatas futuras, mas nao materializados nesta rodada.

## Riscos Remanescentes

- o primeiro treino foi controlado em `1 epoch` para validacao operacional, nao para qualidade final de producao;
- o backend ainda precisa evoluir para pipeline Compose automatizado nas fases seguintes.

## Decisao de Aceite

Aceita localmente.
