-- Convite para várias pessoas: mesmo código, número máximo de usos, prazo e espaço menor por conta.
alter table raiox.convites add column usos_max int not null default 1 check (usos_max between 1 and 200), add column usos int not null default 0, add column limite_bytes bigint;
create or replace function raiox.ativar(p_codigo text, p_login text, p_senha text, p_aparelho text) returns jsonb language plpgsql security definer set search_path = '' as $$
declare k raiox.convites; l text := lower(btrim(coalesce(p_login,''))); c uuid;
begin
  if length(coalesce(p_senha,'')) < 8 or octet_length(p_senha) > 72 then return '{"erro":"senha_curta"}'; end if;
  select * into k from raiox.convites where codigo_hash = raiox.hash(upper(regexp_replace(coalesce(p_codigo,''), '[^A-Za-z0-9]', '', 'g'))) for update;
  if not found or k.usado is not null or k.expira <= now() or k.usos >= k.usos_max then return '{"erro":"codigo"}'; end if;
  if k.conta is not null then
    c := k.conta;
    update raiox.contas set senha = extensions.crypt(p_senha, extensions.gen_salt('bf', 10)), tentativas = 0, bloqueio = null where id = c;
    delete from raiox.sessoes where conta = c;
  else
    if l !~ '^[a-z0-9._@-]{3,60}$' then return '{"erro":"login"}'; end if;
    insert into raiox.contas(login, senha, limite_bytes) values (l, extensions.crypt(p_senha, extensions.gen_salt('bf', 10)), coalesce(k.limite_bytes, 104857600)) on conflict (login) do nothing returning id into c;
    if c is null then return '{"erro":"login_usado"}'; end if;
  end if;
  update raiox.convites set usos = usos + 1, usado = case when usos + 1 >= usos_max then now() end where codigo_hash = k.codigo_hash;
  return raiox.abrir_sessao(c, p_aparelho);
end $$;
