from __future__ import annotations

import uuid
from collections.abc import Sequence
from typing import Any

from supabase import Client

from app.interfaces.base_vector_store import (
    BaseVectorStore,
    SimilarityHit,
    VectorRecord,
)


def _embedding_to_pgvector_literal(embedding: Sequence[float]) -> str:
    return "[" + ",".join(str(float(x)) for x in embedding) + "]"


class SupabaseVectorStore(BaseVectorStore):
    """pgvector-backed store via Supabase PostgREST + RPC ``match_doc_chunks``."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def upsert_vectors(self, records: Sequence[VectorRecord]) -> list[str]:
        if not records:
            return []

        ids: list[str] = []
        rows: list[dict[str, Any]] = []
        for r in records:
            chunk_id = r.id or str(uuid.uuid4())
            ids.append(chunk_id)
            rows.append(
                {
                    "id": chunk_id,
                    "doc_id": r.doc_id,
                    "content": r.content,
                    "metadata": r.metadata,
                    "embedding": [float(x) for x in r.embedding],
                }
            )

        self._client.table("doc_chunks").insert(rows).execute()
        return ids

    def similarity_search(
        self,
        query_embedding: Sequence[float],
        *,
        top_k: int = 5,
        doc_id: str | None = None,
    ) -> list[SimilarityHit]:
        payload: dict[str, Any] = {
            "query_embedding": _embedding_to_pgvector_literal(query_embedding),
            "match_count": top_k,
            "filter_doc_id": doc_id,
        }
        res = self._client.rpc("match_doc_chunks", payload).execute()
        rows = res.data or []
        hits: list[SimilarityHit] = []
        for row in rows:
            hits.append(
                SimilarityHit(
                    id=str(row["id"]),
                    doc_id=str(row["doc_id"]),
                    content=str(row["content"]),
                    metadata=dict(row.get("metadata") or {}),
                    score=float(row["similarity"]),
                )
            )
        return hits
