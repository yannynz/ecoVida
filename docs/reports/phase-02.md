# Phase Report - phase-02

## Fase

`phase-02`

## Objetivo

Banco de dados e migracoes.

## Escopo Implementado

- criacao da camada de banco da fase 2 com contrato de tabelas e sessao central;
- criacao do runner de migracoes equivalente ao objetivo da fase;
- criacao da migracao inicial com `users`, `refresh_tokens`, `user_onboarding`, `analyses` e `reports`;
- adaptacao do backend atual para cadastrar e autenticar contra a tabela `users`;
- remocao de senha em texto puro no backend atual com hash PBKDF2;
- criacao dos validadores e testes da fase;
- registro documental do risco do dataset e do plano de remediacao.

## Arquivos Criados

- `backend/app/db/contracts.py`
- `backend/app/db/base.py`
- `backend/app/db/session.py`
- `backend/app/db/models/user.py`
- `backend/app/db/models/refresh_token.py`
- `backend/app/db/models/onboarding.py`
- `backend/app/db/models/analysis.py`
- `backend/app/db/models/report.py`
- `backend/app/core/security.py`
- `backend/migrations/versions/0001_initial_schema.sql`
- `scripts/validate_phase02_database.py`
- `scripts/run_phase02_acceptance.py`
- `tests/backend/unit/test_db_models.py`
- `tests/backend/unit/test_db_session.py`
- `tests/backend/unit/test_security_passwords.py`
- `tests/backend/integration/test_phase02_database.py`
- `tests/e2e/test_phase02_acceptance.py`
- `tests/smoke/test_phase02_smoke.py`
- `docs/DATASET_REMEDIATION.md`

## Arquivos Alterados

- `backend/app/main.py`
- `frontend/src/services/api.js`
- `README.md`
- `docs/HOME.md`
- `docs/INDEX.md`
- `docs/PHASE0_DECISIONS.md`
- `PRD.md`
- `SDS.md`
- `IMPLEMENTATION_PLAN.md`
- `scripts/validate_docs.py`

## Dependencias Introduzidas

Nenhuma dependencia externa nova foi introduzida no runtime local desta fase.

O contrato de `DATABASE_URL` ja reconhece PostgreSQL, mas a conexao real via driver fica para a etapa de Compose.

## Endpoints Criados ou Alterados

- `POST /cadastro`: passa a gravar em `users` com `password_hash`.
- `POST /login`: passa a autenticar via `users` e verificacao de hash.
- `GET /health`: mantido.
- `POST /detect`: mantido.

## Testes Unitarios Executados

Comando:

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

Escopo coberto nesta fase:

- `tests/backend/unit/test_db_models.py`
- `tests/backend/unit/test_db_session.py`
- `tests/backend/unit/test_security_passwords.py`

Resultado:

- verde

## Testes de Integracao Executados

Comandos:

```bash
python3 scripts/validate_phase02_database.py
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

Escopo coberto:

- `tests/backend/integration/test_phase02_database.py`

Resultado:

- verde

## Testes E2E Executados

Comandos:

```bash
python3 scripts/run_phase02_acceptance.py
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

Escopo coberto:

- `tests/e2e/test_phase02_acceptance.py`

Resultado:

- verde

## Smoke Tests Executados

Comandos:

```bash
python3 scripts/validate_docs.py
python3 scripts/validate_phase02_database.py
python3 scripts/run_phase02_acceptance.py
```

Escopo coberto:

- `tests/smoke/test_phase02_smoke.py`

Resultado:

- verde

## Evidencias

- saida verde de `python3 scripts/validate_phase02_database.py`
- saida verde de `python3 scripts/run_phase02_acceptance.py`
- saida verde da suite `python3 -m unittest discover -s tests -p 'test_*.py' -v`
- existencia das tabelas `users`, `refresh_tokens`, `user_onboarding`, `analyses` e `reports`
- reexecucao idempotente de migracao confirmada no aceite da fase

## Pendencias

- conexao real com PostgreSQL fica para a etapa de Compose
- JWT, refresh token HTTP e protecao de rotas ficam para a fase 3
- persistencia de analises e relatorios via endpoints ainda fica para fases posteriores
- o dataset ainda precisa ser remediado antes do treino final do produto

## Riscos Remanescentes

- o runtime atual validado da fase 2 ainda e SQLite
- a fase 3 depende da continuidade coerente da tabela `users` e de `refresh_tokens`
- o dataset atual pode induzir um modelo desalinhado se a remediacao nao for executada

## Decisao de Aceite

Aprovado para a Fase 2.

Restricao de aceite:

- a fase fica aceita como fundacao de banco e migracoes;
- ela nao substitui a entrega de PostgreSQL real em Compose;
- ela nao elimina a necessidade de remediacao do dataset antes do treino final.
