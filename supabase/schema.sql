-- Smart-RAG Phase 0: run once in Supabase SQL Editor (public schema).
-- Requires: pgvector extension (enabled below).

create extension if not exists vector;

-- File-level metadata (one row per uploaded file).
create table if not exists public.documents (
  id uuid primary key default gen_random_uuid(),
  user_id uuid,
  filename text not null,
  storage_path text not null,
  status text not null default 'pending',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

comment on table public.documents is 'Uploaded file metadata; storage_path is key in Supabase Storage.';
comment on column public.documents.status is 'pending | processing | ready | failed';

-- Chunk text + embedding for RAG.
create table if not exists public.doc_chunks (
  id uuid primary key default gen_random_uuid(),
  doc_id uuid not null references public.documents (id) on delete cascade,
  content text not null,
  metadata jsonb not null default '{}'::jsonb,
  embedding vector(1536),
  created_at timestamptz not null default now()
);

comment on table public.doc_chunks is 'Text chunks and embeddings; metadata holds filename, storage_path, page_number, etc.';
comment on column public.doc_chunks.embedding is 'OpenAI text-embedding-3-small dimension 1536';

create index if not exists doc_chunks_doc_id_idx on public.doc_chunks (doc_id);

-- Vector index for cosine similarity search (pgvector HNSW).
-- If this fails on older instances, replace with IVFFLAT (see comment below).
create index if not exists doc_chunks_embedding_hnsw_idx
  on public.doc_chunks
  using hnsw (embedding vector_cosine_ops);

-- Alternative if HNSW is unavailable (uncomment and drop HNSW index first):
-- create index doc_chunks_embedding_ivfflat_idx on public.doc_chunks
--   using ivfflat (embedding vector_cosine_ops) with (lists = 100);

-- Keep updated_at in sync on documents (optional convenience).
create or replace function public.set_updated_at()
returns trigger
language plpgsql
as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

drop trigger if exists documents_set_updated_at on public.documents;
create trigger documents_set_updated_at
  before update on public.documents
  for each row
  execute function public.set_updated_at();

-- RLS: MVP uses FastAPI + service_role (bypasses RLS). Enable policies later if clients connect with anon key.
alter table public.documents enable row level security;
alter table public.doc_chunks enable row level security;

-- No policies = only service_role / postgres direct can access via PostgREST.
-- When you add Supabase Auth + anon client access, add policies here.
