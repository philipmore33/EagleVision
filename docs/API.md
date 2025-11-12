# API

## Índice
- [Autenticação](#autenticação)
- [Rotas](#rotas)
- [Erros](#erros)
- [Performance & Observabilidade](#performance--observabilidade)
- [Referências](#referências)

## Autenticação
- Endpoints protegidos utilizam `Authorization: Bearer <JWT>`.
- JWT emitido via `POST /auth/token?username=<id>` (apenas dev). Em produção usar IdP real.
- Tokens assinam `sub`, `iat`, `exp` com `JWT_SECRET` e `JWT_ALGORITHM` (ver `SECURITY.md`).

## Rotas

### GET `/health`
Retorna estado básico.
```bash
curl http://localhost:8000/health
```
Resposta:
```json
{ "status": "ok" }
```

### POST `/auth/token`
Gera JWT para desenvolvimento.
```
curl -X POST "http://localhost:8000/auth/token?username=demo"
```

### POST `/chat/query`
Gera resposta a partir do índice Pinecone.
```bash
curl -X POST http://localhost:8000/chat/query \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{ "question": "Quais missões estão em atraso?", "index": null }'
```
Resposta:
```json
{
  "answer": "…texto formatado…",
  "sources": [
    "Missão A — missions — https://notion/..."
  ]
}
```

### POST `/drive/sync`
Coloca sincronização manual em background.
```bash
curl -X POST http://localhost:8000/drive/sync \
  -H "Authorization: Bearer <TOKEN>"
```
Resposta:
```json
{
  "message": "Sincronização iniciada.",
  "scheduled_at": "2024-05-01T03:00:00Z"
}
```

> **Nota**: ROTAS `/codex/search` e `/luxgrid/sync` serão adicionadas conforme Pergaminhos CODX-2025XXXX-001 e LUX-FREQ-EV-INIT-001.

## Erros
Padrão FastAPI:
```json
{
  "detail": "Token inválido"
}
```
- 401: JWT inválido/ausente.
- 500: falha em serviços externos (OpenAI/Pinecone). Logs no backend.

## Performance & Observabilidade
- Meta p95 `/chat/query` < 300 ms para top-10 (ver Pergaminho CODX-2025XXXX-001).
- Logs em `backend/containers/api/app/routers/chat.py` e worker.
- Para tracing adicional, adotar OpenTelemetry (futuro ADR).

## Referências
- Especificação OpenAPI completa: `docs/openapi.yaml`.
- Segurança: `SECURITY.md`.
- Runbooks operacionais: `docs/RUNBOOKS.md`.
