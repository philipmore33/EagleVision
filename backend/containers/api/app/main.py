"""Aplicação FastAPI principal do Eagle Vision.

Responsabilidades:
- Configurar middleware, autenticação de desenvolvimento e saúde.
- Incluir routers de chat/drive.
- Agendar sincronizações do worker `drive-sync`.
"""

from datetime import datetime, timedelta
import logging
from typing import Optional, Dict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler
from jose import jwt
from pydantic import BaseModel

from base.config import get_settings
from app.routers.chat import router as chat_router
from app.routers.chat import perform_drive_sync

# Configura logging de arranque (nível INFO adequado ao ambiente dev).
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("eagle-vision-api")
settings = get_settings()
app = FastAPI(title="Eagle Vision API", version="0.1.0")
scheduler = BackgroundScheduler(timezone="UTC")


class TokenResponse(BaseModel):
    """Resposta canónica para /auth/token (usada em ambientes de desenvolvimento)."""

    token: str
    expires_at: datetime


app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_base_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)


def create_access_token(subject: str, expires_delta: Optional[timedelta] = None) -> TokenResponse:
    """Gerar um JWT assinado para desenvolvimento (ver docs/API.md#autenticação).

    Args:
        subject: Identificador do utilizador (armazenado em `sub`).
        expires_delta: Duração customizada; default 1h.

    Returns:
        TokenResponse: token codificado + timestamp de expiração.
    """

    now = datetime.utcnow()
    expire = now + (expires_delta or timedelta(hours=1))
    payload = {"sub": subject, "iat": now.timestamp(), "exp": expire.timestamp()}
    encoded = jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return TokenResponse(token=encoded, expires_at=expire)


@app.post("/auth/token", response_model=TokenResponse)
def issue_token(username: str) -> TokenResponse:
    """Emitir tokens de desenvolvimento rapidamente (NÃO usar em produção)."""

    return create_access_token(subject=username)


@app.get("/health")
def healthcheck() -> Dict[str, str]:
    """Confirmar que a API e dependências básicas arrancaram."""

    return {"status": "ok"}


def schedule_drive_sync() -> None:
    """Criar job cron responsável por disparar o worker `drive-sync`.

    - Usa `_parse_cron` para validar a expressão humana configurada em `.env`.
    - Evita jobs duplicados com `replace_existing=True`.
    - Documentação operacional: docs/RUNBOOKS.md#reindexação-de-dados.
    """

    scheduler.add_job(
        perform_drive_sync,
        "cron",
        id="drive-sync-job",
        replace_existing=True,
        **_parse_cron(settings.scheduler_cron),
    )
    if not scheduler.running:
        scheduler.start()


def _parse_cron(cron_expr: str) -> Dict[str, str]:
    """Converter string cron (min hora dia mês dow) em kwargs APScheduler."""

    parts = cron_expr.split()
    if len(parts) != 5:
        logger.warning("Expressão cron inválida, a usar 0 3 * * *.")
        parts = ["0", "3", "*", "*", "*"]
    return {
        "minute": parts[0],
        "hour": parts[1],
        "day": parts[2],
        "month": parts[3],
        "day_of_week": parts[4],
    }


@app.on_event("startup")
def on_startup() -> None:
    """Hook FastAPI → agenda sincronizações e regista heartbeat."""

    logger.info("Aplicação FastAPI iniciada.")
    schedule_drive_sync()


@app.on_event("shutdown")
def on_shutdown() -> None:
    """Garantir shutdown limpo do scheduler (evita threads órfãs)."""

    logger.info("Aplicação FastAPI a encerrar.")
    if scheduler.running:
        scheduler.shutdown(wait=False)
