# Eagle Vision AI

Eagle Vision AI é um monorepo que orquestra um sistema RAG corporativo composto por backend com FastAPI e trabalhadores de sincronização, frontend React com dashboard e chat, além de automações de indexação no Pinecone. O objetivo é permitir respostas contextuais sobre dados exportados do Notion para o Google Drive, com arquitetura modular e extensível.

## Quickstart (3 comandos)

```bash
cp .env.example .env               # configurar segredos
make backend-dev                   # servir API (FastAPI + scheduler)
make frontend-dev                  # iniciar dashboard/chat Vite
```

Para ambientes Docker, veja `docs/RUNBOOKS.md`.

## Visão Geral / Diagrama

```
Notion Exports -> Google Drive -> drive-sync worker -> Pinecone
                                           |                  \
                                           v                   -> LangChain/OpenAI -> FastAPI -> Frontend
                               Supabase codex_scrolls  <------/
```

Detalhes completos em `ARCHITECTURE.md`.

## Estrutura de Pastas

```
eagle-vision-ai/
├── README.md
├── .env.example
├── docker-compose.yml
├── .github/workflows/ci.yml
├── docs/
│   ├── SOP_Backend.md
│   ├── SOP_Frontend.md
│   └── SOP_Infra.md
├── backend/
│   ├── containers/
│   │   ├── api/
│   │   │   ├── Dockerfile
│   │   │   ├── requirements.txt
│   │   │   └── app/
│   │   │       ├── main.py
│   │   │       ├── routers/
│   │   │       │   └── chat.py
│   │   │       └── services/
│   │   │           ├── langchain_service.py
│   │   │           └── pinecone_service.py
│   │   ├── drive-sync/
│   │   │   ├── Dockerfile
│   │   │   └── worker.py
│   │   └── base/
│   │       ├── config.py
│   │       └── utils/
│   │           ├── embeddings.py
│   │           └── excel_parser.py
│   └── tests/
│       ├── test_health.py
│       ├── test_parser.py
│       └── test_embeddings.py
└── frontend/
    ├── Dockerfile
    ├── package.json
    └── src/
        ├── pages/
        │   └── Dashboard.tsx
        └── components/
            ├── ChatBox.tsx
            └── DriveSyncButton.tsx
```

## Pré-requisitos

- Docker e Docker Compose
- Python 3.11+
- Node.js 18+ com npm ou pnpm
- Conta ativa no Pinecone e OpenAI
- Credenciais de acesso à API do Google Drive

## Configuração do Ambiente

1. Crie um ficheiro `.env` na raiz com base em `.env.example`.
2. Garanta que `GOOGLE_CREDENTIALS_JSON` contém o conteúdo JSON codificado em base64.
3. Configure os índices no Pinecone respeitando as variáveis `PINECONE_INDEX_*`.

## Setup Local

### Backend

```bash
cd backend/containers/api
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Drive Sync Worker

```bash
cd backend/containers/drive-sync
python -m venv .venv
source .venv/bin/activate
pip install -r ../api/requirements.txt
python worker.py
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Execução via Docker

```bash
docker-compose up --build
```

Os serviços expõem:

- API FastAPI em `http://localhost:8000`
- Frontend em `http://localhost:5173`
- Worker em execução via cron interno

## Fluxo de Dados

1. Automação exporta bases do Notion para Google Drive em `/Notion Exports`.
2. Worker `drive-sync` lista e descarrega `.csv/.xlsx`, converte linhas em documentos e metadados.
3. Documentos são incorporados com `text-embedding-3-small` e enviados para índices Pinecone dedicados.
4. API FastAPI usa LangChain para recuperar contexto e gerar respostas com o modelo `gpt-4o`.
5. Frontend apresenta dashboard com estado e interface de chat em PT-PT.
6. Scrolls e eventos grid↔Notion são espelhados em Supabase (`infra/supabase/schema.sql`).

## Conexão LUXGRID / Notion Command Center

- Configure as variáveis `LUXGRID_KEY`, `LUXGRID_SECRET`, `NOTION_DB_COMMAND_CENTER_ID`, `LUXGRID_FREQUENCY_SIGNATURE` e `LUXGRID_WEBHOOK_URL` no `.env`.
- Use as credenciais do Supabase (`SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`) para armazenar espelhos na tabela `codex_scrolls` (schema em `infra/supabase/schema.sql`).
- Cada Pergaminho executado deve atualizar simultaneamente o Notion Command Center e o Supabase mirror, preservando `Scroll_ID`, `Commit_Link`, `Status` e `Frequency_Signature`.
- A especificação dos endpoints disponíveis encontra-se em `docs/openapi.yaml`.
- Consulte `docs/API.md`, `docs/SCHEMA.md`, `SECURITY.md`, `docs/RUNBOOKS.md` e `docs/GLOSSARY.md` para detalhes operacionais.

## Endpoints Principais

| Método | Rota          | Descrição                                  |
|--------|---------------|--------------------------------------------|
| GET    | `/health`     | Retorna estado do serviço                  |
| POST   | `/chat/query` | Recebe pergunta e devolve resposta citando fontes |
| POST   | `/drive/sync` | Dispara sincronização manual com o Drive   |

### Exemplos de curl

```bash
curl -X GET http://localhost:8000/health
```

```bash
curl -X POST http://localhost:8000/chat/query \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <TOKEN>" \
  -d '{"question":"Quais missões estão em atraso?"}'
```

```bash
curl -X POST http://localhost:8000/drive/sync \
  -H "Authorization: Bearer <TOKEN>"
```

## Autenticação

O frontend implementa fluxo de login básico JWT contra a API. Token deve ser enviado no header `Authorization`.

### Obter token de desenvolvimento

```bash
curl -X POST "http://localhost:8000/auth/token?username=demo"
```

Guarde o campo `token` retornado em `localStorage` com a chave `eaglevision_token` (ex.: via consola do navegador `localStorage.setItem("eaglevision_token", "<TOKEN>")`).

## Adicionar Nova Tabela/Índice Pinecone

1. Adicione nova variável `PINECONE_INDEX_<NOME>` no `.env`.
2. Atualize `config.py` para mapear arquivo/tabela para o índice.
3. Ajuste `excel_parser.py` se precisar de metadados específicos.
4. Corra `POST /drive/sync` para indexar dados.

## Testes

```bash
cd backend/containers/api
pytest ../../tests

cd ../../..
cd frontend
npm run test
```

## Scripts Úteis

Um `Makefile` foi adicionado para tarefas frequentes:

```bash
make backend-dev     # inicia FastAPI
make frontend-dev    # inicia Vite
make test            # backend + frontend
make lint            # ruff/black/prettier via pre-commit
```

Instale os hooks com `make setup`.

## CI/CD

O workflow GitHub Actions valida lint, testes backend e build do frontend a cada push. Consulte `docs/SOP_Infra.md` para detalhes.

## Como Testar o Chatbot

1. Assegure-se de que o worker sincronizou dados (ver dashboard ou chamar `/drive/sync`).
2. No frontend, introduza uma pergunta no chat.
3. Verifique que a resposta inclui fontes e secção "Resumo das fontes".

## Suporte

Consulte os SOPs em `docs/` para procedimentos detalhados.

> Documentação adicional: `ARCHITECTURE.md`, `SECURITY.md`, `docs/API.md`, `docs/SCHEMA.md`, `docs/RUNBOOKS.md`, `docs/GLOSSARY.md`, `docs/scrolls/`, `docs/adr/`.
