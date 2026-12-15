-- =====================================================================
-- Mr. K VPN — Supabase backend
-- Run this whole file once in Supabase: Dashboard → SQL Editor → New query.
-- It is safe to run again: it only creates what is missing and replaces
-- the functions.
--
-- Security model
--   * Every table has Row Level Security ON and NO policies, so the app's
--     public (anon) key cannot read or write any table directly.
--   * The app only calls the functions below (RPC). Each one checks the
--     phone's ID + secret, and admin / reseller rights where needed.
--   * Server links are only sent to phones that have an active plan.
-- =====================================================================

create extension if not exists pgcrypto with schema extensions;

-- ---------------------------------------------------------------- tables

create table if not exists devices (
  id           text primary key,              -- e.g. MK-7KQ2-X9PM (shown in the app)
  secret_hash  text not null,                 -- sha256 of the phone's secret
  seller_id    text references devices(id),   -- reseller who owns this client
  created_at   timestamptz not null default now(),
  last_seen    timestamptz not null default now(),
  app_version  text
);

-- Live VPN connection: the app reports every minute while connected.
alter table devices add column if not exists vpn_seen   timestamptz;
alter table devices add column if not exists vpn_since  timestamptz;
alter table devices add column if not exists vpn_server text;
-- All plan data this phone has used, across every plan.
alter table devices add column if not exists total_used bigint not null default 0;

create table if not exists admins (
  device_id text primary key references devices(id) on delete cascade
);

create table if not exists resellers (
  device_id     text primary key references devices(id) on delete cascade,
  name          text not null default '',
  stock_bytes   bigint not null default 0,    -- data they can still sell
  invite_code   text unique not null,         -- clients type it to join
  enabled       boolean not null default true,
  created_at    timestamptz not null default now()
);

create table if not exists servers (
  id         uuid primary key default gen_random_uuid(),
  name       text not null,
  link       text not null,                   -- vless:// vmess:// trojan:// ss:// ssh://
  country    text not null default '',
  enabled    boolean not null default true,
  sort       int not null default 0,
  created_at timestamptz not null default now()
);

create table if not exists offers (
  id        uuid primary key default gen_random_uuid(),
  name      text not null,
  data_gb   numeric not null,                 -- 0 = unlimited
  days      int not null,
  price     int not null,                     -- in FCFA
  enabled   boolean not null default true,
  sort      int not null default 0
);

create table if not exists subscriptions (
  device_id   text primary key references devices(id) on delete cascade,
  plan_name   text not null,
  data_limit  bigint not null default 0,      -- bytes, 0 = unlimited
  data_used   bigint not null default 0,
  expires_at  timestamptz not null,
  updated_at  timestamptz not null default now()
);

create table if not exists activation_codes (
  code        text primary key,               -- 6 letters/digits, e.g. K7P2QX
  plan_name   text not null,
  data_gb     numeric not null,
  days        int not null,
  created_by  text references devices(id),
  used_by     text references devices(id),
  used_at     timestamptz,
  disabled    boolean not null default false,
  created_at  timestamptz not null default now()
);

create table if not exists payment_requests (
  id          uuid primary key default gen_random_uuid(),
  device_id   text not null references devices(id) on delete cascade,
  offer_id    uuid not null references offers(id),
  method      text not null,                  -- 'orange' | 'mtn'
  payer_phone text not null,
  txn_id      text not null unique,           -- transaction ID from the SMS
  status      text not null default 'pending',-- pending | approved | rejected
  created_at  timestamptz not null default now(),
  decided_at  timestamptz
);

-- "Share and win": a user posts the app on their WhatsApp status and sends a
-- screenshot; the admin checks it and approves a data bonus.
create table if not exists share_requests (
  id          uuid primary key default gen_random_uuid(),
  device_id   text not null references devices(id) on delete cascade,
  image       text not null,                    -- JPEG, base64
  status      text not null default 'pending'
              check (status in ('pending', 'approved', 'rejected')),
  reward_gb   numeric,
  created_at  timestamptz not null default now(),
  decided_at  timestamptz
);
create index if not exists share_requests_device on share_requests(device_id, created_at desc);

create table if not exists app_settings (
  key   text primary key,
  value text not null default ''
);

insert into app_settings(key, value) values
  ('orange_number', ''),      -- Orange Money number that receives payments
  ('mtn_number', ''),         -- MTN MoMo number that receives payments
  ('merchant_name', 'Mr. K'),
  ('whatsapp', ''),           -- e.g. 2376XXXXXXXX (no +)
  ('telegram', ''),           -- e.g. mrkvpn (channel or user name)
  ('latest_version', '1.0.0'),
  ('apk_url', ''),            -- link where the newest APK can be downloaded
  ('announcement', ''),       -- short message shown on the home screen
  ('ads_enabled', '1'),       -- AdMob ads on (1) / off (0)
  ('ads_for_paying_users', '0'),
  ('admob_banner_id', ''),    -- empty = Google test ads
  ('admob_interstitial_id', ''),
  ('house_ad_text', ''),      -- extra message in the Mr. K banner
  ('share_enabled', '1'),     -- "Share and win" on (1) / off (0)
  ('share_reward_gb', '1'),   -- bonus GB for an approved share
  ('share_reward_days', '7'), -- days of a bonus plan for users without a plan
  ('share_cooldown_hours', '24'), -- minimum time between two share requests
  ('share_link', '')          -- download link put in the shared message
on conflict (key) do nothing;

alter table devices          enable row level security;
alter table admins           enable row level security;
alter table resellers        enable row level security;
alter table servers          enable row level security;
alter table offers           enable row level security;
alter table subscriptions    enable row level security;
alter table activation_codes enable row level security;
alter table payment_requests enable row level security;
alter table app_settings     enable row level security;
alter table share_requests   enable row level security;

-- ---------------------------------------------------------------- helpers

create or replace function _hash(p text) returns text
language sql immutable as $$
  select encode(extensions.digest(p, 'sha256'), 'hex')
$$;

-- Raises an error unless the phone ID and secret match.
create or replace function _auth(p_device text, p_secret text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not exists (select 1 from devices
                 where id = p_device and secret_hash = _hash(p_secret)) then
    raise exception 'auth_failed';
  end if;
  update devices set last_seen = now() where id = p_device;
end $$;

create or replace function _is_admin(p_device text) returns boolean
language sql security definer set search_path = public as $$
  select exists (select 1 from admins where device_id = p_device)
$$;

create or replace function _require_admin(p_device text, p_secret text) returns void
language plpgsql security definer set search_path = public as $$
begin
  perform _auth(p_device, p_secret);
  if not _is_admin(p_device) then raise exception 'not_admin'; end if;
end $$;

create or replace function _random_code(n int) returns text
language sql volatile as $$
  -- no 0/O/1/I to avoid confusion when typing
  select string_agg(substr('ABCDEFGHJKLMNPQRSTUVWXYZ23456789',
                           1 + floor(random() * 32)::int, 1), '')
  from generate_series(1, n)
$$;

-- Adds data and days to a phone's plan (stacks on an active plan).
create or replace function _grant_plan(p_device text, p_name text,
                                       p_gb numeric, p_days int) returns void
language plpgsql security definer set search_path = public as $$
declare
  v_bytes bigint := (p_gb * 1024 * 1024 * 1024)::bigint;
  s subscriptions;
begin
  select * into s from subscriptions where device_id = p_device for update;
  if not found or s.expires_at < now()
     or (s.data_limit > 0 and s.data_used >= s.data_limit) then
    insert into subscriptions(device_id, plan_name, data_limit, data_used, expires_at)
    values (p_device, p_name, v_bytes, 0, now() + make_interval(days => p_days))
    on conflict (device_id) do update
      set plan_name = excluded.plan_name, data_limit = excluded.data_limit,
          data_used = 0, expires_at = excluded.expires_at, updated_at = now();
  else
    update subscriptions set
      plan_name  = p_name,
      -- unlimited stays unlimited; otherwise add the new data
      data_limit = case when data_limit = 0 or v_bytes = 0 then 0
                        else data_limit + v_bytes end,
      expires_at = expires_at + make_interval(days => p_days),
      updated_at = now()
    where device_id = p_device;
  end if;
end $$;

-- ---------------------------------------------------------------- app API

-- Called on first launch. Creates the phone, or checks its secret.
create or replace function register_device(p_device text, p_secret text,
                                           p_version text default null)
returns void language plpgsql security definer set search_path = public as $$
begin
  if p_device !~ '^MK-[A-Z0-9]{4}-[A-Z0-9]{4}$' or length(p_secret) < 32 then
    raise exception 'bad_device';
  end if;
  insert into devices(id, secret_hash, app_version)
  values (p_device, _hash(p_secret), p_version)
  on conflict (id) do nothing;
  perform _auth(p_device, p_secret);
  update devices set app_version = coalesce(p_version, app_version)
  where id = p_device;
end $$;

-- Everything the app needs for its screens, in one call.
create or replace function get_status(p_device text, p_secret text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  s subscriptions;
  v_active boolean := false;
  v_result jsonb;
begin
  perform _auth(p_device, p_secret);
  select * into s from subscriptions where device_id = p_device;
  if found then
    v_active := s.expires_at > now()
                and (s.data_limit = 0 or s.data_used < s.data_limit);
  end if;

  v_result := jsonb_build_object(
    'device_id', p_device,
    'is_admin', _is_admin(p_device),
    'needs_admin', not exists (select 1 from admins),
    'plan', case when s.device_id is null then null else jsonb_build_object(
        'name', s.plan_name, 'data_limit', s.data_limit,
        'data_used', s.data_used, 'expires_at', s.expires_at,
        'active', v_active) end,
    'servers', case when v_active or _is_admin(p_device) then coalesce((
        select jsonb_agg(jsonb_build_object('id', id, 'name', name,
                         'link', link, 'country', country) order by sort, name)
        from servers where enabled), '[]'::jsonb) else '[]'::jsonb end,
    'offers', coalesce((
        select jsonb_agg(jsonb_build_object('id', id, 'name', name,
                         'data_gb', data_gb, 'days', days, 'price', price)
                         order by sort, price)
        from offers where enabled), '[]'::jsonb),
    'settings', (select jsonb_object_agg(key, value) from app_settings),
    'seller', (select jsonb_build_object('id', r.device_id, 'name', r.name)
               from devices d join resellers r on r.device_id = d.seller_id
               where d.id = p_device),
    'reseller', (select jsonb_build_object('name', name, 'stock_bytes', stock_bytes,
                         'invite_code', invite_code, 'enabled', enabled,
                         'clients', (select count(*) from devices
                                     where seller_id = p_device))
                 from resellers where device_id = p_device),
    'pending_payments', (select count(*) from payment_requests
                         where device_id = p_device and status = 'pending'),
    'share', (select jsonb_build_object('status', status, 'created_at', created_at,
                     'decided_at', decided_at, 'reward_gb', reward_gb)
              from share_requests where device_id = p_device
              order by created_at desc limit 1)
  );
  return v_result;
end $$;

-- A customer types an activation code.
create or replace function activate_code(p_device text, p_secret text, p_code text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare c activation_codes;
begin
  perform _auth(p_device, p_secret);
  select * into c from activation_codes
  where code = upper(trim(p_code)) for update;
  if not found then raise exception 'code_not_found'; end if;
  if c.disabled then raise exception 'code_disabled'; end if;
  if c.used_by is not null then raise exception 'code_used'; end if;
  update activation_codes set used_by = p_device, used_at = now()
  where code = c.code;
  perform _grant_plan(p_device, c.plan_name, c.data_gb, c.days);
  return get_status(p_device, p_secret);
end $$;

-- A customer joins a reseller with the reseller's invite code.
create or replace function join_seller(p_device text, p_secret text, p_invite text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare r resellers;
begin
  perform _auth(p_device, p_secret);
  select * into r from resellers where invite_code = upper(trim(p_invite));
  if not found or not r.enabled then raise exception 'invite_not_found'; end if;
  if r.device_id = p_device then raise exception 'own_code'; end if;
  update devices set seller_id = r.device_id where id = p_device;
  return get_status(p_device, p_secret);
end $$;

-- A customer paid by Orange Money / MTN MoMo and sends the proof.
create or replace function create_payment_request(p_device text, p_secret text,
    p_offer uuid, p_method text, p_phone text, p_txn text)
returns jsonb language plpgsql security definer set search_path = public as $$
begin
  perform _auth(p_device, p_secret);
  if p_method not in ('orange', 'mtn') then raise exception 'bad_method'; end if;
  if length(trim(p_txn)) not between 4 and 40 then raise exception 'bad_txn'; end if;
  if not exists (select 1 from offers where id = p_offer and enabled) then
    raise exception 'offer_not_found';
  end if;
  if (select count(*) from payment_requests
      where device_id = p_device and status = 'pending') >= 3 then
    raise exception 'too_many_pending';
  end if;
  begin
    insert into payment_requests(device_id, offer_id, method, payer_phone, txn_id)
    values (p_device, p_offer, p_method, trim(p_phone), upper(trim(p_txn)));
  exception when unique_violation then
    raise exception 'txn_already_used';
  end;
  return get_status(p_device, p_secret);
end $$;

-- The app reports data used while connected. Returns the plan's state.
create or replace function report_usage(p_device text, p_secret text, p_bytes bigint)
returns jsonb language plpgsql security definer set search_path = public as $$
declare s subscriptions;
begin
  perform _auth(p_device, p_secret);
  if p_bytes < 0 or p_bytes > 50::bigint * 1024 * 1024 * 1024 then
    raise exception 'bad_usage';
  end if;
  update devices set total_used = total_used + p_bytes where id = p_device;
  update subscriptions set data_used = data_used + p_bytes, updated_at = now()
  where device_id = p_device returning * into s;
  if not found then return jsonb_build_object('active', false); end if;
  return jsonb_build_object(
    'active', s.expires_at > now() and (s.data_limit = 0 or s.data_used < s.data_limit),
    'data_limit', s.data_limit, 'data_used', s.data_used,
    'expires_at', s.expires_at);
end $$;

-- ---------------------------------------------------------------- reseller API

-- A reseller loads a plan on one of their clients, paid from their stock.
create or replace function reseller_activate(p_device text, p_secret text,
    p_client text, p_name text, p_gb numeric, p_days int)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  r resellers;
  v_bytes bigint := (p_gb * 1024 * 1024 * 1024)::bigint;
  v_client devices;
begin
  perform _auth(p_device, p_secret);
  select * into r from resellers where device_id = p_device for update;
  if not found or not r.enabled then raise exception 'not_reseller'; end if;
  if p_gb <= 0 or p_gb > 500 or p_days < 1 or p_days > 365 then
    raise exception 'bad_offer';
  end if;
  select * into v_client from devices where id = upper(trim(p_client));
  if not found then raise exception 'client_not_found'; end if;
  if v_client.seller_id is not null and v_client.seller_id <> p_device then
    raise exception 'client_of_other_seller';
  end if;
  if r.stock_bytes < v_bytes then raise exception 'stock_too_low'; end if;
  update resellers set stock_bytes = stock_bytes - v_bytes where device_id = p_device;
  update devices set seller_id = p_device where id = v_client.id;
  perform _grant_plan(v_client.id, p_name, p_gb, p_days);
  return get_status(p_device, p_secret);
end $$;

-- ---------------------------------------------------------------- admin API

create or replace function admin_overview(p_device text, p_secret text)
returns jsonb language plpgsql security definer set search_path = public as $$
begin
  perform _require_admin(p_device, p_secret);
  return jsonb_build_object(
    'pending', coalesce((
      select jsonb_agg(jsonb_build_object('id', p.id, 'device_id', p.device_id,
               'method', p.method, 'payer_phone', p.payer_phone, 'txn_id', p.txn_id,
               'created_at', p.created_at, 'offer', o.name, 'price', o.price)
               order by p.created_at)
      from payment_requests p join offers o on o.id = p.offer_id
      where p.status = 'pending'), '[]'::jsonb),
    'servers', coalesce((select jsonb_agg(to_jsonb(s) order by sort, name)
                         from servers s), '[]'::jsonb),
    'offers', coalesce((select jsonb_agg(to_jsonb(o) order by sort, price)
                        from offers o), '[]'::jsonb),
    'resellers', coalesce((select jsonb_agg(to_jsonb(r) order by created_at)
                           from resellers r), '[]'::jsonb),
    'settings', (select jsonb_object_agg(key, value) from app_settings),
    'shares', coalesce((
      select jsonb_agg(jsonb_build_object('id', id, 'device_id', device_id,
               'status', status, 'created_at', created_at, 'reward_gb', reward_gb)
               order by created_at)
      from share_requests where status = 'pending'), '[]'::jsonb),
    'connected', coalesce((
      select jsonb_agg(jsonb_build_object('device_id', d.id, 'server', d.vpn_server,
               'since', d.vpn_since, 'app_version', d.app_version,
               'plan', sb.plan_name, 'data_used', sb.data_used,
               'data_limit', sb.data_limit) order by d.vpn_since desc)
      from (select * from devices where vpn_seen > now() - interval '3 minutes'
            order by vpn_since desc limit 300) d
      left join subscriptions sb on sb.device_id = d.id), '[]'::jsonb),
    'stats', jsonb_build_object(
      'connected_now', (select count(*) from devices
                        where vpn_seen > now() - interval '3 minutes'),
      'open_now', (select count(*) from devices
                   where last_seen > now() - interval '5 minutes'),
      'devices', (select count(*) from devices),
      'total_used', (select coalesce(sum(total_used), 0) from devices),
      'active_plans', (select count(*) from subscriptions where expires_at > now()),
      'online_today', (select count(*) from devices
                       where last_seen > now() - interval '1 day'))
  );
end $$;

create or replace function admin_decide_payment(p_device text, p_secret text,
    p_id uuid, p_approve boolean)
returns void language plpgsql security definer set search_path = public as $$
declare p payment_requests; o offers;
begin
  perform _require_admin(p_device, p_secret);
  select * into p from payment_requests where id = p_id for update;
  if not found or p.status <> 'pending' then raise exception 'not_pending'; end if;
  update payment_requests
  set status = case when p_approve then 'approved' else 'rejected' end,
      decided_at = now()
  where id = p_id;
  if p_approve then
    select * into o from offers where id = p.offer_id;
    perform _grant_plan(p.device_id, o.name, o.data_gb, o.days);
  end if;
end $$;

-- Creates p_count activation codes and returns them.
create or replace function admin_create_codes(p_device text, p_secret text,
    p_name text, p_gb numeric, p_days int, p_count int)
returns jsonb language plpgsql security definer set search_path = public as $$
declare v_codes text[] := '{}'; v_code text; i int;
begin
  perform _require_admin(p_device, p_secret);
  if p_count < 1 or p_count > 100 then raise exception 'bad_count'; end if;
  for i in 1..p_count loop
    loop
      v_code := _random_code(6);
      exit when not exists (select 1 from activation_codes where code = v_code);
    end loop;
    insert into activation_codes(code, plan_name, data_gb, days, created_by)
    values (v_code, p_name, p_gb, p_days, p_device);
    v_codes := v_codes || v_code;
  end loop;
  return to_jsonb(v_codes);
end $$;

-- Gives a plan straight to a phone ID (e.g. after a cash payment).
create or replace function admin_grant_plan(p_device text, p_secret text,
    p_client text, p_name text, p_gb numeric, p_days int)
returns void language plpgsql security definer set search_path = public as $$
begin
  perform _require_admin(p_device, p_secret);
  if not exists (select 1 from devices where id = upper(trim(p_client))) then
    raise exception 'client_not_found';
  end if;
  perform _grant_plan(upper(trim(p_client)), p_name, p_gb, p_days);
end $$;

create or replace function admin_save_server(p_device text, p_secret text,
    p_id uuid, p_name text, p_link text, p_country text, p_enabled boolean, p_sort int)
returns void language plpgsql security definer set search_path = public as $$
begin
  perform _require_admin(p_device, p_secret);
  if p_link !~* '^(vless|vmess|trojan|ss|ssh)://' then raise exception 'bad_link'; end if;
  if p_id is null then
    insert into servers(name, link, country, enabled, sort)
    values (p_name, p_link, coalesce(p_country, ''), p_enabled, coalesce(p_sort, 0));
  else
    update servers set name = p_name, link = p_link, country = coalesce(p_country, ''),
                       enabled = p_enabled, sort = coalesce(p_sort, 0)
    where id = p_id;
  end if;
end $$;

create or replace function admin_delete_server(p_device text, p_secret text, p_id uuid)
returns void language plpgsql security definer set search_path = public as $$
begin
  perform _require_admin(p_device, p_secret);
  delete from servers where id = p_id;
end $$;

create or replace function admin_save_offer(p_device text, p_secret text,
    p_id uuid, p_name text, p_gb numeric, p_days int, p_price int, p_enabled boolean)
returns void language plpgsql security definer set search_path = public as $$
begin
  perform _require_admin(p_device, p_secret);
  if p_gb < 0 or p_gb > 500 or p_days < 1 or p_days > 365
     or p_price < 0 or p_price > 1000000 then
    raise exception 'bad_offer';
  end if;
  if p_id is null then
    insert into offers(name, data_gb, days, price, enabled)
    values (p_name, p_gb, p_days, p_price, p_enabled);
  else
    update offers set name = p_name, data_gb = p_gb, days = p_days,
                      price = p_price, enabled = p_enabled
    where id = p_id;
  end if;
end $$;

create or replace function admin_set_setting(p_device text, p_secret text,
    p_key text, p_value text)
returns void language plpgsql security definer set search_path = public as $$
begin
  perform _require_admin(p_device, p_secret);
  insert into app_settings(key, value) values (p_key, coalesce(p_value, ''))
  on conflict (key) do update set value = excluded.value;
end $$;

-- Makes a phone a reseller (or tops up their stock).
create or replace function admin_save_reseller(p_device text, p_secret text,
    p_reseller text, p_name text, p_add_stock_gb numeric, p_enabled boolean)
returns jsonb language plpgsql security definer set search_path = public as $$
declare v_id text := upper(trim(p_reseller));
begin
  perform _require_admin(p_device, p_secret);
  if not exists (select 1 from devices where id = v_id) then
    raise exception 'client_not_found';
  end if;
  insert into resellers(device_id, name, stock_bytes, invite_code, enabled)
  values (v_id, coalesce(p_name, ''),
          (coalesce(p_add_stock_gb, 0) * 1024 * 1024 * 1024)::bigint,
          _random_code(6), p_enabled)
  on conflict (device_id) do update set
    name = coalesce(nullif(p_name, ''), resellers.name),
    stock_bytes = resellers.stock_bytes
                  + (coalesce(p_add_stock_gb, 0) * 1024 * 1024 * 1024)::bigint,
    enabled = p_enabled;
  return (select to_jsonb(r) from resellers r where device_id = v_id);
end $$;

-- The very first phone to call this becomes the admin. After that it is
-- locked: more admins can only be added with add_admin() in the SQL editor.
create or replace function claim_admin(p_device text, p_secret text)
returns jsonb language plpgsql security definer set search_path = public as $$
begin
  perform _auth(p_device, p_secret);
  lock table admins in exclusive mode;
  if exists (select 1 from admins) then raise exception 'admin_exists'; end if;
  insert into admins(device_id) values (p_device);
  return get_status(p_device, p_secret);
end $$;

-- ---------------------------------------------------------------- live connections

-- Called every minute while the VPN is on (p_server = server name), and
-- with an empty p_server when it stops. A phone counts as connected for
-- 3 minutes after its last report.
create or replace function report_connection(p_device text, p_secret text, p_server text)
returns void language plpgsql security definer set search_path = public as $$
begin
  perform _auth(p_device, p_secret);
  if coalesce(trim(p_server), '') = '' then
    update devices set vpn_seen = null, vpn_since = null, vpn_server = null,
                       last_seen = now()
    where id = p_device;
  else
    update devices set
      vpn_since  = case when vpn_seen is null or vpn_seen < now() - interval '3 minutes'
                        then now() else vpn_since end,
      vpn_seen   = now(),
      vpn_server = left(p_server, 80),
      last_seen  = now()
    where id = p_device;
  end if;
end $$;

-- Users list for the admin: plan, data used, lifetime data, last seen.
-- p_sort: 'recent' (last seen), 'usage' (most data used) or 'connected'.
create or replace function admin_users(p_device text, p_secret text,
    p_search text, p_sort text)
returns jsonb language plpgsql security definer set search_path = public as $$
begin
  perform _require_admin(p_device, p_secret);
  return coalesce((
    select jsonb_agg(u) from (
      select jsonb_build_object(
          'device_id', d.id, 'last_seen', d.last_seen, 'app_version', d.app_version,
          'total_used', d.total_used,
          'connected', d.vpn_seen > now() - interval '3 minutes',
          'server', case when d.vpn_seen > now() - interval '3 minutes'
                         then d.vpn_server end,
          'plan', sb.plan_name, 'data_used', sb.data_used,
          'data_limit', sb.data_limit, 'expires_at', sb.expires_at,
          'active', sb.expires_at > now()
                    and (sb.data_limit = 0 or sb.data_used < sb.data_limit)) as u
      from devices d left join subscriptions sb on sb.device_id = d.id
      where coalesce(p_search, '') = ''
         or d.id ilike '%' || trim(p_search) || '%'
      order by
        case when p_sort = 'connected'
             then (d.vpn_seen > now() - interval '3 minutes') end desc nulls last,
        case when p_sort = 'usage' then d.total_used end desc nulls last,
        d.last_seen desc
      limit 200) x), '[]'::jsonb);
end $$;

-- ---------------------------------------------------------------- share and win

-- Adds bonus data: to an active plan (unlimited plans get +1 day instead),
-- else a new bonus plan of p_days days.
create or replace function _add_bonus(p_device text, p_gb numeric, p_days int)
returns void language plpgsql security definer set search_path = public as $$
declare s subscriptions;
begin
  select * into s from subscriptions where device_id = p_device for update;
  if found and s.expires_at > now()
     and (s.data_limit = 0 or s.data_used < s.data_limit) then
    if s.data_limit = 0 then
      update subscriptions set expires_at = expires_at + interval '1 day',
                               updated_at = now()
      where device_id = p_device;
    else
      update subscriptions
      set data_limit = data_limit + (p_gb * 1024 * 1024 * 1024)::bigint,
          updated_at = now()
      where device_id = p_device;
    end if;
  else
    perform _grant_plan(p_device, 'Share bonus', p_gb, p_days);
  end if;
end $$;

create or replace function _setting(p_key text, p_default text) returns text
language sql stable security definer set search_path = public as $$
  select coalesce((select nullif(value, '') from app_settings where key = p_key), p_default)
$$;

create or replace function create_share_request(p_device text, p_secret text,
    p_image text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare v_hours int;
begin
  perform _auth(p_device, p_secret);
  if _setting('share_enabled', '1') <> '1' then raise exception 'share_disabled'; end if;
  if p_image is null or length(p_image) < 1000 then raise exception 'share_no_image'; end if;
  if length(p_image) > 1500000 then raise exception 'share_image_too_big'; end if;
  perform pg_advisory_xact_lock(hashtext('share:' || p_device));
  if exists (select 1 from share_requests
             where device_id = p_device and status = 'pending') then
    raise exception 'share_pending';
  end if;
  v_hours := coalesce(nullif(_setting('share_cooldown_hours', '24'), '')::int, 24);
  if exists (select 1 from share_requests
             where device_id = p_device and status = 'approved'
               and decided_at > now() - make_interval(hours => v_hours)) then
    raise exception 'share_too_soon';
  end if;
  insert into share_requests(device_id, image) values (p_device, p_image);
  return get_status(p_device, p_secret);
end $$;

create or replace function admin_share_image(p_device text, p_secret text, p_id uuid)
returns text language plpgsql security definer set search_path = public as $$
begin
  perform _require_admin(p_device, p_secret);
  return (select image from share_requests where id = p_id);
end $$;

create or replace function admin_decide_share(p_device text, p_secret text,
    p_id uuid, p_approve boolean)
returns void language plpgsql security definer set search_path = public as $$
declare r share_requests; v_gb numeric; v_days int;
begin
  perform _require_admin(p_device, p_secret);
  select * into r from share_requests where id = p_id for update;
  if not found then raise exception 'not_found'; end if;
  if r.status <> 'pending' then raise exception 'already_decided'; end if;
  if p_approve then
    v_gb := coalesce(nullif(_setting('share_reward_gb', '1'), '')::numeric, 1);
    v_days := coalesce(nullif(_setting('share_reward_days', '7'), '')::int, 7);
    perform _add_bonus(r.device_id, v_gb, v_days);
    update share_requests set status = 'approved', reward_gb = v_gb,
                              decided_at = now() where id = p_id;
  else
    update share_requests set status = 'rejected', decided_at = now() where id = p_id;
  end if;
  -- Screenshots are only needed for the review: free the space.
  update share_requests set image = ''
  where status <> 'pending' and decided_at < now() - interval '7 days' and image <> '';
end $$;

-- ---------------------------------------------------------------- bootstrap
-- Run ONCE by hand in the SQL editor to make your own phone the admin:
--   select add_admin('MK-XXXX-XXXX');   -- your ID from the app's Settings tab
create or replace function add_admin(p_device text) returns void
language sql security definer set search_path = public as $$
  insert into admins(device_id) values (upper(trim(p_device)))
  on conflict do nothing
$$;

-- ---------------------------------------------------------------- permissions
-- Only the app functions are callable with the public key.
revoke all on all functions in schema public from public, anon, authenticated;
grant execute on function
  register_device(text, text, text),
  get_status(text, text),
  activate_code(text, text, text),
  join_seller(text, text, text),
  create_payment_request(text, text, uuid, text, text, text),
  report_usage(text, text, bigint),
  claim_admin(text, text),
  reseller_activate(text, text, text, text, numeric, int),
  admin_overview(text, text),
  admin_decide_payment(text, text, uuid, boolean),
  admin_create_codes(text, text, text, numeric, int, int),
  admin_grant_plan(text, text, text, text, numeric, int),
  admin_save_server(text, text, uuid, text, text, text, boolean, int),
  admin_delete_server(text, text, uuid),
  admin_save_offer(text, text, uuid, text, numeric, int, int, boolean),
  admin_set_setting(text, text, text, text),
  admin_save_reseller(text, text, text, text, numeric, boolean),
  create_share_request(text, text, text),
  report_connection(text, text, text),
  admin_users(text, text, text, text),
  admin_share_image(text, text, uuid),
  admin_decide_share(text, text, uuid, boolean)
to anon, authenticated;
