# TEST STRATEGY - ECO Vida

## Objetivo

Definir como testar de fato cada camada do projeto.

## Regra Geral

Nada pode ser considerado implementado e validado sem evidencias compatíveis com o tipo de mudança:

- unitario;
- integracao;
- E2E;
- smoke, quando houver impacto operacional.

## Testes Unitarios

Aplicar quando a mudança introduzir ou alterar:

- regras de negocio;
- normalizadores;
- validadores;
- services;
- helpers;
- composicao de payloads;
- clientes HTTP encapsulados;
- componentes de interface com estados isolados.

## Testes de Integracao

Aplicar quando a mudança introduzir ou alterar:

- endpoints;
- integracao com banco;
- integracao com storage;
- integracao de frontend com backend mockado/controlado;
- geracao de relatorio;
- migracoes e bootstrap de dados.

## Testes E2E

Aplicar quando a mudança introduzir ou alterar fluxo navegavel do usuario:

- registro;
- login;
- onboarding;
- dashboard;
- nova analise;
- historico;
- detalhe;
- download de relatorio.

## Smoke Tests

Aplicar quando a mudança alterar:

- Compose;
- bootstrap;
- migracoes;
- readiness;
- gating do treino;
- Dockerfiles.

## Suite Minima por Marco

### Auth

- unitario: hash e JWT
- integracao: `/auth/*`
- E2E: registro/login/logout

### Onboarding

- unitario: service de onboarding
- integracao: endpoints de onboarding
- E2E: primeiro acesso

### Analise

- unitario: services e mapeamentos
- integracao: `/analyses`
- E2E: upload/camera -> resultado

### Relatorios

- unitario: service de report
- integracao: download autenticado
- E2E: baixar PDF

### Compose / Treino

- smoke: boot completo
- integracao operacional: readiness, migracao, gating do treino

## Evidencia Minima

Toda fase deve registrar:

- comando executado;
- resultado;
- escopo coberto;
- falhas encontradas;
- decisao final.

## Gate Consolidado

O comando padrao de entrega para validacao consolidada local e:

```bash
python3 scripts/run_quality_gate.py
```

Quando a rodada exigir smoke operacional da stack completa, o gate pode ser planejado com:

```bash
python3 scripts/run_quality_gate.py --plan
python3 scripts/run_quality_gate.py --with-compose-smoke
```

## Validacao Documental Final

Para rodadas que alterem README, PRD, SDS, plano de execucao ou navegacao documental, executar tambem:

```bash
python3 scripts/validate_phase11_docs.py
python3 scripts/run_phase11_acceptance.py
```

## Homologacao Final

Para a rodada final de demonstracao ponta a ponta sobre a stack Compose real, executar:

```bash
docker compose up -d --build
python3 scripts/run_phase12_live_homologation.py create --state-file /tmp/ecovida-phase12-state.json
docker compose down
docker compose up -d
python3 scripts/run_phase12_live_homologation.py verify --state-file /tmp/ecovida-phase12-state.json
docker compose down
python3 scripts/validate_phase12_homologation.py
python3 scripts/run_phase12_acceptance.py
```
