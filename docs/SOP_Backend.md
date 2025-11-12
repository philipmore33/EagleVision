# SOP Backend

## Objectivo

Descrever o fluxo de sincronização `drive-sync`, a lógica de indexação no Pinecone e a integração com a API FastAPI.

## Fluxo Drive Sync

1. Agendador APScheduler da API invoca o endpoint interno ou chama a fila para o worker.
2. Worker autentica com a Google Drive API usando credenciais de serviço fornecidas em `GOOGLE_CREDENTIALS_JSON`.
3. Worker lista ficheiros em `/Notion Exports`, filtrando apenas `csv` e `xlsx`.
4. Cada ficheiro é descarregado para memória e processado com pandas.
5. `excel_parser` transforma cada linha em texto concatenado `Coluna: Valor`, mantendo metadados dinâmicos e o campo `url`.
6. `embeddings` gera embeddings com `text-embedding-3-small`.
7. Documentos são enviados para o índice Pinecone correto. Se índice não existir, é criado automaticamente com dimensões do modelo.

## Responsabilidades dos Módulos

- `base/config.py`: lê variáveis de ambiente, mapeia tabelas para índices.
- `base/utils/excel_parser.py`: parsing, normalização e validação de dados.
- `base/utils/embeddings.py`: abstração de embeddings OpenAI.
- `drive-sync/worker.py`: orquestração completa do fluxo e comunicação com Pinecone.
- `api/app/services/*`: consumo dos índices, geração de respostas via LangChain e apresentação formatada.

## Boas Práticas

- Nenhum dado sensível em logs.
- Tratar exceções de I/O com mensagens claras.
- Garante idempotência: múltiplas execuções não devem criar duplicados.
- Testes unitários para parser, embeddings e endpoint `/health`.

