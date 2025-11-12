# SECURITY

## Índice
- [Princípios](#princípios)
- [Ameaças Prioritárias](#ameaças-prioritárias)
- [Segredos & Configuração](#segredos--configuração)
- [PII e Logs](#pii-e-logs)
- [Autenticação e Autorização](#autenticação-e-autorização)
- [Integrações Externas](#integrações-externas)
- [Resposta a Incidentes](#resposta-a-incidentes)

## Princípios
- Least privilege: tokens específicos para cada serviço (OpenAI, Pinecone, Supabase, Notion).
- Falhas visíveis: logar erros com contexto mas sem PII ou segredos.
- Integridade: todas as sincronizações LUXGRID devem ser assinadas com `SHA256` + `LUXGRID_SECRET`.

## Ameaças Prioritárias
| Vetor | Mitigação |
|-------|-----------|
| Compromisso de tokens `.env` | Não commitar `.env`; usar gestores de segredos em CI/CD. |
| Ataques ao endpoint `/chat/query` | Requer JWT Bearer; adicionar rate-limit (backlog CODX-2025XXXX-001). |
| Dados sensíveis em logs | Apenas hashes/id são registados; rever `logger` em routers/serviços. |
| Leakage via Supabase mirror | Campos `extra` devem omitir PII; cifrar payload com `LUXGRID_SECRET`. |

## Segredos & Configuração
- `OPENAI_API_KEY`, `PINECONE_API_KEY`, `GOOGLE_CREDENTIALS_JSON`, `SUPABASE_*`, `LUXGRID_*`.
- Guardados em `.env` (ver `.env.example`), nunca em código.
- Python leia via `pydantic_settings` em `backend/containers/base/config.py`.

## PII e Logs
- Não logar perguntas completas; ao implementar `knowledge-search` mascarar ou hash (ver Pergaminho CODX-2025XXXX-001).
- Worker Drive loga nomes de ficheiros mas não conteúdos.
- Para conformidade GDPR, manter retenção máx. 30 dias (política futura).

## Autenticação e Autorização
- JWT Bearer (`/auth/token`) com `JWT_SECRET` e `JWT_ALGORITHM`.
- Endpoints críticos (`/chat/query`, `/drive/sync`) usam `HTTPBearer`.
- Futuro: integrar source-of-truth (e.g. Supabase Auth) e scoping de permissões (ver ADR a criar).

## Integrações Externas
- **OpenAI**: requests contêm texto de utilizador → garantir consentimento.
- **Pinecone**: contém embeddings; tratar como sensíveis.
- **Notion Command Center**: todos os Scrolls devem ter assinaturas e ser sincronizados com Supabase.
- **Supabase**: use chaves diferentes para cliente (`ANON`) e backend (`SERVICE_ROLE_KEY`).

## Resposta a Incidentes
1. Revogar tokens comprometidos.
2. Atualizar `.env` seguros e reiniciar serviços (ver `docs/RUNBOOKS.md`).
3. Comunicar ao LUXGRID (Notion + Supabase) estado do incidente.
