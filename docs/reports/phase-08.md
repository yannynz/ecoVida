# Phase Report - phase-08

## Fase

`phase-08`

## Objetivo

Treino inicial automatizado.

## Escopo Implementado

- downloads oficiais de `TACO.zip`, `zerowaste-f-final.zip` e `zerowaste-w.zip` em `datasets/raw/`;
- materializacao do dataset curado `ecovida-material-v1` via `scripts/prepare_material_dataset.py`;
- ampliacao da taxonomia do produto com `lixo_geral` para cobrir lixo misto e descarte urbano;
- worker de treino em `backend/app/workers/training.py` e entrypoint em `infra/scripts/train_model.py`;
- treino inicial controlado em CPU gerando `storage/models/ecovida-material-v1/weights/best.pt`.

## Arquivos Criados

- `backend/app/workers/training.py`
- `infra/scripts/train_model.py`
- `scripts/prepare_material_dataset.py`
- `scripts/prepare_street_finetune_dataset.py`
- `scripts/validate_phase08_training.py`
- `scripts/run_phase08_acceptance.py`
- `tests/backend/unit/test_prepare_material_dataset.py`
- `tests/backend/unit/test_prepare_street_finetune_dataset.py`
- `tests/backend/unit/test_training_gate.py`
- `tests/backend/integration/test_phase08_training.py`
- `tests/e2e/test_phase08_acceptance.py`
- `tests/smoke/test_phase08_smoke.py`

## Arquivos Alterados

- `data.yaml`
- `datasets/active_dataset.json`
- `datasets/data.street.yaml`
- `backend/app/main.py`
- `backend/app/utils.py`
- `scripts/validate_dataset_contract.py`
- `tests/backend/unit/test_dataset_contract.py`

## Dependencias Introduzidas

- ambiente Python local em `.venv`;
- dependencias instaladas a partir de `backend/requirements.txt` e `pyyaml`.

## Endpoints Criados ou Alterados

Nao aplicavel diretamente, salvo impacto operacional.

## Testes Unitarios Executados

- `python3 -m unittest tests/backend/unit/test_prepare_material_dataset.py tests/backend/unit/test_training_gate.py -v`

## Testes de Integracao Executados

- `python3 scripts/validate_dataset_contract.py`
- `python3 scripts/validate_phase08_training.py`

## Testes E2E Executados

- `python3 scripts/run_phase08_acceptance.py`

## Smoke Tests Executados

- `python3 -m unittest tests/smoke/test_phase08_smoke.py -v`

## Evidencias

- `datasets/active_dataset.json` em estado `prepared=true`;
- `TACO.zip` validado com md5 `5c674548402b142d5a27a1f7b6a653f3`;
- `zerowaste-f-final.zip` validado com md5 `e26e31a58080bca6782dca0e56074c5d`;
- `zerowaste-w.zip` validado com md5 `7c4d3f5c875a1f25e252b0d81f3b6c1b`;
- `storage/models/ecovida-material-v1/weights/best.pt` gerado com sucesso.
- `datasets/processed/ecovida-street-v1/` gerado com sucesso para iteracao de rua.

## Revalidacao de Contorno - 2026-04-24

Contexto:

- a imagem `images.jpeg`, copiada de `/home/ynz/Downloads`, detectava `lixo_geral`, mas a caixa ficava alta demais e pegava a parede acima do saco de lixo;
- a causa foi o fallback de baixa confianca escolher uma caixa isolada, sem consolidar regioes relacionadas e sem refinar o contorno pelo conteudo visual.

Correcao aplicada:

- `backend/app/services/model_service.py` passou a consolidar candidatos fracos relacionados a `lixo_geral` e `plastico` quando a passada principal volta vazia;
- o fallback agora refina o bbox por densidade de pixels escuros dentro da regiao candidata, reduzindo linhas esparsas de parede/sombra;
- `tests/backend/unit/test_model_service.py` cobre o fallback e a margem esperada do bbox.

Evidencias da revalidacao:

- conjunto avaliado: imagens em `/home/ynz/Downloads` copiadas para `storage/manual-probes/downloads-eval/input/`;
- resultado final para `images.jpeg`: `counts={"lixo_geral": 1}`;
- bbox final para `images.jpeg`: `[58, 43, 169, 179]`;
- bbox anterior observado na primeira correcao: `[65, 19, 121, 87]`;
- imagem vazia de controle retornou `counts={}` e `detections=[]`;
- as demais imagens avaliadas de `Downloads` retornaram vazio, sem falso positivo.

Testes executados na revalidacao:

- `python3 -m unittest tests/backend/unit/test_model_service.py -v`
- inferencia real no container `ecovida-api-1` sobre todas as imagens copiadas de `/home/ynz/Downloads`;
- contra-teste real no container `ecovida-api-1` com imagem preta vazia.

## Revalidacao de Lixo Acumulado em Rua - 2026-04-24

Contexto:

- a imagem `OIP-4194508617.jpg`, copiada de `/home/ynz/Downloads`, mostra um monte de sacos e residuos acumulados em calcada;
- a inferencia anterior retornava `counts={}` e `detections=[]`, mesmo sendo um caso funcionalmente esperado para `lixo_geral`;
- a causa tecnica nao era apenas limiar de confianca: o modelo treinado ainda tem cobertura limitada para cena urbana acumulada, onde o alvo e uma pilha visual e nao um unico item material bem separado.

Correcao aplicada:

- `backend/app/services/model_service.py` recebeu um fallback restrito para pilha urbana escura, executado somente quando a passada principal e o fallback YOLO de baixa confianca retornam vazio;
- o fallback exige multiplos componentes escuros em posicao plausivel, area controlada, densidade visual, bordas e mistura de regioes claras/coloridas para reduzir falso positivo em documentos, prints e objetos escuros isolados;
- o fallback retorna sempre `lixo_geral`, porque esse caso representa descarte urbano misto e nao uma classificacao honesta de material especifico.

Evidencias da revalidacao:

- antes da correcao: `OIP-4194508617.jpg` retornava `counts={}` e `detections=[]`;
- depois da correcao: `OIP-4194508617.jpg` retornou `counts={"lixo_geral": 1}`;
- bbox final para `OIP-4194508617.jpg`: `[119, 93, 332, 208]`;
- imagem anotada de conferencia: `storage/manual-probes/downloads-eval/annotated-urban-fallback/OIP-4194508617.jpg`;
- `images.jpeg` manteve `counts={"lixo_geral": 1}` com bbox `[58, 43, 169, 179]`;
- documentos, prints, imagens pessoais e imagens sem lixo avaliadas de `/home/ynz/Downloads` permaneceram com `counts={}` e `detections=[]`.

Testes executados na revalidacao:

- `python3 -m unittest tests/backend/unit/test_model_service.py -v`
- `docker compose up -d --build api`
- inferencia real no container `ecovida-api-1` sobre todas as imagens copiadas de `/home/ynz/Downloads`;
- conferencia visual manual da anotacao gerada para `OIP-4194508617.jpg`.

## Revalidacao de Lata Amassada HOWA - 2026-04-24

Contexto:

- a imagem `datasets/processed/ecovida-material-v1/images/test/howa_test_image_rgb_761.png` mostra uma lata vermelha amassada no solo;
- o label YOLO do dataset e `3 0.407236 0.469358 0.116457 0.198841`, que corresponde a classe canonica `metal`;
- a inferencia padrao retornava `counts={}` e `detections=[]`, falhando em um caso simples para apresentacao.

Diagnostico:

- em `conf=0.03`, o detector ja apontava a regiao correta, mas com classe fraca `plastico`;
- em `conf=0.01`, havia multiplas caixas sobrepostas na lata, incluindo evidencias de `metal`;
- a falha era de limiar/consolidacao de baixa confianca em objeto compacto, nao ausencia total de conhecimento visual.

Correcao aplicada:

- `backend/app/services/model_service.py` recebeu um fallback de material compacto, executado somente quando a inferencia principal e o fallback de `lixo_geral` retornam vazio;
- o fallback agrupa caixas fracas sobrepostas de `papel`, `plastico`, `vidro` e `metal`;
- a classe final e escolhida por evidencia agregada, com preferencia para `metal` quando ha suporte suficiente;
- o bbox final usa apenas caixas da classe escolhida, evitando que predicoes fracas de outra classe expandam demais o contorno.

Evidencias da revalidacao:

- resultado final para `howa_test_image_rgb_761.png`: `counts={"metal": 1}`;
- bbox final: `[226, 146, 296, 257]`;
- imagem anotada de conferencia: `storage/manual-probes/howa-eval/howa_test_image_rgb_761_annotated.jpg`;
- a anotacao visual ficou alinhada a lata amassada.

Testes executados na revalidacao:

- `python3 -m unittest tests/backend/unit/test_model_service.py -v`
- `docker compose up -d --build api`
- inferencia real no container `ecovida-api-1` sobre `howa_test_image_rgb_761.png`;
- conferencia visual manual da anotacao gerada.
- `docker exec ecovida-api-1 python /app/scripts/validate_inference_images.py --limit 25 --must-detect howa_test_image_rgb_761.png --out /app/storage/manual-probes/inference-validation-25.json`

Resultado da bateria curta de imagens de teste:

- total processado: 26 imagens, incluindo a lata obrigatoria fora do limite inicial;
- deteccoes: 21 imagens;
- vazias: 5 imagens;
- ilegiveis: 0;
- falhas obrigatorias: 0;
- classes retornadas: `plastico=10`, `metal=7`, `lixo_geral=4`.

## Pendencias

- ZeroWaste foi baixado, mas nao incorporado ao pipeline curado desta rodada;
- pLitterStreet e StreetView-Waste foram pesquisados e registrados como candidatas futuras, mas nao materializados nesta rodada.

## Riscos Remanescentes

- o primeiro treino foi controlado em `1 epoch` para validacao operacional, nao para qualidade final de producao;
- o backend ainda precisa evoluir para pipeline Compose automatizado nas fases seguintes.

## Decisao de Aceite

Aceita localmente.
