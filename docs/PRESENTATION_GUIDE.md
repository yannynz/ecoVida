# Guia de Apresentacao - ECO Vida

## 1. Resumo Executivo

O ECO Vida e uma plataforma web para identificacao de residuos por imagem. O sistema permite que um usuario crie uma conta, passe por um onboarding simples, envie uma imagem por upload ou camera, visualize os residuos detectados, consulte o historico das analises e gere um relatorio em PDF.

O objetivo academico do projeto e demonstrar uma aplicacao completa de visao computacional aplicada a educacao ambiental e triagem inicial de residuos. A proposta nao e substituir uma central profissional de reciclagem, mas oferecer um fluxo acessivel para reconhecer categorias amplas de residuos e registrar evidencias visuais.

O projeto esta dividido em cinco dominios principais:

- produto: cadastro, login, onboarding, upload/camera, historico, detalhe e relatorio;
- frontend: SPA React/Vite servida por Nginx;
- backend: API FastAPI com autenticacao, persistencia, inferencia e relatorios;
- modelo: YOLO/Ultralytics treinado com dataset curado;
- infraestrutura: Docker Compose com `trainer`, `api` e `web`.

## 2. Problema Trabalhado

O descarte incorreto de residuos ainda e um problema pratico em ambientes urbanos. Muitas pessoas nao sabem diferenciar corretamente material reciclavel, lixo misto e descarte inadequado. O ECO Vida ataca esse problema com uma interface simples: o usuario fotografa ou envia uma imagem e recebe um resultado visual com as classes detectadas.

Problemas especificos abordados:

- dificuldade de identificar rapidamente residuos reciclaveis;
- falta de historico para acompanhar analises anteriores;
- ausencia de relatorio simples para demonstracao, estudo ou comprovacao;
- necessidade de uma stack local reproduzivel para apresentacao academica;
- necessidade de tratar imagens reais, como lata no chao, saco de lixo e lixo acumulado em rua.

## 3. Objetivos Do Sistema

Objetivo principal:

- reconhecer residuos em imagens e apresentar o resultado ao usuario de forma simples, visual e rastreavel.

Objetivos secundarios:

- manter conta de usuario com autenticacao JWT;
- permitir primeiro uso guiado por onboarding;
- salvar historico individual das analises;
- gerar relatorio PDF por analise;
- registrar a imagem original, a imagem anotada e os metadados;
- subir toda a aplicacao com `docker compose up --build`;
- treinar ou reaproveitar o modelo de forma automatizada na primeira subida;
- manter documentacao e validadores para sustentacao academica.

## 4. Publico-Alvo

Publico principal:

- estudantes, professores e avaliadores que precisam demonstrar uma aplicacao completa com IA aplicada;
- usuarios interessados em educacao ambiental;
- pessoas que desejam identificar residuos comuns por imagem.

Publico tecnico:

- desenvolvedores que precisam entender o projeto rapidamente;
- avaliadores de TCC que precisam verificar arquitetura, testes, dataset, limites e modo de uso;
- parceiro de frontend ou backend que precise continuar a evolucao.

## 5. Escopo Funcional

Funcionalidades entregues:

- cadastro de usuario;
- login com access token e refresh token;
- logout;
- consulta de usuario autenticado;
- onboarding de primeiro uso;
- dashboard autenticado;
- upload de imagem;
- captura por camera no frontend;
- analise de imagem via API;
- resposta com contagens por classe;
- imagem anotada com caixas de deteccao;
- mensagem clara quando nada e detectado;
- historico de analises por usuario;
- detalhe de analise;
- perfil do usuario;
- geracao de relatorio PDF;
- download de relatorio;
- execucao completa por Docker Compose.

Fora do escopo atual:

- classificacao universal de qualquer lixo existente;
- separacao fina por marca ou produto comercial;
- garantia de acerto em todas as condicoes de luz, distancia e oclusao;
- reconhecimento de pessoas, placas, documentos ou objetos que nao sejam residuos;
- operacao em producao publica sem hardening adicional de seguranca.

## 6. Classes Reconhecidas

O contrato canonico do produto possui cinco classes:

- `papel`
- `plastico`
- `vidro`
- `metal`
- `lixo_geral`

Interpretacao das classes:

- `papel`: papelao, papel, cartonagem e embalagens equivalentes;
- `plastico`: garrafa PET, sacola, plastico rigido, filme plastico e embalagens plasticas;
- `vidro`: garrafas, potes e fragmentos de vidro;
- `metal`: latas, aluminio, lata de conserva e embalagens metalicas;
- `lixo_geral`: lixo misto, saco de lixo, descarte urbano acumulado e residuos sem material unico confiavel.

Decisao importante:

- quando a cena mostra um monte de residuos urbanos misturados, o sistema nao tenta fingir que sabe separar todos os materiais; ele retorna `lixo_geral`, que e a classe honesta para descarte misto.

## 7. Como A Aplicacao Funciona

Fluxo basico:

1. O usuario abre `http://localhost:8080`.
2. Se nao estiver logado, entra em `/login`.
3. Se nao tiver conta, cria conta em `/register`.
4. No primeiro acesso, passa pelo onboarding.
5. No dashboard, escolhe upload ou camera.
6. A imagem e enviada para a API.
7. A API decodifica a imagem.
8. O modelo executa a inferencia.
9. O backend salva imagem original, imagem anotada e metadados.
10. O frontend mostra resultado, contagens e imagem com caixas.
11. O usuario pode consultar o historico.
12. O usuario pode abrir um detalhe e baixar o relatorio PDF.

Fluxo tecnico da analise:

1. Frontend envia `multipart/form-data` para a API.
2. API valida o JWT no header `Authorization`.
3. API normaliza o tipo de origem: `upload` ou `camera`.
4. API salva bytes originais da imagem.
5. API converte a imagem para matriz BGR com OpenCV/Pillow.
6. `ModelService` chama o detector YOLO.
7. Se a inferencia principal retorna vazia, fallbacks controlados podem tentar recuperar casos reais de baixa confianca.
8. API desenha caixas na imagem anotada.
9. API persiste `counts_json`, `detections_json`, `model_version` e caminhos dos arquivos.
10. API retorna JSON com mensagem, analise, imagem base64 e deteccoes.

## 8. Arquitetura

Camada frontend:

- localizada em `frontend/`;
- implementada com React e Vite;
- servida em producao local por Nginx;
- consome a API por proxy `/api`;
- gerencia sessao, refresh token, rotas protegidas e telas do usuario.

Camada backend:

- localizada em `backend/app/`;
- implementada com FastAPI;
- concentra autenticacao, usuario, onboarding, analises e relatorios;
- usa SQLite local no caminho `storage/ecovida.db`;
- usa servicos de dominio para manter regras fora dos endpoints.

Camada de modelo:

- usa Ultralytics YOLO;
- carrega o melhor peso treinado em `storage/models/ecovida-material-v1/weights/best.pt`;
- se o peso treinado nao existir, usa fallback tecnico configurado;
- possui taxonomia canonica independente dos nomes brutos do dataset.

Camada de storage:

- `storage/uploads/`: imagens originais enviadas;
- `storage/annotated/`: imagens com deteccoes desenhadas;
- `storage/reports/`: relatorios PDF;
- `storage/models/`: pesos finais do modelo;
- `storage/training-runs/`: artefatos de treino;
- `storage/ecovida.db`: banco SQLite.

Camada de infraestrutura:

- `compose.yml` sobe `trainer`, `api` e `web`;
- `trainer` prepara/valida o modelo antes da API ficar pronta;
- `api` depende do `trainer`;
- `web` depende da API saudavel.

## 9. Componentes Principais Do Codigo

Backend:

- `backend/app/main.py`: instancia FastAPI, configura CORS, inicializa servicos e registra endpoints;
- `backend/app/model.py`: encapsula chamada ao YOLO;
- `backend/app/services/model_service.py`: normaliza deteccoes, aplica fallbacks, gera resultado de inferencia;
- `backend/app/services/analysis_service.py`: cria, lista e consulta analises;
- `backend/app/services/auth_service.py`: cadastro, login, refresh e logout;
- `backend/app/services/file_storage_service.py`: persiste imagens e codifica arquivos em base64;
- `backend/app/services/report_service.py`: gera relatorios PDF;
- `backend/app/core/taxonomy.py`: canonizacao de classes e cores;
- `backend/app/db/session.py`: conexao, bootstrap e migracao SQLite.

Frontend:

- `frontend/src/app/router.jsx`: rotas publicas e autenticadas;
- `frontend/src/app/providers.jsx`: carregamento de sessao;
- `frontend/src/pages/LoginPage.jsx`: login;
- `frontend/src/pages/RegisterPage.jsx`: cadastro;
- `frontend/src/pages/OnboardingPage.jsx`: primeiro uso;
- `frontend/src/pages/DashboardPage.jsx`: home autenticada;
- `frontend/src/pages/UploadPage.jsx`: envio de imagem;
- `frontend/src/pages/CameraPage.jsx`: captura por camera;
- `frontend/src/pages/HistoryPage.jsx`: historico;
- `frontend/src/pages/AnalysisDetailsPage.jsx`: detalhe da analise;
- `frontend/src/services/http.js`: cliente HTTP com refresh automatico;
- `frontend/src/services/analyses.js`: chamadas de analise;
- `frontend/src/utils/labels.js`: nomes amigaveis das classes.

Dataset e treino:

- `data.yaml`: contrato YOLO do dataset ativo;
- `datasets/active_dataset.json`: metadados do dataset oficial;
- `datasets/processed/ecovida-material-v1/`: dataset processado ativo;
- `datasets/data.street.yaml`: subconjunto de rua para fine-tune;
- `scripts/prepare_material_dataset.py`: materializacao do dataset;
- `scripts/prepare_street_finetune_dataset.py`: subset de rua;
- `infra/scripts/train_model.py`: entrada de treino automatizado;
- `backend/app/workers/training.py`: regras do gate de treino.

Testes e qualidade:

- `tests/backend/unit/`: testes unitarios de servicos, auth, taxonomia e treino;
- `tests/backend/integration/`: testes de integracao;
- `tests/frontend/unit/`: contratos do frontend;
- `tests/e2e/`: aceite ponta a ponta;
- `tests/smoke/`: smoke tests por fase;
- `scripts/run_quality_gate.py`: gate consolidado;
- `scripts/validate_docs.py`: integridade documental.

## 10. Como Subir Para Apresentacao

Comando recomendado:

```bash
docker compose up --build
```

Comando em segundo plano:

```bash
docker compose up -d --build
docker compose ps -a
```

Estado esperado:

- `trainer`: `Exited (0)`;
- `api`: `healthy`;
- `web`: `healthy`.

Enderecos:

- aplicacao: `http://localhost:8080`;
- API: `http://localhost:8000`;
- healthcheck da API: `http://localhost:8000/health`.

Encerrar:

```bash
docker compose down
```

## 11. Como Usar Na Demonstracao

Roteiro recomendado:

1. Abrir `http://localhost:8080`.
2. Criar um usuario novo em `/register`.
3. Fazer login em `/login`.
4. Mostrar onboarding no primeiro acesso.
5. Abrir dashboard.
6. Entrar em upload.
7. Enviar uma imagem de lata, garrafa, papel, vidro ou lixo urbano.
8. Mostrar resultado com classe, confianca e imagem anotada.
9. Abrir historico.
10. Abrir detalhe da analise.
11. Gerar ou baixar o relatorio PDF.
12. Enviar uma imagem sem lixo para demonstrar a mensagem negativa.

Mensagem negativa esperada:

```text
Nao foi detectado nenhum lixo nesta imagem.
```

Imagens boas para demonstracao:

- lata amassada no chao;
- garrafa PET isolada;
- caixa de papelao;
- garrafa de vidro;
- saco de lixo na rua;
- monte de sacos de lixo na calcada;
- imagem sem lixo, como uma parede, documento ou paisagem limpa.

Imagens ruins para demonstracao:

- objeto muito distante;
- imagem borrada;
- foto muito escura;
- residuo cortado pela borda;
- cena com muitos objetos pequenos sem foco;
- imagem de documento, pessoa ou veiculo sem residuo.

## 12. Casos De Uso

Caso de uso 1: cadastro de usuario.

- Ator: visitante.
- Entrada: nome, e-mail e senha.
- Resultado: usuario criado e apto para login.
- Justificativa: separa historico e relatorios por usuario.

Caso de uso 2: login.

- Ator: usuario cadastrado.
- Entrada: e-mail e senha.
- Resultado: access token e refresh token.
- Justificativa: protege as rotas de analise, historico e perfil.

Caso de uso 3: onboarding.

- Ator: usuario autenticado no primeiro uso.
- Entrada: confirmacao simples.
- Resultado: usuario entende como usar a plataforma.
- Justificativa: reduz erro de uso na demonstracao.

Caso de uso 4: upload de imagem.

- Ator: usuario autenticado.
- Entrada: arquivo de imagem.
- Resultado: analise criada com imagem anotada.
- Justificativa: fluxo principal do produto.

Caso de uso 5: captura por camera.

- Ator: usuario autenticado.
- Entrada: imagem capturada pelo navegador.
- Resultado: analise criada.
- Justificativa: aproxima o uso de um cenario real mobile/notebook.

Caso de uso 6: historico.

- Ator: usuario autenticado.
- Entrada: acesso a `/history`.
- Resultado: lista de analises anteriores.
- Justificativa: permite acompanhar os testes e revisitar resultados.

Caso de uso 7: relatorio.

- Ator: usuario autenticado.
- Entrada: uma analise existente.
- Resultado: PDF com dados da analise.
- Justificativa: evidencia formal para apresentacao, estudo ou avaliacao.

Caso de uso 8: imagem sem lixo.

- Ator: usuario autenticado.
- Entrada: imagem que nao contem residuo.
- Resultado: mensagem informando que nada foi detectado.
- Justificativa: evita induzir o usuario a acreditar em falso positivo.

## 13. Como A IA Foi Preparada

O modelo usa uma taxonomia reduzida e defensavel. Em vez de tentar reconhecer dezenas de objetos comerciais, o projeto trabalha com cinco classes amplas alinhadas ao objetivo ambiental.

Fontes de dados usadas ou registradas:

- HOWA: residuos domesticos com classes alinhadas a material;
- TACO: lixo em contexto real, como ruas, praias e bosques;
- ZeroWaste: registrado como fonte futura para cenarios industriais;
- StreetView-Waste e pLitterStreet: registrados como candidatas futuras para ampliar lixo urbano.

Pipeline:

1. Baixar ou disponibilizar bases em `datasets/raw/`.
2. Extrair bases para `datasets/extracted/`.
3. Mapear classes originais para a taxonomia do produto.
4. Gerar dataset YOLO em `datasets/processed/ecovida-material-v1/`.
5. Validar contrato com `scripts/validate_dataset_contract.py`.
6. Treinar com Ultralytics.
7. Salvar melhor peso em `storage/models/ecovida-material-v1/weights/best.pt`.
8. Usar esse peso na API.

## 14. Fallbacks De Inferencia

O sistema usa o YOLO como mecanismo principal. Entretanto, imagens reais podem apresentar casos com baixa confianca, principalmente quando o objeto esta amassado, parcialmente deformado ou misturado ao ambiente.

Foram adicionados fallbacks controlados:

- fallback de `lixo_geral` para saco de lixo e descarte misto quando a inferencia principal retorna vazia;
- fallback de material de baixa confianca para objetos compactos, como uma lata amassada que aparece com deteccoes fracas;
- fallback de pilha urbana escura para montes de sacos de lixo em calcada.

Esses fallbacks nao substituem o treino. Eles existem para reduzir silencio operacional em casos que o produto precisa demonstrar, mantendo filtros de area, sobreposicao, densidade visual e classe canonica.

## 15. Caso Corrigido: Lata Amassada

Imagem analisada:

- `datasets/processed/ecovida-material-v1/images/test/howa_test_image_rgb_761.png`

Problema:

- a imagem possui uma lata amassada no chao;
- o label do dataset indica classe `3`, ou seja, `metal`;
- a inferencia padrao nao retornava deteccao.

Diagnostico:

- em baixa confianca, o detector retornava caixas sobrepostas na regiao correta;
- havia evidencias fracas de `metal`;
- a confianca padrao cortava essas predicoes.

Correcao:

- foi criado fallback de material compacto em `ModelService`;
- o fallback so roda quando a inferencia principal fica vazia;
- ele agrupa caixas fracas sobrepostas e escolhe a classe por evidencia;
- quando ha evidencias de `metal` suficientes, o resultado volta como `metal`.

Resultado esperado:

- `counts={"metal": 1}`;
- bbox sobre a lata.

## 16. Caso Corrigido: Saco De Lixo

Imagem analisada:

- `~/Downloads/images.jpeg`

Problema:

- o sistema detectava `lixo_geral`, mas o contorno ficava alto demais.

Correcao:

- o fallback passou a consolidar regioes relacionadas;
- o bbox passou a ser refinado por densidade de pixels escuros;
- a caixa final ficou alinhada ao saco, nao a parede.

Resultado validado:

- `counts={"lixo_geral": 1}`;
- bbox `[58, 43, 169, 179]`.

## 17. Caso Corrigido: Monte De Lixo Na Rua

Imagem analisada:

- `~/Downloads/OIP-4194508617.jpg`

Problema:

- a imagem mostra um monte de sacos de lixo na calcada;
- a inferencia anterior retornava vazio.

Correcao:

- foi criado fallback de pilha urbana escura;
- ele detecta grupos de componentes escuros em posicao plausivel;
- exige area, bordas e mistura visual suficiente;
- retorna `lixo_geral`.

Resultado validado:

- `counts={"lixo_geral": 1}`;
- bbox `[119, 93, 332, 208]`.

## 18. Testes Que Sustentam A Entrega

Testes unitarios:

- validam taxonomia;
- validam servicos de autenticacao;
- validam tokens;
- validam contratos de dataset;
- validam fallbacks do modelo;
- validam serializacao de analise;
- validam storage e relatorios.

Testes de integracao:

- validam auth;
- validam banco;
- validam analise;
- validam relatorios;
- validam Compose;
- validam documentacao.

Testes E2E e smoke:

- validam aceite por fase;
- validam rotas principais;
- validam boot minimo;
- validam fluxo documentado.

Comandos uteis:

```bash
python3 -m unittest tests/backend/unit/test_model_service.py -v
python3 scripts/validate_dataset_contract.py
python3 scripts/validate_docs.py
python3 scripts/run_quality_gate.py
```

## 19. Como Escolher Imagens Para Apresentar

Use imagens com:

- objeto principal visivel;
- boa iluminacao;
- pouco borrado;
- residuo ocupando area relevante da imagem;
- fundo nao excessivamente poluido;
- uma categoria clara para explicar ao avaliador.

A pasta oficial de apresentacao fica fora de `datasets/`:

- `presentation/images/`

Ela foi criada para ser versionavel e leve. A pasta contem apenas imagens pequenas e selecionadas para demonstracao ao vivo, sem carregar o dataset bruto.

Imagens validadas para demonstracao:

- `presentation/images/01-plastico-howa.jpg`: deve retornar `plastico`;
- `presentation/images/02-metal-lata-amassada-howa.jpg`: deve retornar `metal`;
- `presentation/images/03-lixo-geral-saco.jpeg`: deve retornar `lixo_geral`;
- `presentation/images/04-lixo-geral-rua.jpg`: deve retornar `lixo_geral`;
- `presentation/images/05-negativo-sem-lixo.jpg`: deve retornar sem deteccao.

Resultado da validacao real no container:

- total: 5 imagens;
- detectadas: 4;
- vazias: 1;
- ilegiveis: 0;
- falhas obrigatorias: 0;
- classes detectadas: `plastico=1`, `metal=1`, `lixo_geral=2`.

Comando usado para validar:

```bash
docker exec ecovida-api-1 python /app/scripts/validate_inference_images.py \
  --images-dir /tmp/presentation-images \
  --must-detect 01-plastico-howa.jpg \
  --must-detect 02-metal-lata-amassada-howa.jpg \
  --must-detect 03-lixo-geral-saco.jpeg \
  --must-detect 04-lixo-geral-rua.jpg \
  --out /app/storage/manual-probes/presentation-images-validation.json
```

Observacao importante:

- `papel` e `vidro` continuam no contrato do produto;
- os candidatos locais testados para `papel` e `vidro` nao ficaram estaveis o suficiente para demonstracao ao vivo;
- por rigor de apresentacao, eles nao foram incluidos na pasta final ate haver retreino ou selecao de imagens melhores.

Durante a apresentacao:

- comece por uma imagem facil;
- depois mostre uma imagem real de rua;
- depois mostre uma imagem sem lixo;
- finalize mostrando historico e relatorio.

## 20. Onde Buscar Imagens Faceis Para Demonstracao

Fontes recomendadas:

- Pexels: fotos gratuitas de sacos de lixo, rua, reciclagem e residuos urbanos;
- Pixabay: fotos gratuitas de lixo, sacolas, garrafas e reciclagem;
- Wikimedia Commons: imagens com licencas abertas, conferindo a licenca em cada pagina;
- TACO: dataset academico de lixo em contexto real;
- imagens proprias: fotos tiradas pelo apresentador, desde que nao exponham pessoas, placas ou dados sensiveis.

Links praticos:

- Pexels - Garbage Bags on Sidewalk: https://www.pexels.com/photo/garbage-bags-on-sidewalk-15041929/
- Pexels - Trash Bags near Street: https://www.pexels.com/photo/trash-bags-near-street-18563007/
- Pexels - Garbage bags near building on street: https://www.pexels.com/photo/garbage-bags-near-building-on-street-7434587/
- Pexels - A Pile of Trash Bags: https://www.pexels.com/photo/a-pile-of-trash-bags-5789369/
- Pexels - A Pile of Garbage Bags: https://www.pexels.com/photo/trash-garbage-refuse-sack-4651148/
- Pixabay - busca por trash bags: https://pixabay.com/images/search/trash%20bags/
- Pixabay - busca por garbage: https://pixabay.com/images/search/garbage/
- Wikimedia Commons - busca por aluminum can: https://commons.wikimedia.org/w/index.php?search=aluminum+can&title=Special:MediaSearch&type=image
- TACO no Zenodo: https://zenodo.org/records/3587843

Cuidados:

- evitar imagens com marcas muito evidentes quando for usar em slide publico;
- evitar pessoas identificaveis;
- registrar a fonte da imagem no slide ou em anexo;
- preferir imagens proprias para demonstracao ao vivo, quando possivel.

## 21. Roteiro De Apresentacao Para Banca

Tempo sugerido: 10 a 15 minutos.

1. Problema ambiental e motivacao.
2. Objetivo do ECO Vida.
3. Demonstracao do fluxo de usuario.
4. Explicacao da arquitetura.
5. Explicacao do dataset e das classes.
6. Demonstracao da analise com uma imagem facil.
7. Demonstracao da analise com lixo urbano.
8. Demonstracao de imagem sem deteccao.
9. Historico e relatorio.
10. Testes, validacao e limitacoes.
11. Trabalhos futuros.

Frase tecnica para defender o modelo:

```text
O sistema nao tenta reconhecer qualquer objeto do mundo. Ele trabalha com uma taxonomia reduzida e defensavel de cinco classes, validada por contrato de dataset, e usa fallbacks controlados somente quando a inferencia principal fica silenciosa em casos reais esperados.
```

## 22. Limitacoes Honestas

Limitacoes atuais:

- o modelo ainda precisa de mais imagens urbanas anotadas para producao;
- confianca baixa pode ocorrer em objetos pequenos ou deformados;
- lixo muito distante pode nao ser detectado;
- cenas muito carregadas podem gerar apenas `lixo_geral`;
- imagens sem foco ou muito escuras reduzem a qualidade;
- a seguranca atual e adequada para ambiente local academico, nao para internet publica.

Como explicar para a banca:

- o projeto demonstra uma arquitetura completa e funcional;
- a qualidade do modelo depende de dataset e treino, como qualquer solucao de visao computacional;
- as limitacoes foram documentadas e tratadas com testes e fallbacks conservadores;
- a evolucao natural e ampliar dataset urbano, reanotar casos reais e treinar mais epocas.

## 23. Trabalhos Futuros

Melhorias tecnicas:

- ampliar dataset de lixo urbano acumulado;
- adicionar conjunto fixo de homologacao visual;
- treinar por mais epocas com GPU;
- medir metricas por classe em relatorio automatizado;
- adicionar matriz de confusao resumida no README;
- versionar modelos com changelog.

Melhorias de produto:

- modo professor/aluno;
- painel com estatisticas por usuario;
- exportacao CSV;
- dicas educativas por classe;
- geolocalizacao opcional para descarte urbano;
- painel administrativo.

Melhorias de infraestrutura:

- banco PostgreSQL opcional;
- object storage para imagens;
- CI com quality gate;
- deploy em ambiente cloud;
- observabilidade com logs estruturados.

## 24. GitHub E Tamanho Do Repositorio

O dataset local nao deve ser enviado ao GitHub. Ele existe para treino e validacao local, mas e pesado demais para versionamento comum.

O que deve ir para o GitHub:

- codigo fonte;
- documentacao;
- contratos de dataset pequenos, como `data.yaml` e `datasets/active_dataset.json`;
- mapeamentos em `datasets/mappings/`;
- imagens leves de apresentacao em `presentation/images/`;
- modelo treinado final em `storage/models/ecovida-material-v1/weights/best.pt`.

O que deve ficar fora do GitHub:

- `datasets/raw/`;
- `datasets/extracted/`;
- `datasets/processed/`;
- `datasets/archived/*/images`;
- `datasets/archived/*/labels`;
- `storage/training-runs/`;
- `storage/uploads/`;
- `storage/annotated/`;
- `storage/reports/`;
- `storage/manual-probes/`;
- caches do Ultralytics.

Motivo:

- o dataset local chegou a dezenas de GB;
- o modelo final tem cerca de 6 MB e e suficiente para executar a inferencia;
- quem clonar o projeto consegue subir a aplicacao com o modelo versionado, sem precisar baixar todo o dataset imediatamente.

Antes de commitar, conferir:

```bash
git status --short
git ls-files -o --exclude-standard storage/models presentation
git ls-files -ci --exclude-standard
```

O resultado esperado e que `storage/models/ecovida-material-v1/weights/best.pt` apareca como arquivo novo versionavel, mas `datasets/raw`, `datasets/extracted` e `datasets/processed` nao aparecam como arquivos a adicionar.

## 25. Referencias

- Ultralytics YOLO: https://docs.ultralytics.com/
- FastAPI: https://fastapi.tiangolo.com/
- React: https://react.dev/
- Vite: https://vite.dev/
- Docker Compose: https://docs.docker.com/compose/
- TACO Dataset, Zenodo: https://zenodo.org/records/3587843
- TACO official site: http://tacodataset.org/
- HOWA Dataset: https://www.iuii.ua.es/datasets/howa/index.html
- ZeroWaste Dataset: https://ai.bu.edu/zerowaste/
- StreetView-Waste: https://streetview-waste.di.ubi.pt/
- Pexels License: https://www.pexels.com/license/
- Pixabay Content License Summary: https://pixabay.com/service/license-summary/
- Wikimedia Commons Licensing: https://commons.wikimedia.org/wiki/Commons:Licensing
