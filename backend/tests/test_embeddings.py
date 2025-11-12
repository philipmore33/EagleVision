from typing import List
import sys
from pathlib import Path

import pytest

sys.path.append(str(Path(__file__).resolve().parents[1]))

from backend.containers.base.utils import embeddings  # noqa: E402


class DummyEmbeddingItem:
    def __init__(self, embedding: List[float]):
        self.embedding = embedding


class DummyEmbeddingResponse:
    def __init__(self, data):
        self.data = data


def test_embed_texts_returns_vectors(monkeypatch: pytest.MonkeyPatch):
    def fake_create(*args, **kwargs):
        return DummyEmbeddingResponse([DummyEmbeddingItem([0.1, 0.2, 0.3])])

    monkeypatch.setattr(embeddings.openai_client.embeddings, "create", fake_create)
    vectors = embeddings.embed_texts(["teste"])
    assert vectors == [[0.1, 0.2, 0.3]]
