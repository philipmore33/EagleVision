# SOP Frontend

## Objectivo

Documentar o fluxo do dashboard e chat, assegurar consistência na experiência de utilizador e detalhar integrações com a API.

## Stack

- React + Vite + TypeScript
- TailwindCSS + shadcn/ui para componentes reutilizáveis
- Axios para chamadas HTTP autenticadas
- Zustand (se necessário futuramente) para estado global

## Fluxos Principais

### Autenticação

1. Utilizador autentica via formulário de login (futuro).
2. Token JWT é armazenado de forma segura (ex.: `localStorage` com expiração controlada).
3. `axios` adiciona header `Authorization` automaticamente.

### Dashboard

- Exibe número de índices ativos e data da última sincronização usando endpoint `/chat/indices` (ajustável).
- Botão "Reindexar Drive" chama `/drive/sync`.
- Estados de carregamento e erro são apresentados com feedback textual e visual.

### Chat

- Interface semelhante ao ChatGPT.
- Mostra mensagens do utilizador e modelo.
- Inclui fontes com título, origem e link.
- Concatena no final "Resumo das fontes".

## Boas Práticas

- Comentários linha a linha em componentes principais.
- Evitar re-renderizações desnecessárias com `useMemo`/`useCallback` quando fizer sentido.
- Validar respostas da API antes de apresentar ao utilizador.
- Tratamento explícito de erros de rede.

