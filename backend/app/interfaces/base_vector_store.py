from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class VectorRecord:
    doc_id: str
    content: str
    metadata: dict[str, Any]
    embedding: list[float]
    id: str | None = None


@dataclass(frozen=True, slots=True)
class SimilarityHit:
    id: str
    doc_id: str
    content: str
    metadata: dict[str, Any]
    score: float


class BaseVectorStore(ABC):
    """Vector persistence and similarity search (implementation-agnostic)."""

    @abstractmethod
    def upsert_vectors(self, records: Sequence[VectorRecord]) -> list[str]:
        """Insert or update chunk rows. Returns chunk ids (database primary keys)."""

    @abstractmethod
    def similarity_search(
        self,
        query_embedding: Sequence[float],
        *,
        top_k: int = 5,
        doc_id: str | None = None,
    ) -> list[SimilarityHit]:
        """Return the top-k nearest chunks (cosine similarity, higher is better)."""
