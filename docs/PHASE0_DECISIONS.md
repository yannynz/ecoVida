# PHASE 0 DECISIONS - ECO Vida

## Objetivo

Registrar as decisoes de dominio e baseline fechadas na execucao da Fase 0.

## Decisao 1 - Taxonomia Canonica

A taxonomia canonica de reconhecimento do projeto passa a ser a taxonomia de 30 classes declarada em `data.yaml`.

Isso significa:

- o modelo reconhece classes de deteccao conforme o dataset;
- qualquer agrupamento futuro em categorias maiores deve ser tratado como metadado derivado;
- a classificacao derivada nao substitui a classe primaria reconhecida pelo modelo.

Referencias:

- `data.yaml:1-35`
- `backend/app/model.py:17-37`

## Decisao 2 - Agrupamento de Reciclagem

O agrupamento em categorias como papel, plastico, vidro e metal nao sera a taxonomia primaria do modelo.

Ele pode ser introduzido depois como:

- camada de mapeamento derivada;
- campo adicional de relatorio;
- filtro de apresentacao.

Motivo:

- o dataset atual nao foi definido originalmente em quatro classes;
- a UX antiga de quatro categorias nao reflete o contrato atual do modelo.

## Decisao 3 - Frontend Oficial

O frontend oficial do produto sera a SPA evoluida em `frontend/src/`.

Passam a ser apenas referencia:

- `frontend/frontend-simple/*`
- `legacy/flask-web/*`

## Decisao 4 - Artefatos Reaproveitaveis

Mantidos como reaproveitamento tecnico:

- `backend/app/model.py`
- `backend/app/utils.py`
- partes de `backend/app/main.py`
- `frontend/src/CameraCapture.jsx`
- `frontend/frontend-simple/*` como referencia funcional
- `legacy/flask-web/*` como referencia de fluxo
- `data.yaml`
- `images/`
- `labels/`

## Decisao 5 - Consistencia de Dataset Local

O `data.yaml` foi normalizado para uso local no repositório, removendo dependencia do caminho absoluto do Kaggle.

Diretorios esperados:

- `images/train`
- `images/val`
- `labels/train`
- `labels/val`

## Riscos Abertos

- o modelo final ainda precisa ser avaliado contra a taxonomia definida;
- o mapeamento derivado para categorias de reciclagem continua pendente;
- o frontend antigo ainda mostra um dominio mais simples do que o modelo atual.
