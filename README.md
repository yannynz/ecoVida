# ecoVida

## Documentacao

Arquivos principais:

- `docs/HOME.md`
- `docs/INDEX.md`
- `docs/FRONTEND_PARTNER_GUIDE.md`
- `docs/PHASE0_DECISIONS.md`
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

Backend unificado, com `/login`, `/cadastro`, `/health` e `/detect`:

```bash
cd backend/app
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

O banco SQLite de usuarios e criado automaticamente em `storage/usuarios.db` quando o backend sobe.

Frontend:

```bash
cd frontend
npm run dev
```

## Estado

O projeto atual ainda esta em transicao entre a baseline de demonstracao e a arquitetura alvo descrita nesses documentos.

## Estrutura

Camada documental:

- `docs/HOME.md`: ponto de entrada narrativo
- `docs/INDEX.md`: indice navegavel e mapa do projeto
- `docs/FRONTEND_PARTNER_GUIDE.md`: escopo, responsabilidades e testes do parceiro de frontend
- `docs/PHASE0_DECISIONS.md`: decisoes fechadas de dominio e baseline
- `docs/TEST_STRATEGY.md`: estrategia obrigatoria de testes
- `docs/PHASE_REPORT_TEMPLATE.md`: template de relatorio por fase
- `docs/reports/`: relatorios de execucao por fase
- `PRD.md`: produto alvo
- `SDS.md`: arquitetura e engenharia
- `IMPLEMENTATION_PLAN.md`: execucao faseada
