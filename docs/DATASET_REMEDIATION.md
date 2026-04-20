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

Fontes oficiais revalidadas em `2026-04-19`:

- HOWA v1 informa 6943 imagens de residuos domesticos em solo, com quatro classes: plastic, carton, glass e metal: https://www.iuii.ua.es/datasets/howa/index.html
- TACO v0.2 descreve lixo em ambiente real, em ruas, praias e bosques, com anotacoes em formato COCO e licenca CC BY 4.0: https://zenodo.org/records/3354286
- O repositorio oficial do TACO observa que muitas classes originais possuem poucas anotacoes e precisam ser mescladas conforme o problema: https://github.com/pedropro/TACO
- ZeroWaste foi desenhado para residuos reciclaveis em cenarios muito congestionados de triagem industrial: https://ai.bu.edu/zerowaste/
- TrashNet continua sendo apenas baseline auxiliar, por ter sido coletado em fundo branco controlado: https://github.com/garythung/trashnet

## Decisao Final

O contrato oficial do produto passa a ser o dataset curado `ecovida-material-v1`.

Taxonomia final do produto:

- `papel`
- `plastico`
- `vidro`
- `metal`

Estrutura oficial do contrato:

- `data.yaml`
- `datasets/active_dataset.json`
- `datasets/mappings/howa_to_ecovida_material_v1.json`

## Estrategia de Fontes

### Base principal

HOWA v1 entra como base principal de taxonomia porque ja oferece quatro classes materialmente alinhadas ao produto:

- plastic -> `plastico`
- carton -> `papel`
- glass -> `vidro`
- metal -> `metal`

### Base secundaria

TACO v0.2 entra como fonte secundaria para ampliar contexto real de lixo em ambiente aberto.

Regra de uso:

- importar apenas classes inequivocamente mapeaveis para `papel`, `plastico`, `vidro` e `metal`;
- descartar classes ambiguas ou nao reciclaveis no escopo atual do produto.

### Base opcional futura

ZeroWaste fica reservada para um modo futuro de triagem industrial, nao como base principal do caso de uso atual.

### Base auxiliar experimental

TrashNet pode ser usada apenas como baseline auxiliar ou comparativo, nunca como dataset principal do produto.

## Execucao no Repositorio

As seguintes mudancas passam a valer:

- o `data.yaml` ativo foi trocado para quatro classes;
- o dataset antigo saiu do caminho ativo do projeto;
- a raiz nao deve mais manter `images/` e `labels/` como dataset oficial;
- a base antiga deve permanecer apenas em `datasets/archived/invalid-local-v0/`.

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
- onboarding, historico e relatorios podem agora ser desenhados sobre a taxonomia final de quatro classes;
- o proximo ganho tecnico passa a ser a incorporacao adicional de HOWA, agora ja baixado localmente, e, se fizer sentido para o caso de uso, ZeroWaste ao pipeline curado.

## Referencias

- `data.yaml`
- `datasets/active_dataset.json`
- `datasets/README.md`
- `datasets/mappings/howa_to_ecovida_material_v1.json`
- `docs/PHASE0_DECISIONS.md`
- HOWA dataset: https://www.iuii.ua.es/datasets/howa/index.html
- TACO dataset: https://zenodo.org/records/3354286
- TACO official repository: https://github.com/pedropro/TACO
- ZeroWaste official page: https://ai.bu.edu/zerowaste/
- TrashNet official repository: https://github.com/garythung/trashnet
