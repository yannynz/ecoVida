# Phase Report - phase-06

## Fase

`phase-06`

## Objetivo

Pipeline de analise persistida.

## Escopo Implementado

- `backend/app/services/model_service.py` para isolamento da inferencia;
- `backend/app/services/file_storage_service.py` para persistencia de imagem original e anotada;
- `backend/app/services/analysis_service.py` para criar, listar e detalhar analises por usuario;
- `backend/app/schemas/analysis.py` e `backend/app/api/routes/analyses.py` para o contrato da fase;
- endpoints `POST /analyses`, `GET /analyses` e `GET /analyses/{id}` em `backend/app/main.py`;
- alinhamento do frontend atual para criar analises persistidas por upload e camera;
- historico do frontend atual migrado para consumo de `GET /analyses`, com detalhe via `GET /analyses/{id}`;
- manutencao de `/detect` como compatibilidade nao persistida.

## Arquivos Criados

- `backend/app/schemas/analysis.py`
- `backend/app/api/routes/analyses.py`
- `backend/app/services/file_storage_service.py`
- `backend/app/services/model_service.py`
- `backend/app/services/analysis_service.py`
- `tests/backend/unit/test_file_storage_service.py`
- `tests/backend/unit/test_model_service.py`
- `tests/backend/unit/test_analysis_service.py`
- `scripts/validate_phase06_analysis.py`
- `scripts/run_phase06_acceptance.py`
- `tests/backend/integration/test_phase06_analysis.py`
- `tests/e2e/test_phase06_acceptance.py`
- `tests/smoke/test_phase06_smoke.py`
- `tests/frontend/unit/analysis-api.test.mjs`

## Arquivos Alterados

- `backend/app/main.py`
- `frontend/src/services/api.js`
- `frontend/src/pages/UploadPage.jsx`
- `frontend/src/components/CameraCapture.jsx`
- `frontend/src/pages/HistoryPage.jsx`

## Dependencias Introduzidas

- nenhuma dependencia nova obrigatoria no runtime do repositório;
- fallback de imagem em `PIL` para permitir que os testes da fase rodem com `python3` mesmo sem `cv2`.

## Endpoints Criados ou Alterados

- `POST /analyses`
- `GET /analyses`
- `GET /analyses/{id}`
- `POST /detect` mantido como compatibilidade, sem persistencia

## Testes Unitarios Executados

- `python3 -m unittest tests/backend/unit/test_file_storage_service.py tests/backend/unit/test_model_service.py tests/backend/unit/test_analysis_service.py -v`
- `node --test tests/frontend/unit/auth-session.test.mjs tests/frontend/unit/labels.test.mjs tests/frontend/unit/analysis-api.test.mjs`

## Testes de Integracao Executados

- `python3 scripts/validate_phase06_analysis.py`
- `python3 -m unittest tests/backend/integration/test_phase06_analysis.py -v`

## Testes E2E Executados

- `python3 scripts/run_phase06_acceptance.py`
- `python3 -m unittest tests/e2e/test_phase06_acceptance.py -v`

## Smoke Tests Executados

- `python3 -m unittest tests/smoke/test_phase06_smoke.py -v`
- `cd frontend && npm run build`

## Evidencias

- analise autenticada passa a gravar `source_image_path`, `annotated_image_path`, `counts_json`, `detections_json` e `model_version`;
- `GET /analyses` retorna historico segregado por usuario;
- `GET /analyses/{id}` retorna detalhe com imagem anotada persistida;
- frontend atual deixou de depender do `localStorage` como fonte primaria do historico.

## Pendencias

- ainda nao existe pagina de detalhe com roteamento formal da SPA final;
- ainda nao existe endpoint de relatorio PDF.

## Riscos Remanescentes

- `frontend/src/services/history.js` ainda existe no repositorio como legado local, embora nao seja mais a fonte primaria do historico;
- o runtime de producao continua dependente do ambiente com OpenCV/Ultralytics para inferencia real.

## Decisao de Aceite

Aceita localmente.
