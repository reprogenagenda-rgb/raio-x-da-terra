-- Nuvem do Raio-X da Terra (Fase 1). Tudo no esquema próprio "raiox"; nada do Cocho é alterado.
create schema raiox;
revoke all on schema raiox from public;

create table raiox.contas (
  id uuid primary key default gen_random_uuid(), login text not null unique check (login ~ '^[a-z0-9._@-]{3,60}$'),
  senha text not null, tentativas int not null default 0, bloqueio timestamptz,
  limite_bytes bigint not null default 104857600, criada timestamptz not null default now());
create table raiox.convites (
  codigo_hash bytea primary key, conta uuid references raiox.contas(id) on delete cascade,
  expira timestamptz not null, usado timestamptz);
create table raiox.sessoes (
  token_hash bytea primary key, conta uuid not null references raiox.contas(id) on delete cascade,
  aparelho text, criada timestamptz not null default now(), vista timestamptz not null default now(), expira timestamptz not null);
create index sessoes_conta on raiox.sessoes(conta);
create sequence raiox.versoes;
create table raiox.itens (
  conta uuid not null references raiox.contas(id) on delete cascade,
  tipo text not null check (tipo in ('prop','med','ponto','traj','cons','uso','nota','vist','doc','forma')),
  id text not null check (length(id) between 1 and 200), dados jsonb not null, apagado boolean not null default false,
  versao bigint not null, bytes int not null, aparelho text, recebido timestamptz not null default now(),
  primary key (conta, tipo, id));
create unique index itens_versao on raiox.itens(conta, versao);
-- versões anteriores: nada é sobrescrito sem deixar cópia (3 últimas de cada item)
create table raiox.anteriores (
  seq bigint generated always as identity primary key, conta uuid not null references raiox.contas(id) on delete cascade,
  tipo text not null, id text not null, dados jsonb not null, versao bigint not null, bytes int not null, trocado timestamptz not null default now());
create index anteriores_item on raiox.anteriores(conta, tipo, id, seq desc);

alter table raiox.contas enable row level security;
alter table raiox.convites enable row level security;
alter table raiox.sessoes enable row level security;
alter table raiox.itens enable row level security;
alter table raiox.anteriores enable row level security;
revoke all on all tables in schema raiox from public, anon, authenticated;
revoke all on all sequences in schema raiox from public, anon, authenticated;

create function raiox.hash(t text) returns bytea language sql immutable set search_path = '' as $$ select extensions.digest(coalesce(t,''), 'sha256') $$;

create function raiox.abrir_sessao(c uuid, ap text) returns jsonb language plpgsql set search_path = '' as $$
declare t text := encode(extensions.gen_random_bytes(32), 'hex'); e timestamptz := now() + interval '180 days';
begin
  delete from raiox.sessoes where conta = c and expira < now();
  insert into raiox.sessoes(token_hash, conta, aparelho, expira) values (raiox.hash(t), c, left(ap, 80), e);
  return jsonb_build_object('token', t, 'expira', e, 'login', (select login from raiox.contas where id = c));
end $$;

create function raiox.conta_de(t text) returns uuid language plpgsql set search_path = '' as $$
declare c uuid;
begin
  if t is null or length(t) <> 64 then return null; end if;
  update raiox.sessoes set vista = now(), expira = now() + interval '180 days' where token_hash = raiox.hash(t) and expira > now() returning conta into c;
  return c;
end $$;

create function raiox.ativar(p_codigo text, p_login text, p_senha text, p_aparelho text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare k raiox.convites; l text := lower(btrim(coalesce(p_login,''))); c uuid;
begin
  if length(coalesce(p_senha,'')) < 8 or octet_length(p_senha) > 72 then return '{"erro":"senha_curta"}'; end if;
  select * into k from raiox.convites where codigo_hash = raiox.hash(upper(regexp_replace(coalesce(p_codigo,''), '[^A-Za-z0-9]', '', 'g'))) and usado is null and expira > now() for update;
  if not found then return '{"erro":"codigo"}'; end if;
  if k.conta is not null then
    c := k.conta;
    update raiox.contas set senha = extensions.crypt(p_senha, extensions.gen_salt('bf', 10)), tentativas = 0, bloqueio = null where id = c;
    delete from raiox.sessoes where conta = c;
  else
    if l !~ '^[a-z0-9._@-]{3,60}$' then return '{"erro":"login"}'; end if;
    insert into raiox.contas(login, senha) values (l, extensions.crypt(p_senha, extensions.gen_salt('bf', 10))) on conflict (login) do nothing returning id into c;
    if c is null then return '{"erro":"login_usado"}'; end if;
  end if;
  update raiox.convites set usado = now() where codigo_hash = k.codigo_hash;
  return raiox.abrir_sessao(c, p_aparelho);
end $$;

create function raiox.entrar(p_login text, p_senha text, p_aparelho text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare c raiox.contas;
begin
  select * into c from raiox.contas where login = lower(btrim(coalesce(p_login,''))) for update;
  if not found then perform extensions.crypt(coalesce(p_senha,''), extensions.gen_salt('bf', 10)); return '{"erro":"entrada"}'; end if;
  if c.bloqueio > now() then return '{"erro":"bloqueado"}'; end if;
  if extensions.crypt(coalesce(p_senha,''), c.senha) <> c.senha then
    update raiox.contas set tentativas = case when tentativas >= 4 then 0 else tentativas + 1 end, bloqueio = case when tentativas >= 4 then now() + interval '15 minutes' end where id = c.id;
    return '{"erro":"entrada"}';
  end if;
  update raiox.contas set tentativas = 0, bloqueio = null where id = c.id;
  return raiox.abrir_sessao(c.id, p_aparelho);
end $$;

create function raiox.sair(p_token text, p_todos boolean) returns jsonb language plpgsql security definer set search_path = '' as $$
declare c uuid := raiox.conta_de(p_token);
begin
  if c is null then return '{"ok":true}'; end if;
  delete from raiox.sessoes where conta = c and (p_todos or token_hash = raiox.hash(p_token));
  return '{"ok":true}';
end $$;

create function raiox.enviar(p_token text, p_itens jsonb, p_aparelho text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare c uuid := raiox.conta_de(p_token); i jsonb; a raiox.itens; d jsonb; tam int; v bigint; antes bigint; total bigint; lim bigint; r jsonb := '[]'; del boolean;
begin
  if c is null then return '{"erro":"sessao"}'; end if;
  if jsonb_typeof(p_itens) is distinct from 'array' or jsonb_array_length(p_itens) > 500 then return '{"erro":"formato"}'; end if;
  select limite_bytes into lim from raiox.contas where id = c for update; -- uma gravação por vez em cada conta
  select coalesce(max(versao), 0), coalesce(sum(bytes), 0) into antes, total from raiox.itens where conta = c;
  total := total + coalesce((select sum(bytes) from raiox.anteriores where conta = c), 0);
  for i in select * from jsonb_array_elements(p_itens) loop
    a := null; del := coalesce((i->>'apagado')::boolean, false);
    select * into a from raiox.itens where conta = c and tipo = i->>'tipo' and id = i->>'id';
    if a.versao is not null and a.versao > coalesce((i->>'base')::bigint, 0) then
      r := r || jsonb_build_object('tipo', a.tipo, 'id', a.id, 'conflito', true, 'versao', a.versao); continue;
    end if;
    if del and a.versao is null then r := r || jsonb_build_object('tipo', i->>'tipo', 'id', i->>'id', 'versao', 0); continue; end if;
    d := case when del then a.dados else i->'dados' end;
    if d is null then return jsonb_build_object('erro', 'formato', 'itens', r); end if;
    if a.versao is not null and a.dados = d and a.apagado = del then
      r := r || jsonb_build_object('tipo', a.tipo, 'id', a.id, 'versao', a.versao); continue;
    end if;
    tam := octet_length(d::text);
    if tam > 6291456 then r := r || jsonb_build_object('tipo', i->>'tipo', 'id', i->>'id', 'grande', true); continue; end if;
    if not del and total + tam > lim then return jsonb_build_object('erro', 'cheio', 'itens', r, 'antes', antes); end if;
    v := nextval('raiox.versoes');
    if a.versao is not null and a.dados <> d then
      insert into raiox.anteriores(conta, tipo, id, dados, versao, bytes) values (c, a.tipo, a.id, a.dados, a.versao, a.bytes);
      delete from raiox.anteriores where conta = c and tipo = a.tipo and id = a.id and seq not in (select seq from raiox.anteriores where conta = c and tipo = a.tipo and id = a.id order by seq desc limit 3);
    end if;
    insert into raiox.itens(conta, tipo, id, dados, apagado, versao, bytes, aparelho) values (c, i->>'tipo', i->>'id', d, del, v, tam, left(p_aparelho, 80))
      on conflict (conta, tipo, id) do update set dados = excluded.dados, apagado = excluded.apagado, versao = excluded.versao, bytes = excluded.bytes, aparelho = excluded.aparelho, recebido = now();
    total := total + tam;
    r := r || jsonb_build_object('tipo', i->>'tipo', 'id', i->>'id', 'versao', v);
  end loop;
  return jsonb_build_object('itens', r, 'antes', antes);
end $$;

create function raiox.baixar(p_token text, p_depois bigint) returns jsonb language plpgsql security definer set search_path = '' as $$
declare c uuid := raiox.conta_de(p_token); r jsonb; m bigint; ult bigint;
begin
  if c is null then return '{"erro":"sessao"}'; end if;
  with f as (select versao, bytes from raiox.itens where conta = c and versao > coalesce(p_depois, 0) order by versao limit 300),
       s as (select versao, sum(bytes) over (order by versao) - bytes as antes from f),
       p as (select versao from s where antes < 1500000)
  select coalesce(jsonb_agg(jsonb_build_object('tipo', x.tipo, 'id', x.id, 'versao', x.versao, 'apagado', x.apagado, 'dados', case when x.apagado then null else x.dados end) order by x.versao), '[]'), coalesce(max(x.versao), p_depois, 0)
    into r, m from raiox.itens x where x.conta = c and x.versao in (select versao from p);
  select coalesce(max(versao), 0) into ult from raiox.itens where conta = c;
  return jsonb_build_object('itens', r, 'ate', m, 'mais', ult > m);
end $$;

create function raiox.estado(p_token text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare c uuid := raiox.conta_de(p_token);
begin
  if c is null then return '{"erro":"sessao"}'; end if;
  return jsonb_build_object('bytes', (select coalesce(sum(bytes), 0) from raiox.itens where conta = c) + (select coalesce(sum(bytes), 0) from raiox.anteriores where conta = c),
    'limite', (select limite_bytes from raiox.contas where id = c), 'aparelhos', (select count(*) from raiox.sessoes where conta = c and expira > now()),
    'tipos', (select coalesce(jsonb_object_agg(tipo, n), '{}') from (select tipo, count(*) n from raiox.itens where conta = c and not apagado group by tipo) t));
end $$;

revoke all on all functions in schema raiox from public, anon, authenticated;
grant usage on schema raiox to anon, authenticated;
grant execute on function raiox.ativar(text,text,text,text), raiox.entrar(text,text,text), raiox.sair(text,boolean), raiox.enviar(text,jsonb,text), raiox.baixar(text,bigint), raiox.estado(text) to anon, authenticated;

-- portas de entrada (a API só enxerga o esquema public)
create function public.raiox_ativar(p_codigo text, p_login text, p_senha text, p_aparelho text) returns jsonb language sql set search_path = '' as $$ select raiox.ativar(p_codigo, p_login, p_senha, p_aparelho) $$;
create function public.raiox_entrar(p_login text, p_senha text, p_aparelho text) returns jsonb language sql set search_path = '' as $$ select raiox.entrar(p_login, p_senha, p_aparelho) $$;
create function public.raiox_sair(p_token text, p_todos boolean) returns jsonb language sql set search_path = '' as $$ select raiox.sair(p_token, p_todos) $$;
create function public.raiox_enviar(p_token text, p_itens jsonb, p_aparelho text) returns jsonb language sql set search_path = '' as $$ select raiox.enviar(p_token, p_itens, p_aparelho) $$;
create function public.raiox_baixar(p_token text, p_depois bigint) returns jsonb language sql set search_path = '' as $$ select raiox.baixar(p_token, p_depois) $$;
create function public.raiox_estado(p_token text) returns jsonb language sql set search_path = '' as $$ select raiox.estado(p_token) $$;
revoke all on function public.raiox_ativar(text,text,text,text), public.raiox_entrar(text,text,text), public.raiox_sair(text,boolean), public.raiox_enviar(text,jsonb,text), public.raiox_baixar(text,bigint), public.raiox_estado(text) from public;
grant execute on function public.raiox_ativar(text,text,text,text), public.raiox_entrar(text,text,text), public.raiox_sair(text,boolean), public.raiox_enviar(text,jsonb,text), public.raiox_baixar(text,bigint), public.raiox_estado(text) to anon, authenticated;
