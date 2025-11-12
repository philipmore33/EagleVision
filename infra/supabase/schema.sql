-- Supabase schema para registar Pergaminhos sincronizados
create table if not exists public.codex_scrolls (
    id uuid primary key default gen_random_uuid(),
    scroll_id text not null,
    title text not null,
    description text,
    commit_link text,
    status text not null default 'pending',
    frequency_signature text,
    synced_at timestamptz not null default now(),
    extra jsonb default '{}'::jsonb
);

comment on table public.codex_scrolls is 'Linhas de sincronização entre Codex Lux e Notion Command Center.';
