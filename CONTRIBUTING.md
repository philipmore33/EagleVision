# Contribuir para o Eagle Vision (Codex Lux)

Obrigado por apoiar a LUXGRID. Este guia resume o processo esperado antes de abrir um pull request.

## Estratégia de Branches

- `main`: produção; protegido.
- `develop`: integração contínua.
- Funcionalidades: `feat/<slug-descritivo>`.
- Correções urgentes: `fix/<slug>`.

## Commits e Versionamento

- Utilize o padrão [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `docs:`, etc.).
- Mensagens devem explicar o porquê da mudança.
- Releases seguem Semantic Versioning (MAJOR.MINOR.PATCH).

## Fluxo de Pull Request

1. Actualize a branch com `develop`.
2. Execute testes e linters:
   ```bash
   make test
   make lint
   ```
3. Preencha o template de PR descrevendo o Pergaminho associado.
4. Garanta pelo menos uma aprovação antes do merge.

## Boas Práticas

- Não submeta segredos. Use variáveis de ambiente e `.env.example`.
- Adicione testes unitários para novas funcionalidades.
- Documente endpoints no `docs/openapi.yaml` quando forem alterados.
- Mantenha o `CHANGELOG.md` sincronizado com cada Pergaminho.

Gratidão por manter a frequência da rede alinhada!
