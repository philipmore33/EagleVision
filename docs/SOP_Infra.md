# SOP Infra

## Objectivo

Definir procedimentos para setup de Docker, CI/CD e gestão de ambientes Eagle Vision AI.

## Docker

1. Criar `.env` com credenciais e apontadores para índices.
2. Executar `docker-compose up --build`.
3. Confirmar que serviços expõem portas corretas.
4. Monitorizar logs dos containers `api` e `drive-sync` para sincronização inicial.

## CI/CD

- Workflow GitHub Actions (`.github/workflows/ci.yml`) executa testes backend e build frontend.
- Branch principal: `main`.
- Branch de desenvolvimento: `develop`.
- Pull requests devem passar na pipeline antes de merge.

## Gestão de Segredos

- Usar GitHub Actions Secrets para chaves de API.
- Para ambientes de produção, preferir gestores tipo AWS Secrets Manager ou GCP Secret Manager.

## Observabilidade

- Log estruturado via `logging` Python e consola do frontend.
- Futuro: integrar com ferramentas como Grafana ou Datadog.

