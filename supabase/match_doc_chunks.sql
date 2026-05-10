-- Run once in Supabase SQL Editor after schema.sql (Phase 1).
-- Enables cosine-distance retrieval for LangGraph / RAG.

drop function if exists public.match_doc_chunks(vector(1536), integer, uuid);
drop function if exists public.match_doc_chunks(text, integer, uuid);

create or replace function public.match_doc_chunks (
  query_embedding text,
  match_count int default 5,
  filter_doc_id uuid default null
)
returns table (
  id uuid,
  doc_id uuid,
  content text,
  metadata jsonb,
  similarity double precision
)
language sql
stable
as $$
  select
    c.id,
    c.doc_id,
    c.content,
    c.metadata,
    1 - (c.embedding <=> query_embedding::vector(1536)) as similarity
  from public.doc_chunks c
  where c.embedding is not null
    and (filter_doc_id is null or c.doc_id = filter_doc_id)
  order by c.embedding <=> query_embedding::vector(1536)
  limit greatest(match_count, 1);
$$;

comment on function public.match_doc_chunks is
  'Top-k chunks by cosine distance; similarity = 1 - (embedding <=> query). query_embedding: pgvector text literal e.g. [0.1,0.2,...]';

grant execute on function public.match_doc_chunks(text, integer, uuid) to service_role;
