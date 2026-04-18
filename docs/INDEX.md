# INDEX - Mapa do Projeto

## Documentos Centrais

- `docs/HOME.md`: resumo e entrada principal
- `docs/FRONTEND_PARTNER_GUIDE.md`: handoff do parceiro de frontend
- `docs/PHASE0_DECISIONS.md`: decisoes fechadas da fase 0
- `PRD.md`: requisitos de produto
- `SDS.md`: desenho tecnico e arquitetura
- `IMPLEMENTATION_PLAN.md`: plano faseado de execucao
- `README.md`: resumo curto e comando do validador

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
- `backend/app/model.py`
- `backend/app/utils.py`
- `backend/app/requirements.txt`
- `backend/models/best.pt`
- `backend/app/yolov8n.pt`

### Frontend Secundario

- `frontend/src/*`: React minimo
- `frontend/frontend-simple/*`: prototipo HTML/JS mais completo

### Dados

- `data.yaml`
- `images/`
- `labels/`

### Infra e Estrutura Minima Criadas

- `infra/compose/`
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
- frontend React atual como base incompleta;
- historico em `localStorage`.

## Nova Home e Nova Index

### Nova Index Publica

Responsabilidades alvo:

- apresentar o produto;
- oferecer login e registro;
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
- `backend/app/main.py:21-72`
- `frontend/src/App.jsx:4-10`
- `frontend/frontend-simple/index.html:22-74`
- `frontend/frontend-simple/history.html:28-86`
