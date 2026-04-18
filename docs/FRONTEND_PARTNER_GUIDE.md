# FRONTEND PARTNER GUIDE - ECO Vida

## Objetivo

Este documento define, de forma clara e simples, o que o parceiro responsavel pelo frontend deve fazer, como deve fazer, por que deve fazer e onde isso deve ser implementado.

## Escopo do Parceiro de Frontend

O parceiro de frontend fica responsavel por toda a camada de interface do produto alvo.

Isso inclui:

- nova `index` publica;
- nova `home` autenticada;
- fluxo de login;
- fluxo de registro;
- onboarding de primeiro uso;
- dashboard do usuario;
- tela de nova analise;
- historico;
- detalhe da analise;
- download de relatorios;
- perfil do usuario;
- dockerizacao do frontend;
- testes do frontend;
- relatorios de fase do frontend.

Nao fica sob responsabilidade principal do parceiro:

- modelagem de banco;
- autenticacao backend;
- servico de inferencia;
- treino do modelo;
- compose da stack como um todo;
- migracoes;
- storage backend;
- geracao backend dos relatorios.

## O Que Construir

### 1. Nova Index Publica

Responsabilidades:

- apresentar a plataforma;
- concentrar login e registro;
- encaminhar o usuario para onboarding ou dashboard.

Arquivos-alvo:

- `frontend/src/pages/LandingPage.jsx`
- `frontend/src/pages/LoginPage.jsx`
- `frontend/src/pages/RegisterPage.jsx`

## 2. Nova Home Autenticada

Responsabilidades:

- funcionar como dashboard principal;
- resumir atividade recente;
- apontar para nova analise, historico, relatorios e perfil;
- respeitar o estado de onboarding.

Arquivos-alvo:

- `frontend/src/pages/DashboardPage.jsx`
- `frontend/src/pages/ProfilePage.jsx`

## 3. Fluxo de Onboarding

Responsabilidades:

- mostrar tutorial curto no primeiro acesso;
- persistir a conclusao via API;
- nao reapresentar apos conclusao.

Arquivos-alvo:

- `frontend/src/pages/OnboardingPage.jsx`

## 4. Fluxo de Analise

Responsabilidades:

- permitir camera ou upload;
- enviar imagem autenticada;
- exibir status de processamento;
- abrir o detalhe apos criacao.

Arquivos-alvo:

- `frontend/src/pages/AnalyzePage.jsx`
- `frontend/src/pages/AnalysisDetailsPage.jsx`
- `frontend/src/services/analyses.js`

## 5. Historico e Relatorios

Responsabilidades:

- listar analises do usuario;
- abrir detalhe;
- baixar relatorio PDF.

Arquivos-alvo:

- `frontend/src/pages/HistoryPage.jsx`
- `frontend/src/services/reports.js`

## Como Fazer

## 1. Estrutura Esperada

```text
frontend/
├── Dockerfile
├── package.json
├── public/
└── src/
    ├── main.jsx
    ├── app/
    │   ├── router.jsx
    │   └── providers.jsx
    ├── pages/
    │   ├── LandingPage.jsx
    │   ├── LoginPage.jsx
    │   ├── RegisterPage.jsx
    │   ├── OnboardingPage.jsx
    │   ├── DashboardPage.jsx
    │   ├── AnalyzePage.jsx
    │   ├── HistoryPage.jsx
    │   ├── AnalysisDetailsPage.jsx
    │   └── ProfilePage.jsx
    ├── components/
    ├── services/
    │   ├── http.js
    │   ├── auth.js
    │   ├── analyses.js
    │   └── reports.js
    ├── hooks/
    ├── domain/
    └── utils/
```

## 2. Regras de Implementacao

- nao hardcodar URL de API em componentes;
- centralizar acesso HTTP em `frontend/src/services/`;
- separar pagina, componente, servico e utilitario;
- manter interface limpa e intuitiva;
- tratar estados de loading, erro e vazio;
- proteger rotas autenticadas;
- armazenar sessao conforme contrato definido com o backend;
- nao acoplar a UI a estruturas antigas de `legacy/flask-web/` ou `frontend/frontend-simple/`.

## 3. Contratos que o Frontend Deve Consumir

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

## 4. Quando Chamar Cada Endpoint

### Na nova index

- `POST /auth/register`: ao submeter cadastro
- `POST /auth/login`: ao submeter login
- `GET /auth/me`: apos login ou restauracao de sessao

### Na nova home

- `GET /users/me/onboarding`: ao carregar a area autenticada
- `GET /analyses`: ao carregar resumo e historico

### No onboarding

- `POST /users/me/onboarding/complete`: ao concluir o tutorial

### Na nova analise

- `POST /analyses`: ao enviar imagem
- `GET /analyses/{analysis_id}`: ao abrir o detalhe

### Nos relatorios

- `GET /analyses/{analysis_id}/report`: ao baixar PDF

## Por Que Cada Parte Existe

- `LandingPage`: centraliza a entrada publica.
- `LoginPage` e `RegisterPage`: isolam autenticacao e validacao de formularios.
- `OnboardingPage`: reduz friccao do primeiro uso.
- `DashboardPage`: vira a nova home real do usuario.
- `AnalyzePage`: concentra o caso principal de uso do produto.
- `HistoryPage`: garante rastreabilidade do usuario.
- `AnalysisDetailsPage`: detalha resultado e artefatos.
- `services/http.js`: evita espalhar cliente HTTP na UI.
- `services/auth.js`: concentra sessao e renovacao de token.
- `services/analyses.js`: concentra contratos de analise.
- `services/reports.js`: concentra download de relatorios.

## Onde Trabalhar

Trabalhar prioritariamente em:

- `frontend/src/`
- `frontend/package.json`
- `frontend/Dockerfile`

Usar apenas como referencia:

- `frontend/src/CameraCapture.jsx`
- `frontend/frontend-simple/*`
- `legacy/flask-web/*`

## Dependencias Esperadas

Minimo esperado:

- React
- React DOM
- roteamento SPA
- cliente HTTP
- ferramental de build
- ferramental de testes

## Testes Obrigatorios do Parceiro

Nada do frontend deve ser considerado pronto sem:

- teste unitario;
- teste de integracao;
- teste E2E aplicavel;
- registro no relatorio da fase.

### Unitarios

Cobrir:

- paginas;
- componentes;
- hooks;
- services;
- estados de loading/erro;
- guards de autenticacao.

### Integracao

Cobrir:

- login e redirecionamento;
- onboarding;
- nova analise;
- historico;
- detalhe;
- download de relatorio com contrato controlado.

### E2E

Cobrir:

- registro;
- login;
- onboarding;
- dashboard;
- analise;
- historico;
- download de relatorio.

## Relatorios Obrigatorios do Parceiro

O parceiro deve preencher, conforme avancar:

- `docs/reports/phase-04.md`
- `docs/reports/phase-05.md`
- `docs/reports/phase-06.md`
- `docs/reports/phase-07.md`
- `docs/reports/phase-09.md`
- `docs/reports/phase-10.md`
- `docs/reports/phase-11.md`
- `docs/reports/phase-12.md`

Sempre registrando:

- arquivos criados/alterados;
- endpoints consumidos;
- testes unitarios executados;
- testes de integracao executados;
- testes E2E executados;
- evidencias;
- pendencias;
- riscos remanescentes.

## Integracao com o Resto do Projeto

Enquanto o parceiro cuida do frontend, a outra trilha do projeto cobre:

- backend;
- banco;
- auth server-side;
- persistencia;
- treino;
- compose;
- storage;
- validacao operacional.

O alinhamento entre as duas trilhas deve ocorrer pelos contratos documentados em:

- `PRD.md`
- `SDS.md`
- `IMPLEMENTATION_PLAN.md`
- `docs/TEST_STRATEGY.md`
