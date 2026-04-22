# Phase Report - phase-09

## Fase

`phase-09`

## Objetivo

Docker Compose completo.

## Escopo Implementado

- `compose.yml` na raiz para `docker compose up --build`;
- espelho em `infra/compose/compose.yml`;
- `trainer` one-shot como gate de treino com `service_completed_successfully`;
- `api` com healthcheck em `/health`;
- `web` em Nginx com fallback SPA e proxy `/api`;
- `.env.example` para portas, segredo JWT, banco e parametros de treino;
- `.dockerignore` para reduzir contexto de build;
- `backend/Dockerfile` revisto para uso compartilhado por `trainer` e `api`.

## Arquivos Criados

- `compose.yml`
- `infra/compose/compose.yml`
- `.env.example`
- `.dockerignore`
- `frontend/nginx.conf`
- `scripts/validate_phase09_compose.py`
- `scripts/run_phase09_acceptance.py`
- `tests/backend/integration/test_phase09_compose.py`
- `tests/e2e/test_phase09_acceptance.py`
- `tests/smoke/test_phase09_smoke.py`
- `tests/smoke/test_compose_boot.py`

## Arquivos Alterados

- `backend/Dockerfile`
- `backend/app/main.py`
- `frontend/Dockerfile`
- `README.md`
- `docs/HOME.md`
- `docs/INDEX.md`
- `PRD.md`
- `SDS.md`
- `IMPLEMENTATION_PLAN.md`

## Dependencias Introduzidas

- nenhuma dependencia de aplicacao nova fora das ja instaladas nos Dockerfiles;
- Docker/Compose passam a ser dependencia operacional obrigatoria da fase;
- `VITE_API_BASE_URL=/api` passa a ser parametro de build do frontend.

## Endpoints Criados ou Alterados

- nenhum endpoint HTTP novo;
- `/health` passa a ser healthcheck formal da stack;
- `/api/*` passa a ser caminho proxied pelo Nginx do `web` para a `api`.

## Testes Unitarios Executados

- `python3 scripts/validate_phase09_compose.py`

## Testes de Integracao Executados

- `python3 scripts/run_phase09_acceptance.py`
- `python3 -m unittest tests/backend/integration/test_phase09_compose.py -v`

## Testes E2E Executados

- `python3 -m unittest tests/e2e/test_phase09_acceptance.py -v`

## Smoke Tests Executados

- `python3 -m unittest tests/smoke/test_phase09_smoke.py tests/smoke/test_compose_boot.py -v`
- `docker compose up -d --build`
- verificacao manual de `http://127.0.0.1:8000/health`
- verificacao manual de `http://127.0.0.1:8080/`
- `docker compose down`

## Evidencias

- a stack agora sobe com um unico comando na raiz;
- o frontend em container nao quebra rotas diretas como `/history/:analysisId`;
- o browser deixa de depender de CORS para a stack containerizada, porque `web` usa proxy `/api`;
- a API so sobe depois do `trainer` concluir com sucesso;
- o runtime Compose atual persiste dados em SQLite dentro de `storage/ecovida.db`.

## Pendencias

- consolidar a documentacao operacional final da stack na Fase 11;
- fechar a homologacao final ponta a ponta na Fase 12.

## Riscos Remanescentes

- o runtime containerizado ainda usa SQLite, nao PostgreSQL dedicado;
- o primeiro boot limpo pode ser demorado quando o artefato de modelo ainda nao existe;
- a validacao final em multiplos ambientes ainda depende da homologacao.

## Decisao de Aceite

Aceita localmente.
