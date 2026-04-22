# PHASE 0 DECISIONS - ECO Vida

## Objetivo

Registrar as decisoes de dominio e baseline fechadas para a Fase 0 e a revisao formal feita em `2026-04-19`.

## Historico da Decisao Original

A decisao original da Fase 0 tratou as 30 classes do `data.yaml` antigo como taxonomia canonica.

Essa decisao fica registrada apenas como historico, porque a auditoria posterior mostrou um erro semantico serio:

- o `data.yaml` antigo misturava alimentos e objetos de consumo;
- a amostra antes localizada em `images/train/60cfbe06c2014b76.jpg` mostrava banca de frutas;
- isso nao descrevia o dominio de residuos do produto.

Por isso, a decisao original com `30 classes` foi suspensa.

## Decisao 1 - Taxonomia Canonica do Produto

A taxonomia canonica do ECO Vida passa a ser:

- `papel`
- `plastico`
- `vidro`
- `metal`
- `lixo_geral`

Essas cinco classes deixam de ser apenas camada de apresentacao e passam a ser o contrato oficial do produto em:

- `data.yaml`
- `datasets/active_dataset.json`

## Decisao 2 - Fontes Oficiais de Dataset

As fontes corretas selecionadas para compor o contrato `ecovida-material-v1` sao:

- HOWA v1 como base principal de taxonomia material: `https://www.iuii.ua.es/datasets/howa/index.html`
- TACO v0.2 como base secundaria de contexto real: `https://zenodo.org/records/3354286`
- pLitterStreet como referencia futura para borda de rua: `https://zenodo.org/records/8288500`
- StreetView-Waste como referencia futura para lixo e contentores em cena urbana: `https://streetview-waste.di.ubi.pt/`
- ZeroWaste como referencia futura para modo industrial: `https://ai.bu.edu/zerowaste/`
- TrashNet apenas como baseline auxiliar: `https://github.com/garythung/trashnet`

## Decisao 3 - Arquivamento da Base Invalida

O dataset local incorreto deixa de ocupar o caminho ativo do projeto.

Ele deve permanecer apenas em:

- `datasets/archived/invalid-local-v0/`

O runtime do projeto nao deve mais depender de `images/` e `labels/` na raiz.

## Decisao 4 - Frontend Oficial

O frontend oficial do produto continua sendo a SPA em `frontend/src/`.

Passam a ser apenas referencia:

- `frontend/frontend-simple/*`
- `legacy/flask-web/*`

## Decisao 5 - Artefatos Reaproveitaveis

Mantidos como reaproveitamento tecnico:

- `backend/app/model.py`
- `backend/app/utils.py`
- partes de `backend/app/main.py`
- `frontend/src/components/CameraCapture.jsx`
- `frontend/frontend-simple/*` como referencia funcional
- `legacy/flask-web/*` como referencia de fluxo
- `backend/models/best.pt`
- `backend/app/yolov8n.pt`

## Estado Atual da Remediacao

- o contrato de dataset foi corrigido;
- a taxonomia final ja esta congelada;
- o download oficial foi concluido para `HOWA.zip`, `TACO.zip`, `zerowaste-f-final.zip` e `zerowaste-w.zip` em `datasets/raw/`;
- o dataset curado foi materializado localmente em `datasets/processed/ecovida-material-v1/`;
- `prepared=true` em `datasets/active_dataset.json` confirma que o contrato ativo ja possui arquivos processados;
- o treino inicial ja foi executado e gerou `storage/models/ecovida-material-v1/weights/best.pt`.

## Riscos Abertos

- ZeroWaste foi baixado e validado por hash, mas ainda nao foi incorporado ao pipeline curado desta rodada;
- pLitterStreet e StreetView-Waste ainda nao foram materializados e ficam como expansoes futuras de rua;
- o frontend antigo ainda guarda historico local sem relacao com a persistencia final do produto.

## Referencias

- `data.yaml`
- `datasets/active_dataset.json`
- `datasets/mappings/howa_to_ecovida_material_v1.json`
- `datasets/README.md`
- `docs/DATASET_REMEDIATION.md`
