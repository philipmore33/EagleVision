# SCHEMA

## Índice
- [Tabela Supabase](#tabela-supabase)
- [Pinecone Index Mapping](#pinecone-index-mapping)
- [Política de Migrações](#política-de-migrações)
- [Exemplos de Consultas](#exemplos-de-consultas)

## Tabela Supabase
Definida em `infra/supabase/schema.sql`.

| Coluna | Tipo | Descrição |
|--------|------|-----------|
| `id` | `uuid` | PK gerada no servidor. |
| `scroll_id` | `text` | Identificador único do Pergaminho (ex: `CODX-20250210-001`). |
| `title` | `text` | Título do Scroll. |
| `description` | `text` | Resumo técnico. |
| `commit_link` | `text` | URL do commit/PR. |
| `status` | `text` | `pending`, `synced`, `deployed`. |
| `frequency_signature` | `text` | Valor de `LUXGRID_FREQUENCY_SIGNATURE`. |
| `synced_at` | `timestamptz` | Hora em que a linha foi espelhada. |
| `extra` | `jsonb` | Campo flexível para payloads assinados. |

## Pinecone Index Mapping
Mantido em `backend/containers/base/config.py`.

| Nome lógico | Variável `.env` | Uso |
|-------------|-----------------|-----|
| `missions` | `PINECONE_INDEX_MISSIONS` | Base principal de missões. |
| `client_pipeline` | `PINECONE_INDEX_CLIENT_PIPELINE` | Estados comerciais. |
| `mission_support` | `PINECONE_INDEX_MISSION_SUPPORT` | Conhecimento de suporte. |

## Política de Migrações
- Alterações SQL devem gerar ficheiros sob `infra/supabase/migrations/<timestamp>_descrição.sql`.
- Atualize `docs/SCHEMA.md` e referencie em `CHANGELOG.md`.
- Para Pinecone, atualize `.env.example` e `config.py`.

## Exemplos de Consultas
Listar Scrolls sincronizados:
```sql
select scroll_id, status, synced_at
from public.codex_scrolls
order by synced_at desc
limit 20;
```

Filtrar por estado:
```sql
select *
from public.codex_scrolls
where status = 'pending';
```
