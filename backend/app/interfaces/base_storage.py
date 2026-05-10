from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping


class BaseStorage(ABC):
    """Object storage abstraction (e.g. Supabase Storage, S3, GCS)."""

    @abstractmethod
    def upload_file(
        self,
        object_path: str,
        data: bytes,
        *,
        content_type: str | None = None,
        upsert: bool = False,
        extra_headers: Mapping[str, str] | None = None,
    ) -> str:
        """Store bytes at ``object_path`` (bucket-relative key). Returns the path/key used."""

    @abstractmethod
    def get_public_url(self, object_path: str) -> str:
        """
        Return a URL suitable for HTTP access.

        For private buckets, implementations typically return a **signed** URL
        even though the method name stays ``get_public_url`` for a stable interface.
        """
