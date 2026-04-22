# Implementation Plan - ECO Vida

## 0. Status Executivo do Plano

### 0.1 Estado Real em `2026-04-21`

O plano abaixo ja nao representa apenas intencao. Parte relevante dele foi executada, validada e registrada em codigo, testes e relatorios.

Resumo consolidado:

- Fase 0: concluida e aceita localmente
- Fase 1: concluida e aceita localmente
- Fase 2: concluida e aceita localmente
- Fase 3: concluida e aceita localmente
- Fase 4: concluida e aceita localmente
- Fase 5: concluida e aceita localmente
- Fase 6: concluida e aceita localmente
- Fase 7: concluida e aceita localmente
- Fase 8: concluida e aceita localmente
- Fase 9: concluida e aceita localmente
- Fase 10: concluida e aceita localmente
- Fase 11: concluida e aceita localmente
- Fase 12: concluida e aceita localmente

### 0.2 Matriz de Status por Fase

| Fase | Status | Situacao resumida |
| --- | --- | --- |
| 0 | concluida | taxonomia final congelada em `papel`, `plastico`, `vidro`, `metal` e `lixo_geral`; dataset invalido arquivado |
| 1 | concluida | estrutura do monorepo, `infra/`, `storage/`, `tests/` e navegacao documental prontas |
| 2 | concluida | migracao inicial, contratos de tabela e sessao SQLite/PostgreSQL-like implementados |
| 3 | concluida | JWT, refresh token, logout revogavel e `GET /auth/me` implementados |
| 4 | concluida | onboarding persistido, dashboard minimo e perfil do usuario implementados |
| 5 | concluida | SPA oficial com roteamento formal, refresh automatico, detalhe de analise, client split minimo e Dockerfile proprio |
| 6 | concluida | analises persistidas, storage de artefatos, historico autenticado e detalhe de analise implementados |
| 7 | concluida | relatorios PDF autenticados por analise, com persistencia e download minimo no frontend atual |
| 8 | concluida | downloads oficiais trazidos, dataset materializado e treino inicial controlado executado |
| 9 | concluida | `compose.yml` na raiz, espelho em `infra/compose/compose.yml`, gating por `trainer`, healthchecks de `api` e `web` e `docker compose up --build` validado localmente |
| 10 | concluida | suites consolidadas, fluxo autenticado integrado e gate unico de entrega implementados e validados |
| 11 | concluida | README, PRD, SDS, HOME, INDEX, estrategia de testes e trilha de troubleshooting foram consolidados e validados |
| 12 | concluida | homologacao ponta a ponta executada sobre a stack Compose real, com persistencia confirmada apos reinicio |

### 0.3 Fatos Fechados por Pesquisa Oficial

Pesquisa refeita e usada para encerrar pontas abertas do plano:

- HOWA v1 e oficialmente uma base de 6943 imagens com quatro classes `plastic`, `carton`, `glass` e `metal`, mas o download oficial depende de formulario manual:
  - https://www.iuii.ua.es/datasets/howa/index.html
- TACO v0.2 segue como fonte oficial aberta e reutilizavel, com `TACO.zip md5: 5c674548402b142d5a27a1f7b6a653f3`:
  - https://zenodo.org/records/3354286
- ZeroWaste possui distribuicao oficial no Zenodo, com senha de extracao publicada e hashes oficiais dos arquivos:
  - `zerowaste-f-final.zip md5: e26e31a58080bca6782dca0e56074c5d`
  - `zerowaste-w.zip md5: 7c4d3f5c875a1f25e252b0d81f3b6c1b`
  - https://zenodo.org/records/6412647

Conclusao operacional fechada:

- TACO ja foi incorporado ao pipeline curado;
- ZeroWaste ja foi baixado e validado por hash, mas ainda nao foi mapeado/materializado no dataset ativo desta rodada;
- HOWA ja esta disponivel localmente em `datasets/raw/HOWA.zip` e foi materializado no dataset ativo desta rodada.

## 1. Objetivo do Plano

Este plano cobre a implementacao completa do estado alvo definido no `PRD.md` e no `SDS.md`, sem omitir etapas de arquitetura, dados, deploy, testes, documentacao e validacao.

Ele tambem explicita:

- quais endpoints serao criados;
- como frontend e backend se comunicarao;
- o que trafega em cada chamada;
- quando a chamada acontece;
- por que ela existe.

## 2. Premissas

- O repositorio atual e baseline, nao produto final.
- A stack alvo deve subir com `docker compose up --build`.
- O primeiro boot deve instalar dependencias e treinar o modelo quando nao houver artefato pronto.
- A entrega final de cada fase deve conter testes executados e relatorio de validacao.
- Nenhuma fase sera marcada como concluida neste plano sem referencia cruzada com `docs/reports/phase-XX.md`, codigo e testes presentes no repositorio.

## 2.1 Baseline Tecnica Considerada

Este plano parte dos artefatos reais hoje presentes no repositorio:

### Backend de Inferencia Atual

- `backend/app/main.py`
- `backend/app/model.py`
- `backend/app/utils.py`
- `backend/app/requirements.txt`
- `backend/Dockerfile`
- `backend/app/core/config.py`
- `backend/app/core/security.py`
- `backend/app/core/taxonomy.py`
- `backend/app/api/deps.py`
- `backend/app/api/routes/auth.py`
- `backend/app/api/routes/users.py`
- `backend/app/db/base.py`
- `backend/app/db/contracts.py`
- `backend/app/db/session.py`
- `backend/app/db/models/*.py`
- `backend/app/schemas/auth.py`
- `backend/app/schemas/user.py`
- `backend/app/schemas/onboarding.py`
- `backend/app/services/auth_service.py`
- `backend/app/services/onboarding_service.py`
- `backend/app/workers/training.py`

### Frontend Atual

- `frontend/index.html`
- `frontend/package.json`
- `frontend/src/main.jsx`
- `frontend/src/App.jsx`
- `frontend/src/components/CameraCapture.jsx`
- `frontend/src/components/ResultSummary.jsx`
- `frontend/src/pages/LoginPage.jsx`
- `frontend/src/pages/RegisterPage.jsx`
- `frontend/src/pages/OnboardingPage.jsx`
- `frontend/src/pages/DashboardPage.jsx`
- `frontend/src/pages/ProfilePage.jsx`
- `frontend/src/pages/UploadPage.jsx`
- `frontend/src/pages/CameraPage.jsx`
- `frontend/src/pages/HistoryPage.jsx`
- `frontend/src/pages/AnalysisDetailsPage.jsx`
- `frontend/src/services/api.js`
- `frontend/src/services/auth.js`
- `frontend/src/services/analyses.js`
- `frontend/src/services/reports.js`
- `frontend/src/services/session.js`
- `frontend/src/utils/labels.js`
- `frontend/frontend-simple/index.html`
- `frontend/frontend-simple/camera.html`
- `frontend/frontend-simple/upload.html`
- `frontend/frontend-simple/history.html`
- `frontend/frontend-simple/js/api.js`

### Baseline Legada

- `legacy/flask-web/app.py`
- `legacy/flask-web/database.py`
- `legacy/flask-web/index.html`
- `legacy/flask-web/home.html`
- `legacy/flask-web/upload.html`
- `legacy/flask-web/telaCadastro.html`

### Dados e Artefatos

- `data.yaml`
- `datasets/active_dataset.json`
- `datasets/mappings/howa_to_ecovida_material_v1.json`
- `datasets/mappings/taco_to_ecovida_material_v1.json`
- `datasets/mappings/zerowaste_to_ecovida_material_v1.json`
- `datasets/processed/ecovida-material-v1/`
- `datasets/raw/HOWA.zip`
- `datasets/raw/TACO.zip`
- `datasets/raw/zerowaste-f-final.zip`
- `datasets/raw/zerowaste-w.zip`
- `backend/models/best.pt`
- `backend/app/yolov8n.pt`
- `storage/models/ecovida-material-v1/weights/best.pt`
- `storage/training-runs/ecovida-material-v1/`

### Documentacao e Automacao

- `README.md`
- `docs/HOME.md`
- `docs/INDEX.md`
- `PRD.md`
- `SDS.md`
- `IMPLEMENTATION_PLAN.md`
- `scripts/validate_docs.py`

## 2.1.1 Divisao Formal de Execucao

### Parceiro de Frontend

Assume a implementacao de:

- `frontend/src/pages/*`
- `frontend/src/components/*`
- `frontend/src/services/*`
- `frontend/src/app/*`
- `frontend/Dockerfile`
- testes frontend
- E2E de fluxos centrados na interface
- relatorios de fase com impacto em frontend

### Trilha Principal

Mantem a responsabilidade sobre:

- backend
- banco
- autenticacao server-side
- analise e relatorios no backend
- treino do modelo
- compose
- storage
- smoke operacional
- validacao integrada

## 2.2 Estrutura Alvo de Pastas e Arquivos

Estrutura recomendada para a implementacao final:

```text
.
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── migrations/
│   └── app/
│       ├── main.py
│       ├── core/
│       │   ├── config.py
│       │   ├── security.py
│       │   └── logging.py
│       ├── db/
│       │   ├── base.py
│       │   ├── session.py
│       │   └── models/
│       │       ├── user.py
│       │       ├── refresh_token.py
│       │       ├── onboarding.py
│       │       ├── analysis.py
│       │       └── report.py
│       ├── schemas/
│       │   ├── auth.py
│       │   ├── user.py
│       │   ├── onboarding.py
│       │   ├── analysis.py
│       │   └── report.py
│       ├── api/
│       │   ├── deps.py
│       │   └── routes/
│       │       ├── auth.py
│       │       ├── users.py
│       │       ├── analyses.py
│       │       ├── reports.py
│       │       └── health.py
│       ├── services/
│       │   ├── auth_service.py
│       │   ├── onboarding_service.py
│       │   ├── analysis_service.py
│       │   ├── report_service.py
│       │   ├── file_storage_service.py
│       │   └── model_service.py
│       └── workers/
│           └── training.py
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── public/
│   └── src/
│       ├── main.jsx
│       ├── app/
│       │   ├── router.jsx
│       │   └── providers.jsx
│       ├── pages/
│       │   ├── LoginPage.jsx
│       │   ├── RegisterPage.jsx
│       │   ├── OnboardingPage.jsx
│       │   ├── DashboardPage.jsx
│       │   ├── UploadPage.jsx
│       │   ├── CameraPage.jsx
│       │   ├── HistoryPage.jsx
│       │   ├── AnalysisDetailsPage.jsx
│       │   └── ProfilePage.jsx
│       ├── components/
│       ├── services/
│       │   ├── http.js
│       │   ├── auth.js
│       │   ├── analyses.js
│       │   └── reports.js
│       ├── hooks/
│       ├── domain/
│       └── utils/
├── infra/
│   ├── compose/
│   │   └── compose.yml
│   ├── db/
│   └── scripts/
│       ├── wait_for_db.sh
│       ├── bootstrap.sh
│       └── train_model.sh
├── storage/
│   ├── uploads/
│   ├── annotated/
│   ├── reports/
│   └── models/
├── tests/
│   ├── backend/
│   ├── frontend/
│   ├── integration/
│   └── smoke/
├── docs/
├── scripts/
└── legacy/
```

## 2.3 Dependencias Tecnicas Previstas

### Backend

Dependencias atuais observadas:

- `fastapi`
- `uvicorn[standard]`
- `ultralytics`
- `opencv-python-headless`
- `numpy`
- `pillow`

Referencia: `backend/app/requirements.txt:1-6`

Dependencias esperadas na arquitetura alvo:

- framework HTTP e ASGI;
- biblioteca ORM/migracoes;
- biblioteca de hash de senha;
- biblioteca JWT;
- driver PostgreSQL;
- camada de validacao de schemas;
- dependencias atuais de visao computacional.

### Frontend

Dependencias atuais observadas:

- `react`
- `react-dom`
- `vite`
- `@vitejs/plugin-react`

Referencia: `frontend/package.json:5-12`

Dependencias esperadas na arquitetura alvo:

- roteamento;
- cliente HTTP;
- gerenciamento de sessao/token;
- ferramental de build real;
- ferramental de testes.

### Infra

Dependencias esperadas:

- PostgreSQL;
- Compose;
- scripts shell ou Python para bootstrap;
- volume persistente para artefatos.

## 2.4 Regras de Organizacao de Codigo

- Cada modulo deve ter responsabilidade unica.
- Regras de dominio devem sair de handlers HTTP e ir para `services/` e `domain/`.
- Persistencia deve ficar isolada de regras de negocio.
- Frontend deve centralizar chamadas HTTP em `services/`.
- Componentes visuais nao devem codificar chamadas diretas para URLs hardcoded.
- Variaveis de ambiente devem substituir URLs e secrets estaticos.

## 2.5 Regra de Qualidade e Validacao

Nada pode ser escrito como "implementado e validado" sem:

- teste unitario do bloco de logica criado ou alterado;
- teste de integracao do contrato ou integracao impactada;
- teste E2E do fluxo do usuario impactado, quando houver interface/fluxo navegavel;
- registro disso em relatorio de fase.

Se uma camada nao for aplicavel em uma fase, o relatorio deve justificar explicitamente por que ela nao se aplica.

## 2.6 Estrutura Alvo de Testes

Estrutura recomendada:

```text
tests/
├── backend/
│   ├── unit/
│   │   ├── test_auth_service.py
│   │   ├── test_onboarding_service.py
│   │   ├── test_analysis_service.py
│   │   ├── test_report_service.py
│   │   └── test_model_service.py
│   └── integration/
│       ├── test_auth_routes.py
│       ├── test_user_routes.py
│       ├── test_analysis_routes.py
│       ├── test_report_routes.py
│       └── test_health_routes.py
├── frontend/
│   ├── unit/
│   │   ├── LoginPage.test.jsx
│   │   ├── RegisterPage.test.jsx
│   │   ├── OnboardingPage.test.jsx
│   │   ├── DashboardPage.test.jsx
│   │   ├── RouterContract.test.mjs
│   │   ├── HistoryPage.test.jsx
│   │   └── AnalysisDetailsPage.test.jsx
│   └── integration/
│       ├── auth-flow.test.jsx
│       ├── onboarding-flow.test.jsx
│       ├── analysis-flow.test.jsx
│       └── history-flow.test.jsx
├── e2e/
│   ├── auth.spec.ts
│   ├── onboarding.spec.ts
│   ├── analysis.spec.ts
│   ├── history.spec.ts
│   └── report-download.spec.ts
└── smoke/
    ├── test_compose_boot.py
    ├── test_bootstrap.py
    └── test_training_gate.py
```

## 2.7 Estrategia Real de Testes

### Unitarios

Objetivo:

- validar regras isoladas sem depender de rede, browser real ou banco externo.

Devem cobrir:

- autenticacao;
- transformacoes de dominio;
- servicos de onboarding;
- servicos de persistencia encapsulada;
- montagem de relatorios;
- logica de mapeamento de deteccoes.

### Integracao

Objetivo:

- validar contratos reais entre camadas.

Devem cobrir:

- rotas HTTP;
- banco e migracoes;
- autenticacao JWT;
- persistencia de analises;
- geracao e acesso a relatorios;
- integracao do frontend com API mockada ou ambiente controlado.

### E2E

Objetivo:

- validar o comportamento do usuario no sistema rodando.

Devem cobrir:

- registro;
- login;
- onboarding;
- criacao de analise;
- visualizacao do historico;
- download de relatorio.

### Smoke / Operacional

Objetivo:

- validar boot, compose, healthchecks, migracoes e gating do treino inicial.

## 2.8 Como Testar de Fato

### Backend Unitario

Executar suite isolada de servicos e utilitarios.

Exemplos de escopo:

- hash e verificacao de senha;
- expiracao/assinatura de token;
- normalizacao de payloads;
- montagem de objetos de dominio.

### Backend Integracao

Subir banco de teste, aplicar migracoes e executar rotas reais.

Fluxos minimos:

- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/me`
- `GET /users/me/onboarding`
- `POST /analyses`
- `GET /analyses`
- `GET /analyses/{analysis_id}`
- `GET /analyses/{analysis_id}/report`

### Frontend Unitario

Renderizar paginas/componentes e validar:

- estados de loading;
- exibicao de erro;
- protecao de rotas;
- comportamento de componentes centrais.

### Frontend Integracao

Executar fluxos com cliente HTTP controlado.

Fluxos minimos:

- login e redirecionamento;
- onboarding e conclusao;
- criacao de analise;
- lista de historico;
- abertura do detalhe.

### E2E

Executar o sistema com Compose e testar ponta a ponta.

Fluxos minimos obrigatorios:

1. registro;
2. login;
3. onboarding;
4. nova analise;
5. historico;
6. download do relatorio.

### Smoke

Executar:

1. boot do Compose;
2. readiness do banco;
3. migracoes;
4. gating do treino;
5. readiness da API;
6. disponibilidade do frontend.

## 2.9 Matriz Operacional Arquivo x Fase x Teste

| Arquivo/Pasta | Papel | Fase | Teste minimo obrigatorio |
| --- | --- | --- | --- |
| `backend/app/core/config.py` | configuracao e env | 3 | unitario |
| `backend/app/core/security.py` | hash/JWT | 3 | unitario + integracao |
| `backend/app/db/models/user.py` | modelo de usuario | 2 | integracao |
| `backend/app/db/models/refresh_token.py` | sessao persistida | 2/3 | integracao |
| `backend/app/db/models/onboarding.py` | estado de onboarding | 2/4 | integracao |
| `backend/app/db/models/analysis.py` | persistencia de analise | 2/6 | integracao |
| `backend/app/db/models/report.py` | persistencia de relatorio | 2/7 | integracao |
| `backend/app/api/routes/auth.py` | endpoints de auth | 3 | integracao + E2E |
| `backend/app/api/routes/users.py` | perfil/onboarding | 4 | integracao + E2E |
| `backend/app/api/routes/analyses.py` | analises | 6 | integracao + E2E |
| `backend/app/api/routes/reports.py` | relatorios | 7 | integracao + E2E |
| `backend/app/services/auth_service.py` | regra auth | 3 | unitario |
| `backend/app/services/onboarding_service.py` | regra onboarding | 4 | unitario |
| `backend/app/services/analysis_service.py` | regra de analise | 6 | unitario + integracao |
| `backend/app/services/report_service.py` | regra de relatorio | 7 | unitario + integracao |
| `backend/app/services/model_service.py` | inferencia/modelo | 6 | unitario + integracao |
| `backend/app/services/file_storage_service.py` | storage de artefatos | 6 | unitario + integracao |
| `frontend/src/app/router.jsx` | entrada publica, guards e navegacao | 5 | unitario + integracao + E2E |
| `frontend/src/pages/LoginPage.jsx` | login | 5 | unitario + integracao + E2E |
| `frontend/src/pages/RegisterPage.jsx` | cadastro | 5 | unitario + integracao + E2E |
| `frontend/src/pages/OnboardingPage.jsx` | onboarding | 4/5 | unitario + integracao + E2E |
| `frontend/src/pages/DashboardPage.jsx` | nova home | 4/5 | unitario + integracao + E2E |
| `frontend/src/pages/UploadPage.jsx` | nova analise por upload | 5/6 | unitario + integracao + E2E |
| `frontend/src/pages/CameraPage.jsx` | nova analise por camera | 5/6 | unitario + integracao + E2E |
| `frontend/src/pages/HistoryPage.jsx` | historico | 5/6 | unitario + integracao + E2E |
| `frontend/src/pages/AnalysisDetailsPage.jsx` | detalhe | 5/6 | unitario + integracao + E2E |
| `frontend/src/services/http.js` | cliente HTTP | 4/5 | unitario + integracao |
| `frontend/src/services/auth.js` | sessao/auth client | 4/5 | unitario + integracao |
| `frontend/src/services/analyses.js` | client de analises | 5/6 | unitario + integracao |
| `frontend/src/services/reports.js` | client de relatorios | 5/7 | unitario + integracao |
| `compose.yml` | orquestracao raiz | 9 | smoke + E2E |
| `infra/compose/compose.yml` | orquestracao espelhada | 9 | smoke + E2E |
| `infra/scripts/train_model.py` | bootstrap de treino | 8 | smoke + integracao |
| `backend/app/workers/training.py` | treino | 8 | unitario + smoke |
| `scripts/validate_docs.py` | validacao documental | 11 | unitario/manual |

## 2.10 Template Obrigatorio de Relatorio por Fase

Todo incremento deve gerar um relatorio em:

- `docs/reports/phase-00.md`
- `docs/reports/phase-01.md`
- ...

Estrutura minima obrigatoria:

1. fase;
2. objetivo;
3. escopo implementado;
4. arquivos criados;
5. arquivos alterados;
6. dependencias introduzidas;
7. endpoints criados ou alterados;
8. testes unitarios executados;
9. testes de integracao executados;
10. testes E2E executados;
11. testes smoke executados;
12. comandos utilizados;
13. resultados obtidos;
14. evidencias;
15. pendencias;
16. riscos remanescentes;
17. decisao de aceite da fase.

## 3. Definicao de Pronto Global

O projeto sera considerado pronto quando:

1. A documentacao estiver coerente e validada por script.
2. A stack subir integralmente com Compose.
3. O banco inicializar corretamente.
4. O treino inicial acontecer automaticamente em ambiente limpo.
5. Um usuario puder se registrar, fazer login e concluir onboarding.
6. Um usuario puder criar analises autenticadas.
7. O historico e os relatorios estiverem persistidos por usuario.
8. A entrega incluir testes automatizados e relatorio de validacao.

Estado frente a essa definicao:

- itens `1`, `3`, `5`, `6` e `7` estao satisfeitos localmente;
- item `4` esta satisfeito apenas no runtime local/manual, nao no Compose;
- item `8` esta satisfeito localmente, mas ainda depende das Fases 9, 10, 11 e 12 para fechamento global em stack completa.

## 4. Fase 0 - Saneamento de Dominio e Baseline

### Objetivo

Remover ambiguidades antes de codificar.

### Tarefas

1. Confirmar taxonomia oficial de classes do produto.
2. Decidir se o produto final exibira 30 classes ou categorias agregadas.
3. Congelar a lista de artefatos atuais reaproveitaveis.
4. Marcar `frontend/frontend-simple` como legado ou referencia temporaria.
5. Revisar o dataset local e consistencia do contrato ativo em `data.yaml` e `datasets/active_dataset.json`.
6. Suspender qualquer taxonomia canonica que dependa de dataset semanticamente invalido.

### Entregaveis

- decisao de taxonomia;
- decisao de frontend oficial;
- inventario de reaproveitamento.
- registro de remediacao do dataset em `docs/DATASET_REMEDIATION.md`.
- `docs/PHASE0_DECISIONS.md`

### Testes e Validacao

- validacao manual de consistencia entre `data.yaml`, UX alvo e relatorios;
- auditoria visual minima do dataset local antes de aceitar sua taxonomia;
- teste unitario para qualquer parser, mapper ou normalizador criado nesta fase;
- relatorio `docs/reports/phase-00.md`.

Atualizacao executada em `2026-04-19`:

- a taxonomia foi congelada em `papel`, `plastico`, `vidro` e `metal`;
- o dataset oficial passou a ser `ecovida-material-v1`;
- a base antiga foi arquivada em `datasets/archived/invalid-local-v0/`.

Status:

- concluida
- validada por `scripts/validate_dataset_contract.py`
- referenciada em `docs/reports/phase-00.md`

## 5. Fase 1 - Reestruturacao de Repositorio

### Objetivo

Preparar o monorepo para backend, frontend, infraestrutura e scripts.

### Tarefas

1. Criar estrutura clara para backend, frontend, compose e scripts.
2. Adicionar pasta de storage persistente ou volume documentado.
3. Adicionar pasta de migracoes.
4. Adicionar pasta de testes por camada.
5. Adicionar pasta de documentacao complementar se necessario.
6. Organizar a navegacao documental com `docs/HOME.md` e `docs/INDEX.md`.
7. Criar a estrutura alvo minima de backend, frontend, `infra/`, `storage/` e `tests/`.
8. Definir quais arquivos atuais serao mantidos, movidos, refatorados ou aposentados.

### Arquivos e Pastas Impactados

#### Manter como baseline de referencia

- `legacy/flask-web/*`
- `frontend/frontend-simple/*`

#### Refatorar

- `backend/app/main.py`
- `backend/app/model.py`
- `backend/app/utils.py`
- `frontend/src/*`
- `frontend/package.json`

#### Criar

- `compose.yml`
- `infra/compose/compose.yml`
- `tests/backend/`
- `tests/frontend/`
- `tests/integration/`
- `tests/smoke/`
- `storage/uploads/`
- `storage/annotated/`
- `storage/reports/`
- `storage/models/`

### Entregaveis

- nova estrutura de diretorios;
- convencoes de nomenclatura;
- base de scripts de automacao.
- validadores estruturais e de contrato do dataset.

### Testes e Validacao

- validacao manual da nova arvore;
- script de validacao documental ainda passando;
- smoke test da nova estrutura de pastas e scripts;
- relatorio `docs/reports/phase-01.md`.

Status:

- concluida
- validada por `scripts/validate_repo_structure.py` e `scripts/run_phase01_acceptance.py`

## 6. Fase 2 - Banco de Dados e Migracoes

### Objetivo

Introduzir persistencia central.

### Tarefas

1. Escolher camada ORM/mapeamento.
2. Configurar conexao com PostgreSQL.
3. Criar modelos de `users`, `refresh_tokens`, `user_onboarding`, `analyses`, `reports`.
4. Configurar migracoes.
5. Criar seeds minimos apenas se necessario.
6. Garantir que a camada criada funcione localmente mesmo sem PostgreSQL ativo, desde que preserve o contrato de migracao para a etapa de Compose.

### Arquivos a Criar

- `backend/alembic.ini` ou equivalente
- `backend/migrations/`
- `backend/app/db/base.py`
- `backend/app/db/contracts.py`
- `backend/app/db/session.py`
- `backend/app/db/models/user.py`
- `backend/app/db/models/refresh_token.py`
- `backend/app/db/models/onboarding.py`
- `backend/app/db/models/analysis.py`
- `backend/app/db/models/report.py`

### Dependencias desta Fase

- ORM/mapeamento
- driver PostgreSQL
- ferramenta de migracao

### Execucao Atual da Fase

Implementado nesta execucao:

- runner equivalente de migracoes em `backend/app/db/session.py`;
- schema inicial em `backend/migrations/versions/0001_initial_schema.sql`;
- contrato tipado de tabelas em `backend/app/db/base.py` e `backend/app/db/models/*.py`;
- adaptacao do backend atual para usar a tabela `users`;
- hash de senha antecipado em `backend/app/core/security.py` para remover senha em texto puro do fluxo existente.

Observacao importante:

- a fase foi validada localmente em SQLite;
- `DATABASE_URL` ja reconhece PostgreSQL, mas a conexao real via driver fica para a etapa de Compose.

### Dependencias de Fase

- depende da Fase 1 concluida
- desbloqueia Fase 3, Fase 6 e Fase 7

### Entregaveis

- modelos de banco;
- migracoes iniciais;
- configuracao de sessao.

### Testes e Validacao

- subir banco localmente;
- aplicar migracoes do zero;
- validar rollback/reexecucao se adotado;
- teste unitario dos modelos utilitarios e config de sessao;
- teste de integracao de migracoes e CRUD minimo;
- teste E2E do aceite da fase com reexecucao idempotente e cascade delete;
- relatorio `docs/reports/phase-02.md`.

Status:

- concluida
- validada por `scripts/validate_phase02_database.py` e `scripts/run_phase02_acceptance.py`
- implementada localmente sobre SQLite, com contrato pronto para PostgreSQL na fase de Compose

## 7. Fase 3 - Autenticacao e Autorizacao

### Objetivo

Implementar login, registro e sessao JWT.

### Tarefas

1. Implementar hash de senha.
2. Implementar `POST /auth/register`.
3. Implementar `POST /auth/login`.
4. Implementar emissao de access token JWT.
5. Implementar refresh token persistido.
6. Implementar `POST /auth/refresh`.
7. Implementar `POST /auth/logout`.
8. Implementar `GET /auth/me`.
9. Proteger rotas autenticadas.

### Arquivos a Criar ou Refatorar

- `backend/app/core/security.py`
- `backend/app/core/config.py`
- `backend/app/schemas/auth.py`
- `backend/app/api/deps.py`
- `backend/app/api/routes/auth.py`
- `backend/app/services/auth_service.py`
- `backend/app/db/models/user.py`
- `backend/app/db/models/refresh_token.py`

### Dependencias Tecnicas

- biblioteca de hash de senha
- biblioteca JWT
- variaveis de ambiente para secrets e expiracao

### Execucao Atual da Fase

Implementado nesta execucao:

- configuracao de auth em `backend/app/core/config.py`;
- emissao e validacao de access token JWT em `backend/app/core/security.py`;
- `AuthService` com registro, login, refresh, logout e `me` em `backend/app/services/auth_service.py`;
- helpers de auth em `backend/app/api/deps.py` e `backend/app/api/routes/auth.py`;
- publicacao dos endpoints da fase em `backend/app/main.py`;
- alinhamento minimo do frontend com sessao local, novos endpoints e logout.

Observacao importante:

- o runtime local validado da fase 3 usa JWT implementado e testado em codigo proprio;
- a fase 4 passou a acoplar essa auth ao onboarding, dashboard e perfil do frontend atual.

### Comunicacoes

#### `POST /auth/register`

- o que: dados de registro;
- quando: criacao de conta;
- por que: persistir novo usuario.

#### `POST /auth/login`

- o que: credenciais;
- quando: acesso inicial;
- por que: iniciar sessao autenticada.

#### `POST /auth/refresh`

- o que: refresh token;
- quando: access token expira;
- por que: evitar novo login frequente.

#### `POST /auth/logout`

- o que: token de sessao;
- quando: logout explicito;
- por que: revogar sessao.

#### `GET /auth/me`

- o que: bearer token;
- quando: restauracao de sessao e montagem da nova home;
- por que: obter contexto do usuario atual.

### Entregaveis

- modulo de seguranca;
- rotas de autenticacao;
- testes de auth.

### Testes e Validacao

- cadastro com email novo;
- falha para email duplicado;
- login valido;
- login invalido;
- refresh valido;
- logout com revogacao;
- acesso negado sem token;
- teste unitario de hash/JWT/auth service;
- teste de integracao das rotas de auth;
- teste E2E de registro/login/logout;
- relatorio `docs/reports/phase-03.md`.

Status:

- concluida
- validada por `scripts/validate_phase03_auth.py` e `scripts/run_phase03_acceptance.py`
- ainda dependente de endurecimento de CORS e integracao com as rotas de analise futuras

## 8. Fase 4 - Perfil e Onboarding

### Objetivo

Criar a area inicial do usuario e o tutorial de primeiro uso.

### Tarefas

1. Criar entidade/estado de onboarding.
2. Criar endpoints de consulta e conclusao do onboarding.
3. Criar rotas/telas autenticadas do dashboard.
4. Criar tutorial curto em etapas.
5. Persistir a conclusao do onboarding.
6. Bloquear reexibicao apos conclusao.

### Arquivos a Criar ou Refatorar

- `backend/app/schemas/user.py`
- `backend/app/schemas/onboarding.py`
- `backend/app/api/routes/users.py`
- `backend/app/services/onboarding_service.py`
- `backend/app/db/models/onboarding.py`
- `frontend/src/pages/OnboardingPage.jsx`
- `frontend/src/pages/DashboardPage.jsx`
- `frontend/src/pages/ProfilePage.jsx`
- `frontend/src/services/auth.js`
- `frontend/src/services/http.js`

Execucao real observada:

- `backend/app/schemas/user.py`: implementado
- `backend/app/schemas/onboarding.py`: implementado
- `backend/app/api/routes/users.py`: implementado
- `backend/app/services/onboarding_service.py`: implementado
- `backend/app/db/models/onboarding.py`: implementado
- `frontend/src/pages/OnboardingPage.jsx`: implementado
- `frontend/src/pages/DashboardPage.jsx`: implementado
- `frontend/src/pages/ProfilePage.jsx`: implementado
- `frontend/src/services/auth.js`: ainda nao implementado
- `frontend/src/services/http.js`: ainda nao implementado
- solucao provisoria atual: `frontend/src/services/api.js` concentra auth, onboarding, profile e detect

### Comunicacoes

#### `GET /users/me/profile`

- o que: bearer token;
- quando: carregamento da area do usuario;
- por que: preencher contexto do dashboard.

#### `PATCH /users/me/profile`

- o que: alteracoes de perfil;
- quando: atualizacao de dados;
- por que: manter perfil persistido.

#### `GET /users/me/onboarding`

- o que: bearer token;
- quando: primeiro carregamento da nova home;
- por que: decidir entre tutorial e dashboard pleno.

#### `POST /users/me/onboarding/complete`

- o que: estado final do onboarding;
- quando: conclusao do tutorial;
- por que: nao reapresentar onboarding.

### Entregaveis

- telas de dashboard;
- onboarding funcional;
- persistencia do estado.

### Testes e Validacao

- primeiro login mostra onboarding;
- segundo login nao mostra onboarding;
- conclusao persiste;
- usuario autenticado acessa dashboard;
- teste unitario de onboarding service;
- teste de integracao dos endpoints de onboarding e profile;
- teste E2E do fluxo primeiro acesso -> concluir onboarding -> dashboard;
- relatorio `docs/reports/phase-04.md`.

Status:

- concluida
- validada por `scripts/validate_phase04_onboarding.py` e `scripts/run_phase04_acceptance.py`
- pendencia residual legitima: a consolidacao visual e operacional do frontend agora depende da stack Compose e nao mais da estrutura SPA

## 9. Fase 5 - Frontend Oficial

### Objetivo

Substituir o frontend atual por uma SPA independente limpa e intuitiva.

### Responsavel Primario

Parceiro de frontend.

### Tarefas

1. Definir stack final do frontend.
2. Criar layout base e sistema de rotas.
3. Criar paginas publicas de login e registro.
4. Criar dashboard.
5. Criar pagina de nova analise.
6. Criar pagina de historico.
7. Criar pagina de detalhe da analise.
8. Criar fluxo de expiracao/renovacao de token.
9. Definir tratamento de estados de loading e erro.

Execucao real observada:

- stack final permanece React + Vite;
- roteamento SPA formal entregue em `frontend/src/app/router.jsx`;
- provider de auth e bootstrap autenticado entregues em `frontend/src/app/providers.jsx`;
- paginas publicas de login e registro existem;
- dashboard, onboarding e perfil consolidados;
- paginas de upload, camera, historico e detalhe da analise entregues;
- split minimo de `http.js`, `auth.js`, `analyses.js` e `reports.js` entregue;
- renovacao automatica de token entregue no client HTTP;
- Dockerfile proprio do frontend entregue;
- estados de loading e erro distribuidos nas paginas principais.

### Arquivos Atuais a Absorver ou Aposentar

#### Inspiracao funcional

- `frontend/src/components/CameraCapture.jsx`
- `frontend/frontend-simple/camera.html`
- `frontend/frontend-simple/upload.html`
- `frontend/frontend-simple/history.html`
- `frontend/frontend-simple/js/api.js`
- `legacy/flask-web/index.html`
- `legacy/flask-web/home.html`

#### Runtime alvo

- `frontend/src/main.jsx`
- `frontend/src/app/router.jsx`
- `frontend/src/app/providers.jsx`
- `frontend/src/pages/LoginPage.jsx`
- `frontend/src/pages/RegisterPage.jsx`
- `frontend/src/pages/OnboardingPage.jsx`
- `frontend/src/pages/DashboardPage.jsx`
- `frontend/src/pages/UploadPage.jsx`
- `frontend/src/pages/CameraPage.jsx`
- `frontend/src/pages/HistoryPage.jsx`
- `frontend/src/pages/AnalysisDetailsPage.jsx`
- `frontend/src/pages/ProfilePage.jsx`
- `frontend/src/services/http.js`
- `frontend/src/services/auth.js`
- `frontend/src/services/analyses.js`
- `frontend/src/services/reports.js`

### Dependencias Tecnicas

- roteamento SPA
- cliente HTTP com interceptacao de token
- build real do frontend
- ferramentas de teste de UI

### Estrutura de Navegacao

- `/`: entrada publica e rota de despacho
- `/login`: login explicito
- `/register`: cadastro explicito
- `/onboarding`: tutorial de primeiro uso
- `/dashboard`: nova home autenticada
- `/upload`: nova analise por upload
- `/camera`: nova analise por camera
- `/history`: historico
- `/history/:analysisId`: detalhe de analise
- `/profile`: perfil

### Entregaveis

- frontend oficial;
- remocao do papel central do frontend legado;
- dockerizacao propria do frontend.
- relatorio da fase preenchido pelo parceiro.

### Testes e Validacao

- smoke tests das rotas;
- fluxo de autenticacao;
- fluxo de onboarding;
- fluxo de analise;
- fluxo de historico;
- testes unitarios das paginas/componentes centrais;
- testes de integracao do frontend com API controlada;
- testes E2E das rotas publicas e autenticadas;
- validacao visual manual desktop e mobile;
- relatorio `docs/reports/phase-05.md`.

Status:

- concluida
- validada por `scripts/validate_phase05_frontend.py` e `scripts/run_phase05_acceptance.py`
- build local do frontend verde e `react-router-dom` instalado no runtime local

## 10. Fase 6 - Pipeline de Analise Persistida

### Objetivo

Transformar a inferencia atual em caso de uso autenticado persistido.

### Responsabilidade Compartilhada

- parceiro: telas, fluxo de envio, consumo de contrato e detalhe;
- trilha principal: backend, persistencia, storage e inferencia.

### Tarefas

1. Isolar a inferencia atual em servico dedicado.
2. Salvar imagem original.
3. Salvar imagem anotada.
4. Persistir contagens e deteccoes.
5. Vincular analise ao usuario.
6. Expor endpoint `POST /analyses`.
7. Expor endpoint `GET /analyses`.
8. Expor endpoint `GET /analyses/{id}`.

Ponto de partida real ja pronto para esta fase:

- `backend/app/model.py` e `backend/app/utils.py` ja encapsulam a inferencia basica
- `backend/app/main.py` ja recebe imagem em `POST /detect`
- `backend/app/db/models/analysis.py` ja existe no contrato de banco
- `storage/uploads/` e `storage/annotated/` ja existem
- frontend atual ja envia imagem e exibe retorno, mas ainda sem persistencia backend da analise

Execucao real observada:

- `backend/app/schemas/analysis.py`: implementado
- `backend/app/api/routes/analyses.py`: implementado
- `backend/app/services/analysis_service.py`: implementado
- `backend/app/services/file_storage_service.py`: implementado
- `backend/app/services/model_service.py`: implementado
- a logica de inferencia foi isolada no `ModelService`
- a analise autenticada agora persiste `source_image_path`, `annotated_image_path`, `counts_json`, `detections_json` e `model_version`
- `frontend/src/pages/UploadPage.jsx` e `frontend/src/components/CameraCapture.jsx` passaram a criar analises persistidas
- `frontend/src/pages/HistoryPage.jsx` passou a consumir `GET /analyses` e `GET /analyses/{id}`

### Arquivos Atuais Reaproveitaveis

- `backend/app/model.py`
- `backend/app/utils.py`
- partes de `backend/app/main.py`

### Arquivos a Criar ou Refatorar

- `backend/app/schemas/analysis.py`
- `backend/app/api/routes/analyses.py`
- `backend/app/services/analysis_service.py`
- `backend/app/services/file_storage_service.py`
- `backend/app/services/model_service.py`
- `backend/app/db/models/analysis.py`
- `frontend/src/pages/UploadPage.jsx`
- `frontend/src/pages/CameraPage.jsx`
- `frontend/src/pages/AnalysisDetailsPage.jsx`
- `frontend/src/services/analyses.js`

### Estrutura de Dados Esperada

- payload de request para upload autenticado
- resposta resumida de criacao
- payload completo de detalhe
- representacao persistida de contagens e deteccoes

### Comunicacoes

#### `POST /analyses`

- o que: imagem + origem + metadados;
- quando: usuario confirma analise;
- por que: disparar inferencia e persistencia.

#### `GET /analyses`

- o que: bearer token + filtros opcionais;
- quando: dashboard e historico;
- por que: listar analises do usuario.

#### `GET /analyses/{id}`

- o que: bearer token + identificador;
- quando: detalhe da analise;
- por que: recuperar payload completo.

### Entregaveis

- pipeline de analise autenticada;
- persistencia completa da analise.

### Testes e Validacao

- criacao de analise autenticada;
- bloqueio para usuario nao autenticado;
- segregacao de historico por usuario;
- consistencia entre resposta e banco;
- teste unitario de analysis/model/file storage services;
- teste de integracao das rotas de analise;
- teste E2E de criacao e visualizacao de analise;
- relatorio `docs/reports/phase-06.md`.

Status:

- concluida
- validada por `scripts/validate_phase06_analysis.py` e `scripts/run_phase06_acceptance.py`
- serviu como base direta para a Fase 7, que ja foi concluida na rodada seguinte

## 11. Fase 7 - Relatorios

### Objetivo

Gerar e disponibilizar relatorios persistidos.

### Responsabilidade Compartilhada

- parceiro: consumo e download no frontend;
- trilha principal: geracao, persistencia e autorizacao backend.

### Tarefas

1. Definir template do PDF.
2. Implementar servico de geracao.
3. Persistir referencia do relatorio.
4. Disponibilizar download autenticado.
5. Exibir acesso ao relatorio na pagina da analise e no historico.

Ponto de partida real ja pronto para esta fase:

- `backend/app/db/models/report.py` ja existe no contrato de banco
- `storage/reports/` ja existe
- a fase 6 ja preve o identificador de analise ao qual o relatorio sera vinculado

Decisao fechada para reduzir ambiguidade:

- o endpoint preferencial deve ser `GET /analyses/{analysis_id}/report`
- `GET /reports/{report_id}` fica como opcional arquitetural e nao deve ser implementado antes do fluxo principal

### Arquivos a Criar ou Refatorar

- `backend/app/schemas/report.py`
- `backend/app/api/routes/reports.py`
- `backend/app/services/report_service.py`
- `backend/app/db/models/report.py`
- `frontend/src/services/reports.js`
- componentes de download/preview no frontend

### Dependencias Tecnicas

- biblioteca de geracao PDF ou renderer equivalente
- armazenamento persistente do arquivo final

### Comunicacoes

#### `GET /analyses/{analysis_id}/report`

- o que: bearer token + id da analise;
- quando: usuario solicita o PDF;
- por que: entregar o artefato certo sem expor dados de outros usuarios.

#### `GET /reports/{report_id}` opcional

- o que: bearer token + id do relatorio;
- quando: arquitetura separar relatorio de analise;
- por que: permitir acesso direto a artefatos persistidos.

### Entregaveis

- relatorio PDF por analise;
- endpoints e telas de acesso.

### Testes e Validacao

- geracao de PDF apos analise;
- download autenticado;
- bloqueio entre usuarios;
- verificacao visual do conteudo do PDF;
- teste unitario de report service;
- teste de integracao dos endpoints de relatorio;
- teste E2E de download do PDF;
- relatorio `docs/reports/phase-07.md`.

Status:

- concluida
- validada por `scripts/validate_phase07_reports.py` e `scripts/run_phase07_acceptance.py`
- entrega PDF persistido por analise em `storage/reports/` e download autenticado em `GET /analyses/{analysis_id}/report`

## 12. Fase 8 - Treino Inicial Automatizado

### Objetivo

Automatizar o treino do modelo no primeiro boot.

### Tarefas

1. Criar script idempotente de treino.
2. Verificar se o artefato final ja existe.
3. Se nao existir, disparar treino com Ultralytics.
4. Escrever artefatos em volume persistente.
5. Registrar metadata do treino.
6. Garantir codigo de saida correto.
7. Integrar ao Compose como servico one-shot.

Execucao real observada:

- `infra/scripts/train_model.py`: implementado
- `backend/app/workers/training.py`: implementado
- `scripts/prepare_material_dataset.py`: implementado
- `scripts/validate_phase08_training.py`: implementado
- `scripts/run_phase08_acceptance.py`: implementado
- downloads oficiais trazidos para `datasets/raw/`
- dataset ativo materializado a partir de TACO
- treino controlado executado em CPU com artefato final gerado em `storage/models/ecovida-material-v1/weights/best.pt`

O que ainda falta para a fase fechar no alvo total:

- integracao do treino ao Compose como servico one-shot
- metadata mais rica do treino no proprio repositorio/artefato
- eventual ampliacao do dataset curado com HOWA e ZeroWaste, quando operacionalmente viavel

### Arquivos a Criar

- `infra/scripts/train_model.sh` ou `infra/scripts/train_model.py`
- `backend/app/workers/training.py`
- `storage/models/`
- configuracao de ambiente para treino

### Arquivos Atuais Relevantes

- `data.yaml`
- `datasets/active_dataset.json`
- `datasets/processed/ecovida-material-v1/`
- `backend/models/best.pt`
- `backend/app/yolov8n.pt`

### Dependencias Tecnicas

- Ultralytics
- dataset processado em formato YOLO dentro de `datasets/processed/ecovida-material-v1/`
- politica de artefato final esperado

### Entregaveis

- script de treino;
- servico `trainer`;
- volume de modelos;
- documentacao do tempo esperado de boot.

### Testes e Validacao

- ambiente limpo sem modelo;
- boot com treino automatico;
- segundo boot sem retreino desnecessario;
- `FORCE_RETRAIN=true` se adotado;
- teste unitario das funcoes auxiliares de treino;
- teste de integracao do worker de treino;
- smoke test do gating do modelo via Compose;
- relatorio `docs/reports/phase-08.md`.

Status:

- concluida localmente
- concluida tambem no contexto de Compose

## 13. Fase 9 - Docker Compose Completo

### Objetivo

Orquestrar a stack completa com um unico comando.

### Tarefas

1. Criar `compose.yml` com `trainer`, `api`, `web` e, se necessario, `db` opcional.
2. Adicionar persistencia para `storage` e dataset.
3. Adicionar healthchecks.
4. Configurar `depends_on` com condicoes corretas.
5. Adicionar `.env.example`.
6. Garantir builds reproduziveis.

Execucao real observada:

- `compose.yml` foi criado na raiz para cumprir o comando direto `docker compose up --build`;
- `infra/compose/compose.yml` foi criado como espelho documental/estrutural da mesma stack;
- `backend/Dockerfile` foi revisado para servir tanto `trainer` quanto `api`;
- `frontend/Dockerfile` passou a buildar a SPA com `VITE_API_BASE_URL=/api`;
- `frontend/nginx.conf` foi criado para fallback SPA e proxy `/api`;
- `.env.example` foi criado com portas, segredo JWT, banco SQLite em volume e parametros de treino;
- o runtime Compose atual fecha com SQLite persistido em `storage/ecovida.db`, sem `db` sidecar, porque a camada de servicos ainda e nativamente SQLite.

### Arquivos a Criar ou Refatorar

- `compose.yml`
- `infra/compose/compose.yml`
- `backend/Dockerfile`
- `frontend/Dockerfile`
- `frontend/nginx.conf`
- `.env.example`
- `.dockerignore`
- `scripts/validate_phase09_compose.py`
- `scripts/run_phase09_acceptance.py`
- `tests/backend/integration/test_phase09_compose.py`
- `tests/e2e/test_phase09_acceptance.py`
- `tests/smoke/test_phase09_smoke.py`
- `tests/smoke/test_compose_boot.py`

### Dependencias Entre Servicos

- `trainer` deve terminar com sucesso antes da API pronta
- `api` depende de `trainer` via `service_completed_successfully`
- `web` depende de `api` saudavel via `service_healthy`
- `storage` e dataset devem estar acessiveis por bind/volume para reaproveitar artefatos e persistencia

### Entregaveis

- stack Compose completa;
- instrucoes de uso atualizadas.

### Testes e Validacao

- `docker compose up --build` em ambiente limpo;
- verificacao da ordem de boot;
- verificacao da liberacao da API apenas apos treino;
- smoke test do compose completo;
- teste de integracao do bootstrap operacional;
- E2E de disponibilidade ponta a ponta apos boot;
- relatorio `docs/reports/phase-09.md`.

Status:

- concluida e aceita localmente
- validada por `scripts/validate_phase09_compose.py`, `scripts/run_phase09_acceptance.py` e smoke real via `docker compose up -d --build`

## 14. Fase 10 - Testes Automatizados

### Objetivo

Estabelecer cobertura minima confiavel.

### Divisao

- parceiro: unitarios e integracao de frontend, mais E2E de interface;
- trilha principal: unitarios backend, integracao backend e smoke operacional.

### Tarefas

1. Criar testes unitarios backend.
2. Criar testes de integracao backend.
3. Criar testes frontend.
4. Criar smoke tests de Compose.
5. Criar validacao do fluxo principal autenticado.
6. Incluir testes no processo de entrega.

Execucao real observada:

- testes unitarios, integracao, E2E e smoke ja existem para Fases 0 a 9
- `python3 -m unittest discover -s tests -p 'test_*.py' -v` cobre a suite consolidada do repositorio
- `frontend/package.json` ja expõe `npm run test:unit`
- `frontend` ja builda localmente com `npm run build`
- `tests/backend/integration/test_authenticated_main_flow.py` passou a validar o fluxo principal autenticado de produto
- `scripts/run_quality_gate.py` passou a consolidar a execucao de validadores, suite Python, unitarios do frontend e build do frontend

### Estrutura de Arquivos de Teste

- `tests/backend/unit/test_auth_service.py`
- `tests/backend/unit/test_onboarding_service.py`
- `tests/backend/unit/test_analysis_service.py`
- `tests/backend/unit/test_report_service.py`
- `tests/backend/integration/test_auth_routes.py`
- `tests/backend/integration/test_user_routes.py`
- `tests/backend/integration/test_analysis_routes.py`
- `tests/backend/integration/test_report_routes.py`
- `tests/frontend/unit/`
- `tests/frontend/integration/`
- `tests/e2e/auth.spec.ts`
- `tests/e2e/onboarding.spec.ts`
- `tests/e2e/analysis.spec.ts`
- `tests/e2e/history.spec.ts`
- `tests/e2e/report-download.spec.ts`
- `tests/smoke/test_compose_boot.py`

### Dependencias Tecnicas

- runner de testes backend
- runner de testes frontend
- ferramenta para smoke/integracao

### Entregaveis

- suites de teste por camada;
- comando padronizado de execucao em `scripts/run_quality_gate.py`.

### Testes e Validacao

- todas as suites executando localmente;
- relatorio consolidado de resultados;
- publicacao de `docs/reports/phase-10.md`.

Status:

- concluida e aceita localmente
- a ampliacao futura de cobertura vira como manutencao continua das fases 11 e 12, nao como pendencia da fase

## 15. Fase 11 - Documentacao Final

### Objetivo

Fechar o ciclo entre implementacao e contexto.

### Tarefas

1. Atualizar `PRD.md`.
2. Atualizar `SDS.md`.
3. Atualizar README de uso e operacao.
4. Registrar arquitetura final.
5. Registrar plano de testes e validacao.
6. Registrar troubleshooting de boot e treino.

Execucao real observada:

- `README.md` passou a consolidar execucao local, Compose, gate, operacao assistida e troubleshooting
- `docs/HOME.md` e `docs/INDEX.md` passaram a refletir o estado aceito das fases 0 a 11
- `PRD.md` e `SDS.md` foram corrigidos para remover contradicoes com o runtime atual
- `docs/TEST_STRATEGY.md` passou a incluir a trilha documental final
- `scripts/validate_phase11_docs.py` e `scripts/run_phase11_acceptance.py` foram adicionados
- `scripts/run_quality_gate.py` passou a incluir os passos da fase 11
- `docs/reports/phase-11.md` foi preenchido com as evidencias desta rodada

### Arquivos Documentais a Fechar

- `README.md`
- `docs/HOME.md`
- `docs/INDEX.md`
- `docs/TEST_STRATEGY.md`
- `docs/PHASE_REPORT_TEMPLATE.md`
- `docs/reports/`
- `PRD.md`
- `SDS.md`
- `IMPLEMENTATION_PLAN.md`
- `scripts/validate_docs.py`

### Entregaveis

- documentacao final coerente;
- checklist operacional.

### Testes e Validacao

- executar script de validacao documental;
- revisar links, comandos e premissas;
- validar coerencia entre documento e testes existentes;
- executar a validacao estrutural da fase 11;
- relatorio `docs/reports/phase-11.md`.

Status:

- concluida e aceita localmente
- consolidada como base documental final do projeto homologado localmente

## 16. Fase 12 - Homologacao Final

### Objetivo

Validar o produto como incremento integravel e demonstravel.

### Tarefas

1. Rodar stack completa em ambiente limpo.
2. Cadastrar usuario.
3. Fazer login.
4. Completar onboarding.
5. Executar analise.
6. Verificar historico.
7. Baixar relatorio.
8. Reiniciar stack e verificar persistencia.
9. Reexecutar validador documental.

Dependencias reais para a homologacao final:

- Fase 7 concluida
- Fase 9 concluida
- Fase 10 concluida
- Fase 11 consolidada

### Entregaveis

- relatorio final de homologacao;
- lista de pendencias remanescentes.

### Testes e Validacao

- unitarios consolidados verdes;
- integracao consolidada verde;
- E2E consolidado verde;
- smoke operacional verde;
- relatorio `docs/reports/phase-12.md`.

Status:

- concluida e aceita localmente
- executada com stack Compose real, fluxo HTTP completo e verificacao de persistencia apos reinicio

## 17. Matriz de Dependencias

### Dependencias Criticas

- Fase 0 antes de qualquer codificacao estrutural.
- Fase 2 antes da Fase 3 e Fase 6.
- Fase 3 antes da Fase 4, Fase 6 e Fase 7.
- Fase 5 pode avancar em paralelo apos definicao da API de auth.
- Fase 8 deve estar pronta antes da Fase 9 encerrar.
- Fase 10 e 11 acompanham todas as fases, mas fecham formalmente antes da homologacao.

Dependencia pratica consolidada no estado atual:

- a stack Compose deixou de ser bloqueio estrutural
- o fechamento agora se concentra em validacao consolidada, documentacao operacional final e homologacao
- as proximas fases de maior retorno tecnico sao 11 e 12

## 17.0 Matriz de Dependencias por Camada

### Backend

- depende de banco, seguranca, migracoes e storage
- exposto via rotas em `api/routes`
- regras em `services`
- persistencia em `db/models`

### Frontend

- depende de rotas HTTP do backend
- depende de estrategia de sessao JWT
- depende de definicao de UX de onboarding, dashboard, historico e relatorios
- responsabilidade primaria do parceiro de frontend

### Infra

- depende de Dockerfiles do backend e frontend
- depende de scripts de bootstrap, espera e treino

### Dados

- depende da definicao final de taxonomia
- depende do dataset local
- depende da politica de versionamento de artefatos

Estado atual da camada de dados:

- taxonomia final definida
- dataset ativo materializado
- treino inicial executado
- incorporacao adicional de HOWA/ZeroWaste permanece opcional de melhoria, nao bloqueio absoluto do MVP tecnico

## 17.1 Matriz de Endpoints

### Autenticacao

- `POST /auth/register`
- `POST /auth/login`
- `POST /auth/refresh`
- `POST /auth/logout`
- `GET /auth/me`

### Usuario

- `GET /users/me/profile`
- `PATCH /users/me/profile`
- `GET /users/me/onboarding`
- `POST /users/me/onboarding/complete`

### Analises

- `POST /analyses`
- `GET /analyses`
- `GET /analyses/{analysis_id}`

### Relatorios

- `GET /analyses/{analysis_id}/report`
- `GET /reports/{report_id}` opcional

### Infra

- `GET /health`
- `GET /ready` opcional, se o readiness separado for introduzido na homologacao final

## 17.2 Sequencia de Comunicacao da Nova Index para a Nova Home

1. Usuario acessa `/`.
2. Se registrar: `POST /auth/register`.
3. Se logar: `POST /auth/login`.
4. Frontend valida sessao: `GET /auth/me`.
5. Frontend verifica onboarding: `GET /users/me/onboarding`.
6. Se onboarding pendente, navega para `/onboarding`.
7. Ao concluir: `POST /users/me/onboarding/complete`.
8. Frontend navega para `/dashboard`.
9. Dashboard carrega resumo: `GET /analyses`.

Estado atual dessa sequencia:

- etapas `2`, `3`, `4`, `5`, `6`, `7`, `8` e `9` ja existem de forma funcional no frontend oficial atual

## 17.4 Mapa de Arquivos por Endpoint

### `POST /auth/register`

- `backend/app/api/routes/auth.py`
- `backend/app/schemas/auth.py`
- `backend/app/services/auth_service.py`
- `backend/app/db/models/user.py`

### `POST /auth/login`

- `backend/app/api/routes/auth.py`
- `backend/app/core/security.py`
- `backend/app/services/auth_service.py`
- `backend/app/db/models/refresh_token.py`

### `GET /auth/me`

- `backend/app/api/routes/auth.py`
- `backend/app/api/deps.py`
- `backend/app/schemas/user.py`

### `GET /users/me/onboarding`

- `backend/app/api/routes/users.py`
- `backend/app/services/onboarding_service.py`
- `backend/app/db/models/onboarding.py`

### `POST /analyses`

- `backend/app/api/routes/analyses.py`
- `backend/app/schemas/analysis.py`
- `backend/app/services/analysis_service.py`
- `backend/app/services/model_service.py`
- `backend/app/services/file_storage_service.py`
- `backend/app/db/models/analysis.py`

### `GET /analyses/{analysis_id}/report`

- `backend/app/api/routes/reports.py` ou `backend/app/api/routes/analyses.py`
- `backend/app/services/report_service.py`
- `backend/app/db/models/report.py`

## 17.5 Matriz de Testes por Endpoint

| Endpoint | Unitario | Integracao | E2E |
| --- | --- | --- | --- |
| `POST /auth/register` | auth service | auth routes | `auth.spec.ts` |
| `POST /auth/login` | auth service | auth routes | `auth.spec.ts` |
| `POST /auth/refresh` | auth service | auth routes | `auth.spec.ts` |
| `POST /auth/logout` | auth service | auth routes | `auth.spec.ts` |
| `GET /auth/me` | deps/auth service | auth routes | `auth.spec.ts` |
| `GET /users/me/profile` | user service | user routes | fluxo profile |
| `PATCH /users/me/profile` | user service | user routes | fluxo profile |
| `GET /users/me/onboarding` | onboarding service | user routes | `onboarding.spec.ts` |
| `POST /users/me/onboarding/complete` | onboarding service | user routes | `onboarding.spec.ts` |
| `POST /analyses` | analysis/model/file services | analysis routes | `analysis.spec.ts` |
| `GET /analyses` | analysis service | analysis routes | `history.spec.ts` |
| `GET /analyses/{analysis_id}` | analysis service | analysis routes | `analysis.spec.ts` |
| `GET /analyses/{analysis_id}/report` | report service | report routes | `report-download.spec.ts` |

## 17.3 Sequencia de Comunicacao da Analise

1. Usuario entra em `/upload` ou `/camera`.
2. Envia imagem via `POST /analyses`.
3. Backend processa, persiste e retorna identificador.
4. Frontend abre `/history/:analysisId`.
5. Pagina consulta `GET /analyses/{analysis_id}`.
6. Ao pedir PDF, frontend chama `GET /analyses/{analysis_id}/report`.

Estado atual dessa sequencia:

- a sequencia ja existe de forma funcional no frontend oficial atual
- a pendencia restante saiu da UX e foi para a homologacao final das Fases 10, 11 e 12

## 18. Requisitos de Relatorio por Fase

Cada fase deve encerrar com:

- resumo do que foi implementado;
- arquivos alterados;
- testes executados;
- validacoes manuais;
- falhas encontradas;
- riscos remanescentes;
- proximos passos.

## 19. Script de Validacao Documental

O projeto deve manter um script que verifique, no minimo:

- existencia de `PRD.md`, `SDS.md` e deste plano;
- existencia de `docs/HOME.md` e `docs/INDEX.md`;
- existencia de `docs/TEST_STRATEGY.md`, `docs/PHASE_REPORT_TEMPLATE.md` e `docs/reports/`;
- presenca de secoes sobre login, JWT, onboarding, area do usuario, historico, relatorios, docker compose, treino inicial, testes e validacao;
- presenca de estrutura alvo de pastas, arquivos e dependencias no plano;
- existencia de referencias externas oficiais;
- coerencia minima da estrutura documental.

## 20. Comandos de Teste Esperados

Os comandos exatos dependem da stack final, mas a documentacao final deve expor, no minimo:

- comando de testes unitarios backend;
- comando de testes de integracao backend;
- comando de testes unitarios/integracao frontend;
- comando de E2E;
- comando de smoke operacional;
- comando de validacao documental.

Comandos ja padronizados no estado atual:

- `python3 scripts/validate_docs.py`
- `python3 scripts/validate_dataset_contract.py`
- `python3 scripts/validate_phase02_database.py`
- `python3 scripts/validate_phase03_auth.py`
- `python3 scripts/validate_phase04_onboarding.py`
- `python3 scripts/validate_phase08_training.py`
- `python3 scripts/run_phase01_acceptance.py`
- `python3 scripts/run_phase02_acceptance.py`
- `python3 scripts/run_phase03_acceptance.py`
- `python3 scripts/run_phase04_acceptance.py`
- `python3 scripts/run_phase08_acceptance.py`
- `python3 -m unittest discover -s tests -p 'test_*.py' -v`
- `cd frontend && npm run test:unit`
- `cd frontend && npm run build`

## 21. Referencias Operacionais Adicionais

- `docs/TEST_STRATEGY.md`
- `docs/PHASE_REPORT_TEMPLATE.md`
- `docs/reports/`

## 20. Referencias

- `PRD.md`
- `SDS.md`
- https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/
- https://docs.docker.com/compose/how-tos/startup-order/
- https://docs.docker.com/reference/cli/docker/compose/up/
- https://docs.ultralytics.com/
