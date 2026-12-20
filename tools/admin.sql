-- KARTtoWC 관리 페이지용 서버 (v2.0.4-d1, d2 메시지 제목). 찬우가 Supabase SQL Editor에 통째로 붙여 넣고 Run.
-- 다시 돌려도 됨(있는 건 건너뜀). 단, 맨 아래 '비밀번호 정하기' 줄을 고치지 않고 돌리면 로그인이 안 됨(일부러).
-- 비밀번호는 시트 Apps Script의 KEY와 같게 정할 것: 관리 페이지가 한 비밀번호로 둘 다 씀.
-- 이 파일은 공개 저장소에 있으니 비밀번호를 고친 채로 저장·커밋하지 말 것(SQL Editor에서만 고쳐서 Run).
-- 관리 함수(adm_*)는 비밀번호를 확인한 뒤에만 일함(틀리면 빈 목록이나 -9). 한 시간에 20번 틀리면 그 시간엔 맞아도 거절.

create extension if not exists pgcrypto with schema extensions;

-- ===== 비밀번호·작업 기록 =====
create table if not exists public.adm_key (id int primary key default 1 check (id = 1), h text not null);
alter table public.adm_key enable row level security;
revoke all on public.adm_key from anon, authenticated;

create table if not exists public.adm_fail (at timestamptz not null default now());
alter table public.adm_fail enable row level security;
revoke all on public.adm_fail from anon, authenticated;

create table if not exists public.adm_log (
  id bigserial primary key,
  at timestamptz not null default now(),
  act text not null,
  target text,
  note text
);
alter table public.adm_log enable row level security;
revoke all on public.adm_log from anon, authenticated;

create or replace function public.adm_ok(p_key text)
returns boolean language plpgsql security definer set search_path = public, extensions as $$
declare h text;
begin
  delete from adm_fail where at < now() - interval '1 day';
  if (select count(*) from adm_fail where at > now() - interval '1 hour') >= 20 then return false; end if;
  select adm_key.h into h from adm_key where id = 1;
  if h is not null and p_key is not null and length(p_key) >= 8 and p_key <> '여기에_비밀번호' and extensions.crypt(p_key, h) = h then return true; end if;
  insert into adm_fail default values;
  return false;
end $$;
revoke execute on function public.adm_ok(text) from public, anon, authenticated;

-- 로그인 확인(관리 페이지 첫 화면)
create or replace function public.adm_login(p_key text)
returns boolean language sql security definer set search_path = public as $$ select adm_ok(p_key) $$;
grant execute on function public.adm_login(text) to anon;

create or replace function public.adm_log_list(p_key text)
returns table (id bigint, at timestamptz, act text, target text, note text)
language plpgsql security definer set search_path = public as $$
begin
  if not adm_ok(p_key) then return; end if;  -- 틀린 비밀번호: 에러 대신 빈 값(에러면 틀린 횟수 기록도 롤백됨)
  return query select l.id, l.at, l.act, l.target, l.note from adm_log l order by l.id desc limit 100;
end $$;
grant execute on function public.adm_log_list(text) to anon;

-- ===== 메시지: 기록 ID 하나에게 한 번 뜨는 창 =====
create table if not exists public.dev_msg (
  id bigserial primary key,
  uid text not null check (uid ~ '^[0-9a-z]{8,40}$'),
  body text not null check (length(body) between 1 and 2000),
  created_at timestamptz not null default now(),
  read_at timestamptz
);
alter table public.dev_msg enable row level security;
revoke all on public.dev_msg from anon, authenticated;
create index if not exists dev_msg_uid on public.dev_msg (uid) where read_at is null;

-- 게임: 내 ID로 온 안 읽은 메시지(무작위 ID를 아는 기기만 받음)
-- v2.0.4-d2: 제목 칸(비우면 게임에서 '메시지'). 반환 칸이 바뀌어서 지우고 다시 만듦
alter table public.dev_msg add column if not exists title text check (title is null or length(title) <= 40);
drop function if exists public.msg_get(text);
create or replace function public.msg_get(p_uid text)
returns table (id bigint, title text, body text, created_at timestamptz)
language sql security definer set search_path = public as $$
  select m.id, m.title, m.body, m.created_at from dev_msg m where m.uid = p_uid and m.read_at is null order by m.id limit 5;
$$;
grant execute on function public.msg_get(text) to anon;

-- 게임: '확인'을 누르면 읽음
create or replace function public.msg_read(p_uid text, p_id bigint)
returns integer language plpgsql security definer set search_path = public as $$
declare n integer;
begin
  update dev_msg set read_at = now() where id = p_id and uid = p_uid and read_at is null;
  get diagnostics n = row_count;
  return n;
end $$;
grant execute on function public.msg_read(text, bigint) to anon;

drop function if exists public.adm_msg_send(text, text, text);
create or replace function public.adm_msg_send(p_key text, p_uid text, p_title text, p_body text)
returns bigint language plpgsql security definer set search_path = public as $$
declare i bigint;
begin
  if not adm_ok(p_key) then return -9; end if;  -- 틀린 비밀번호: 에러 대신 빈 값(에러면 틀린 횟수 기록도 롤백됨)
  insert into dev_msg (uid, title, body) values (lower(trim(p_uid)), nullif(trim(p_title), ''), p_body) returning id into i;
  insert into adm_log (act, target, note) values ('메시지 보냄', lower(trim(p_uid)), left(coalesce(nullif(trim(p_title), '') || ' · ', '') || p_body, 60));
  return i;
end $$;
grant execute on function public.adm_msg_send(text, text, text, text) to anon;

drop function if exists public.adm_msg_list(text);
create or replace function public.adm_msg_list(p_key text)
returns table (id bigint, uid text, title text, body text, created_at timestamptz, read_at timestamptz)
language plpgsql security definer set search_path = public as $$
begin
  if not adm_ok(p_key) then return; end if;  -- 틀린 비밀번호: 에러 대신 빈 값(에러면 틀린 횟수 기록도 롤백됨)
  return query select m.id, m.uid, m.title, m.body, m.created_at, m.read_at from dev_msg m order by m.id desc limit 200;
end $$;
grant execute on function public.adm_msg_list(text) to anon;

-- 안 읽은 메시지 취소
create or replace function public.adm_msg_del(p_key text, p_id bigint)
returns integer language plpgsql security definer set search_path = public as $$
declare n integer; u text;
begin
  if not adm_ok(p_key) then return -9; end if;  -- 틀린 비밀번호: 에러 대신 빈 값(에러면 틀린 횟수 기록도 롤백됨)
  delete from dev_msg where id = p_id and read_at is null returning uid into u;
  get diagnostics n = row_count;
  if n > 0 then insert into adm_log (act, target) values ('메시지 취소', u); end if;
  return n;
end $$;
grant execute on function public.adm_msg_del(text, bigint) to anon;

-- ===== 부정 표시 풀기: 여기 있는 커리어(cid)는 게임이 표시를 지우고 랭킹에 다시 올림 =====
create table if not exists public.x_ok (
  cid text primary key check (cid ~ '^[0-9]{6,20}$'),
  uid text,
  created_at timestamptz not null default now()
);
alter table public.x_ok enable row level security;
revoke all on public.x_ok from anon, authenticated;

-- 게임: 내 표시된 커리어 중 풀린 것
create or replace function public.x_ok_check(p_cids text[])
returns setof text language sql security definer set search_path = public as $$
  select cid from x_ok where cid = any (p_cids[1:50]);
$$;
grant execute on function public.x_ok_check(text[]) to anon;

create or replace function public.adm_x_ok(p_key text, p_cid text, p_uid text, p_on boolean)
returns integer language plpgsql security definer set search_path = public as $$
declare n integer;
begin
  if not adm_ok(p_key) then return -9; end if;  -- 틀린 비밀번호: 에러 대신 빈 값(에러면 틀린 횟수 기록도 롤백됨)
  if p_on then insert into x_ok (cid, uid) values (p_cid, nullif(p_uid, '')) on conflict (cid) do nothing;
  else delete from x_ok where cid = p_cid; end if;
  get diagnostics n = row_count;
  if n > 0 then insert into adm_log (act, target) values (case when p_on then '부정 표시 풀기' else '풀기 취소' end, p_cid); end if;
  return n;
end $$;
grant execute on function public.adm_x_ok(text, text, text, boolean) to anon;

create or replace function public.adm_x_list(p_key text)
returns table (cid text, uid text, created_at timestamptz)
language plpgsql security definer set search_path = public as $$
begin
  if not adm_ok(p_key) then return; end if;  -- 틀린 비밀번호: 에러 대신 빈 값(에러면 틀린 횟수 기록도 롤백됨)
  return query select x.cid, x.uid, x.created_at from x_ok x order by x.created_at desc;
end $$;
grant execute on function public.adm_x_list(text) to anon;

-- ===== 헬멧 갤러리 신고 처리(hz_gallery.sql의 함수를 버튼으로) =====
create or replace function public.adm_hz_reported(p_key text)
returns table (id bigint, name text, author text, dz text, b text, reports integer, created_at timestamptz, dev text)
language plpgsql security definer set search_path = public as $$
begin
  if not adm_ok(p_key) then return; end if;  -- 틀린 비밀번호: 에러 대신 빈 값(에러면 틀린 횟수 기록도 롤백됨)
  return query select g.id, g.name, g.author, g.dz, g.b, g.reports, g.created_at, g.dev from hz_gallery g where g.reports > 0 order by g.reports desc, g.id desc;
end $$;
grant execute on function public.adm_hz_reported(text) to anon;

-- 신고 무시(신고 수 0으로)
create or replace function public.adm_hz_keep(p_key text, p_id bigint)
returns integer language plpgsql security definer set search_path = public as $$
declare n integer;
begin
  if not adm_ok(p_key) then return -9; end if;  -- 틀린 비밀번호: 에러 대신 빈 값(에러면 틀린 횟수 기록도 롤백됨)
  update hz_gallery set reports = 0 where id = p_id;
  get diagnostics n = row_count;
  if n > 0 then insert into adm_log (act, target) values ('신고 무시', p_id::text); end if;
  return n;
end $$;
grant execute on function public.adm_hz_keep(text, bigint) to anon;

-- 지우고 같은 그림 금지
create or replace function public.adm_hz_ban(p_key text, p_id bigint)
returns integer language plpgsql security definer set search_path = public as $$
declare n integer;
begin
  if not adm_ok(p_key) then return -9; end if;  -- 틀린 비밀번호: 에러 대신 빈 값(에러면 틀린 횟수 기록도 롤백됨)
  n := hz_ban(p_id);
  if n > 0 then insert into adm_log (act, target) values ('헬멧 지움', p_id::text); end if;
  return n;
end $$;
grant execute on function public.adm_hz_ban(text, bigint) to anon;

-- 올린 기기를 막고 그 기기 헬멧 전부 지움(기기를 모르면 -1)
create or replace function public.adm_hz_ban_dev(p_key text, p_id bigint)
returns integer language plpgsql security definer set search_path = public as $$
declare n integer;
begin
  if not adm_ok(p_key) then return -9; end if;  -- 틀린 비밀번호: 에러 대신 빈 값(에러면 틀린 횟수 기록도 롤백됨)
  n := hz_ban_dev(p_id);
  if n >= 0 then insert into adm_log (act, target, note) values ('기기 막음', p_id::text, n || '개 지움'); end if;
  return n;
end $$;
grant execute on function public.adm_hz_ban_dev(text, bigint) to anon;

-- ===== 비밀번호 정하기: '여기에_비밀번호'를 시트 KEY와 같은 값으로 바꾸고 Run (바꿀 때도 이 줄만 다시) =====
insert into public.adm_key (id, h) values (1, extensions.crypt('여기에_비밀번호', extensions.gen_salt('bf')))
  on conflict (id) do update set h = excluded.h;
