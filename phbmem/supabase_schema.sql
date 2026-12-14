-- PHB Codex pages mirrored from the Termux node.
-- Run once in the Supabase SQL editor or through the Management API.

create table if not exists public.phb_pages (
  page_id text primary key,
  ts double precision not null,
  node text,
  coherence double precision,
  content text,
  page jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

create index if not exists phb_pages_ts_idx on public.phb_pages (ts desc);

alter table public.phb_pages enable row level security;

-- Public dashboards may read pages; writes go through the service role.
drop policy if exists phb_pages_read on public.phb_pages;
create policy phb_pages_read on public.phb_pages for select using (true);
