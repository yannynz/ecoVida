# Phase Report - phase-11

## Fase

`phase-11`

## Objetivo

Documentacao final.

## Escopo Implementado

- alinhamento final de `README.md`, `docs/HOME.md`, `docs/INDEX.md`, `docs/TEST_STRATEGY.md`, `PRD.md`, `SDS.md` e `IMPLEMENTATION_PLAN.md` com o runtime real;
- consolidacao de execucao via Compose, gate de entrega, troubleshooting e estado atual das fases;
- criacao da trilha de validacao estrutural e aceite da fase 11.

## Arquivos Criados

- `scripts/validate_phase11_docs.py`
- `scripts/run_phase11_acceptance.py`
- `tests/backend/integration/test_phase11_docs.py`
- `tests/e2e/test_phase11_acceptance.py`
- `tests/smoke/test_phase11_smoke.py`

## Arquivos Alterados

- `README.md`
- `docs/HOME.md`
- `docs/INDEX.md`
- `docs/TEST_STRATEGY.md`
- `PRD.md`
- `SDS.md`
- `IMPLEMENTATION_PLAN.md`
- `scripts/run_quality_gate.py`
- `docs/reports/phase-11.md`

## Dependencias Introduzidas

- nenhuma dependencia nova de biblioteca;
- a validacao documental final passa a depender formalmente de `scripts/validate_phase11_docs.py`.

## Endpoints Criados ou Alterados

Nao aplicavel diretamente, salvo atualizacao documental de contratos.

## Testes Unitarios Executados

- `python3 scripts/validate_phase11_docs.py`

## Testes de Integracao Executados

- `python3 scripts/run_phase11_acceptance.py`
- `python3 -m unittest tests/backend/integration/test_phase11_docs.py -v`

## Testes E2E Executados

- `python3 -m unittest tests/e2e/test_phase11_acceptance.py -v`

## Smoke Tests Executados

- `python3 -m unittest tests/smoke/test_phase11_smoke.py -v`
- `python3 scripts/run_quality_gate.py`

## Evidencias

- a documentacao principal agora descreve o comando real de subida, a ordem esperada do boot, o comportamento do `trainer` e os artefatos persistidos;
- as contradicoes remanescentes do `PRD.md` e do `SDS.md` com o runtime atual foram removidas;
- a fase ganhou validacao estrutural e aceite automatizado no mesmo padrao das fases anteriores.

## Pendencias

- homologacao final ponta a ponta da Fase 12.

## Riscos Remanescentes

- o primeiro build segue pesado por causa da stack de ML;
- a documentacao esta aceita localmente, mas a demonstracao final ainda depende da rodada formal de homologacao.

## Decisao de Aceite

Aceita localmente.

## Complemento de Apresentacao - 2026-04-27

Contexto:

- o projeto precisava de um material direto para TCC, com roteiro de apresentacao, modo de uso, casos de uso, imagens demonstrativas e referencias;
- tambem era necessario manter imagens de apresentacao fora de `datasets/` para evitar confusao com o dataset bruto e facilitar commit no GitHub.

Correcao aplicada:

- criado `docs/PRESENTATION_GUIDE.md` com roteiro completo de apresentacao, arquitetura, fluxo de uso, casos de uso, limitacoes, testes, imagens recomendadas e referencias;
- criada a pasta `presentation/images/` com imagens leves e versionaveis para demonstracao ao vivo;
- atualizado `docs/INDEX.md` para referenciar o guia de apresentacao;
- atualizado `.gitignore` para manter datasets, runs e artefatos locais fora do Git, liberando apenas `storage/models/ecovida-material-v1/weights/best.pt` como modelo treinado versionavel.

Imagens finais de apresentacao:

- `presentation/images/01-plastico-howa.jpg`: `plastico`;
- `presentation/images/02-metal-lata-amassada-howa.jpg`: `metal`;
- `presentation/images/03-lixo-geral-saco.jpeg`: `lixo_geral`;
- `presentation/images/04-lixo-geral-rua.jpg`: `lixo_geral`;
- `presentation/images/05-negativo-sem-lixo.jpg`: sem deteccao.

Resultado de validacao:

- total: 5 imagens;
- detectadas: 4;
- vazias: 1;
- ilegiveis: 0;
- falhas obrigatorias: 0;
- classes detectadas: `plastico=1`, `metal=1`, `lixo_geral=2`.

Testes executados:

- `python3 -m unittest tests/backend/unit/test_model_service.py -v`;
- `python3 scripts/validate_docs.py`;
- `docker exec ecovida-api-1 python /app/scripts/validate_inference_images.py --images-dir /tmp/presentation-images --must-detect 01-plastico-howa.jpg --must-detect 02-metal-lata-amassada-howa.jpg --must-detect 03-lixo-geral-saco.jpeg --must-detect 04-lixo-geral-rua.jpg --out /app/storage/manual-probes/presentation-images-validation.json`.
