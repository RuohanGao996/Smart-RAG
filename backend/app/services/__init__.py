from __future__ import annotations

from app.core.config import Settings, get_settings
from app.interfaces.base_storage import BaseStorage
from app.interfaces.base_vector_store import BaseVectorStore
from app.services.supabase_client import make_supabase_client
from app.services.supabase_storage import SupabaseStorage
from app.services.supabase_vector_store import SupabaseVectorStore


def supabase_storage_from_settings(settings: Settings | None = None) -> BaseStorage:
    s = settings or get_settings()
    client = make_supabase_client(s)
    return SupabaseStorage(
        client,
        bucket=s.supabase_storage_bucket,
        signed_url_expires_seconds=s.supabase_storage_signed_url_expires_seconds,
    )


def supabase_vector_store_from_settings(settings: Settings | None = None) -> BaseVectorStore:
    s = settings or get_settings()
    client = make_supabase_client(s)
    return SupabaseVectorStore(client)
