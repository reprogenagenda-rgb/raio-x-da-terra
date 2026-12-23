-- Só leitura. Roda igual no banco de ensaio e no real: as linhas precisam sair iguais nos dois.
with f as (select n.nspname || '.' || p.proname || '(' || pg_get_function_identity_arguments(p.oid) || ')' nome,
    md5(regexp_replace(regexp_replace(p.prosrc, '--[^\n]*', '', 'g'), '\s+', '', 'g')) || ' ' || coalesce(array_to_string(p.proconfig, ';'), '') || ' anon=' || has_function_privilege('anon', p.oid, 'execute') valor
  from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'raiox' or (n.nspname = 'public' and p.proname like 'raiox\_%')),
c as (select 'raiox.' || table_name nome, string_agg(column_name || ':' || data_type, ',' order by column_name) || ' anon_le=' || has_table_privilege('anon', 'raiox.' || table_name, 'select') valor
  from information_schema.columns where table_schema = 'raiox' group by table_name),
t as (select 'tipos aceitos' nome, string_agg(x[1], ',' order by x[1]) valor from pg_constraint k, regexp_matches(pg_get_constraintdef(k.oid), '''([a-z]+)''', 'g') x where k.conrelid = 'raiox.itens'::regclass and k.contype = 'c' and pg_get_constraintdef(k.oid) like '%tipo%')
select md5(string_agg(nome || '=' || valor, '|' order by nome)) impressao, jsonb_object_agg(nome, valor) itens from (select * from f union all select * from c union all select * from t) z;
