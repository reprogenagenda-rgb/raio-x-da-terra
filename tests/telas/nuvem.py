"""Nuvem com dois celulares, contra um PostgreSQL LOCAL de ensaio com a mesma estrutura do Supabase. Nunca usa o banco real.
Preparar: um PostgreSQL com pgcrypto e um banco vazio. Uso: BANCO="host=127.0.0.1 user=postgres password=x dbname=ensaio" python3 tests/telas/nuvem.py"""
import psycopg2
from base import *
BANCO = os.environ.get('BANCO', ''); LOCAL = any(x in BANCO for x in ('127.0.0.1', 'localhost'))
if not LOCAL: sys.exit('Defina BANCO com um PostgreSQL local de ensaio.')
def sql(q, a=None, anon=False, ler=False):
    c = psycopg2.connect(BANCO)
    try:
        with c:
            k = c.cursor()
            if anon: k.execute("set role anon; set statement_timeout='3s'")
            k.execute(q, a); return k.fetchone()[0] if ler else None
    finally: c.close()
sql("""drop schema if exists raiox cascade; drop schema if exists extensions cascade; create schema extensions; create extension pgcrypto schema extensions;
do $$ begin create role anon; exception when duplicate_object then null; end $$; do $$ begin create role authenticated; exception when duplicate_object then null; end $$;
drop function if exists public.raiox_ativar(text,text,text,text), public.raiox_entrar(text,text,text), public.raiox_sair(text,boolean), public.raiox_enviar(text,jsonb,text), public.raiox_baixar(text,bigint), public.raiox_estado(text);""")
sql(open(os.path.join(RAIZ, 'nuvem', 'estrutura.sql'), encoding='utf-8').read()); sql("insert into raiox.convites values (raiox.hash('CODIGO1'), null, now() + interval '1 day')"); sql(open(os.path.join(RAIZ, 'nuvem', '2-convites.sql'), encoding='utf-8').read()); sql(open(os.path.join(RAIZ, 'nuvem', '3-tempo.sql'), encoding='utf-8').read()); sql("insert into raiox.convites(codigo_hash, expira, usos_max, limite_bytes) values (raiox.hash('GRUPO2345'), now() + interval '1 day', 2, 10485760)")
ARG = {'ativar': ['p_codigo', 'p_login', 'p_senha', 'p_aparelho'], 'entrar': ['p_login', 'p_senha', 'p_aparelho'], 'sair': ['p_token', 'p_todos'], 'enviar': ['p_token', 'p_itens', 'p_aparelho'], 'baixar': ['p_token', 'p_depois'], 'estado': ['p_token']}
CORPOS, FALHAS, CORTA = [], [], []
async def rpc(r, j):
    f = r.request.url.split('raiox_')[1]; CORPOS.append(r.request.post_data); b = json.loads(r.request.post_data)
    if CORTA and f == 'enviar' and len(r.request.post_data) > 900000: CORTA.append(1); return await j({'code': '57014', 'message': 'canceling statement due to statement timeout'}, 500)
    try: await j(await asyncio.to_thread(sql, 'select public.raiox_%s(%s)' % (f, ','.join(a + '=>%s' + ('::jsonb' if a == 'p_itens' else '') for a in ARG[f])), [json.dumps(b[a]) if a == 'p_itens' else b[a] for a in ARG[f]], True, True))
    except psycopg2.Error as e: await j({'message': str(e)}, 400)
def ok(n, v, x=''):
    print('ok   ' if v else 'FALHA', n, '' if v else str(x)[:300])
    if not v: FALHAS.append(n)
async def main():
    url = servidor(); er = []; B = Bases(); B.nuvem = rpc
    async with async_playwright() as p:
        b = await navegador(p); A = await aparelho(b, B, url, er); C = await aparelho(b, B, url, er)
        ls = lambda g, k: g.evaluate("k=>JSON.parse(localStorage.getItem('raiox.v1.'+k)||'null')", k)
        por = lambda g, k, v: g.evaluate("([k,v])=>localStorage.setItem('raiox.v1.'+k,JSON.stringify(v))", [k, v])
        uso = "()=>new Promise(k=>{let r=indexedDB.open('raiox');r.onsuccess=()=>{let q=r.result.transaction('usos').objectStore('usos').getAll();q.onsuccess=()=>{k(RAIOX.NUVEM.canon(q.result.map(u=>{delete u.verif;return u})));r.result.close()}}})"
        async def sinc(g):
            await g.evaluate("()=>{window.__r=null;(function f(){RAIOX.ui.sincronizar(true,(e,c)=>{if(e==='rodando')return setTimeout(f,300);window.__r=[e,c]})})()}"); await g.wait_for_function('window.__r', timeout=60000); return await g.evaluate('window.__r')
        async def entrar(g, cod=''):
            await g.click('nav >> text=Consultas'); await g.evaluate("document.querySelector('#nv-det').open=true")
            if cod: await g.click('#nv-troca'); await g.fill('#nv-cod', cod); await g.fill('#nv-senha2', 'ensaio-123')
            await g.fill('#nv-login', 'teste'); await g.fill('#nv-senha', 'ensaio-123'); await g.click('#nv-form [type=submit]'); await g.wait_for_timeout(1800)
        await A.set_input_files('#i-arq', zip_car()); await A.wait_for_timeout(1000); await A.click('#cf-ok'); await A.wait_for_selector('#resultado .rsec', timeout=60000); await A.wait_for_timeout(500)
        await A.click('.acoes [data-uso-salvar]'); await A.fill('#ub-nome', 'Fazenda Um'); await A.click('#ub-ok'); await A.wait_for_timeout(1800)
        x = await ls(A, 'propriedades'); x[0]['proprietario'] = 'Nomesecreto'; await por(A, 'propriedades', x); await por(A, 'pontos', [{'id': 'P1', 'nome': 'Porteira', 'lat': Y, 'lon': X, 'prec': 3, 'n': 1, 'quando': '2026-01-02'}]); await por(A, 'notas', {'n1': 'Cerca'})
        await entrar(A, 'codigo-1'); r = await sinc(A); ok('primeiro celular em dia', r[0] is None and r[1]['foi'] == 0, r); ok('nome do proprietário não sai do aparelho', not any('nomesecreto' in (c or '').lower() for c in CORPOS))
        await entrar(C); r = await sinc(C); ok('celular novo recebe tudo', len(await ls(C, 'propriedades')) == 1 and len(await ls(C, 'pontos')) == 1 and await A.evaluate(uso) == await C.evaluate(uso) != '[]', r)
        a = await ls(A, 'propriedades'); a[0]['nome'] = 'Fazenda Nova'; await por(A, 'propriedades', a); c = await ls(C, 'propriedades'); c[0]['municipio'] = 'Irituia'; await por(C, 'propriedades', c); await por(A, 'notas', {'n1': 'Cerca. Água'}); await por(C, 'notas', {'n1': 'Cerca. Ponte'})
        for g in (C, A, C, A): await sinc(g)
        a, c = (await ls(A, 'propriedades'))[0], (await ls(C, 'propriedades'))[0]; ok('mudanças dos dois lados se juntam', a['nome'] == c['nome'] == 'Fazenda Nova' and a['municipio'] == c['municipio'] == 'Irituia' and a['proprietario'] == 'Nomesecreto' and 'proprietario' not in c, [a, c])
        n = (await ls(A, 'notas'))['n1']; ok('notas se juntam', 'Água' in n and 'Ponte' in n and n == (await ls(C, 'notas'))['n1'], n)
        await A.evaluate("localStorage.removeItem('raiox.v1.pontos')"); await sinc(A); await sinc(C); ok('sumiço sem comando não apaga da nuvem', len(await ls(C, 'pontos')) == 1)
        await C.reload(); await C.wait_for_timeout(900); await C.click('nav >> text=Campo'); await C.click('[data-papagar]'); await C.click('[data-papagar]'); await sinc(C); await A.evaluate("localStorage.removeItem('raiox.v1.nuvem')"); await A.reload(); await A.wait_for_timeout(900); await entrar(A); await sinc(A); ok('apagado de propósito não volta', not await ls(A, 'pontos'))
        await A.click('nav >> text=Consultas'); await A.click('#nuvem details summary'); await A.click('#nv-todos'); await A.wait_for_timeout(900); r = await sinc(C); ok('sair de todos derruba o outro sem perder dados', r[0] == 'sessao' and len(await ls(C, 'propriedades')) == 1, r); 
        async def convidado(nome):
            g = await aparelho(b, B, url + '#convite=grupo-2345', er); await g.fill('#cv-nome', nome); await g.fill('#cv-senha', 'senha-boa-1'); await g.click('#cv-ok'); await g.wait_for_timeout(1800); return g
        g1, g2, g3 = await convidado('José da Silva'), await convidado('Jose da  Silva'), await convidado('Maria')
        if os.environ.get('FOTOS'): await g1.screenshot(path=os.path.join(os.environ['FOTOS'], 'conv2.png'))
        u1, u2 = await g1.inner_text('#cv-login'), await g2.inner_text('#cv-login'); ok('convite cadastra com nome e senha, mesmo com nomes iguais', u1 == 'jose.da.silva' and u2.startswith('jose.da.silva') and u1 != u2, [u1, u2])
        ok('convite respeita o limite de pessoas', 'limite de pessoas' in await g3.inner_text('#cv-erro'), await g3.inner_text('#cv-erro')); ok('conta de convidado começa vazia, com espaço menor', await ls(g1, 'propriedades') in (None, []) and sql("select max(limite_bytes) from raiox.contas where login like 'jose%'", ler=True) == 10485760)
        await por(g1, 'pontos', [{'id': 'Z1', 'nome': 'X', 'lat': Y, 'lon': X, 'quando': '2026-01-02'}]); await sinc(g1); r = await sinc(g2); ok('um convidado não vê os dados do outro', not await ls(g2, 'pontos'), r)
        ok('código antigo de uma pessoa só continua valendo uma vez', sql("select usado is not null and usos = 1 from raiox.convites where codigo_hash = raiox.hash('CODIGO1')", ler=True))
        CORTA.append(0); await por(g1, 'notas', {'pesada': 'x' * 1200000}); await por(g1, 'pontos', [{'id': 'Z2', 'nome': 'Depois', 'lat': Y, 'lon': X, 'quando': '2026-01-03'}]); r = await sinc(g1)
        n = lambda: sql("select count(*) from raiox.itens i join raiox.contas c on c.id=i.conta where c.login='jose.da.silva' and (i.id='Z2' or i.id='pesada')", ler=True); m = await g1.evaluate("document.querySelector('#nuvem').innerText"); a1 = n(); q = len(CORTA)
        await g1.evaluate("()=>{window.__r=null;RAIOX.ui.sincronizar(false,(e,c)=>{window.__r=[e]})}"); await g1.wait_for_function('window.__r', timeout=20000); q2 = len(CORTA); CORTA.clear(); await sinc(g1)
        ok('item pesado não segura o resto, avisa, não gasta dados à toa e sobe depois', r[0] is None and a1 == 1 and 'Ainda não subiu' in m and q in (2, 3) and q2 == q and n() == 2, [a1, q, q2, n(), m, r])
        CORPOS.clear(); pes = json.dumps([{'tipo': 'uso', 'id': 'PESADO', 'base': 0, 'dados': {'g': [[-47 - i / 1e7, -1.9 + i / 1e7] for i in range(150000)]}}]); tk = await g1.evaluate("JSON.parse(localStorage.getItem('raiox.v1.nuvem')).token")
        r = sql('select public.raiox_enviar(p_token=>%s,p_itens=>%s::jsonb,p_aparelho=>%s)', [tk, pes, 'x'], True, True); ok('imóvel de %.1f MB sobe inteiro' % (len(pes) / 1048576), r.get('itens') and r['itens'][0].get('versao'), r)
        k = psycopg2.connect(BANCO).cursor(); k.execute(open(os.path.join(RAIZ, 'nuvem', 'conferir.sql'), encoding='utf-8').read()); imp = k.fetchone(); print('impressão do banco de ensaio:', imp[0]); json.dump(imp[1], open('/tmp/impressao.json', 'w'), indent=1, sort_keys=True)
        ok('sem erro de página', not er, er); await b.close()
    print('NUVEM:', 'tudo certo' if not FALHAS else 'FALHAS: ' + ', '.join(FALHAS)); sys.exit(1 if FALHAS else 0)
asyncio.run(main())
