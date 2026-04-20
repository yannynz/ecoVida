# Phase Report - phase-04

## Fase

`phase-04`

## Objetivo

Perfil e onboarding.

## Escopo Implementado

- servico de onboarding e perfil em `backend/app/services/onboarding_service.py`;
- schemas de profile/onboarding em `backend/app/schemas/user.py` e `backend/app/schemas/onboarding.py`;
- serializacao das novas respostas em `backend/app/api/routes/users.py`;
- endpoints `GET/PATCH /users/me/profile`, `GET /users/me/onboarding` e `POST /users/me/onboarding/complete` em `backend/app/main.py`;
- onboarding, dashboard e perfil acoplados ao frontend atual em `frontend/src/App.jsx` e novas paginas de `frontend/src/pages/`.

## Arquivos Criados

- `backend/app/schemas/user.py`
- `backend/app/schemas/onboarding.py`
- `backend/app/services/onboarding_service.py`
- `backend/app/api/routes/users.py`
- `frontend/src/pages/OnboardingPage.jsx`
- `frontend/src/pages/DashboardPage.jsx`
- `frontend/src/pages/ProfilePage.jsx`
- `tests/backend/unit/test_onboarding_service.py`
- `scripts/validate_phase04_onboarding.py`
- `scripts/run_phase04_acceptance.py`
- `tests/backend/integration/test_phase04_onboarding.py`
- `tests/e2e/test_phase04_acceptance.py`
- `tests/smoke/test_phase04_smoke.py`

## Arquivos Alterados

- `backend/app/main.py`
- `frontend/src/App.jsx`
- `frontend/src/pages/LoginPage.jsx`
- `frontend/src/services/api.js`
- `frontend/src/styles.css`

## Dependencias Introduzidas

- nenhuma dependencia nova de runtime;
- reaproveitamento da stack existente de FastAPI, SQLite, React e Vite.

## Endpoints Criados ou Alterados

- `GET /users/me/profile`
- `PATCH /users/me/profile`
- `GET /users/me/onboarding`
- `POST /users/me/onboarding/complete`

## Testes Unitarios Executados

- `python3 -m unittest tests/backend/unit/test_onboarding_service.py tests/backend/unit/test_training_gate.py -v`
- `npm run test:unit`

## Testes de Integracao Executados

- `python3 scripts/validate_phase04_onboarding.py`

## Testes E2E Executados

- `python3 scripts/run_phase04_acceptance.py`

## Smoke Tests Executados

- `python3 -m unittest tests/smoke/test_phase04_smoke.py -v`

## Evidencias

- primeiro acesso retorna onboarding pendente;
- conclusao persiste em `user_onboarding`;
- perfil passa a ser consultado e atualizado por endpoint dedicado;
- frontend decide entre onboarding e dashboard usando sessao JWT existente.

## Pendencias

- historico e relatorios ainda seguem para as fases posteriores;
- o frontend ainda nao usa roteamento formal.

## Riscos Remanescentes

- historico ainda esta em `localStorage`;
- a sessao do frontend ainda nao faz renovacao automatica de token.

## Decisao de Aceite

Aceita localmente.
