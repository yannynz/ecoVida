# ecoVida

## Documentacao

Arquivos principais:

- `docs/HOME.md`
- `docs/INDEX.md`
- `docs/FRONTEND_PARTNER_GUIDE.md`
- `docs/PHASE0_DECISIONS.md`
- `docs/DATASET_REMEDIATION.md`
- `docs/TEST_STRATEGY.md`
- `docs/PHASE_REPORT_TEMPLATE.md`
- `PRD.md`
- `SDS.md`
- `IMPLEMENTATION_PLAN.md`

## Validacao

Para validar a cobertura minima da documentacao:

```bash
python3 scripts/validate_docs.py
```

## Execucao local

Backend atual, com bootstrap de migracoes SQLite, auth JWT e inferencia:

- `POST /auth/register`
- `POST /auth/login`
- `POST /auth/refresh`
- `POST /auth/logout`
- `GET /auth/me`
- `GET /users/me/profile`
- `PATCH /users/me/profile`
- `GET /users/me/onboarding`
- `POST /users/me/onboarding/complete`
- `POST /analyses`
- `GET /analyses`
- `GET /analyses/{id}`
- `GET /analyses/{id}/report`
- aliases legados: `POST /cadastro` e `POST /login`
- `GET /health`
- `POST /detect`

```bash
cd backend/app
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

O banco SQLite local da fase 2 e criado automaticamente em `storage/ecovida.db` quando o backend sobe.

Frontend:

```bash
cd frontend
npm run dev
```

Teste unitario isolado da camada de sessao do frontend:

```bash
cd frontend
npm run test:unit
```

## Estado

O projeto atual ainda esta em transicao entre a baseline de demonstracao e a arquitetura alvo descrita nesses documentos.

A Fase 3 ja foi implementada e validada localmente com:

- access token JWT;
- refresh token persistido e revogavel;
- `GET /auth/me` protegido;
- logout com revogacao;
- sessao minima alinhada no frontend.

A Fase 4 tambem ja foi implementada e validada localmente com:

- onboarding de primeiro acesso persistido em `user_onboarding`;
- dashboard autenticado acoplado ao frontend atual;
- consulta e atualizacao de perfil em `/users/me/profile`.

A Fase 6 tambem ja foi implementada e validada localmente com:

- analise autenticada persistida;
- storage de imagem original e anotada;
- historico autenticado em `/analyses`;
- detalhe de analise em `/analyses/{id}`;
- frontend atual consumindo historico persistido em vez de `localStorage` como fonte primaria.

A Fase 7 tambem ja foi implementada e validada localmente com:

- geracao idempotente de relatorio PDF por analise;
- download autenticado em `/analyses/{id}/report`;
- persistencia de artefato em `storage/reports`;
- consumo minimo do download no historico atual do frontend.

A Fase 8 ja tem a trilha minima executada:

- downloads oficiais de `HOWA.zip`, `TACO.zip`, `zerowaste-f-final.zip` e `zerowaste-w.zip` em `datasets/raw/`;
- dataset curado `ecovida-material-v1` materializado em `datasets/processed/ecovida-material-v1`;
- treino inicial controlado gerando `storage/models/ecovida-material-v1/weights/best.pt`.

## Estrutura

Camada documental:

- `docs/HOME.md`: ponto de entrada narrativo
- `docs/INDEX.md`: indice navegavel e mapa do projeto
- `docs/FRONTEND_PARTNER_GUIDE.md`: escopo, responsabilidades e testes do parceiro de frontend
- `docs/PHASE0_DECISIONS.md`: decisoes fechadas de dominio e baseline
- `docs/DATASET_REMEDIATION.md`: auditoria do dataset atual e plano de substituicao/remapeamento
- `datasets/README.md`: contrato ativo do dataset e fontes oficiais escolhidas
- `docs/TEST_STRATEGY.md`: estrategia obrigatoria de testes
- `docs/PHASE_REPORT_TEMPLATE.md`: template de relatorio por fase
- `docs/reports/`: relatorios de execucao por fase
- `PRD.md`: produto alvo
- `SDS.md`: arquitetura e engenharia
- `IMPLEMENTATION_PLAN.md`: execucao faseada
