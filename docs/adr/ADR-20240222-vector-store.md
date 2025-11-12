# ADR: Escolha do Pinecone como vector store
Status: Accepted

## Context
Eagle Vision requer armazenamento vectorial gerido, com suporte a índices separados e escaláveis para missões, pipeline de clientes e suporte. Alternativas (FAISS self-hosted, Weaviate) exigiriam manutenção infra adicional.

## Decision
Adotar Pinecone Serverless (cloud=aws, region=`PINECONE_ENV`) como vector store padrão. Integração via `pinecone-client` em `backend/containers/api/app/services/pinecone_service.py` e worker `drive-sync`.

## Consequences
- **Positivos**: API simples, criação automática de índices, SLA do fornecedor.
- **Negativos**: Custo recorrente, dependência externa. Necessita gestão de chaves.
- **Riscos**: Rate limits → implementar retries futuros; dados sensíveis devem ser cifrados antes de envio se o regulamento exigir.

## Links
- Código: `app/services/pinecone_service.py`, `drive-sync/worker.py`
- Scroll: `docs/scrolls/CODX-20240222-001.md`
