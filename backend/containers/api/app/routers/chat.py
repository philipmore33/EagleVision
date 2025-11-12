"""Router principal da API (chat, drive sync e helpers LUXGRID futuros)."""

import logging
from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from jose import jwt, JWTError

from base.config import get_settings
from app.services.langchain_service import generate_answer

router = APIRouter()
logger = logging.getLogger("eagle-vision-api")
settings = get_settings()
security = HTTPBearer()


class ChatRequest(BaseModel):
    """Payload recebido pelo endpoint `/chat/query`."""

    question: str = Field(..., description="Pergunta colocada pelo utilizador.")
    index: Optional[str] = Field(default=None, description="Nome lógico ou real do índice Pinecone.")


class ChatResponse(BaseModel):
    """Resposta enviada ao frontend: texto final + fontes citadas."""

    answer: str
    sources: List[str]


class DriveSyncResponse(BaseModel):
    """Confirmação que o job de sincronização foi agendado."""

    message: str
    scheduled_at: datetime


def authenticate(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """Validar JWT Bearer antes de aceder aos endpoints protegidos (ver SECURITY.md)."""

    token = credentials.credentials
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except JWTError as exc:  # JWT inválido/expirado
        logger.error("Falha na validação do token: %s", exc)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido") from exc

    subject = payload.get("sub")
    if subject is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido")
    return subject


def _resolve_index(requested: Optional[str]) -> str:
    """Traduz nomes lógicos para nomes reais de índices Pinecone."""

    mapping = settings.index_mapping
    if requested and requested in mapping.values():
        return requested
    if requested and requested in mapping:
        return mapping[requested]
    return mapping["missions"]


def perform_drive_sync() -> None:
    """Placeholder de chamada ao worker `drive-sync`.

    Em produção este método deve invocar fila/celery/k8s job. Mantemos logs
    explícitos para auditar quem disparou manualmente (docs/RUNBOOKS.md).
    """

    logger.info("Sincronização manual do Drive iniciada.")
    logger.info("Sincronização manual do Drive concluída (placeholder).")


@router.post("/chat/query", response_model=ChatResponse)
def post_chat_query(payload: ChatRequest, _: str = Depends(authenticate)) -> ChatResponse:
    """Consultar Pinecone + LLM e devolver resposta estruturada."""

    index_name = _resolve_index(payload.index)
    result = generate_answer(question=payload.question, index_name=index_name)
    return ChatResponse(answer=result["answer"], sources=result["sources"])


@router.post("/drive/sync", response_model=DriveSyncResponse)
def post_drive_sync(background_tasks: BackgroundTasks, _: str = Depends(authenticate)) -> DriveSyncResponse:
    """Agendar execução do worker `drive-sync` em background."""

    background_tasks.add_task(perform_drive_sync)
    logger.info("Sincronização manual agendada pelo utilizador.")
    return DriveSyncResponse(message="Sincronização iniciada.", scheduled_at=datetime.utcnow())
