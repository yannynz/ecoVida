# HOME - Documentacao ECO Vida

## Objetivo

Esta e a porta de entrada da documentacao do projeto. Ela resume:

- o que o projeto e hoje;
- para onde ele deve evoluir;
- quais documentos consultar em seguida;
- como navegar pela base documental.

## O Projeto Hoje

O repositorio possui tres camadas principais em paralelo:

- uma baseline web estatica/Flask em `legacy/flask-web/` com `index.html`, `home.html`, `telaCadastro.html`, `upload.html`, `app.py`, `database.py` e `usuarios.db`;
- um backend FastAPI em `backend/app/*`, hoje com inferencia, migracoes SQLite, JWT, refresh token e `auth/me`;
- dois frontends em `frontend/`, sendo um React/Vite em evolucao e um HTML/JS de referencia.

Referencias:

- `legacy/flask-web/index.html:1-75`
- `legacy/flask-web/home.html:1-59`
- `legacy/flask-web/telaCadastro.html:1-95`
- `legacy/flask-web/upload.html:1-45`
- `legacy/flask-web/app.py:1-52`
- `legacy/flask-web/database.py:1-20`
- `backend/app/main.py:35-192`
- `backend/app/db/session.py:11-155`
- `backend/app/services/auth_service.py:75-283`
- `backend/migrations/versions/0001_initial_schema.sql:1-62`
- `frontend/src/CameraCapture.jsx:3-61`
- `frontend/frontend-simple/camera.html:24-124`

## O Projeto Alvo

O alvo definido na documentacao e uma plataforma unificada com:

- login e registro com JWT;
- area autenticada do usuario;
- onboarding de primeiro uso;
- historico persistido com relatorios;
- frontend oficial independente;
- stack completa via `docker compose up --build`;
- treino inicial automatico do modelo;
- testes e relatorio de validacao obrigatorios.

Neste momento, o projeto passa a ter duas trilhas de execucao:

- trilha frontend, a cargo do parceiro;
- trilha backend/dados/infra/treino, a cargo desta trilha principal.

Estado atual da execucao:

- Fase 2 concluida e validada;
- Fase 3 concluida e validada no backend e na sessao minima do frontend;
- Fase 4 concluida e validada com onboarding, dashboard e perfil;
- Fase 6 concluida e validada com analise persistida e historico autenticado;
- Fase 7 concluida e validada com relatorio PDF autenticado por analise;
- Fase 8 concluida e validada com dataset materializado e treino inicial controlado;
- Compose total e homologacao operacional seguem para fases posteriores.

Referencias:

- `PRD.md`
- `SDS.md`
- `IMPLEMENTATION_PLAN.md`
- `docs/PHASE0_DECISIONS.md`
- `docs/DATASET_REMEDIATION.md`

## Navegacao Recomendada

1. Leia `docs/INDEX.md` para ver o mapa completo do repositorio e da documentacao.
2. Leia `PRD.md` para entender o produto alvo.
3. Leia `SDS.md` para entender a arquitetura alvo e a baseline atual.
4. Leia `IMPLEMENTATION_PLAN.md` para ver a ordem exata de implementacao.
5. Leia `docs/PHASE0_DECISIONS.md` para as decisoes ja fechadas e revisadas de dominio.
6. Leia `docs/DATASET_REMEDIATION.md` e `datasets/README.md` para entender a troca do dataset incorreto pelo contrato `ecovida-material-v1`.
7. Leia `docs/FRONTEND_PARTNER_GUIDE.md` para o escopo operacional do parceiro de frontend.

## Estado da Home e da Index

### Baseline Atual

- `legacy/flask-web/index.html` e uma tela de login que conversa com o backend Flask em `http://127.0.0.1:5000/login` (`legacy/flask-web/index.html:49-58`).
- `legacy/flask-web/telaCadastro.html` chama `http://127.0.0.1:5000/cadastro` (`legacy/flask-web/telaCadastro.html:74-80`).
- `legacy/flask-web/home.html` e uma home simples com botoes de upload e historico, mas sem fluxo completo de historico real (`legacy/flask-web/home.html:23-43`).

### Direcao Alvo

- a nova `index` publica deve ser a porta de autenticacao e apresentacao do produto;
- a nova `home` autenticada deve equivaler ao dashboard do usuario;
- ambas precisam ser absorvidas pelo frontend oficial, nao mantidas como paginas soltas na raiz.

## Validacao

Para verificar a integridade minima da documentacao:

```bash
python3 scripts/validate_docs.py
```

## Risco Principal Atual

O maior risco funcional do repositorio hoje saiu do dominio do dataset e entrou no fechamento operacional do produto: analises persistidas e relatorios PDF autenticados ja existem, mas Compose integral, stack completa de boot e homologacao final ainda dependem das fases seguintes. A trilha desta decisao esta em `docs/DATASET_REMEDIATION.md`, `datasets/README.md` e `IMPLEMENTATION_PLAN.md`.
