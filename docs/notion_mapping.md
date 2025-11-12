# Notion Command Center Mapping

| Campo Notion             | Origem no Codex Lux                        |
|--------------------------|--------------------------------------------|
| `Title`                  | `Pergaminho` > título                      |
| `Scroll_ID`              | Identificador único do Pergaminho          |
| `Commit_Link`            | URL do commit/PR que materializa a missão  |
| `Description`            | Resumo técnico da alteração                |
| `Status`                 | Estado (`pending`, `synced`, `deployed`)   |
| `Frequency_Signature`    | Valor de `LUXGRID_FREQUENCY_SIGNATURE`     |
| `Timestamp`              | Hora UTC de sincronização                  |

Configure as seguintes variáveis de ambiente:

- `LUXGRID_KEY`: token de acesso à API Notion Command Center.
- `NOTION_DB_COMMAND_CENTER_ID`: ID da base de dados alvo.
- `LUXGRID_SECRET`: segredo utilizado para assinar payloads (`SHA256`).

Logs e espelhos adicionais são persistidos em `Supabase.public.codex_scrolls`. O webhook de confirmação deve chamar `/luxgrid/sync` com `{ "scroll_synced": true }`.
