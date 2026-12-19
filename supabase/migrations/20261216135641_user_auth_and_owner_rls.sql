alter table public.study_materials
    add column user_id uuid not null references auth.users (id) on delete cascade;
alter table public.recruiting_opportunities
    add column user_id uuid not null references auth.users (id) on delete cascade;
alter table public.recruiting_details
    add column user_id uuid not null references auth.users (id) on delete cascade;
alter table public.recruiting_conversations
    add column user_id uuid not null references auth.users (id) on delete cascade;

create index idx_study_materials_user_id on public.study_materials (user_id);
create index idx_recruiting_opportunities_user_id on public.recruiting_opportunities (user_id);
create index idx_recruiting_details_user_id on public.recruiting_details (user_id);
create index idx_recruiting_conversations_user_id on public.recruiting_conversations (user_id);

alter table public.study_materials enable row level security;
alter table public.recruiting_opportunities enable row level security;
alter table public.recruiting_details enable row level security;
alter table public.recruiting_conversations enable row level security;

revoke all on public.study_materials, public.recruiting_opportunities,
    public.recruiting_details, public.recruiting_conversations from anon, authenticated;
revoke all on sequence public.study_materials_id_seq,
    public.recruiting_opportunities_id_seq, public.recruiting_details_id_seq,
    public.recruiting_conversations_id_seq from anon, authenticated;
grant usage on schema public to authenticated;
grant select, insert, update, delete on public.study_materials,
    public.recruiting_opportunities, public.recruiting_details,
    public.recruiting_conversations to authenticated;
grant usage, select on sequence public.study_materials_id_seq,
    public.recruiting_opportunities_id_seq, public.recruiting_details_id_seq,
    public.recruiting_conversations_id_seq to authenticated;

create policy study_materials_select_own on public.study_materials
    for select to authenticated using ((select auth.uid()) = user_id);
create policy study_materials_insert_own on public.study_materials
    for insert to authenticated with check ((select auth.uid()) = user_id);
create policy study_materials_update_own on public.study_materials
    for update to authenticated using ((select auth.uid()) = user_id)
    with check ((select auth.uid()) = user_id);
create policy study_materials_delete_own on public.study_materials
    for delete to authenticated using ((select auth.uid()) = user_id);

create policy recruiting_opportunities_select_own on public.recruiting_opportunities
    for select to authenticated using ((select auth.uid()) = user_id);
create policy recruiting_opportunities_insert_own on public.recruiting_opportunities
    for insert to authenticated with check ((select auth.uid()) = user_id);
create policy recruiting_opportunities_update_own on public.recruiting_opportunities
    for update to authenticated using ((select auth.uid()) = user_id)
    with check ((select auth.uid()) = user_id);
create policy recruiting_opportunities_delete_own on public.recruiting_opportunities
    for delete to authenticated using ((select auth.uid()) = user_id);

create policy recruiting_details_select_own on public.recruiting_details
    for select to authenticated using (
        (select auth.uid()) = user_id and exists (
            select 1 from public.recruiting_opportunities o
            where o.id = opportunity_id and o.user_id = (select auth.uid())
        )
    );
create policy recruiting_details_insert_own on public.recruiting_details
    for insert to authenticated with check (
        (select auth.uid()) = user_id and exists (
            select 1 from public.recruiting_opportunities o
            where o.id = opportunity_id and o.user_id = (select auth.uid())
        )
    );
create policy recruiting_details_update_own on public.recruiting_details
    for update to authenticated using (
        (select auth.uid()) = user_id and exists (
            select 1 from public.recruiting_opportunities o
            where o.id = opportunity_id and o.user_id = (select auth.uid())
        )
    ) with check (
        (select auth.uid()) = user_id and exists (
            select 1 from public.recruiting_opportunities o
            where o.id = opportunity_id and o.user_id = (select auth.uid())
        )
    );
create policy recruiting_details_delete_own on public.recruiting_details
    for delete to authenticated using (
        (select auth.uid()) = user_id and exists (
            select 1 from public.recruiting_opportunities o
            where o.id = opportunity_id and o.user_id = (select auth.uid())
        )
    );

create policy recruiting_conversations_select_own on public.recruiting_conversations
    for select to authenticated using (
        (select auth.uid()) = user_id and exists (
            select 1 from public.recruiting_opportunities o
            where o.id = opportunity_id and o.user_id = (select auth.uid())
        )
    );
create policy recruiting_conversations_insert_own on public.recruiting_conversations
    for insert to authenticated with check (
        (select auth.uid()) = user_id and exists (
            select 1 from public.recruiting_opportunities o
            where o.id = opportunity_id and o.user_id = (select auth.uid())
        )
    );
create policy recruiting_conversations_update_own on public.recruiting_conversations
    for update to authenticated using (
        (select auth.uid()) = user_id and exists (
            select 1 from public.recruiting_opportunities o
            where o.id = opportunity_id and o.user_id = (select auth.uid())
        )
    ) with check (
        (select auth.uid()) = user_id and exists (
            select 1 from public.recruiting_opportunities o
            where o.id = opportunity_id and o.user_id = (select auth.uid())
        )
    );
create policy recruiting_conversations_delete_own on public.recruiting_conversations
    for delete to authenticated using (
        (select auth.uid()) = user_id and exists (
            select 1 from public.recruiting_opportunities o
            where o.id = opportunity_id and o.user_id = (select auth.uid())
        )
    );
