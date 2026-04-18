# Implementation Plan - ECO Vida

## 1. Objetivo do Plano

Este plano cobre a implementacao completa do estado alvo definido no `PRD.md` e no `SDS.md`, sem omitir etapas de arquitetura, dados, deploy, testes, documentacao e validacao.

Ele tambem explicita:

- quais endpoints serao criados;
- como frontend e backend se comunicarao;
- o que trafega em cada chamada;
- quando a chamada acontece;
- por que ela existe.

## 2. Premissas

- O repositorio atual e baseline, nao produto final.
- A stack alvo deve subir com `docker compose up --build`.
- O primeiro boot deve instalar dependencias e treinar o modelo quando nao houver artefato pronto.
- A entrega final de cada fase deve conter testes executados e relatorio de validacao.

## 3. Definicao de Pronto Global

O projeto sera considerado pronto quando:

1. A documentacao estiver coerente e validada por script.
2. A stack subir integralmente com Compose.
3. O banco inicializar corretamente.
4. O treino inicial acontecer automaticamente em ambiente limpo.
5. Um usuario puder se registrar, fazer login e concluir onboarding.
6. Um usuario puder criar analises autenticadas.
7. O historico e os relatorios estiverem persistidos por usuario.
8. A entrega incluir testes automatizados e relatorio de validacao.

## 4. Fase 0 - Saneamento de Dominio e Baseline

### Objetivo

Remover ambiguidades antes de codificar.

### Tarefas

1. Confirmar taxonomia oficial de classes do produto.
2. Decidir se o produto final exibira 30 classes ou categorias agregadas.
3. Congelar a lista de artefatos atuais reaproveitaveis.
4. Marcar `frontend/frontend-simple` como legado ou referencia temporaria.
5. Revisar o dataset local e consistencia de `images/` e `labels/`.

### Entregaveis

- decisao de taxonomia;
- decisao de frontend oficial;
- inventario de reaproveitamento.

### Testes e Validacao

- validacao manual de consistencia entre `data.yaml`, UX alvo e relatorios.

## 5. Fase 1 - Reestruturacao de Repositorio

### Objetivo

Preparar o monorepo para backend, frontend, infraestrutura e scripts.

### Tarefas

1. Criar estrutura clara para backend, frontend, compose e scripts.
2. Adicionar pasta de storage persistente ou volume documentado.
3. Adicionar pasta de migracoes.
4. Adicionar pasta de testes por camada.
5. Adicionar pasta de documentacao complementar se necessario.
6. Organizar a navegacao documental com `docs/HOME.md` e `docs/INDEX.md`.

### Entregaveis

- nova estrutura de diretorios;
- convencoes de nomenclatura;
- base de scripts de automacao.

### Testes e Validacao

- validacao manual da nova arvore;
- script de validacao documental ainda passando.

## 6. Fase 2 - Banco de Dados e Migracoes

### Objetivo

Introduzir persistencia central.

### Tarefas

1. Escolher camada ORM/mapeamento.
2. Configurar conexao com PostgreSQL.
3. Criar modelos de `users`, `refresh_tokens`, `user_onboarding`, `analyses`, `reports`.
4. Configurar migracoes.
5. Criar seeds minimos apenas se necessario.

### Entregaveis

- modelos de banco;
- migracoes iniciais;
- configuracao de sessao.

### Testes e Validacao

- subir banco localmente;
- aplicar migracoes do zero;
- validar rollback/reexecucao se adotado;
- relatorio de validacao da modelagem.

## 7. Fase 3 - Autenticacao e Autorizacao

### Objetivo

Implementar login, registro e sessao JWT.

### Tarefas

1. Implementar hash de senha.
2. Implementar `POST /auth/register`.
3. Implementar `POST /auth/login`.
4. Implementar emissao de access token JWT.
5. Implementar refresh token persistido.
6. Implementar `POST /auth/refresh`.
7. Implementar `POST /auth/logout`.
8. Implementar `GET /auth/me`.
9. Proteger rotas autenticadas.

### Comunicacoes

#### `POST /auth/register`

- o que: dados de registro;
- quando: criacao de conta;
- por que: persistir novo usuario.

#### `POST /auth/login`

- o que: credenciais;
- quando: acesso inicial;
- por que: iniciar sessao autenticada.

#### `POST /auth/refresh`

- o que: refresh token;
- quando: access token expira;
- por que: evitar novo login frequente.

#### `POST /auth/logout`

- o que: token de sessao;
- quando: logout explicito;
- por que: revogar sessao.

#### `GET /auth/me`

- o que: bearer token;
- quando: restauracao de sessao e montagem da nova home;
- por que: obter contexto do usuario atual.

### Entregaveis

- modulo de seguranca;
- rotas de autenticacao;
- testes de auth.

### Testes e Validacao

- cadastro com email novo;
- falha para email duplicado;
- login valido;
- login invalido;
- refresh valido;
- logout com revogacao;
- acesso negado sem token;
- relatorio final da fase.

## 8. Fase 4 - Perfil e Onboarding

### Objetivo

Criar a area inicial do usuario e o tutorial de primeiro uso.

### Tarefas

1. Criar entidade/estado de onboarding.
2. Criar endpoints de consulta e conclusao do onboarding.
3. Criar rotas/telas autenticadas do dashboard.
4. Criar tutorial curto em etapas.
5. Persistir a conclusao do onboarding.
6. Bloquear reexibicao apos conclusao.

### Comunicacoes

#### `GET /users/me/profile`

- o que: bearer token;
- quando: carregamento da area do usuario;
- por que: preencher contexto do dashboard.

#### `PATCH /users/me/profile`

- o que: alteracoes de perfil;
- quando: atualizacao de dados;
- por que: manter perfil persistido.

#### `GET /users/me/onboarding`

- o que: bearer token;
- quando: primeiro carregamento da nova home;
- por que: decidir entre tutorial e dashboard pleno.

#### `POST /users/me/onboarding/complete`

- o que: estado final do onboarding;
- quando: conclusao do tutorial;
- por que: nao reapresentar onboarding.

### Entregaveis

- telas de dashboard;
- onboarding funcional;
- persistencia do estado.

### Testes e Validacao

- primeiro login mostra onboarding;
- segundo login nao mostra onboarding;
- conclusao persiste;
- usuario autenticado acessa dashboard;
- relatorio de validacao UX basica.

## 9. Fase 5 - Frontend Oficial

### Objetivo

Substituir o frontend atual por uma SPA independente limpa e intuitiva.

### Tarefas

1. Definir stack final do frontend.
2. Criar layout base e sistema de rotas.
3. Criar paginas publicas de login e registro.
4. Criar dashboard.
5. Criar pagina de nova analise.
6. Criar pagina de historico.
7. Criar pagina de detalhe da analise.
8. Criar fluxo de expiracao/renovacao de token.
9. Definir tratamento de estados de loading e erro.

### Estrutura de Navegacao

- `/`: nova index publica
- `/login`: login explicito
- `/register`: cadastro explicito
- `/onboarding`: tutorial de primeiro uso
- `/dashboard`: nova home autenticada
- `/analyze`: nova analise
- `/history`: historico
- `/history/:analysisId`: detalhe de analise
- `/profile`: perfil

### Entregaveis

- frontend oficial;
- remocao do papel central do frontend legado;
- dockerizacao propria do frontend.

### Testes e Validacao

- smoke tests das rotas;
- fluxo de autenticacao;
- fluxo de onboarding;
- fluxo de analise;
- fluxo de historico;
- validacao visual manual desktop e mobile.

## 10. Fase 6 - Pipeline de Analise Persistida

### Objetivo

Transformar a inferencia atual em caso de uso autenticado persistido.

### Tarefas

1. Isolar a inferencia atual em servico dedicado.
2. Salvar imagem original.
3. Salvar imagem anotada.
4. Persistir contagens e deteccoes.
5. Vincular analise ao usuario.
6. Expor endpoint `POST /analyses`.
7. Expor endpoint `GET /analyses`.
8. Expor endpoint `GET /analyses/{id}`.

### Comunicacoes

#### `POST /analyses`

- o que: imagem + origem + metadados;
- quando: usuario confirma analise;
- por que: disparar inferencia e persistencia.

#### `GET /analyses`

- o que: bearer token + filtros opcionais;
- quando: dashboard e historico;
- por que: listar analises do usuario.

#### `GET /analyses/{id}`

- o que: bearer token + identificador;
- quando: detalhe da analise;
- por que: recuperar payload completo.

### Entregaveis

- pipeline de analise autenticada;
- persistencia completa da analise.

### Testes e Validacao

- criacao de analise autenticada;
- bloqueio para usuario nao autenticado;
- segregacao de historico por usuario;
- consistencia entre resposta e banco;
- relatorio da fase.

## 11. Fase 7 - Relatorios

### Objetivo

Gerar e disponibilizar relatorios persistidos.

### Tarefas

1. Definir template do PDF.
2. Implementar servico de geracao.
3. Persistir referencia do relatorio.
4. Disponibilizar download autenticado.
5. Exibir acesso ao relatorio na pagina da analise e no historico.

### Comunicacoes

#### `GET /analyses/{analysis_id}/report`

- o que: bearer token + id da analise;
- quando: usuario solicita o PDF;
- por que: entregar o artefato certo sem expor dados de outros usuarios.

#### `GET /reports/{report_id}` opcional

- o que: bearer token + id do relatorio;
- quando: arquitetura separar relatorio de analise;
- por que: permitir acesso direto a artefatos persistidos.

### Entregaveis

- relatorio PDF por analise;
- endpoints e telas de acesso.

### Testes e Validacao

- geracao de PDF apos analise;
- download autenticado;
- bloqueio entre usuarios;
- verificacao visual do conteudo do PDF;
- relatorio da fase.

## 12. Fase 8 - Treino Inicial Automatizado

### Objetivo

Automatizar o treino do modelo no primeiro boot.

### Tarefas

1. Criar script idempotente de treino.
2. Verificar se o artefato final ja existe.
3. Se nao existir, disparar treino com Ultralytics.
4. Escrever artefatos em volume persistente.
5. Registrar metadata do treino.
6. Garantir codigo de saida correto.
7. Integrar ao Compose como servico one-shot.

### Entregaveis

- script de treino;
- servico `trainer`;
- volume de modelos;
- documentacao do tempo esperado de boot.

### Testes e Validacao

- ambiente limpo sem modelo;
- boot com treino automatico;
- segundo boot sem retreino desnecessario;
- `FORCE_RETRAIN=true` se adotado;
- relatorio da fase.

## 13. Fase 9 - Docker Compose Completo

### Objetivo

Orquestrar a stack completa com um unico comando.

### Tarefas

1. Criar `compose.yml` com `db`, `trainer`, `api`, `web` e opcionais.
2. Adicionar volumes nomeados.
3. Adicionar healthchecks.
4. Configurar `depends_on` com condicoes corretas.
5. Adicionar `.env.example`.
6. Garantir builds reproduziveis.

### Entregaveis

- stack Compose completa;
- instrucoes de uso atualizadas.

### Testes e Validacao

- `docker compose up --build` em ambiente limpo;
- verificacao da ordem de boot;
- verificacao de readiness do banco;
- verificacao da liberacao da API apenas apos treino;
- relatorio da fase.

## 14. Fase 10 - Testes Automatizados

### Objetivo

Estabelecer cobertura minima confiavel.

### Tarefas

1. Criar testes unitarios backend.
2. Criar testes de integracao backend.
3. Criar testes frontend.
4. Criar smoke tests de Compose.
5. Criar validacao do fluxo principal autenticado.
6. Incluir testes no processo de entrega.

### Entregaveis

- suites de teste por camada;
- comando(s) padronizados de execucao.

### Testes e Validacao

- todas as suites executando localmente;
- relatorio consolidado de resultados.

## 15. Fase 11 - Documentacao Final

### Objetivo

Fechar o ciclo entre implementacao e contexto.

### Tarefas

1. Atualizar `PRD.md`.
2. Atualizar `SDS.md`.
3. Atualizar README de uso e operacao.
4. Registrar arquitetura final.
5. Registrar plano de testes e validacao.
6. Registrar troubleshooting de boot e treino.

### Entregaveis

- documentacao final coerente;
- checklist operacional.

### Testes e Validacao

- executar script de validacao documental;
- revisar links, comandos e premissas.

## 16. Fase 12 - Homologacao Final

### Objetivo

Validar o produto como incremento integravel e demonstravel.

### Tarefas

1. Rodar stack completa em ambiente limpo.
2. Cadastrar usuario.
3. Fazer login.
4. Completar onboarding.
5. Executar analise.
6. Verificar historico.
7. Baixar relatorio.
8. Reiniciar stack e verificar persistencia.
9. Reexecutar validador documental.

### Entregaveis

- relatorio final de homologacao;
- lista de pendencias remanescentes.

## 17. Matriz de Dependencias

### Dependencias Criticas

- Fase 0 antes de qualquer codificacao estrutural.
- Fase 2 antes da Fase 3 e Fase 6.
- Fase 3 antes da Fase 4, Fase 6 e Fase 7.
- Fase 5 pode avancar em paralelo apos definicao da API de auth.
- Fase 8 deve estar pronta antes da Fase 9 encerrar.
- Fase 10 e 11 acompanham todas as fases, mas fecham formalmente antes da homologacao.

## 17.1 Matriz de Endpoints

### Autenticacao

- `POST /auth/register`
- `POST /auth/login`
- `POST /auth/refresh`
- `POST /auth/logout`
- `GET /auth/me`

### Usuario

- `GET /users/me/profile`
- `PATCH /users/me/profile`
- `GET /users/me/onboarding`
- `POST /users/me/onboarding/complete`

### Analises

- `POST /analyses`
- `GET /analyses`
- `GET /analyses/{analysis_id}`

### Relatorios

- `GET /analyses/{analysis_id}/report`
- `GET /reports/{report_id}` opcional

### Infra

- `GET /health`
- `GET /ready`

## 17.2 Sequencia de Comunicacao da Nova Index para a Nova Home

1. Usuario acessa `/`.
2. Se registrar: `POST /auth/register`.
3. Se logar: `POST /auth/login`.
4. Frontend valida sessao: `GET /auth/me`.
5. Frontend verifica onboarding: `GET /users/me/onboarding`.
6. Se onboarding pendente, navega para `/onboarding`.
7. Ao concluir: `POST /users/me/onboarding/complete`.
8. Frontend navega para `/dashboard`.
9. Dashboard carrega resumo: `GET /analyses`.

## 17.3 Sequencia de Comunicacao da Analise

1. Usuario entra em `/analyze`.
2. Envia imagem via `POST /analyses`.
3. Backend processa, persiste e retorna identificador.
4. Frontend abre `/history/:analysisId`.
5. Pagina consulta `GET /analyses/{analysis_id}`.
6. Ao pedir PDF, frontend chama `GET /analyses/{analysis_id}/report`.

## 18. Requisitos de Relatorio por Fase

Cada fase deve encerrar com:

- resumo do que foi implementado;
- arquivos alterados;
- testes executados;
- validacoes manuais;
- falhas encontradas;
- riscos remanescentes;
- proximos passos.

## 19. Script de Validacao Documental

O projeto deve manter um script que verifique, no minimo:

- existencia de `PRD.md`, `SDS.md` e deste plano;
- existencia de `docs/HOME.md` e `docs/INDEX.md`;
- presenca de secoes sobre login, JWT, onboarding, area do usuario, historico, relatorios, docker compose, treino inicial, testes e validacao;
- existencia de referencias externas oficiais;
- coerencia minima da estrutura documental.

## 20. Referencias

- `PRD.md`
- `SDS.md`
- https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/
- https://docs.docker.com/compose/how-tos/startup-order/
- https://docs.docker.com/reference/cli/docker/compose/up/
- https://docs.ultralytics.com/
