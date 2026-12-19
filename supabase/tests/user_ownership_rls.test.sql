begin;
create extension if not exists pgtap with schema extensions;
select plan(16);

insert into auth.users (id, email) values
    ('10000000-0000-4000-8000-000000000001', 'owner-one@example.test'),
    ('20000000-0000-4000-8000-000000000002', 'owner-two@example.test');

insert into public.study_materials
    (id, title, url, category, user_id)
values
    (7001, 'Private study item', 'https://example.test/study', 'LLM', '10000000-0000-4000-8000-000000000001');
insert into public.recruiting_opportunities
    (id, company, role, user_id)
values
    (8001, 'Private company', 'Engineer', '10000000-0000-4000-8000-000000000001');
insert into public.recruiting_details
    (opportunity_id, area, value, user_id)
values
    (8001, 'Location', 'New York', '10000000-0000-4000-8000-000000000001');
insert into public.recruiting_conversations
    (opportunity_id, conversation_date, notes, user_id)
values
    (8001, '2026-01-01', 'Private conversation', '10000000-0000-4000-8000-000000000001');

set local role anon;
select throws_ok(
    $$select * from public.study_materials$$,
    '42501', 'permission denied for table study_materials',
    'anonymous visitors have no table access'
);
reset role;
select set_config('request.jwt.claims', '{"sub":"20000000-0000-4000-8000-000000000002","role":"authenticated"}', true);
set local role authenticated;

select is((select count(*)::int from public.study_materials), 0, 'another user cannot read study materials');
select is((select count(*)::int from public.recruiting_opportunities), 0, 'another user cannot read opportunities');
select is((select count(*)::int from public.recruiting_details), 0, 'another user cannot read recruiting details');
select is((select count(*)::int from public.recruiting_conversations), 0, 'another user cannot read conversations');
select throws_ok(
    $$insert into public.study_materials (title, url, category, user_id)
      values ('Forged owner', 'https://example.test/forged', 'LLM', '10000000-0000-4000-8000-000000000001')$$,
    '42501', 'new row violates row-level security policy for table "study_materials"',
    'a user cannot insert a row for a different owner'
);
select throws_ok(
    $$insert into public.recruiting_details (opportunity_id, area, value, user_id)
      values (8001, 'Compensation', '$200k', '20000000-0000-4000-8000-000000000002')$$,
    '42501', 'new row violates row-level security policy for table "recruiting_details"',
    'a user cannot attach notes to another users opportunity'
);
select is_empty(
    $$update public.study_materials set notes = 'changed'
      where id = 7001 returning id$$,
    'a user cannot update another owners study material'
);
select is_empty(
    $$delete from public.recruiting_opportunities where id = 8001 returning id$$,
    'a user cannot delete another owners opportunity'
);
select is_empty(
    $$update public.recruiting_details set value = 'changed'
      where opportunity_id = 8001 returning id$$,
    'a user cannot update another owners recruiting details'
);
select is_empty(
    $$delete from public.recruiting_conversations where opportunity_id = 8001 returning id$$,
    'a user cannot delete another owners conversation'
);

reset role;
select set_config('request.jwt.claims', '{"sub":"10000000-0000-4000-8000-000000000001","role":"authenticated"}', true);
set local role authenticated;
select is((select count(*)::int from public.study_materials), 1, 'owner can read their study material');
select throws_ok(
    $$update public.study_materials set user_id = '20000000-0000-4000-8000-000000000002' where id = 7001$$,
    '42501', 'new row violates row-level security policy for table "study_materials"',
    'owner cannot transfer a row to another user'
);
select is((select count(*)::int from public.recruiting_opportunities), 1, 'owner can read their opportunity');
select is((select count(*)::int from public.recruiting_details), 1, 'owner can read child notes for their opportunity');
select is((select count(*)::int from public.recruiting_conversations), 1, 'owner can read their conversation history');

select * from finish();
rollback;
