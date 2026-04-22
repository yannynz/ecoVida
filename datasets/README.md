# Datasets - ECO Vida

## Objetivo

Definir o contrato oficial de dados do projeto depois da remocao do conjunto local semanticamente incorreto.

## Dataset Ativo

O dataset ativo do produto agora e o dataset curado `ecovida-material-v1`.

Ele representa a taxonomia de produto do ECO Vida:

- `papel`
- `plastico`
- `vidro`
- `metal`
- `lixo_geral`

O contrato tecnico fica em:

- `data.yaml`
- `datasets/active_dataset.json`
- `datasets/mappings/howa_to_ecovida_material_v1.json`
- `datasets/mappings/taco_to_ecovida_material_v1.json`
- `datasets/mappings/zerowaste_to_ecovida_material_v1.json`

## Fontes Oficiais Selecionadas

### Base principal de taxonomia material

- HOWA v1: https://www.iuii.ua.es/datasets/howa/index.html

Motivo:

- possui 6943 imagens de residuos domesticos em ambiente terrestre;
- ja traz quatro classes materiais alinhadas ao nucleo do produto: plastic, carton, glass e metal;
- cobre lixo em solo, o que ajuda o contexto real do produto.

### Base secundaria de contexto real

- TACO v0.2: https://zenodo.org/records/3354286

Motivo:

- adiciona lixo em contexto real de rua, praia e ambientes abertos;
- e a melhor fonte aberta e diretamente reutilizavel para reduzir overfitting em contexto controlado;
- entra via remapeamento conservador das classes materiais e por meio de `lixo_geral` para lixo misto em rua.

## Subconjunto de Fine-Tune de Rua

Para o caso especifico de saco de lixo e descarte urbano, o projeto agora materializa tambem um subconjunto derivado do TACO:

- dataset processado: `datasets/processed/ecovida-street-v1`
- contrato de treino: `datasets/data.street.yaml`
- script de preparo: `scripts/prepare_street_finetune_dataset.py`

Contagens atuais do subconjunto:

- `train`: 977 imagens
- `val`: 153 imagens
- `test`: 115 imagens

Objetivo desse subconjunto:

- acelerar iteracoes de treino para lixo em rua;
- reforcar `lixo_geral` sem precisar reexecutar HOWA inteiro a cada tentativa;
- melhorar especificamente casos como saco de lixo e descarte urbano misto.

### Base opcional futura

- ZeroWaste: https://ai.bu.edu/zerowaste/

Motivo:

- e util para um modo futuro de triagem industrial ou esteiras muito congestionadas;
- nao e a melhor base principal para o caso de uso atual do ECO Vida.

### Base auxiliar apenas experimental

- TrashNet: https://github.com/garythung/trashnet

Motivo:

- serve como experimento auxiliar ou comparativo;
- nao deve ser usado como base principal porque foi coletado em fundo branco controlado.

## Status Atual

- `datasets/active_dataset.json` marca o dataset como `prepared`;
- `prepared` esta `true` porque o conjunto curado ja foi processado em `datasets/processed/ecovida-material-v1`;
- `HOWA.zip`, `TACO.zip`, `zerowaste-f-final.zip` e `zerowaste-w.zip` estao presentes em `datasets/raw/`;
- `HOWA.zip` foi incorporado ao projeto a partir de `Downloads` e materializado no dataset curado;
- `TACO.zip`, `zerowaste-f-final.zip` e `zerowaste-w.zip` ja haviam sido validados por hash, e `HOWA.zip` agora esta registrado com md5 `b6614b20b9e36003fdca6291934ff130`;
- o dataset ativo desta rodada foi materializado a partir de HOWA e TACO via `scripts/prepare_material_dataset.py`;
- o dataset antigo foi arquivado em `datasets/archived/invalid-local-v0/`;
- a raiz do projeto nao deve mais carregar `images/` e `labels/` ativos.

## Observacao de Validacao

O primeiro treino controlado ja foi executado e gerou `storage/models/ecovida-material-v1/weights/best.pt`.

Observacao adicional:

- `lixo_geral` existe para cobrir lixo misto e descarte urbano quando uma promessa material estrita nao e honesta para a cena;
- pLitterStreet (`https://zenodo.org/records/8288500`) e StreetView-Waste (`https://streetview-waste.di.ubi.pt/`) ficam registrados como candidatas futuras para ampliar ainda mais a cobertura de rua.
