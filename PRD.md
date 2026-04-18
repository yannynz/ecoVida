# PRD - ECO Vida

## 1. Resumo Executivo

O ECO Vida deve evoluir de uma demonstracao local de inferencia para uma plataforma web completa de identificacao de residuos com autenticacao, area do usuario, historico persistido, relatorios exportaveis, onboarding de primeiro uso e implantacao integral via `docker compose up --build`.

O produto atual ainda nao atende esse objetivo. Hoje existem:

- uma API FastAPI de inferencia (`backend/app/main.py:9-79`);
- um frontend React minimo com captura por camera (`frontend/src/CameraCapture.jsx:3-61`);
- um frontend HTML/JS paralelo com camera, upload, historico local e exportacao PDF (`frontend/frontend-simple/camera.html:24-124`, `frontend/frontend-simple/upload.html:23-91`, `frontend/frontend-simple/history.html:20-86`);
- um dataset YOLO e pesos prontos (`data.yaml:1-35`, `backend/models/best.pt`, `backend/app/yolov8n.pt`).

Este documento redefine o alvo do produto com base no pedido atual do projeto.

## 2. Problema

Usuarios e gestores precisam identificar residuos com rapidez, registrar historico por usuario, gerar relatorios reutilizaveis e operar a plataforma localmente sem setup manual fragmentado.

O problema hoje esta parcialmente resolvido apenas no nivel de inferencia isolada:

- nao existe login;
- nao existe cadastro;
- nao existe persistencia central;
- nao existe area autenticada do usuario;
- nao existe onboarding;
- nao existe orquestracao completa via Compose;
- nao existe treino automatizado no primeiro boot;
- nao existe criterio formal de testes e validacao embutido no fluxo de entrega.

## 3. Objetivo do Produto

### 3.1 Objetivo Geral

Entregar uma plataforma completa e inteligivel para deteccao de residuos em imagens, com experiencia de primeiro uso simples, autenticacao segura baseada em token, historico persistente por usuario, relatorios acessiveis, frontend independente e stack totalmente dockerizada.

### 3.2 Objetivos Especificos

- Registrar e autenticar usuarios com token seguro equivalente a JWT.
- Disponibilizar area autenticada do usuario.
- Persistir analises, imagens derivadas e relatorios por usuario.
- Exibir onboarding/tutorial no primeiro acesso autenticado.
- Subir toda a plataforma com `docker compose up --build`.
- Instalar dependencias automaticamente na primeira subida.
- Treinar o modelo automaticamente na primeira subida quando nao houver artefato treinado.
- Manter o frontend independente, limpo e intuitivo.
- Tornar obrigatorios testes e validacao com relatorio a cada entrega tecnica.
- Padronizar documentacao suficiente para qualquer pessoa assumir o projeto.

## 4. Estado Atual vs Estado Alvo

### 4.1 Estado Atual

- Existe uma baseline de autenticacao simples em Flask/SQLite em `legacy/flask-web/` com login, cadastro e redirecionamento para `home.html`, mas sem JWT, sem area autenticada real e sem segregacao de dados por usuario (`legacy/flask-web/app.py:5-49`, `legacy/flask-web/database.py:4-18`, `legacy/flask-web/index.html:35-72`, `legacy/flask-web/telaCadastro.html:46-91`, `legacy/flask-web/home.html:20-56`).
- Backend sem autenticacao, sem banco e sem historico persistente (`backend/app/main.py:43-79`).
- Frontend React incompleto e sem pipeline real de build (`frontend/package.json:9-12`).
- Frontend simples com historico apenas em `localStorage` (`frontend/frontend-simple/js/api.js:23-45`).
- Exportacao de PDF apenas no navegador e sem vinculo a usuario (`frontend/frontend-simple/history.html:63-85`).
- CORS aberto e sem protecao de sessao (`backend/app/main.py:12-18`).
- Dataset com 30 classes e frontend simples assumindo 4 categorias finais (`data.yaml:1-35`, `frontend/frontend-simple/camera.html:41-47`).

Decisao fechada na Fase 0:

- a taxonomia canonica do reconhecimento passa a ser a taxonomia de 30 classes do dataset;
- agrupamentos de reciclabilidade passam a ser derivados, nao canonicos.

Referencia:

- `docs/PHASE0_DECISIONS.md`

### 4.2 Estado Alvo

- Nova `index` publica centralizando apresentacao, login e registro.
- Nova `home` autenticada equivalente ao dashboard do usuario.
- Backend FastAPI modular com JWT, refresh token, banco PostgreSQL e persistencia de analises.
- Frontend SPA independente com rotas publicas e autenticadas.
- Onboarding simples no primeiro login.
- Historico autenticado com visualizacao, filtros e download de relatorios.
- Pipeline de treino inicial automatizado e reexecucao controlada.
- Stack completa em Compose com healthchecks, dependencias e volumes.
- Testes automatizados e checklist de validacao obrigatorios por feature.
- Nenhuma entrega pode ser considerada valida sem evidencia de testes unitarios, de integracao e E2E aplicaveis ao escopo implementado.

## 5. Personas

### 5.1 Usuario Operacional

Quer tirar ou enviar foto, ver resultado rapidamente, guardar o historico e baixar relatorios.

### 5.2 Usuario Recorrente

Precisa de conta, login, area pessoal, relatorios passados e onboarding somente no primeiro uso.

### 5.3 Avaliador Tecnico / Banca

Precisa subir o sistema com um unico comando, validar arquitetura, autenticacao, persistencia, treino e cobertura documental.

### 5.4 Parceiro de Frontend

Precisa de um escopo claro de interface, contratos de API, obrigacoes de testes e relatorios, sem absorver responsabilidade por banco, treino, backend e infraestrutura total.

## 6. Escopo do Produto Alvo

### 6.1 Dentro do Escopo

- Cadastro com email e senha.
- Login com emissao de access token JWT e refresh token.
- Logout e revogacao logica basica de sessao.
- Tela publica de autenticacao.
- Dashboard autenticado do usuario.
- Captura por camera e upload de imagem.
- Persistencia de analises por usuario.
- Historico com busca, filtro e ordenacao.
- Detalhe de analise com contagens, deteccoes e artefatos visuais.
- Relatorio em PDF vinculado a analise.
- Onboarding simples de primeiro acesso.
- Docker Compose para todos os servicos.
- Treino automatico na primeira subida.
- Validacao documental automatizada.
- Testes tecnicos obrigatorios e relatorio de validacao por entrega.

## 6.3 Divisao de Responsabilidades

### Trilha do Parceiro de Frontend

- nova `index`
- nova `home`
- login/registro na interface
- onboarding
- dashboard
- nova analise no cliente
- historico
- detalhe da analise
- download de relatorios
- testes frontend
- relatorios de fase de frontend

### Trilha Principal do Projeto

- backend FastAPI
- banco e migracoes
- JWT server-side
- persistencia de analises e relatorios
- treino do modelo
- compose
- storage
- validacao integrada da stack
- Relatorio formal por fase com escopo, arquivos alterados, testes executados, evidencias e riscos remanescentes.

### 6.2 Fora do Escopo Inicial

- Login social.
- Multi-tenant.
- Aplicativo mobile nativo.
- Streaming de cameras publicas em tempo real.
- Observabilidade enterprise.
- Re-treinamento continuo agendado automatico.

## 7. Proposta de Valor

### 7.1 Valor de Produto

- Experiencia completa de ponta a ponta, nao apenas uma demo.
- Historico pessoal persistente e rastreavel.
- Setup previsivel e repetivel com Compose.
- Primeiro boot automatizado sem instalacao manual de dependencias.
- Plataforma adequada para apresentacao, evolucao e futura operacao.

### 7.2 Valor Tecnico

- Arquitetura padronizada.
- Documentacao coerente com o codigo.
- Testes e validacao exigidos como parte da entrega.
- Menor risco de abandono por falta de contexto.

## 8. Jornadas Principais

### 8.1 Jornada A - Primeiro Uso

1. Usuario abre a plataforma.
2. Usuario entra pela nova `index` publica.
2. Usuario cria conta.
3. Usuario faz login.
4. Sistema detecta primeiro acesso.
5. Sistema exibe onboarding curto com:
   - como enviar imagem;
   - como tirar foto;
   - onde ver historico;
   - onde baixar relatorios.
6. Usuario conclui onboarding.
7. Dashboard passa a ser a tela principal nos proximos acessos.

### 8.1.1 Papel da Nova Index

A nova `index` deve substituir a combinacao atual de `legacy/flask-web/index.html` e `legacy/flask-web/telaCadastro.html`, consolidando:

- contexto do produto;
- login;
- registro;
- redirecionamento inteligente para onboarding ou dashboard.

Referencias de baseline:

- `legacy/flask-web/index.html:10-72`
- `legacy/flask-web/telaCadastro.html:10-91`

### 8.1.2 Papel da Nova Home

A nova `home` deve substituir a `legacy/flask-web/home.html` atual e virar a area principal do usuario autenticado.

Ela deve existir porque:

- o usuario precisa de um ponto central apos login;
- o onboarding precisa de ponto de retorno;
- analises, historico e relatorios precisam estar agrupados de forma clara.

Referencia de baseline:

- `legacy/flask-web/home.html:20-56`

### 8.2 Jornada B - Login Recorrente

1. Usuario informa credenciais.
2. Backend valida senha com hash seguro.
3. Backend emite access token JWT e refresh token.
4. Frontend armazena sessao conforme politica definida.
5. Usuario entra na area autenticada.

### 8.3 Jornada C - Nova Analise

1. Usuario escolhe camera ou upload.
2. Frontend envia imagem autenticada ao backend.
3. Backend executa inferencia.
4. Backend persiste analise, contagens, deteccoes e artefatos.
5. Backend gera relatorio associado.
6. Frontend redireciona para a pagina de resultado.

### 8.4 Jornada D - Historico e Relatorios

1. Usuario acessa sua area.
2. Frontend lista historico paginado.
3. Usuario abre uma analise.
4. Usuario visualiza imagem anotada, classes detectadas e metadados.
5. Usuario baixa relatorio PDF.

## 9. Requisitos Funcionais

### RF-01 - Cadastro

O sistema deve permitir cadastro por email e senha com validacao de formato e politica minima de senha.

### RF-02 - Login JWT

O sistema deve autenticar usuarios e emitir access token JWT e refresh token, em linha com o fluxo recomendado pela documentacao do FastAPI para OAuth2 Password Flow com Bearer JWT.

Referencia externa: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/

### RF-03 - Area do Usuario

O sistema deve disponibilizar uma area autenticada contendo:

- dados basicos do usuario;
- historico de analises;
- acesso a relatorios;
- status do onboarding.

### RF-03.1 - Nova Home

A nova `home` autenticada deve ser o dashboard principal do usuario e substituir a navegacao parcial hoje espalhada entre `legacy/flask-web/home.html`, `legacy/flask-web/upload.html` e historicos locais.

### RF-03.2 - Nova Index

A nova `index` deve ser a landing page e a porta de autenticacao do sistema, substituindo o login estatico atual.

### RF-04 - Onboarding de Primeiro Uso

O sistema deve mostrar tutorial curto e simples apenas no primeiro acesso autenticado, com opcao de concluir e nao exibir novamente.

### RF-05 - Analise de Imagem

O sistema deve permitir envio de imagem por upload e camera.

Base atual de inferencia: `backend/app/main.py:43-72`, `frontend/src/CameraCapture.jsx:22-44`, `frontend/frontend-simple/upload.html:73-83`.

### RF-06 - Persistencia de Analise

Cada analise deve ser armazenada com:

- `user_id`;
- data e hora;
- imagem original ou referencia a ela;
- imagem anotada ou referencia a ela;
- contagens;
- deteccoes;
- relatorio associado;
- status da execucao.

### RF-07 - Historico por Usuario

O sistema deve listar somente analises do usuario autenticado, com filtros por periodo e status.

### RF-08 - Relatorios

O sistema deve gerar relatorio por analise, acessivel posteriormente no historico.

### RF-08.1 - Endpoints de Comunicacao

O produto alvo deve expor pelo menos os seguintes endpoints, porque cada um atende uma etapa distinta da jornada:

- `POST /auth/register`
  - o que passa: nome opcional, email, senha;
  - quando passa: criacao de conta;
  - por que passa: criar identidade persistente.
- `POST /auth/login`
  - o que passa: credenciais;
  - quando passa: autenticacao inicial;
  - por que passa: emitir sessao segura.
- `POST /auth/refresh`
  - o que passa: refresh token;
  - quando passa: expiracao do access token;
  - por que passa: renovar sessao sem novo login.
- `GET /auth/me`
  - o que passa: bearer token;
  - quando passa: carregamento da area autenticada;
  - por que passa: identificar usuario e estado de onboarding.
- `GET /users/me/onboarding`
  - o que passa: bearer token;
  - quando passa: apos login;
  - por que passa: decidir se exibe tutorial.
- `POST /users/me/onboarding/complete`
  - o que passa: bearer token e marcador de conclusao;
  - quando passa: fim do tutorial;
  - por que passa: nao repetir onboarding.
- `POST /analyses`
  - o que passa: imagem e metadados;
  - quando passa: nova analise;
  - por que passa: disparar inferencia e persistencia.
- `GET /analyses`
  - o que passa: bearer token e filtros opcionais;
  - quando passa: carregamento do historico;
  - por que passa: listar analises do usuario.
- `GET /analyses/{analysis_id}`
  - o que passa: bearer token e id;
  - quando passa: abertura do detalhe;
  - por que passa: recuperar o resultado completo.
- `GET /analyses/{analysis_id}/report`
  - o que passa: bearer token e id;
  - quando passa: download do relatorio;
  - por que passa: entregar o artefato persistido.

### RF-09 - Deploy Unico com Compose

O sistema deve subir integralmente com `docker compose up --build`.

Referencia externa: https://docs.docker.com/reference/cli/docker/compose/up/

### RF-10 - Treino Automatico Inicial

No primeiro boot sem artefato treinado, o stack deve executar treino automaticamente antes da API de inferencia ficar disponivel.

Referencia externa: https://docs.ultralytics.com/

### RF-11 - Dependencias Instaladas Automaticamente

Toda dependencia necessaria deve ser resolvida no build das imagens e na execucao dos servicos de inicializacao.

### RF-12 - Validacao Documental

O projeto deve incluir script de verificacao automatica para validar a completude minima da documentacao.

### RF-13 - Entrega com Testes e Relatorio de Validacao

Toda implementacao futura deve deixar explicito:

- quais testes foram executados;
- quais validacoes manuais foram feitas;
- quais pendencias permaneceram;
- qual foi o relatorio final da entrega.

### RF-13.1 - Regra de Validacao Minima

Nada pode ser descrito como implementado e validado sem:

- teste unitario para a logica nova ou alterada;
- teste de integracao para contratos HTTP, persistencia ou integracoes relevantes;
- teste E2E para os fluxos de usuario impactados quando houver interface/fluxo completo envolvido;
- registro do resultado no relatorio da fase.

## 10. Requisitos Nao Funcionais

### RNF-01 - Clareza de Uso

O frontend deve ser limpo, intuitivo e independente do frontend legado.

### RNF-02 - Seguranca Basica

- senhas com hash seguro;
- JWT assinado;
- rotas protegidas;
- segregacao por usuario;
- CORS restrito por ambiente.

### RNF-03 - Reprodutibilidade

O sistema deve ser reproduzivel integralmente via Compose em ambiente limpo.

### RNF-04 - Observabilidade Minima

Os servicos devem expor healthchecks e logs suficientes para diagnostico do boot.

Referencia externa: https://docs.docker.com/compose/how-tos/startup-order/

### RNF-05 - Testabilidade

Arquitetura e codigo devem facilitar testes unitarios, integracao e smoke tests do stack.

## 11. Requisitos de Implantacao

### 11.1 Comando de Subida

O comando de referencia deve ser:

```bash
docker compose up --build
```

### 11.2 Servicos Minimos Esperados

- `db`
- `trainer`
- `api`
- `web`

Opcionalmente:

- `migrate`
- `nginx`
- `worker`

### 11.3 Regras de Inicializacao

- `db` deve ficar saudavel antes de servicos dependentes.
- `trainer` deve concluir com sucesso antes da API de inferencia definitiva.
- `api` deve depender de `db` saudavel e de `trainer` concluido com sucesso.

Referencia externa: https://docs.docker.com/compose/how-tos/startup-order/

## 12. Requisitos de Dados

### 12.1 Entidades de Produto

- Usuario
- Sessao ou refresh token
- Estado da home/dashboard
- Analise
- Relatorio
- Estado de onboarding
- Artefato de modelo

### 12.2 Regra de Dominio Crtica

A taxonomia de classes do modelo e a taxonomia exibida ao usuario precisam ser unificadas. Hoje ha desalinhamento entre `data.yaml:1-35` e a UX do frontend simples (`frontend/frontend-simple/camera.html:41-47`).

Decisao atual:

- classes do modelo = fonte primaria de verdade;
- categorias agregadas = camada secundaria futura.

## 13. Riscos e Restricoes

- Treino automatico no primeiro boot pode demorar bastante.
- O dataset atual usa 30 classes, enquanto a UX atual assume 4 categorias.
- O frontend React atual nao esta pronto para ser o frontend oficial.
- O Dockerfile atual do backend nao representa a stack futura completa (`backend/Dockerfile:1-17`).
- Historico atual em `localStorage` nao serve como base final de persistencia (`frontend/frontend-simple/js/api.js:23-45`).

## 14. Criterios de Aceite do Produto Alvo

O incremento principal sera considerado pronto quando:

1. Um usuario consegue se cadastrar e fazer login.
2. O sistema exibe onboarding somente no primeiro acesso.
3. O usuario consegue criar uma analise autenticada.
4. A analise fica persistida e aparece no historico do usuario.
5. O usuario consegue abrir e baixar o relatorio da analise.
6. Todo o stack sobe com `docker compose up --build`.
7. Em ambiente limpo, o primeiro boot instala dependencias e dispara o treino quando necessario.
8. A entrega inclui testes executados e relatorio de validacao.
9. A documentacao passa no script de validacao.

## 15. Referencias

### 15.1 Referencias do Repositorio Atual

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
- `frontend/src/App.jsx:4-10`
- `frontend/src/CameraCapture.jsx:3-61`
- `frontend/frontend-simple/camera.html:24-124`
- `frontend/frontend-simple/upload.html:23-91`
- `frontend/frontend-simple/history.html:20-86`
- `frontend/frontend-simple/js/api.js:7-45`
- `data.yaml:1-35`

### 15.2 Referencias Externas Oficiais

- FastAPI JWT: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/
- Docker Compose startup order: https://docs.docker.com/compose/how-tos/startup-order/
- Docker Compose up: https://docs.docker.com/reference/cli/docker/compose/up/
- Ultralytics YOLO docs: https://docs.ultralytics.com/

### 15.3 Referencia Local Consultada

- `/home/ynz/Documents/firebase-web/README.md`
- `/home/ynz/Documents/firebase-web/docs/implementation-log.md`
- `/home/ynz/Documents/firebase-web/public/src/main.js`
- `/home/ynz/Documents/firebase-web/tests/*.test.js`
- `docs/HOME.md`
- `docs/INDEX.md`
