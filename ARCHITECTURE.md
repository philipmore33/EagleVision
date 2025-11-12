# ARCHITECTURE

## Índice
- [Contexto](#contexto)
- [Módulos](#módulos)
- [Fluxos de Dados](#fluxos-de-dados)
- [Dependências Externas](#dependências-externas)
- [Falhas Esperadas e Mitigações](#falhas-esperadas-e-mitigações)
- [Observabilidade](#observabilidade)

## Contexto
Eagle Vision (Codex Lux) é um sistema RAG corporativo. O backend FastAPI coordena sincronização de dados (Google Drive → Pinecone), expõe endpoints de chat e operações LUXGRID. O frontend React oferece dashboard e chat. Workers independentes tratam pipeline ETL e indexação.

## Módulos

| Pasta | Função | Interfaces |
|-------|--------|------------|
| `backend/containers/api` | API FastAPI, autenticação JWT, endpoints `/chat/query`, `/drive/sync`, `/auth/token`, `/health`, futuros `/codex/*`. | HTTP/JSON (ver `docs/API.md`). |
| `backend/containers/base` | Configuração partilhada e utilitários (embeddings, parsing). | Importado por API e workers. |
| `backend/containers/drive-sync` | Worker que liga ao Google Drive, processa ficheiros e faz upsert em Pinecone. | Agendado pela API ou executado standalone. |
| `frontend` | Dashboard React/Vite, componentes `ChatBox`, `DriveSyncButton`. | Consome API HTTP + local storage token. |
| `infra/supabase` | Esquema `codex_scrolls` para espelho de Pergaminhos. | SQL (executado via Supabase). |
| `docs` | Conhecimento operacional (SOP, API, SCHEMA, RUNBOOKS, Scrolls, ADR). | Lido por humanos. |

## Fluxos de Dados

```
Notion Export -> Google Drive -> drive-sync worker
        |                            |
        v                            v
    Supabase mirror <---- Pinecone <---- embeddings
        ^                            |
        |                            v
Frontend React <---- FastAPI <---- LangChain/OpenAI
```

- **Ingestão**: `drive-sync/worker.py` descarrega CSV/XLSX exportados do Notion, normaliza (`excel_parser`), gera embeddings (`base/utils/embeddings.py`) e envia para Pinecone (`pinecone_service`).
- **Serviço**: `langchain_service` cria contexto a partir de Pinecone e chama OpenAI para gerar respostas. Router `chat.py` autentica via JWT e expõe endpoints.
- **LUXGRID**: futuros módulos sincronizam Pergaminhos com Notion + Supabase (ver `docs/notion_mapping.md` e `infra/supabase/schema.sql`).

## Dependências Externas
- **OpenAI**: geração de embeddings e respostas (`OPENAI_API_KEY`).
- **Pinecone**: armazenamento vectorial (`PINECONE_API_KEY`, `PINECONE_ENV`).
- **Google Drive API**: fonte de dados (service account JSON).
- **Supabase**: mirror operacional (`SUPABASE_*`).
- **Notion API**: Command Center (LUXGRID).

## Falhas Esperadas e Mitigações

| Falha | Detectar | Mitigar |
|-------|----------|---------|
| Expiração de tokens OpenAI/Pinecone | Logs FastAPI/worker | Rotacionar chaves no `.env`, reiniciar serviços. |
| Cron mal configurado | Log `Expressão cron inválida` | Ajustar `SCHEDULER_CRON`, reiniciar API. |
| Timeout Pinecone | Resposta vazia no chat | Implementar retries (futuro ADR), monitorizar `p95` (docs/API.md). |
| PII em logs | Revisar `logging` | Usar `SECURITY.md` para redigir políticas de masking. |

## Observabilidade
- Logs estruturados via `logging` Python; níveis INFO/ERROR.
- Dashboard frontend mostra `health` e estado de sincronização.
- CI executa pytest + build Vite (`.github/workflows/ci.yml`).
- Para métricas avançadas ver ADR futuro (p.e. Prometheus). Entretanto, logs são a principal fonte de verdade.
