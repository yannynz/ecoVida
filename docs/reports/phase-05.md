# Phase Report - phase-05

## Fase

`phase-05`

## Objetivo

Frontend oficial.

## Escopo Implementado

- SPA oficial em React/Vite consolidada em `frontend/src/*`;
- roteamento formal com guards publicos e autenticados;
- provider de autenticacao com bootstrap da sessao;
- refresh automatico de token no client HTTP;
- rotas de login, registro, onboarding, dashboard, upload, camera, historico, detalhe da analise e perfil;
- split minimo dos clients em `http.js`, `auth.js`, `analyses.js` e `reports.js`;
- Dockerfile proprio do frontend;
- remocao dos residuos `HomePage.jsx` e `services/history.js` do runtime oficial.

## Arquivos Criados

- `frontend/src/services/auth.js`
- `frontend/src/services/analyses.js`
- `frontend/src/pages/AnalysisDetailsPage.jsx`
- `frontend/Dockerfile`
- `frontend/.dockerignore`
- `tests/frontend/unit/router-contract.test.mjs`
- `scripts/validate_phase05_frontend.py`
- `scripts/run_phase05_acceptance.py`
- `tests/frontend/integration/test_phase05_frontend.py`
- `tests/e2e/test_phase05_acceptance.py`
- `tests/smoke/test_phase05_smoke.py`

## Arquivos Alterados

- `frontend/package.json`
- `frontend/package-lock.json`
- `frontend/src/app/router.jsx`
- `frontend/src/app/providers.jsx`
- `frontend/src/services/api.js`
- `frontend/src/pages/LoginPage.jsx`
- `frontend/src/pages/RegisterPage.jsx`
- `frontend/src/pages/ProfilePage.jsx`
- `frontend/src/pages/UploadPage.jsx`
- `frontend/src/components/CameraCapture.jsx`
- `frontend/src/pages/HistoryPage.jsx`
- `frontend/src/styles.css`

## Dependencias Introduzidas

- `react-router-dom` resolvido no runtime local do frontend;
- nenhuma dependencia adicional fora da trilha React/Vite atual.

## Endpoints Criados ou Alterados

- consumo de `POST /auth/login`
- consumo de `POST /auth/register`
- consumo de `POST /auth/refresh`
- consumo de `POST /auth/logout`
- consumo de `GET /auth/me`
- consumo de `GET /users/me/profile`
- consumo de `PATCH /users/me/profile`
- consumo de `GET /users/me/onboarding`
- consumo de `POST /users/me/onboarding/complete`
- consumo de `POST /analyses`
- consumo de `GET /analyses`
- consumo de `GET /analyses/{id}`
- consumo de `GET /analyses/{id}/report`

## Testes Unitarios Executados

- `cd frontend && npm run test:unit`

## Testes de Integracao Executados

- `python3 scripts/validate_phase05_frontend.py`
- `python3 -m unittest tests/frontend/integration/test_phase05_frontend.py -v`

## Testes E2E Executados

- `python3 scripts/run_phase05_acceptance.py`
- `python3 -m unittest tests/e2e/test_phase05_acceptance.py -v`

## Smoke Tests Executados

- `python3 -m unittest tests/smoke/test_phase05_smoke.py -v`
- `cd frontend && npm run build`

## Evidencias

- o frontend oficial saiu da navegacao por `useState` e passou para rotas reais;
- o bootstrap autenticado decide entre login, onboarding e dashboard;
- o historico navega para rota dedicada de detalhe em `/history/:analysisId`;
- o frontend ja builda localmente com o conjunto de dependencias atual;
- o frontend agora tem Dockerfile proprio e pronto para entrar na Compose da Fase 9.

## Pendencias

- a homologacao completa do frontend ainda depende da stack Compose da Fase 9;
- a documentacao operacional final do frontend ainda sera consolidada na Fase 11.

## Riscos Remanescentes

- o frontend simples continua no repositorio como referencia e pode gerar ambiguidade se for tratado como runtime;
- a validacao final desktop/mobile ainda depende do teste completo na stack integrada.

## Decisao de Aceite

Aceita localmente.
