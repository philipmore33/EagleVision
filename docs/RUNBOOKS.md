# RUNBOOKS

## Índice
- [Arranque Local](#arranque-local)
- [Reindexação de Dados](#reindexação-de-dados)
- [Rotação de Chaves](#rotação-de-chaves)
- [Rollback de Deploy](#rollback-de-deploy)
- [Hotfix Emergencial](#hotfix-emergencial)

## Arranque Local
1. Copiar `.env.example` → `.env` e preencher segredos.
2. Backend:
   ```bash
   cd backend/containers/api
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```
3. Frontend:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
4. Worker opcional:
   ```bash
   cd backend/containers/drive-sync
   python worker.py
   ```

## Reindexação de Dados
1. Garantir exportação Notion atualizada no Google Drive (/Notion Exports).
2. Disparar `POST /drive/sync` com token válido.
3. Monitorizar logs `drive-sync` para confirmar `indexado no índice ...`.
4. Validar via `POST /chat/query`.

## Rotação de Chaves
1. Atualizar secretos no gestor (GitHub Secrets / Vault).
2. Atualizar `.env` local e em servidores.
3. Reiniciar containers (`docker-compose up --build`).
4. Verificar `GET /health` e logs de inicialização.

## Rollback de Deploy
1. Identificar commit estável (`git log`).
2. `git checkout <commit>` no servidor ou reverter PR.
3. Rebuild Docker images.
4. Atualizar Notion Scroll com estado `rolled back` (ver `docs/scrolls/`).

## Hotfix Emergencial
1. Criar branch `hotfix/<slug>`.
2. Aplicar patch mínimo, adicionar testes.
3. Executar `make lint && make test`.
4. Deploy direto em produção após aprovação.
5. Atualizar `CHANGELOG.md` e Pergaminho correspondente.
