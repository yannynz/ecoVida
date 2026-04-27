# ecoVida

## O Que E Este Projeto

O `ecoVida` e uma plataforma web de identificacao de residuos reciclaveis por imagem.

Hoje o projeto entrega, de forma funcional e validada localmente:

- autenticacao com JWT e refresh token;
- onboarding de primeiro uso;
- dashboard autenticado;
- analise de imagem por upload ou camera;
- historico persistido por usuario;
- detalhe de analise com imagem anotada;
- geracao e download de relatorio PDF por analise;
- stack completa via `docker compose up --build`;
- treino inicial controlado do modelo no boot da stack.

Em termos tecnicos, o projeto combina:

- frontend SPA em React/Vite;
- backend FastAPI;
- inferencia com YOLO/Ultralytics;
- persistencia local em SQLite;
- Nginx para servir o frontend em Compose;
- `trainer`, `api` e `web` orquestrados por Compose.

## O Que O Sistema Reconhece

O modelo atual trabalha com cinco classes canonicas:

- `papel`
- `plastico`
- `vidro`
- `metal`
- `lixo_geral`

Isso significa que o sistema esta focado em **materiais reciclaveis** e em uma classe residual de **lixo misto / lixo de rua** quando a cena mostra descarte real, mas nao sustenta um material especifico com honestidade.

Exemplos praticos que fazem sentido para o uso atual:

- garrafa PET, embalagem plastica, pote plastico, sacola plastica;
- caixa de papelao, folha, papel amassado, cartonagem;
- garrafa de vidro, frasco de vidro, pote de vidro;
- lata de aluminio, lata de conserva, embalagem metalica.
- saco de lixo, descarte urbano generico e pequenos residuos de rua podem cair em `lixo_geral`.

Mapeamentos relevantes no runtime atual:

- `cardboard`, `carton` e `papelao` entram em `papel`;
- `plastic` entra em `plastico`;
- `glass` entra em `vidro`;
- `aluminum`, `aluminium` e `tin can` entram em `metal`.
- `garbage bag`, `unlabeled litter`, `food waste` e correlatas entram em `lixo_geral`.

Arquivos de referencia:

- `data.yaml`
- `datasets/README.md`
- `backend/app/core/taxonomy.py`
- `frontend/src/utils/labels.js`

Observacao operacional:

- o runtime principal continua baseado em `ecovida-material-v1`;
- para corrigir o caso de lixo em rua e saco de lixo, o projeto passou a usar um fine-tune de rua derivado do TACO (`datasets/data.street.yaml`);
- quando a passada principal nao encontra nada, a API faz uma segunda passada controlada para `lixo_geral`, em limiar baixo e com filtro de area, para evitar que cenas de descarte real caiam em silencio.

## Quando Este Projeto Faz Sentido

O `ecoVida` foi desenhado para:

- demonstracao academica e tecnica de uma plataforma completa;
- avaliacao de residuos reciclaveis em imagens;
- fluxo autenticado com persistencia de historico e relatorios;
- operacao local reproduzivel em uma unica maquina.

Ele **nao deve ser tratado hoje** como classificador universal de residuos.

Fora do escopo atual do modelo:

- residuos organicos;
- roupas, madeira, eletronicos e entulho;
- fotos sem residuos visiveis;
- imagens de pessoas, paisagens ou documentos;
- classificacao por marca, objeto comercial ou categoria semantica fina.

## Como O Projeto Esta Organizado

Camadas principais:

- `frontend/`: SPA oficial em React/Vite;
- `backend/`: API FastAPI, auth, persistencia, inferencia e relatorios;
- `compose.yml`: stack principal com `trainer`, `api` e `web`;
- `storage/`: banco, uploads, imagens anotadas, relatorios e modelos treinados;
- `datasets/`: contrato ativo do dataset e materializacao local;
- `docs/`: navegacao documental, plano, estrategia de testes e relatorios por fase.

Documentos principais para aprofundamento:

- `docs/HOME.md`
- `docs/INDEX.md`
- `docs/PRESENTATION_GUIDE.md`
- `PRD.md`
- `SDS.md`
- `IMPLEMENTATION_PLAN.md`
- `docs/TEST_STRATEGY.md`

## Pre-Requisitos

Para usar a stack principal com Compose:

- Docker;
- Docker Compose.

Para rodar em desenvolvimento sem Compose:

- Python 3;
- Node.js e npm.

## Como Subir A Aplicacao

### Opcao Recomendada: Compose

Suba tudo com:

```bash
docker compose up --build
```

Ou, se quiser acompanhar em segundo plano:

```bash
docker compose up -d --build
docker compose ps -a
```

Condicoes esperadas antes de usar a aplicacao:

- `trainer` deve aparecer como `Exited (0)`;
- `api` deve aparecer como `healthy`;
- `web` deve aparecer como `healthy`.

Endereco principal da aplicacao:

- `http://localhost:8080`

Encerramento:

```bash
docker compose down
```

### Opcao De Desenvolvimento Local

Backend:

```bash
cd backend/app
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Frontend:

```bash
cd frontend
npm run dev
```

Nesse modo, o frontend de desenvolvimento fala com a API em `http://localhost:8000`.

## Como Usar A Plataforma

### 1. Entrada

Abra `http://localhost:8080`.

Comportamento da rota `/`:

- se voce nao estiver autenticado, o sistema redireciona para `/login`;
- se ja houver sessao valida, o sistema redireciona para `/onboarding` ou `/dashboard`.

Rotas publicas:

- `/login`
- `/register`

Rotas autenticadas:

- `/onboarding`
- `/dashboard`
- `/upload`
- `/camera`
- `/history`
- `/history/:analysisId`
- `/profile`

## 2. Cadastro E Login

Se ainda nao tiver conta:

1. abra `/register`;
2. preencha `Nome`, `Email`, `Senha` e `Confirmar Senha`;
3. clique em `Cadastrar`;
4. depois volte para `/login`.

Para entrar:

1. abra `/login`;
2. preencha `Email` e `Senha`;
3. clique em `Entrar`.

O sistema salva a sessao no frontend e hidrata:

- usuario atual;
- perfil;
- estado do onboarding.

## 3. Onboarding

No primeiro acesso autenticado, voce vai para `/onboarding`.

O tutorial explica o fluxo principal:

- enviar ou capturar imagem;
- ver o resultado por material;
- consultar o historico.

Para liberar o uso normal:

1. leia o tutorial;
2. clique em `Concluir tutorial`.

Depois disso, os proximos logins vao para `/dashboard`.

## 4. Dashboard

O dashboard e a `home` autenticada do projeto.

Nele voce encontra os atalhos principais:

- `Upload da imagem`
- `Tirar foto`
- `Historico de analises`
- `Meu perfil`

Tambem aparece o status do onboarding.

## 5. Upload De Imagem

Onde fazer:

- menu `Upload`; ou
- botao `Upload da imagem` no dashboard.

Fluxo:

1. abra `/upload`;
2. clique em `Selecionar arquivo`;
3. escolha uma imagem do seu computador;
4. clique em `Analisar agora`;
5. aguarde a resposta;
6. veja a imagem anotada e o resumo por material.

O backend persiste:

- imagem original;
- imagem anotada;
- contagens por material;
- deteccoes;
- versao do modelo;
- timestamp da analise.

## 6. Captura Pela Camera

Onde fazer:

- menu `Camera`; ou
- botao `Tirar foto` no dashboard.

Fluxo:

1. abra `/camera`;
2. permita acesso a camera no navegador;
3. use `Ligar camera` se necessario;
4. enquadre os residuos;
5. clique em `Tirar foto`;
6. aguarde a analise;
7. veja a imagem anotada e o resumo por material.

Se o navegador ou dispositivo bloquear a camera, a propria tela informa a falha.

## 7. Historico

Onde fazer:

- menu `Historico`; ou
- botao `Historico de analises` no dashboard.

Em `/history`, cada item mostra:

- data e hora da analise;
- origem (`upload` ou `camera`);
- resumo das contagens;
- miniatura anotada, quando disponivel.

Acoes da tela:

- `Ver detalhes`
- `Baixar PDF`

## 8. Detalhe Da Analise

Onde fazer:

- clique em `Ver detalhes` no historico;
- isso abre `/history/:analysisId`.

O detalhe mostra:

- `ID` da analise;
- origem da captura;
- modelo utilizado;
- data de criacao;
- imagem anotada persistida;
- resumo das contagens;
- lista de deteccoes com confianca;
- acao `Baixar relatorio PDF`;
- atalho `Nova analise`.

## 9. Relatorio PDF

Onde baixar:

- no historico, via `Baixar PDF`;
- no detalhe da analise, via `Baixar relatorio PDF`.

Comportamento atual:

- o PDF e gerado de forma idempotente no backend;
- o arquivo fica persistido em `storage/reports/`;
- downloads futuros reaproveitam o relatorio existente quando ele ja estiver salvo.

## 10. Perfil

Onde fazer:

- menu `Perfil`; ou
- botao `Meu perfil` no dashboard.

Em `/profile`, voce pode:

- alterar seu nome;
- ver o email associado;
- salvar o perfil atualizado.

## Quais Imagens Usar

### Imagens Recomendadas

Priorize fotos reais de residuos visiveis, sejam materiais reciclaveis ou descarte urbano generico em contexto real.

Boas opcoes para teste manual:

- uma garrafa PET sobre mesa ou piso;
- uma lata de aluminio bem visivel;
- uma garrafa ou pote de vidro;
- uma caixa de papelao ou folha de papel descartada;
- um saco de lixo ou saco preto descartado, desde que apareca nitidamente;
- uma cena curta de lixo em calcada, meio-fio, rua ou chao, com os residuos ocupando parte relevante da foto;
- uma cena com mais de um item, desde que os residuos estejam nitidos.

### Teste Rapido Com Uma Imagem Publica

Se quiser um teste imediato sem tirar foto agora, voce pode usar esta imagem publica de garrafa plastica:

- Wikimedia Commons: `File:Cilíndrica botella de agua con tapa negra.jpg`
- pagina da imagem: `https://commons.wikimedia.org/wiki/File:Cil%C3%ADndrica_botella_de_agua_con_tapa_negra.jpg`

Ela e um bom primeiro teste porque mostra uma garrafa plastica unica, centralizada, em boa iluminacao e com fundo simples. A propria pagina informa licenca `CC0 1.0 Universal Public Domain Dedication`.

### Como A Imagem Deve Estar

Para aumentar a chance de um resultado util:

- use boa iluminacao;
- mantenha o residuo ocupando parte relevante da foto;
- evite enquadrar o objeto muito longe;
- prefira fundo relativamente simples;
- use imagens nitidas;
- se houver varios itens, tente nao sobrepor tudo em excesso.

### Formatos Mais Seguros

O upload aceita `image/*`, mas os formatos mais seguros para a operacao atual sao:

- `JPG`
- `JPEG`
- `PNG`

### O Que Evitar

Evite usar:

- prints de tela;
- imagens com texto ou slides;
- imagens borradas;
- fotos muito escuras;
- residuos muito pequenos no quadro;
- cenas sem material reciclavel reconhecivel;
- imagens de frutas, comida, pessoas, ruas inteiras ou paisagens sem foco em residuos;
- materiais fora do escopo atual, como roupa, organico, entulho e eletronicos.

## Como Interpretar O Resultado

O sistema retorna:

- imagem anotada com caixas;
- contagem agregada por material;
- lista de deteccoes com confianca;
- historico persistido da analise;
- PDF com o resumo.

Importante:

- o produto atual resume a predicao em **material**, nao em nome comercial do objeto;
- uma caixa de papelao e contabilizada como `Papel`;
- uma lata e contabilizada como `Metal`;
- uma garrafa PET e contabilizada como `Plastico`.
- um saco de lixo, descarte urbano generico ou cena mista de rua pode ser contabilizado como `Lixo Geral`.
- se a analise terminar sem caixas, a interface deve orientar com `Nao foi detectado nenhum lixo nesta imagem.`

## Persistencia E Artefatos

Arquivos relevantes gerados pelo sistema:

- banco local: `storage/ecovida.db`
- uploads originais: `storage/uploads/`
- imagens anotadas: `storage/annotated/`
- relatorios PDF: `storage/reports/`
- pesos treinados: `storage/models/ecovida-material-v1/weights/`

## Validacao E Qualidade

Validador documental:

```bash
python3 scripts/validate_docs.py
```

Validacao documental final:

```bash
python3 scripts/validate_phase11_docs.py
python3 scripts/run_phase11_acceptance.py
```

Gate consolidado de entrega:

```bash
python3 scripts/run_quality_gate.py
```

Planejamento do gate:

```bash
python3 scripts/run_quality_gate.py --plan
```

Smoke com Compose:

```bash
python3 scripts/run_quality_gate.py --with-compose-smoke
```

Homologacao final da stack:

```bash
docker compose up -d --build
python3 scripts/run_phase12_live_homologation.py create --state-file /tmp/ecovida-phase12-state.json
docker compose down
docker compose up -d
python3 scripts/run_phase12_live_homologation.py verify --state-file /tmp/ecovida-phase12-state.json
docker compose down
```

## Troubleshooting

Problemas mais provaveis:

- primeiro build lento: esperado, porque `trainer` e `api` instalam a stack de ML;
- `trainer` falhou: revise `docker compose ps -a` e `docker compose logs trainer`;
- `api` nao ficou `healthy`: revise `docker compose logs api` e confirme que o modelo treinado existe;
- `web` nao ficou `healthy`: revise `docker compose logs web`;
- erro de camera: confirme permissao do navegador e disponibilidade do dispositivo;
- resultado fraco ou vazio: revise o tipo de imagem usada, enquadramento, nitidez e aderencia as cinco classes suportadas.

Diagnostico operacional minimo:

```bash
docker compose ps -a
docker compose logs trainer
docker compose logs api
docker compose logs web
```

## Estado Atual Do Projeto

O projeto esta fechado localmente como MVP tecnico demonstravel.

Todas as fases do plano foram executadas e aceitas localmente:

- `0`
- `1`
- `2`
- `3`
- `4`
- `5`
- `6`
- `7`
- `8`
- `9`
- `10`
- `11`
- `12`

O que resta a partir daqui nao e bloqueio de uso local, e sim evolucao incremental:

- endurecimento de CORS por ambiente;
- otimizacao do primeiro boot da stack de ML;
- ampliacao adicional do dataset curado;
- melhorias de UX e cobertura futura.
