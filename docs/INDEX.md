# INDEX - Mapa do Projeto

## Documentos Centrais

- `docs/HOME.md`: resumo e entrada principal
- `docs/PRESENTATION_GUIDE.md`: roteiro completo para apresentacao/TCC e demonstracao
- `docs/FRONTEND_PARTNER_GUIDE.md`: handoff do parceiro de frontend
- `docs/PHASE0_DECISIONS.md`: decisoes fechadas da fase 0
- `docs/DATASET_REMEDIATION.md`: diagnostico e correcao do dataset
- `datasets/README.md`: contrato ativo do dataset e fontes oficiais
- `PRD.md`: requisitos de produto
- `SDS.md`: desenho tecnico e arquitetura
- `IMPLEMENTATION_PLAN.md`: plano faseado de execucao
- `README.md`: resumo curto e comando do validador

## Operacao e Validacao

- `compose.yml`: stack raiz oficial
- `infra/compose/compose.yml`: espelho estrutural da stack
- `.env.example`: variaveis de ambiente de referencia
- `scripts/validate_docs.py`: integridade documental minima
- `scripts/validate_phase11_docs.py`: validacao estrutural da documentacao final
- `scripts/validate_phase12_homologation.py`: validacao estrutural da homologacao final
- `scripts/run_quality_gate.py`: gate consolidado de entrega
- `scripts/run_phase11_acceptance.py`: aceite documental da fase 11
- `scripts/run_phase12_acceptance.py`: aceite estrutural da homologacao final
- `scripts/run_phase12_live_homologation.py`: fluxo ao vivo de homologacao sobre a stack real
- `docs/reports/phase-11.md`: relatorio de fechamento da documentacao final
- `docs/reports/phase-12.md`: relatorio de homologacao final

## Baseline Atual do Projeto

### Camada Web Legada

- `legacy/flask-web/index.html`: login legado
- `legacy/flask-web/telaCadastro.html`: cadastro legado
- `legacy/flask-web/home.html`: home legada
- `legacy/flask-web/upload.html`: upload legado
- `legacy/flask-web/style.css`, `legacy/flask-web/stylehome.css`, `legacy/flask-web/styleupload.css`: estilos da camada legada
- `legacy/flask-web/app.py`: backend Flask de autenticacao simples
- `legacy/flask-web/database.py`: bootstrap de SQLite
- `legacy/flask-web/usuarios.db`: banco SQLite local

### Backend de Inference

- `backend/app/main.py`
- `backend/app/core/config.py`
- `backend/app/core/security.py`
- `backend/app/db/session.py`
- `backend/app/db/base.py`
- `backend/app/db/models/*.py`
- `backend/app/schemas/auth.py`
- `backend/app/api/deps.py`
- `backend/app/api/routes/auth.py`
- `backend/app/services/auth_service.py`
- `backend/migrations/versions/0001_initial_schema.sql`
- `backend/app/model.py`
- `backend/app/utils.py`
- `backend/app/requirements.txt`
- `backend/models/best.pt`
- `backend/app/yolov8n.pt`

### Frontend Oficial Atual

- `frontend/src/*`: SPA oficial React/Vite
- `frontend/src/app/router.jsx`: roteamento e guards
- `frontend/src/app/providers.jsx`: bootstrap autenticado
- `frontend/src/services/http.js`: cliente HTTP com refresh automatico
- `frontend/src/services/auth.js`, `frontend/src/services/analyses.js`, `frontend/src/services/reports.js`: clients por dominio
- `frontend/Dockerfile`: empacotamento proprio do frontend
- `frontend/nginx.conf`: fallback SPA e proxy `/api`
- `frontend/frontend-simple/*`: prototipo HTML/JS mantido apenas como referencia

### Dados

- `data.yaml`
- `datasets/active_dataset.json`
- `datasets/processed/ecovida-material-v1/`
- `datasets/archived/invalid-local-v0/`
- `docs/DATASET_REMEDIATION.md`

### Infra e Estrutura Minima Criadas

- `compose.yml`
- `infra/compose/compose.yml`
- `infra/db/`
- `infra/scripts/`
- `storage/uploads/`
- `storage/annotated/`
- `storage/reports/`
- `storage/models/`
- `tests/backend/unit/`
- `tests/backend/integration/`
- `tests/frontend/unit/`
- `tests/frontend/integration/`
- `tests/e2e/`
- `tests/smoke/`

## Transicao Arquitetural

### O que sera mantido como referencia

- fluxo visual basico da home/upload da raiz;
- fluxo de cadastro/login legado como evidência de necessidade de auth;
- pipeline de inferencia FastAPI atual;
- prototipo HTML/JS como referencia de camera/upload/historico.

### O que sera substituido

- `legacy/flask-web/index.html`, `legacy/flask-web/home.html`, `legacy/flask-web/telaCadastro.html`, `legacy/flask-web/upload.html` como runtime final;
- `legacy/flask-web/app.py`, `legacy/flask-web/database.py` e `legacy/flask-web/usuarios.db` como backend final;
- frontend simples e camada legada como runtime final;
- dataset local invalido como base final de treino.

## Nova Home e Nova Index

### Nova Index Publica

Responsabilidades alvo:

- despachar o visitante para `/login`;
- redirecionar o usuario autenticado para onboarding ou dashboard;
- manter login e registro em rotas publicas explicitas;
- encaminhar para onboarding ou dashboard;
- concentrar a entrada publica do sistema.

### Nova Home Autenticada

Responsabilidades alvo:

- funcionar como dashboard;
- mostrar onboarding pendente ou concluido;
- listar atalhos para nova analise, historico e relatorios;
- resumir atividade recente do usuario.

## Divisao de Responsabilidades

### Parceiro de Frontend

- SPA oficial
- nova index
- nova home/dashboard
- onboarding
- analise no cliente
- historico
- detalhe
- download de relatorios
- testes frontend
- relatorios das fases de frontend

### Trilha Principal

- backend
- autenticacao server-side
- banco e migracoes
- persistencia
- treino
- compose
- storage
- validacao operacional

## Referencias de Codigo da Baseline

- `legacy/flask-web/index.html:10-72`
- `legacy/flask-web/home.html:20-56`
- `legacy/flask-web/telaCadastro.html:10-91`
- `legacy/flask-web/upload.html:12-42`
- `legacy/flask-web/app.py:5-49`
- `legacy/flask-web/database.py:4-18`
- `backend/app/main.py:19-157`
- `backend/app/api/routes/auth.py:1-43`
- `backend/app/services/auth_service.py:75-283`
- `backend/app/db/session.py:11-155`
- `backend/migrations/versions/0001_initial_schema.sql:1-62`
- `frontend/src/App.jsx:4-10`
- `frontend/src/app/router.jsx:1-159`
- `frontend/src/services/http.js:1-81`
- `frontend/src/services/auth.js:1-81`
- `frontend/src/services/analyses.js:1-58`
- `frontend/src/services/session.js:1-81`
- `compose.yml:1-74`
- `frontend/nginx.conf:1-16`
- `frontend/frontend-simple/index.html:22-74`
- `frontend/frontend-simple/history.html:28-86`
