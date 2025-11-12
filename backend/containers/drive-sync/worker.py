"""Worker responsável por sincronizar exportações Notion -> Pinecone (docs/RUNBOOKS.md)."""

import base64
import json
import logging
from pathlib import Path
from typing import List, Dict, Any
from io import BytesIO

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaIoBaseDownload
from google.oauth2.service_account import Credentials

from base.config import get_settings
from base.utils.excel_parser import parse_tabular_file
from base.utils.embeddings import embed_texts

import sys  # noqa: E402

API_PATH = Path(__file__).resolve().parents[1] / "api" / "app"
if str(API_PATH) not in sys.path:
    sys.path.append(str(API_PATH))

from services.pinecone_service import ensure_index, upsert_documents  # type: ignore  # noqa: E402

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("drive-sync-worker")
settings = get_settings()
SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]


def _load_credentials() -> Credentials:
    """Instanciar credenciais da service account a partir de base64 no `.env`."""

    decoded = base64.b64decode(settings.google_credentials_json)
    info = json.loads(decoded)
    return Credentials.from_service_account_info(info, scopes=SCOPES)


def _build_drive_service() -> Any:
    """Criar cliente Google Drive v3 autenticado."""

    credentials = _load_credentials()
    return build("drive", "v3", credentials=credentials)


def _list_export_files(service: Any) -> List[Dict[str, Any]]:
    """Obter ficheiros relevantes (csv/xlsx) da pasta `Notion Exports`."""

    query = "name contains '.csv' or name contains '.xlsx'"
    try:
        response = service.files().list(q=query, spaces="drive", fields="files(id, name)").execute()
        return response.get("files", [])
    except HttpError as exc:
        logger.error("Erro ao listar ficheiros do Drive: %s", exc)
        return []


def _download_file(service: Any, file_id: str, filename: str) -> bytes:
    """Descarregar ficheiro completo para memória (streamed)."""

    request = service.files().get_media(fileId=file_id)
    buffer = BytesIO()
    downloader = MediaIoBaseDownload(buffer, request)
    done = False
    while not done:
        status, done = downloader.next_chunk()
        logger.debug("Download %s: %s%% concluído.", filename, int(status.progress() * 100) if status else "0")
    return buffer.getvalue()


def _infer_index_name(filename: str) -> str:
    """Mapear o nome do ficheiro para o índice Pinecone correto (docs/SCHEMA.md)."""

    lower = filename.lower()
    mapping = settings.index_mapping
    if "mission support" in lower:
        return mapping["mission_support"]
    if "client pipeline" in lower:
        return mapping["client_pipeline"]
    if "mission" in lower:
        return mapping["missions"]
    raise ValueError(f"Não foi possível mapear o ficheiro {filename} para um índice.")


def _process_file(filename: str, content: bytes) -> None:
    """Pipeline por ficheiro: parse -> embeddings -> upsert Pinecone (ver docs/SCHEMA.md)."""

    documents = parse_tabular_file(filename, content)
    texts = [doc["text"] for doc in documents]
    vectors = embed_texts(texts)
    if not vectors:
        logger.warning("Ficheiro %s não produziu vetores, ignorado.", filename)
        return
    dimension = len(vectors[0])
    index_name = _infer_index_name(filename)
    ensure_index(index_name=index_name, dimension=dimension)
    upsert_documents(index_name=index_name, vectors=vectors, documents=documents)
    logger.info("Ficheiro %s indexado no índice %s.", filename, index_name)


def run() -> None:
    """Executar ciclo completo sobre todos os ficheiros listados."""

    service = _build_drive_service()
    files = _list_export_files(service)
    for file in files:
        file_id = file["id"]
        filename = file["name"]
        try:
            content = _download_file(service, file_id, filename)
            _process_file(filename, content)
        except Exception as exc:  # noqa: BLE001
            logger.error("Falha ao processar o ficheiro %s: %s", filename, exc)


if __name__ == "__main__":
    logger.info("Worker drive-sync iniciado manualmente.")
    run()
