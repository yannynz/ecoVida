# Imagens de Apresentacao - ECO Vida

Esta pasta contem um conjunto pequeno, leve e fora de `datasets/` para demonstrar a aplicacao no TCC sem versionar o dataset bruto.

## Como Usar

1. Suba a aplicacao com `docker compose up --build`.
2. Acesse `http://localhost:8080`.
3. Cadastre ou entre com um usuario.
4. Va para upload ou camera.
5. Envie uma imagem por vez desta pasta.
6. Mostre o resultado, a imagem anotada, o historico e o relatorio.

## Imagens

| Arquivo | Resultado Esperado | Uso Na Apresentacao | Origem Local |
| --- | --- | --- | --- |
| `01-plastico-howa.jpg` | `plastico` | demonstrar residuo plastico com deteccao estavel | `datasets/processed/ecovida-material-v1/images/test/howa_test_image_rgb_10246.png` |
| `02-metal-lata-amassada-howa.jpg` | `metal` | demonstrar lata amassada corrigida | `datasets/processed/ecovida-material-v1/images/test/howa_test_image_rgb_761.png` |
| `03-lixo-geral-saco.jpeg` | `lixo_geral` | demonstrar saco de lixo | `storage/manual-probes/downloads-eval/input/images.jpeg` |
| `04-lixo-geral-rua.jpg` | `lixo_geral` | demonstrar monte de lixo na rua | `storage/manual-probes/downloads-eval/input/OIP-4194508617.jpg` |
| `05-negativo-sem-lixo.jpg` | sem deteccao | demonstrar mensagem negativa | `storage/manual-probes/downloads-eval/input/White and Colorful Simple Company Structure Organizational Chart.png` |

## Observacoes

- As imagens derivadas de HOWA/TACO devem ser usadas como material de demonstracao academica local e com a referencia do dataset no documento de apresentacao.
- As imagens `03` e `04` foram usadas para homologar os fallbacks de `lixo_geral`.
- A imagem `05` serve para provar que a plataforma tambem informa quando nao detecta residuos.
- Papel e vidro continuam no contrato do produto, mas nao foram incluidos nesta pasta de apresentacao porque os candidatos locais testados nao ficaram estaveis o suficiente para uma demonstracao ao vivo.
- Nao coloque aqui o dataset bruto, arquivos zip, runs de treino ou imagens em massa.
