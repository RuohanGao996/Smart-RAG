from __future__ import annotations

from collections.abc import Mapping

from supabase import Client

from app.interfaces.base_storage import BaseStorage


class SupabaseStorage(BaseStorage):
    """Supabase Storage (S3-compatible) implementation of :class:`BaseStorage`."""

    def __init__(
        self,
        client: Client,
        *,
        bucket: str,
        signed_url_expires_seconds: int = 3600,
    ) -> None:
        self._client = client
        self._bucket = bucket
        self._signed_ttl = signed_url_expires_seconds

    def upload_file(
        self,
        object_path: str,
        data: bytes,
        *,
        content_type: str | None = None,
        upsert: bool = False,
        extra_headers: Mapping[str, str] | None = None,
    ) -> str:
        opts: dict[str, str] = {
            "content-type": content_type or "application/octet-stream",
        }
        if upsert:
            opts["upsert"] = "true"
        if extra_headers:
            opts.update(dict(extra_headers))

        self._client.storage.from_(self._bucket).upload(
            object_path,
            data,
            file_options=opts,
        )
        return object_path

    def get_public_url(self, object_path: str) -> str:
        signed = self._client.storage.from_(self._bucket).create_signed_url(
            object_path,
            self._signed_ttl,
        )
        if not isinstance(signed, dict):
            raise TypeError("Unexpected signed URL response from storage client")
        url = signed.get("signedURL") or signed.get("signedUrl") or signed.get("signed_url")
        if not url:
            raise KeyError("signed URL missing from storage client response")
        return url
