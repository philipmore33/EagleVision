"""Helper para gerar embeddings OpenAI reutilizados por API e worker."""

from typing import List

from openai import OpenAI

from base.config import get_settings

settings = get_settings()
openai_client = OpenAI(api_key=settings.openai_api_key)


def embed_texts(texts: List[str]) -> List[List[float]]:
    """Converter lista de textos em vetores float."""

    if not texts:
        return []
    response = openai_client.embeddings.create(model=settings.embedding_model, input=texts)
    vectors = [item.embedding for item in response.data]
    return vectors
