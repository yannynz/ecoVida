# SDS - ECO Vida

## 1. Objetivo

Este SDS documenta:

- a baseline tecnica atual do projeto;
- a arquitetura alvo necessaria para atender o novo PRD;
- as decisoes de engenharia propostas;
- os servicos, dados, contratos e fluxos esperados;
- os requisitos de testes, validacao e implantacao.

## 2. Baseline Atual

### 2.0 Camada Legada na Raiz

Existe uma baseline paralela baseada em Flask + SQLite + HTML estatico:

- `legacy/flask-web/app.py:5-49` expoe `/cadastro` e `/login`;
- `legacy/flask-web/database.py:4-18` cria a tabela `usuarios`;
- `legacy/flask-web/index.html:10-72` faz login via `fetch("http://127.0.0.1:5000/login")`;
- `legacy/flask-web/telaCadastro.html:10-91` faz cadastro via `fetch("http://127.0.0.1:5000/cadastro")`;
- `legacy/flask-web/home.html:20-56` funciona como home simplificada;
- `legacy/flask-web/upload.html:12-42` funciona como tela basica de upload;
- `legacy/flask-web/usuarios.db` e o banco SQLite local dessa baseline.

Essa camada nao deve ser tratada como arquitetura final, mas precisa ser documentada porque prova que ja existe uma tentativa inicial de auth e navegacao de `index` e `home`.

### 2.1 Backend Atual

O backend atual continua concentrado em `backend/app/main.py`, mas ja avancou para um estado intermediario com:

- bootstrap de schema SQLite no startup (`backend/app/main.py:57-59`, `backend/app/db/session.py:118-155`);
- `/auth/register` e `/auth/login` sobre `users` (`backend/app/main.py:99-126`);
- `/auth/refresh`, `/auth/logout` e `/auth/me` (`backend/app/main.py:129-153`);
- `/users/me/profile`, `/users/me/onboarding` e `/users/me/onboarding/complete`;
- `/analyses`, `GET /analyses` e `GET /analyses/{analysis_id}`;
- aliases legados `/cadastro` e `/login` ainda mantidos;
- `/health` (`backend/app/main.py:82-96`);
- `/detect` (`backend/app/main.py:156-192`).

O modelo continua sendo carregado no startup por `Detector(model_path=model_path, conf=0.20)` (`backend/app/main.py:50-54`).

### 2.2 Frontends Atuais

- Frontend React/Vite oficial atual: `frontend/index.html`, `frontend/src/main.jsx`, `frontend/src/App.jsx`, `frontend/src/pages/*`, `frontend/src/components/*`, `frontend/src/services/*`.
- Frontend simples legado/prototipo: `frontend/frontend-simple/*`.

O frontend React ja possui build real, roteamento formal, provider de autenticacao, refresh automatico de token, detalhe de analise, download de relatorio e Dockerfile proprio (`frontend/package.json:14-19`, `frontend/src/app/router.jsx`, `frontend/src/app/providers.jsx`, `frontend/src/services/http.js`, `frontend/src/pages/AnalysisDetailsPage.jsx`, `frontend/Dockerfile`).

Atualizacao da baseline:

- onboarding e perfil ja foram acoplados ao frontend atual;
- upload, camera e historico atual ja consomem analises persistidas via backend;
- o frontend oficial atual ja substituiu a navegacao por estado local e o historico em `localStorage` como runtime principal.

### 2.3 Persistencia Atual

Ja existe uma base de persistencia central minima da Fase 2:

- contrato de schema em `backend/app/db/base.py`;
- sessao e migracoes em `backend/app/db/session.py:11-155`;
- migracao inicial em `backend/migrations/versions/0001_initial_schema.sql:1-62`.

Essa persistencia hoje sustenta cadastro, login, refresh token, `auth/me`, onboarding, analises persistidas e relatorios PDF autenticados por analise.

### 2.4 Seguranca Atual

- existe autenticacao com email e senha;
- existe hash de senha em PBKDF2 (`backend/app/core/security.py:13-38`);
- existe access token JWT assinado (`backend/app/core/security.py:61-128`);
- existe refresh token persistido e revogavel (`backend/app/services/auth_service.py:137-203`);
- existe rota protegida por bearer token em `/auth/me` (`backend/app/main.py:147-153`);
- CORS continua permissivo (`backend/app/main.py:61-74`).

### 2.5 Dados e Modelo

- `data.yaml` agora declara 5 classes canonicas do produto: `papel`, `plastico`, `vidro`, `metal` e `lixo_geral`.
- `datasets/active_dataset.json` registra a origem oficial do contrato `ecovida-material-v1`.
- `datasets/data.street.yaml` registra o fine-tune de rua derivado do TACO para iteracoes rapidas em descarte urbano.
- `backend/models/best.pt` e o peso customizado preferencial.
- `backend/app/yolov8n.pt` e o fallback.
- `backend/app/services/model_service.py` agora executa uma segunda passada controlada para `lixo_geral` quando a inferencia principal retorna vazia.

O problema semantico original do dataset foi resolvido no contrato, a base final ja foi preparada localmente e o primeiro treino controlado ja foi executado.

Referencia:

- `docs/PHASE0_DECISIONS.md`
- `docs/DATASET_REMEDIATION.md`
- `datasets/README.md`

## 3. Principais Problemas Tecnicos da Baseline

### 3.1 Produto e codigo estao desalinhados

Esse desalinhamento existiu nas rodadas iniciais, mas foi reduzido ao longo das fases 2 a 11. Hoje auth, onboarding, analises, relatorios, Compose e gate consolidado ja existem no codigo; a principal lacuna restante e a homologacao final da stack.

### 3.2 Duas UIs concorrentes

Ha uma UI legada na raiz, um frontend React incipiente e um frontend HTML/JS mais completo em `frontend/frontend-simple`, sem uma decisao oficial.

### 3.3 Persistencia parcial

Ja ha banco e migracoes no nivel de schema, e agora tambem existe armazenamento duravel do historico autenticado e dos relatorios via API final local.

### 3.4 Dominio inconsistente

O desalinhamento original entre modelo e UX foi encerrado no nivel de contrato.

A taxonomia final do produto agora e de cinco classes fixas:

- `papel`
- `plastico`
- `vidro`
- `metal`
- `lixo_geral`

### 3.5 Empacotamento agora operacional, mas ainda pesado

O empacotamento deixou de ser uma lacuna estrutural: `compose.yml`, `backend/Dockerfile`, `frontend/Dockerfile` e `frontend/nginx.conf` ja sobem a stack local completa com `trainer`, `api` e `web`. O risco remanescente e operacional, nao funcional: o primeiro boot e pesado por causa da stack `ultralytics/torch`.

## 4. Arquitetura Alvo

## 4.1 Visao Geral

Arquitetura alvo proposta:

1. Frontend SPA independente com nova `index` publica e nova `home` autenticada.
2. API FastAPI modular.
3. SQLite persistido no runtime atual e PostgreSQL como evolucao transacional futura.
4. Servico de treino one-shot.
5. Volumes compartilhados para artefatos do modelo e arquivos gerados.
6. Docker Compose como orquestrador unico.

## 4.5 Estado Implementado na Fase 2

O que ja foi executado no codigo:

- migracao inicial das tabelas `users`, `refresh_tokens`, `user_onboarding`, `analyses` e `reports` (`backend/migrations/versions/0001_initial_schema.sql:1-62`);
- sessao local com `DATABASE_URL` e bootstrap de migracoes (`backend/app/db/session.py:28-155`);
- hash de senha em modulo reaproveitavel (`backend/app/core/security.py:13-38`);
- adaptacao do backend atual para usar `users` em vez da tabela legada `usuarios` (`backend/app/main.py:73-118`).

Limitacao atual:

- o runtime validado da fase 2 e SQLite;
- a URL de PostgreSQL ja e reconhecida, mas a conexao real com driver/migrator fica para a etapa de Compose.

## 4.6 Estado Implementado na Fase 3

O que ja foi executado no codigo:

- configuracao de auth em `backend/app/core/config.py`;
- emissao e validacao de access token JWT em `backend/app/core/security.py`;
- persistencia e revogacao de refresh token em `backend/app/services/auth_service.py`;
- endpoints `POST /auth/register`, `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout` e `GET /auth/me` em `backend/app/main.py`;
- sessao local minima do frontend em `frontend/src/services/session.js`.

Limitacoes remanescentes apos a fase 3, posteriormente reduzidas nas fases 4, 5, 6 e 7:

- a consolidacao operacional final da experiencia autenticada foi fechada nas Fases 9 a 12, restando apenas evolucoes incrementais fora do MVP tecnico local.

## 4.4 Divisao de Execucao do Projeto

### Trilha do Parceiro de Frontend

Responsavel por:

- `frontend/src/pages/*`
- `frontend/src/components/*`
- `frontend/src/services/*`
- `frontend/src/app/*`
- `frontend/Dockerfile`
- testes frontend
- E2E dos fluxos de interface

### Trilha Principal

Responsavel por:

- `backend/app/*`
- `backend/migrations/*`
- `infra/*`
- `storage/*`
- treino
- compose
- testes backend, integracao e smoke operacional

## 4.2 Servicos Compose Propostos

### `trainer`

- container one-shot
- instala dependencias e executa treino inicial quando necessario
- grava artefatos em volume compartilhado
- termina com sucesso para liberar a API

### `api`

- FastAPI
- depende de `trainer` concluido com sucesso
- executa bootstrap de migracoes SQLite no startup
- persiste dados em `storage/ecovida.db` no runtime Compose atual

### `web`

- frontend SPA independente
- build proprio
- comunica com `api`
- pode usar proxy `/api` para evitar CORS no runtime containerizado

### `db` opcional

- volta ao desenho quando a persistencia transacional migrar de SQLite para PostgreSQL dedicado

## 4.3 Orquestracao

A dependencia entre servicos deve seguir a capacidade do Compose de aguardar:

- `service_healthy` para API e web;
- `service_completed_successfully` para o treino inicial.

Referencia oficial: https://docs.docker.com/compose/how-tos/startup-order/

## 5. Arquitetura do Backend Alvo

## 5.1 Modulos Recomendados

Estrutura recomendada:

- `backend/app/main.py`
- `backend/app/core/config.py`
- `backend/app/core/security.py`
- `backend/app/db/session.py`
- `backend/app/db/models/*.py`
- `backend/app/schemas/*.py`
- `backend/app/api/routes/auth.py`
- `backend/app/api/routes/users.py`
- `backend/app/api/routes/analyses.py`
- `backend/app/api/routes/reports.py`
- `backend/app/services/auth_service.py`
- `backend/app/services/analysis_service.py`
- `backend/app/services/report_service.py`
- `backend/app/services/onboarding_service.py`
- `backend/app/services/model_service.py`

## 5.2 Fluxo de Autenticacao

### Cadastro

1. Recebe email e senha.
2. Valida unicidade.
3. Gera hash de senha.
4. Cria usuario.
5. Retorna resposta de sucesso.

### Login

1. Recebe credenciais.
2. Verifica hash de senha.
3. Emite access token JWT.
4. Emite refresh token.
5. Retorna dados de sessao.

### Renovacao

1. Recebe refresh token valido.
2. Emite novo access token.
3. Atualiza metadata de sessao se adotado.

### Logout

1. Invalida refresh token ou marca como revogado.

Base de referencia para o padrao JWT:

- https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/

## 5.3 Seguranca Recomendad

- hash de senha com algoritmo seguro;
- JWT assinado com `SECRET_KEY` forte;
- expiracao curta para access token;
- refresh token persistido e revogavel;
- rotas protegidas por dependencia de usuario autenticado;
- segregacao por `user_id` em todas as consultas.

## 5.4 Rotas Alvo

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
- `DELETE /analyses/{analysis_id}` opcional

### Relatorios

- `GET /reports/{report_id}`
- `GET /analyses/{analysis_id}/report`

### Infra

- `GET /health`
- `GET /ready` opcional, se a stack ganhar readiness separado no fechamento final

## 5.5 Comunicacao Entre Frontend e Backend

### Nova Index Publica

#### `POST /auth/register`

- o que envia: `name?`, `email`, `password`, `password_confirmation?`;
- quando: submissao do formulario de registro na nova `index`;
- por que: criar identidade persistente.

#### `POST /auth/login`

- o que envia: email e senha;
- quando: submissao do formulario de login na nova `index`;
- por que: obter sessao autenticada.

#### `GET /auth/me`

- o que envia: bearer token;
- quando: logo apos login ou restauracao de sessao;
- por que: descobrir usuario atual e montar o redirecionamento correto.

### Nova Home Autenticada

#### `GET /users/me/onboarding`

- o que envia: bearer token;
- quando: carregamento inicial da nova `home`;
- por que: decidir se exibe onboarding ou dashboard completo.

#### `GET /analyses`

- o que envia: bearer token e filtros opcionais;
- quando: carregamento da home/dashboard e da pagina de historico;
- por que: popular lista resumida e historico completo.

### Onboarding

#### `POST /users/me/onboarding/complete`

- o que envia: bearer token e versao/estado do onboarding;
- quando: finalizacao do tutorial;
- por que: persistir que o tutorial nao precisa mais ser mostrado.

### Nova Analise

#### `POST /analyses`

- o que envia: imagem, origem (`camera` ou `upload`) e metadados opcionais;
- quando: usuario confirma nova analise;
- por que: criar a analise, executar inferencia e persistir artefatos.

#### `GET /analyses/{analysis_id}`

- o que envia: bearer token e id;
- quando: pagina de detalhe ou retorno apos criacao;
- por que: recuperar payload completo da analise.

### Relatorios

#### `GET /analyses/{analysis_id}/report`

- o que envia: bearer token e id;
- quando: download do relatorio;
- por que: entregar PDF vinculado a analise correta.

### Sessao

#### `POST /auth/refresh`

- o que envia: refresh token;
- quando: expiracao do access token;
- por que: manter a sessao sem exigir login repetido.

#### `POST /auth/logout`

- o que envia: refresh token ou identificador de sessao;
- quando: logout explicito;
- por que: invalidar a sessao.

## 6. Modelo de Dados Alvo

## 6.1 Tabelas Minimas

### `users`

- `id`
- `email`
- `password_hash`
- `full_name` opcional
- `created_at`
- `updated_at`
- `is_active`

### `refresh_tokens`

- `id`
- `user_id`
- `token_hash`
- `expires_at`
- `revoked_at`
- `created_at`

### `user_onboarding`

- `user_id`
- `completed`
- `completed_at`
- `version`

### `analyses`

- `id`
- `user_id`
- `source_type`
- `source_image_path`
- `annotated_image_path`
- `counts_json`
- `detections_json`
- `model_version`
- `created_at`

### `reports`

- `id`
- `analysis_id`
- `report_path`
- `format`
- `created_at`

### `model_artifacts` opcional

- `id`
- `name`
- `version`
- `path`
- `created_at`
- `metadata_json`

## 6.2 Regra de Integridade

Toda `analysis` deve pertencer a um `user`.
Todo `report` deve pertencer a uma `analysis`.
Toda consulta autenticada deve filtrar por `user_id`.

## 6.3 Remediacao do Dataset

O dataset ativo do produto agora e o contrato curado `ecovida-material-v1`.

Composicao definida:

- HOWA v1 como base principal de taxonomia material: https://www.iuii.ua.es/datasets/howa/index.html
- TACO v0.2 como fonte secundaria de contexto real: https://zenodo.org/records/3354286
- ZeroWaste como referencia futura para modo industrial: https://ai.bu.edu/zerowaste/
- TrashNet apenas como baseline auxiliar: https://github.com/garythung/trashnet

Conclusao tecnica:

- a taxonomia final do produto ja foi validada no nivel de contrato;
- onboarding, relatorios e historico podem assumir cinco classes canonicas, incluindo `lixo_geral` para descarte urbano;
- a materializacao local de `ecovida-material-v1` ja foi executada;
- o treino inicial controlado ja gerou `storage/models/ecovida-material-v1/weights/best.pt`.

## 7. Arquitetura do Frontend Alvo

## 7.1 Direcao Arquitetural

O frontend alvo deve ser independente do frontend legado. A recomendacao e consolidar uma unica SPA em React com build moderno e roteamento.

Essa trilha passa a ser atribuida formalmente ao parceiro de frontend, conforme `docs/FRONTEND_PARTNER_GUIDE.md`.

Inspiracao util do projeto `firebase-web` consultado:

- separacao por modulos de dominio, servicos, UI e utilitarios;
- testes em modulos puros;
- registro de implementacao e validacao;
- bootstrap limpo a partir de um ponto unico (`/home/ynz/Documents/firebase-web/public/src/main.js`);
- padrao de testes com `node:test` em `/home/ynz/Documents/firebase-web/tests/*.test.js`.

## 7.2 Rotas de UI Recomendadas

- `/`
- `/login`
- `/register`
- `/onboarding`
- `/dashboard`
- `/upload`
- `/camera`
- `/history`
- `/history/:analysisId`
- `/profile`

## 7.3 Estados de UI Criticos

- visitante nao autenticado;
- usuario autenticado sem onboarding concluido;
- usuario autenticado com onboarding concluido;
- analise em andamento;
- analise concluida;
- historico vazio;
- historico com itens;
- erro de rede;
- expiracao de token.

## 7.4 Onboarding

O onboarding deve ser curto, linear e persistido.

Passos recomendados:

1. Boas-vindas.
2. Como capturar ou subir imagem.
3. Onde ver historico e baixar relatorios.
4. Encerramento e CTA para primeira analise.

## 7.5 Papel da Nova Index e da Nova Home

### Nova Index

Deve absorver o papel hoje fragmentado entre `legacy/flask-web/index.html` e `legacy/flask-web/telaCadastro.html`.

Referencias da baseline:

- `legacy/flask-web/index.html:10-72`
- `legacy/flask-web/telaCadastro.html:10-91`

### Nova Home

Deve absorver o papel hoje parcialmente coberto por `legacy/flask-web/home.html` e pelo historico local do frontend simples.

Referencias da baseline:

- `legacy/flask-web/home.html:20-56`
- `frontend/frontend-simple/history.html:28-86`

## 8. Pipeline de Analise e Relatorios

## 8.1 Fluxo

1. Frontend envia imagem autenticada.
2. API valida usuario.
3. API salva imagem original.
4. API executa inferencia.
5. API gera imagem anotada.
6. API persiste `analysis`.
7. API gera `report`.
8. API retorna id e payload resumido.

## 8.4 Sequencia de Comunicacao

1. `POST /auth/login`
2. `GET /auth/me`
3. `GET /users/me/onboarding`
4. `GET /analyses`
5. `POST /analyses`
6. `GET /analyses/{analysis_id}`
7. `GET /analyses/{analysis_id}/report`

Essa sequencia existe porque o frontend precisa primeiro estabelecer identidade, depois decidir onboarding, depois carregar contexto do usuario e so entao criar ou consultar analises.

## 8.2 Persistencia de Arquivos

Para a primeira iteracao, a estrategia mais simples e segura e usar volume local compartilhado pelo backend:

- `storage/uploads`
- `storage/annotated`
- `storage/reports`
- `storage/models`

Isso reduz complexidade inicial em comparacao a adicionar objeto storage externo.

## 8.3 Relatorios

Conteudo minimo do PDF:

- identificador da analise;
- usuario;
- data/hora;
- contagens;
- deteccoes;
- imagem anotada;
- modelo utilizado.

## 9. Pipeline de Treino Inicial

## 9.1 Requisito

Na primeira subida limpa, o sistema deve treinar o modelo automaticamente.

## 9.2 Estrategia Proposta

O servico `trainer` deve:

1. verificar se existe artefato treinado valido em volume persistente;
2. se nao existir, executar treino com Ultralytics usando o dataset local;
3. exportar ou copiar o melhor peso para o volume compartilhado;
4. registrar metadata minima do treino;
5. encerrar com codigo zero apenas se o artefato esperado existir.

Base documental:

- https://docs.ultralytics.com/

## 9.3 Observacao Operacional

O primeiro boot pode ser demorado. Isso deve ficar explicito na documentacao de uso.

## 9.4 Regras Recomendadas

- `FORCE_RETRAIN=true|false`
- `SKIP_TRAINING=false` apenas para cenarios excepcionais de desenvolvimento
- validacao de existencia do artefato final antes de liberar a API

## 10. Compose e Containerizacao

## 10.1 Requisitos

- um unico `docker-compose.yml` ou `compose.yml`;
- builds reproduziveis;
- binds ou volumes persistentes para `storage` e dataset;
- variaveis por `.env`;
- healthchecks;
- dependencia correta entre servicos.

## 10.2 Comando de Operacao

```bash
docker compose up --build
```

Base documental:

- https://docs.docker.com/reference/cli/docker/compose/up/

## 10.3 Healthchecks

### API

- Expor `/health`.
- No runtime atual, o endpoint de health e suficiente para readiness da Compose local.

### Web

Checagem HTTP simples na raiz, com fallback SPA e proxy `/api`.

## 10.4 Estado Operacional Atual

No estado local validado ate a Fase 11:

- `trainer` executa o gate de treino inicial e encerra com sucesso quando o artefato esperado existe;
- `api` sobe depois de `trainer` com `DATABASE_URL` apontando para `storage/ecovida.db`;
- `web` serve a SPA por Nginx e encaminha `/api` para `api:8000`;
- o primeiro boot pode ser demorado por causa da instalacao das dependencias de ML.

## 11. Testes e Validacao

## 11.1 Requisito Obrigatorio

Toda entrega deve incluir teste e validacao junto com relatorio do que foi feito.

Nada deve ser marcado como validado sem evidencias rastreaveis de:

- teste unitario;
- teste de integracao;
- teste E2E aplicavel;
- relatorio da fase correspondente.

## 11.2 Niveis de Teste Esperados

### Backend

- unitarios de auth;
- unitarios de servicos;
- integracao de rotas;
- validacao de persistencia;
- smoke tests de health e login.

### Frontend

- testes de componentes e estados criticos;
- fluxo de login;
- fluxo de onboarding;
- fluxo de criacao de analise;
- fluxo de historico.

### Stack

- smoke test com Compose;
- validacao de ordem de boot;
- validacao do treino inicial;
- gate consolidado via `scripts/run_quality_gate.py`;
- validacao documental final via `scripts/validate_phase11_docs.py`.
- validacao de migracoes;
- validacao de upload autenticado.

## 11.2.1 Regra por Tipo de Mudanca

### Mudanca de Regra de Negocio

Exige unitario + integracao.

### Mudanca de Endpoint

Exige unitario + integracao.

### Mudanca de Fluxo de Usuario

Exige unitario + integracao + E2E.

### Mudanca de Infra/Compose/Bootstrap

Exige smoke test + integracao pertinente + relatorio operacional.

## 11.3 Relatorio de Validacao

Cada entrega deve informar:

- testes executados;
- resultado de cada grupo;
- validacoes manuais;
- evidencias principais;
- riscos remanescentes;
- itens nao validados.

Template operacional recomendado:

- fase;
- objetivo;
- arquivos criados/alterados;
- dependencias introduzidas;
- testes unitarios executados;
- testes de integracao executados;
- testes E2E executados;
- comandos usados;
- resultado;
- evidencias;
- gaps conhecidos;
- decisao final de aceite.

## 12. Validacao Documental

O projeto deve possuir um script automatizado que:

- verifique a existencia dos documentos obrigatorios;
- confirme a presenca dos temas exigidos;
- falhe se os documentos perderem secoes essenciais.

## 13. Riscos Tecnicos

### 13.1 Tempo de boot

Treino automatico no primeiro boot aumenta significativamente o tempo de subida.

### 13.2 Dominio de classes

A taxonomia ja foi redefinida em `papel`, `plastico`, `vidro`, `metal` e `lixo_geral`.

### 13.3 Complexidade de sessao

Refresh token persistido exige politica clara de revogacao e expiracao.

### 13.4 Artefatos grandes

Imagens anotadas e PDFs podem aumentar consumo de disco.

## 14. Decisoes de Engenharia Recomendadas

1. Adotar JWT com refresh token persistido, nao apenas token efemero.
2. Consolidar um unico frontend oficial e aposentar o frontend simples como runtime.
3. Usar PostgreSQL como persistencia central.
4. Usar volume local para arquivos e artefatos na primeira iteracao.
5. Separar treino em servico one-shot independente da API.
6. Exigir healthchecks e dependencias Compose formais.
7. Exigir testes e relatorio de validacao como parte da definicao de pronto.

## 15. Referencias

### 15.1 Repositorio Atual

- `legacy/flask-web/index.html:10-72`
- `legacy/flask-web/home.html:20-56`
- `legacy/flask-web/upload.html:12-42`
- `legacy/flask-web/telaCadastro.html:10-91`
- `legacy/flask-web/app.py:5-49`
- `legacy/flask-web/database.py:4-18`
- `backend/app/main.py:19-157`
- `backend/app/db/session.py:11-155`
- `backend/app/core/security.py:13-38`
- `backend/migrations/versions/0001_initial_schema.sql:1-62`
- `backend/app/model.py:5-37`
- `backend/app/utils.py:4-72`
- `backend/Dockerfile:1-17`
- `frontend/package.json:1-18`
- `frontend/src/App.jsx:9-45`
- `frontend/src/services/api.js:1-48`
- `frontend/src/components/CameraCapture.jsx:1-100`
- `frontend/frontend-simple/history.html:20-86`
- `frontend/frontend-simple/js/api.js:23-45`
- `data.yaml`
- `datasets/active_dataset.json`
- `datasets/mappings/howa_to_ecovida_material_v1.json`

### 15.2 Referencias Externas Oficiais

- FastAPI JWT: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/
- Docker Compose startup order: https://docs.docker.com/compose/how-tos/startup-order/
- Docker Compose up: https://docs.docker.com/reference/cli/docker/compose/up/
- Ultralytics docs: https://docs.ultralytics.com/
- HOWA dataset: https://www.iuii.ua.es/datasets/howa/index.html
- TACO dataset: https://zenodo.org/records/3354286
- TACO official repository: https://github.com/pedropro/TACO
- ZeroWaste official page: https://ai.bu.edu/zerowaste/
- TrashNet official repository: https://github.com/garythung/trashnet

### 15.3 Referencias Locais Consultadas

- `/home/ynz/Documents/firebase-web/README.md`
- `/home/ynz/Documents/firebase-web/docs/implementation-log.md`
- `/home/ynz/Documents/firebase-web/public/src/main.js`
- `/home/ynz/Documents/firebase-web/tests/json.test.js`
- `/home/ynz/Documents/firebase-web/tests/image.test.js`
- `/home/ynz/Documents/firebase-web/tests/receiptCategory.test.js`
- `/home/ynz/Documents/firebase-web/tests/receiptExtraction.test.js`
- `docs/HOME.md`
- `docs/INDEX.md`
