# DATASET REMEDIATION - ECO Vida

## Objetivo

Registrar a correcao do contrato de dataset do projeto e documentar por que a base anterior foi retirada do caminho ativo.

## Diagnostico do Problema Original

O produto promete reconhecer residuos. O conjunto local anterior nao sustentava essa promessa.

Evidencias internas observadas em `2026-04-19`:

- o `data.yaml` antigo misturava classes como `Banana`, `Apple`, `Pizza`, `Bottle` e `Plastic bag`;
- a auditoria visual mostrou imagens em contexto de consumo, nao em contexto de descarte;
- isso quebrava a relacao entre modelo, UX, historico e relatorios.

Conclusao:

- o dataset antigo nao representava residuos de forma confiavel;
- ele nao podia mais ser tratado como base final do produto;
- a simples troca de nomes no frontend nao resolveria o erro.

## Pesquisa Oficial Refeita

Fontes oficiais revalidadas em `2026-04-22`:

- HOWA v1 informa 6943 imagens de residuos domesticos em solo, com quatro classes: plastic, carton, glass e metal: https://www.iuii.ua.es/datasets/howa/index.html
- TACO v0.2 descreve lixo em ambiente real, em ruas, praias e bosques, com anotacoes em formato COCO e licenca CC BY 4.0: https://zenodo.org/records/3354286
- O repositorio oficial do TACO observa que muitas classes originais possuem poucas anotacoes e precisam ser mescladas conforme o problema: https://github.com/pedropro/TACO
- pLitterStreet disponibiliza mais de 13 mil imagens de litter em borda de rua e foi registrado como fonte futura para ampliar contexto urbano: https://zenodo.org/records/8288500
- StreetView-Waste publica cenas urbanas com lixo e contentores e foi registrado como referencia futura para operacao em rua: https://streetview-waste.di.ubi.pt/
- ZeroWaste foi desenhado para residuos reciclaveis em cenarios muito congestionados de triagem industrial: https://ai.bu.edu/zerowaste/
- TrashNet continua sendo apenas baseline auxiliar, por ter sido coletado em fundo branco controlado: https://github.com/garythung/trashnet

## Decisao Final

O contrato oficial do produto passa a ser o dataset curado `ecovida-material-v1`.

Taxonomia final do produto:

- `papel`
- `plastico`
- `vidro`
- `metal`
- `lixo_geral`

Estrutura oficial do contrato:

- `data.yaml`
- `datasets/active_dataset.json`
- `datasets/mappings/howa_to_ecovida_material_v1.json`

## Estrategia de Fontes

### Base principal

HOWA v1 entra como base principal de taxonomia porque oferece as quatro classes materiais que sustentam o nucleo do produto:

- plastic -> `plastico`
- carton -> `papel`
- glass -> `vidro`
- metal -> `metal`

### Base secundaria

TACO v0.2 entra como fonte secundaria para ampliar contexto real de lixo em ambiente aberto e sustentar `lixo_geral`.

Regra de uso:

- importar apenas classes inequivocamente mapeaveis para `papel`, `plastico`, `vidro` e `metal`;
- remapear classes de descarte urbano como `Garbage bag`, `Unlabeled litter`, `Food waste`, `Cigarette` e correlatas para `lixo_geral`;
- reforcar em treino as cenas de `Garbage bag` e `Unlabeled litter` para cobrir melhor fotos de saco de lixo em rua.

### Base opcional futura

ZeroWaste fica reservada para um modo futuro de triagem industrial, nao como base principal do caso de uso atual.

### Base auxiliar experimental

TrashNet pode ser usada apenas como baseline auxiliar ou comparativo, nunca como dataset principal do produto.

## Execucao no Repositorio

As seguintes mudancas passam a valer:

- o `data.yaml` ativo foi trocado para cinco classes;
- o dataset antigo saiu do caminho ativo do projeto;
- a raiz nao deve mais manter `images/` e `labels/` como dataset oficial;
- a base antiga deve permanecer apenas em `datasets/archived/invalid-local-v0/`.
- um subconjunto derivado do TACO foi materializado em `datasets/processed/ecovida-street-v1/` com contrato `datasets/data.street.yaml` para fine-tune rapido de lixo em rua.

## Estado Atual

- o contrato tecnico foi corrigido e validado;
- os downloads oficiais de `HOWA.zip`, `TACO.zip`, `zerowaste-f-final.zip` e `zerowaste-w.zip` ja estao presentes em `datasets/raw/`;
- os hashes locais bateram com os md5 publicados para TACO, `zerowaste-f-final.zip` e `zerowaste-w.zip`;
- `HOWA.zip` tambem esta agora disponivel localmente no projeto, com md5 `b6614b20b9e36003fdca6291934ff130`;
- `prepared=true` em `datasets/active_dataset.json` indica que o dataset ativo foi materializado com sucesso;
- o treino inicial controlado ja gerou `storage/models/ecovida-material-v1/weights/best.pt`;
- portanto, a remediacao semantica e a preparacao material minima ja estao concluidas.

## Impacto no Plano

- a decisao anterior de tratar `30 classes` como canonicas fica encerrada;
- onboarding, historico e relatorios passam a operar sobre cinco classes, incluindo `lixo_geral` para descarte urbano;
- HOWA e TACO ja foram materializados no pipeline curado local desta rodada;
- o subconjunto `ecovida-street-v1` ficou com 977 imagens de treino, 153 de validacao e 115 de teste para iteracao especifica de descarte urbano;
- pLitterStreet e StreetView-Waste ficam registrados como candidatas futuras se a operacao exigir ainda mais cobertura de rua.

## Referencias

- `data.yaml`
- `datasets/active_dataset.json`
- `datasets/README.md`
- `datasets/mappings/howa_to_ecovida_material_v1.json`
- `docs/PHASE0_DECISIONS.md`
- HOWA dataset: https://www.iuii.ua.es/datasets/howa/index.html
- TACO dataset: https://zenodo.org/records/3354286
- TACO official repository: https://github.com/pedropro/TACO
- pLitterStreet official record: https://zenodo.org/records/8288500
- StreetView-Waste official page: https://streetview-waste.di.ubi.pt/
- ZeroWaste official page: https://ai.bu.edu/zerowaste/
- TrashNet official repository: https://github.com/garythung/trashnet
