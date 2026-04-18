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

O backend atual e um unico modulo FastAPI com duas rotas:

- `/health` (`backend/app/main.py:26-40`);
- `/detect` (`backend/app/main.py:43-79`).

O modelo e carregado no startup do modulo por `Detector(model_path=model_path, conf=0.20)` (`backend/app/main.py:21-24`).

### 2.2 Frontends Atuais

- Frontend React minimo: `frontend/index.html`, `frontend/src/main.jsx`, `frontend/src/App.jsx`, `frontend/src/CameraCapture.jsx`.
- Frontend simples legado/prototipo: `frontend/frontend-simple/*`.

O frontend React ainda nao possui build real, pois `frontend/package.json:9-12` tem script placeholder.

### 2.3 Persistencia Atual

Nao existe persistencia no backend.

O historico atual e apenas local no navegador (`frontend/frontend-simple/js/api.js:23-45`).

### 2.4 Seguranca Atual

- sem autenticacao;
- sem autorizacao;
- sem hash de senha;
- sem tokens;
- CORS permissivo (`backend/app/main.py:12-18`).

### 2.5 Dados e Modelo

- `data.yaml:1-35` declara 30 classes.
- `backend/models/best.pt` e o peso customizado preferencial.
- `backend/app/yolov8n.pt` e o fallback.

Decisao fechada na Fase 0:

- `data.yaml` passa a usar `path: .` para compatibilidade com treino local no repositorio;
- a taxonomia de 30 classes e a taxonomia canonica de inferencia.

Referencia:

- `docs/PHASE0_DECISIONS.md`

## 3. Principais Problemas Tecnicos da Baseline

### 3.1 Produto e codigo estao desalinhados

O PRD anterior passou a listar login e persistencia como se ja existissem, mas isso nao existe no codigo atual.

### 3.2 Duas UIs concorrentes

Ha uma UI legada na raiz, um frontend React incipiente e um frontend HTML/JS mais completo em `frontend/frontend-simple`, sem uma decisao oficial.

### 3.3 Persistencia ausente

Nao ha banco, migracoes nem armazenamento duravel do historico do usuario.

### 3.4 Dominio inconsistente

O dataset aponta 30 classes, enquanto a UX atual simplifica em 4 categorias fixas.

A inconsistencia foi tratada como decisao de fase:

- manter 30 classes como verdade primaria do modelo;
- tratar categorias de reciclabilidade como derivacao futura.

### 3.5 Empacotamento insuficiente

O `backend/Dockerfile:1-17` containeriza apenas a API atual e nao resolve a stack completa pedida.

## 4. Arquitetura Alvo

## 4.1 Visao Geral

Arquitetura alvo proposta:

1. Frontend SPA independente com nova `index` publica e nova `home` autenticada.
2. API FastAPI modular.
3. PostgreSQL para persistencia transacional.
4. Servico de treino one-shot.
5. Volumes compartilhados para artefatos do modelo e arquivos gerados.
6. Docker Compose como orquestrador unico.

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

### `db`

- PostgreSQL
- volume persistente
- healthcheck

### `trainer`

- container one-shot
- instala dependencias e executa treino inicial quando necessario
- grava artefatos em volume compartilhado
- termina com sucesso para liberar a API

### `api`

- FastAPI
- depende de `db` saudavel
- depende de `trainer` concluido com sucesso
- executa migracoes ou depende de servico `migrate`

### `web`

- frontend SPA independente
- build proprio
- comunica com `api`

### `migrate` opcional

- aplica migracoes de banco antes da API

## 4.3 Orquestracao

A dependencia entre servicos deve seguir a capacidade do Compose de aguardar:

- `service_healthy` para banco;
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
- `GET /ready`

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
- `/analyze`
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
- volumes nomeados;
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

### Banco

Usar mecanismo equivalente a `pg_isready`.

### API

Expor `/health` e `/ready`.

### Web

Checagem HTTP simples na porta exposta.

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

A taxonomia atual precisa ser redefinida antes da implementacao final da UX e dos relatorios.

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
- `backend/app/main.py:9-79`
- `backend/app/model.py:5-37`
- `backend/app/utils.py:4-72`
- `backend/Dockerfile:1-17`
- `frontend/package.json:1-13`
- `frontend/src/CameraCapture.jsx:3-61`
- `frontend/frontend-simple/history.html:20-86`
- `frontend/frontend-simple/js/api.js:23-45`
- `data.yaml:1-35`

### 15.2 Referencias Externas Oficiais

- FastAPI JWT: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/
- Docker Compose startup order: https://docs.docker.com/compose/how-tos/startup-order/
- Docker Compose up: https://docs.docker.com/reference/cli/docker/compose/up/
- Ultralytics docs: https://docs.ultralytics.com/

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
