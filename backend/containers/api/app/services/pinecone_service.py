"""Abstrações para interagir com o Pinecone (gestão de índices e queries)."""

from typing import List, Dict, Any

from pinecone import Pinecone, ServerlessSpec

from base.config import get_settings

settings = get_settings()
pinecone_client = Pinecone(api_key=settings.pinecone_api_key)


def _list_index_names() -> List[str]:
    """Obter nomes de índices existentes (normaliza resposta do SDK)."""

    indexes = pinecone_client.list_indexes()
    names: List[str] = []
    for item in indexes:
        if isinstance(item, dict):
            names.append(item.get("name", ""))
        elif hasattr(item, "name"):
            names.append(getattr(item, "name"))
        else:
            names.append(str(item))
    return [name for name in names if name]


def ensure_index(index_name: str, dimension: int) -> None:
    """Criar índice serverless se ainda não existir."""

    existing = _list_index_names()
    if index_name in existing:
        return
    pinecone_client.create_index(
        name=index_name,
        dimension=dimension,
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region=settings.pinecone_env),
    )


def upsert_documents(index_name: str, vectors: List[List[float]], documents: List[Dict[str, Any]]) -> None:
    """Inserir/atualizar vetores e metadados no índice indicado."""

    items = []
    for vector, document in zip(vectors, documents):
        items.append({"id": document["id"], "values": vector, "metadata": document["metadata"]})
    index = pinecone_client.Index(index_name)
    index.upsert(vectors=items)


def query_index(index_name: str, vector: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
    """Executar pesquisa aproximada devolvendo matches com metadados."""

    index = pinecone_client.Index(index_name)
    response = index.query(vector=vector, top_k=top_k, include_metadata=True)
    matches = getattr(response, "matches", []) or response.get("matches", [])
    return matches
