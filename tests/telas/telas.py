"""Testes de tela: usa o app como uma pessoa usaria, num celular simulado.
Uso: python3 tests/telas/telas.py        (precisa de: pip install playwright pyshp, e do Chrome)
Outra cópia do app: APP=/pasta python3 tests/telas/telas.py"""
import re
from base import *

LISTA = dict(re.findall(r'^- (E\d+) (.+)$', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ESSENCIAIS.md'), encoding='utf-8').read(), re.M))
FEITO, FALHAS = {}, []
def ok(cod, valor, info=''):
    FEITO[cod] = FEITO.get(cod, True) and bool(valor)
    if not valor: FALHAS.append(cod); print('FALHA', cod, LISTA.get(cod, '?'), '|', str(info)[:300])

async def main():
    url = servidor(); er = []; B = Bases()
    async with async_playwright() as p:
        b = await navegador(p); g = await aparelho(b, B, url, er)
        esp = g.wait_for_timeout; txt = g.inner_text
        ls = lambda k: g.evaluate("k=>JSON.parse(localStorage.getItem('raiox.v1.'+k)||'null')", k)
        aba = lambda n: g.click('nav >> text=' + n)
        async def fecha(sel): await g.evaluate("s=>{let e=document.querySelector(s);e&&e.click()}", sel)
        async def cores(): return await g.evaluate("()=>{let o={};document.querySelectorAll('.leaflet-pane path').forEach(p=>{let c=p.getAttribute('stroke');o[c]=(o[c]||0)+1});return o}")
        async def copia(sel): await g.evaluate("navigator.clipboard.writeText('vazio')"); await g.click(sel); await esp(250); return await g.evaluate('navigator.clipboard.readText()')
        async def toque(x, y): await g.evaluate("p=>RAIOX.ui.identificar(p[1],p[0])", [X+x, Y+y]); await g.wait_for_selector('.faixa .idt-bt', timeout=20000); await esp(700)
        async def resultado(): await g.wait_for_selector('#resultado .rsec', timeout=60000); await g.wait_for_selector('#progresso', state='hidden'); await esp(500)
        async def limpa_toque(): await g.evaluate("RAIOX.ui.mapa.closePopup()"); await fecha('[data-tema=tudo]'); await esp(200)

        async def tira(n, pg=None):
            if os.environ.get('FOTOS'): await (pg or g).screenshot(path=os.path.join(os.environ['FOTOS'], n + '.png'))

        # ---- abrir e buscar
        ok('E01', await g.is_visible('#i-busca') and await g.is_visible('#b-aqui') and await g.is_visible('label:has(#i-arq)') and not er, er)
        await g.fill('#i-busca', CAR); await g.click('#b-busca'); await resultado(); ok('E02', CAR in await g.evaluate("RAIOX.ui.estado.atual.entrada.origem") and await g.is_visible('.sit'))
        await aba('Mapa'); await fecha('#b-recolher') if not await g.is_visible('#i-busca') else None
        await g.fill('#i-busca', '-1.895, -47.29'); await g.click('#b-busca'); await esp(500); ok('E03', await g.is_visible('#b-anal-ponto') and '47' in await txt('#ponto-info')); await fecha('#modo-ponto .cancelar')
        await g.set_input_files('#i-arq', kml()); await esp(900); t = await txt('#modo-conferir'); ok('E04', '1 área' in t and '1 ponto' in t and await g.is_visible('#cf-ok'), t)
        await g.click('#cf-campo'); await esp(300); ok('E05', [x['nome'] for x in await ls('pontos')] == ['Porteira']); await g.click('#cf-x')

        # ---- resultado
        await g.set_input_files('#i-arq', zip_car()); await esp(1200); await g.click('#cf-ok'); await resultado()
        await g.click('.rsec[data-sec=fund] .rs-h'); await g.click('.rsec[data-sec=uso] .rs-h'); await esp(300)
        ok('E06', await g.is_visible('.sit') and await g.is_visible('.ess') and await g.evaluate("document.querySelectorAll('.rs-h[aria-expanded=true]').length") == 1)
        t = await txt('#uso-bloco'); ok('E07', all(n in t for n in ('Reserva Legal', 'APP', 'Vegetação nativa', 'Área consolidada')) and re.search(r'Reserva Legal\s+7\d,\d\d ha', t), t[:300])
        ok('E13', await copia('#uso-bloco button.copcar') == CAR); n = len(g.context.pages); v = await copia('#uso-bloco a[data-copcar]'); await esp(400); ok('E13', v == CAR and len(g.context.pages) == n + 1)
        for q in g.context.pages[1:]: await q.close()
        await g.bring_to_front(); await g.click('.rsec[data-sec=docs] .rs-h') if await g.query_selector('.rsec[data-sec=docs]') else None
        async with g.expect_download() as d: await fecha('[data-acao=kml]')
        ok('E09', (await d.value).suggested_filename.endswith('.kml')); await fecha('[data-acao=relatorio]'); await g.wait_for_function("document.body.innerText.includes('Ficha fundiária')", timeout=30000); ok('E08', True); await fecha('#dlg-fechar')

        # ---- mapa
        await g.click('[data-acao=mapa]'); await esp(700); await fecha('#leg-bt') if 'Cores' in await txt('#leg-bt') else None; await esp(200); c0 = await cores()
        ok('E16', c0.get('#ef4444') or any(k in c0 for k in ('#dc2626', '#f43f5e')), c0)
        await g.click('[data-lg=cons]'); await esp(150); c1 = await cores(); await g.click('[data-lg=cons]'); await esp(150); ok('E14', c0.get('#d97706') and not c1.get('#d97706') and await cores() == c0, [c0, c1])
        await fecha('#b-camadas'); await g.click('[data-so=rl]'); await esp(150); c2 = await cores(); await g.click('[data-so="*"]'); await esp(150); ok('E15', c2.get('#15803d') and not c2.get('#0284c7') and await cores() == c0, c2); await fecha('#cam-fechar')
        await g.click('#b-olho'); await esp(200); c3 = await cores(); await g.click('#b-olho'); await esp(200); ok('E17', set(c3) <= {'#000', '#fff', '#60a5fa'} and c3.get('#000') and await cores() == c0, c3); await fecha('#b-sair-cheia'); await esp(300)
        await toque(.0075, .005); ok('E11', len(await txt('.faixa')) > 30); ok('E12', await copia('.faixa .copcar') == CAR); await g.click('[data-idt=mais]'); await esp(500); ok('E11', await g.query_selector('.idt-item')); await limpa_toque()
        await g.click('[data-tema=amb]'); await esp(2500); a = await txt('#leg-uso'); await g.click('[data-tema=fund]'); await esp(2500); f = await txt('#leg-uso'); ok('E18', len(a) > 5 and len(f) > 5 and a != f, [a, f]); await g.click('[data-tema=tudo]')
        await g.evaluate("()=>{let u=RAIOX.ui;u.estado.rotacao=40}"); await fecha('#b-norte'); ok('E20', await g.evaluate("RAIOX.ui.estado.rotacao") == 0)
        await aba('Consultas'); await esp(300); n = len(await ls('consultas')); await g.evaluate("document.querySelectorAll('#hist-lista [data-abrir]')[0].click()"); await esp(600); ok('E10', n == 2 and await g.is_visible('#resultado .sit'), n)

        # ---- fazendas
        await aba('Fazendas'); await g.fill('#np-nome', 'Provisória'); await g.click('#b-nova-prop'); await esp(200); tem = 'Provisória' in await txt('#props-lista'); await g.click('[data-del-faz]'); await esp(300); ok('E21', tem and await ls('propriedades') == [], await ls('propriedades'))
        await aba('Mapa'); await toque(.0075, .005); await g.click('[data-idt=mais]'); await esp(400); await g.evaluate("document.querySelector('[data-idt=salvarprop]').click()"); await g.fill('#sv-nova', 'Fazenda Teste'); await g.fill('#sv-dono', 'Dono Fictício'); await g.click('#sv-ok'); await esp(400)
        ps = await ls('propriedades'); ok('E22', len(ps) == 1 and ps[0]['itens'][0]['codigo'] == CAR and ps[0]['proprietario'] == 'Dono Fictício', ps)
        await aba('Resultado'); await g.click('.acoes [data-uso-salvar]'); await esp(700); ok('E23', not await g.is_visible('#uso-box') and 'Fazenda Teste' in await txt('#aviso'), await txt('#aviso')); await esp(1500)

        # ---- medidas
        async def risca(ps):
            for x, y in ps: await g.mouse.click(x, y); await esp(320)
        info = lambda: txt('#med-top-info'); TR = ((120, 300), (260, 300), (260, 420))
        await aba('Medidas'); await g.click('#b-nova-medida'); await esp(500); await risca(TR); i0 = await info(); await g.click('#b-medir-desfazer'); i1 = await info(); await fecha('#med-mais'); await fecha('#med-refazer'); i2 = await info(); await fecha('#b-medir-limpar'); i3 = await info()
        ok('E28', ' ha' in i0 and i1 != i0 and i2 == i0 and 'começar' in i3, [i0, i1, i2, i3])
        await risca(TR); await esp(500); g.perguntas.clear(); rasc = await ls('rascunho.medicao'); await g.evaluate("window.dispatchEvent(new Event('pagehide'))"); await g.reload(); await esp(900); await aba('Medidas'); await esp(300); v = await g.is_visible('#med-recuperar'); await g.click('#med-recuperar'); await esp(500); ok('E32', rasc and v and await info() == i0, [v, await info(), i0])
        await g.click('#med-proximo'); await esp(300); await g.fill('#sv-nome', 'Pasto novo'); await g.select_option('#sv-prop', index=1); await g.click('#sv-ok'); await esp(500); m = await ls('medidas'); ok('E29', len(m) == 1 and m[0]['nome'] == 'Pasto novo' and 'Pasto novo' in await txt('#medidas-lista') and m[0]['propriedadeId'] == ps[0]['id'], m)
        await g.click('[data-med-ver]'); await esp(400); ok('E29', (await cores()).get('#ffb51e')); await aba('Medidas'); await g.click('text=Editar forma'); await esp(700); r = await g.evaluate("(()=>{let e=document.querySelectorAll('.rx-vertex')[0].getBoundingClientRect();return [e.x+e.width/2,e.y+e.height/2]})()")
        await g.mouse.move(*r); await g.mouse.down(); await g.mouse.move(r[0]-25, r[1]+15, steps=5); await g.mouse.up(); await esp(400); await g.click('#med-proximo'); await esp(500); m2 = await ls('medidas'); ok('E30', len(m2) == 1 and abs(m2[0]['area_ha'] - m[0]['area_ha']) > .001 and m2[0].get('atualizado'), m2)
        await g.click('[data-abrir-med=retangulo]'); await esp(400); await risca(((120, 300), (260, 300), (260, 380))); a = await info(); g.perguntas.clear(); await g.click('#med-sair'); await esp(400); ok('E31', any('Sair da edição' in x for x in g.perguntas) and await g.is_visible('#v-medidas') and await ls('rascunho.medicao') is None, g.perguntas)
        await g.click('[data-abrir-med=linha]'); await esp(400); await risca(TR[:2]); l = await info(); await g.click('#med-sair'); await esp(300); await g.click('[data-abrir-med=ponto]'); await esp(400); await risca(TR[:1]); q = await info(); await g.click('#med-sair'); await esp(300); ok('E33', 'Retângulo' in a and (' ha' in a or 'm²' in a) and '2 ponto' in l and '47' in q, [a, l, q])
        await g.click('[data-abrir-med=gps]'); await esp(400); await g.click('#gps-iniciar')
        for k in range(1, 5): await g.context.set_geolocation({'latitude': Y+.005+k*.0004, 'longitude': X+.01, 'accuracy': 5}); await esp(500)
        s1 = await txt('#gps-status'); await g.click('#gps-pausar'); s2 = await txt('#gps-status'); await g.click('#gps-pausar'); await g.click('#gps-finalizar'); await esp(200); s3 = await txt('#gps-status'); ok('E34', 'gravando' in s1 and 'pausado' in s2 and 'finalizado' in s3 and not await g.is_disabled('#med-proximo'), [s1, s2, s3]); await g.click('#med-sair'); await esp(300)

        # ---- cartão da fazenda e uso salvo
        await aba('Fazendas'); await esp(200); t = await txt('#props-lista'); ok('E24', all(x in t for x in ('Uso da terra', CAR, 'Dono Fictício', 'Pasto novo')), t); await g.click('[data-ver-faz]'); await esp(1100); c = await cores(); ok('E25', c.get('#0284c7') and c.get('#28d9e8'), c)
        # ---- nome ao tocar e alfinete ao segurar
        nome = lambda: g.evaluate("()=>{let e=document.querySelector('.nome-toque b');if(!e)return null;let r=e.getBoundingClientRect();return [e.innerText,r.x+r.width/2,r.bottom,r.height]}")
        tela = lambda x, y: g.evaluate("p=>{let u=RAIOX.ui.mapa.latLngToContainerPoint([p[1],p[0]]),r=document.querySelector('#mapa').getBoundingClientRect();return [u.x+r.x,u.y+r.y]}", [X+x, Y+y])
        await esp(900); await fecha('#leg-bt') if await g.is_visible('#leg-uso') else None; n0 = await nome(); d = await tela(.0075, .007); await tira('nome0'); await g.mouse.click(*d); await esp(900); n1 = await nome(); await tira('nome1')
        ok('E46', n0 is None and n1 and len(n1[0]) > 3 and abs(n1[1]-d[0]) < 3 and 4 < d[1]-n1[2] < 24, [n0, n1, d])
        await g.evaluate("RAIOX.ui.mapa.closePopup()"); n2 = await nome(); f = await tela(.0075, .0125); await g.mouse.click(*f); await esp(600); n3 = await nome(); ok('E46', n2 is None and n3 is None, [n2, n3]); await g.evaluate("RAIOX.ui.mapa.closePopup()")
        await esp(400); await g.evaluate("RAIOX.ui.mapa.panBy([0,-190],{animate:false})"); f = await tela(.0075, .005); await g.mouse.click(*f); await esp(900); await tira('nome3'); c = await g.query_selector('.nome-cx'); ok('E46', c and await c.inner_text() == n1[0], ['nome coberto pela caixa', f]); await g.evaluate("RAIOX.ui.mapa.closePopup();RAIOX.ui.mapa.panBy([0,190],{animate:false})")
        await g.evaluate("()=>{let u=RAIOX.ui;u.estado.rotacao=40;u.mapa.fire('move')}"); await g.mouse.click(206, 440); await esp(700); n4 = await nome(); await tira('nome2'); ok('E46', n4 and n4[3] < 45 and abs(n4[1]-206) < 4 and 4 < 440-n4[2] < 24, n4); await g.evaluate("RAIOX.ui.mapa.closePopup()")
        cd = await g.context.new_cdp_session(g); dedo = lambda tp, *ps: cd.send('Input.dispatchTouchEvent', {'type': tp, 'touchPoints': [{'x': a, 'y': b} for a, b in ps]})
        bola = lambda i: g.evaluate("i=>{let r=document.querySelectorAll('.rx-vertex')[i].getBoundingClientRect(),e=document.querySelectorAll('.rx-vertex em')[i].getBoundingClientRect();return [r.x,r.y,e.width,e.x+e.width/2,e.y+e.height/2]}", i)
        for giro in (0, 40):
            await aba('Medidas'); await g.click('[data-abrir-med=linha]'); await esp(500); await g.evaluate("r=>{let u=RAIOX.ui;u.estado.rotacao=r;u.mapa.fire('move')}", giro); await risca(((120, 300), (250, 420))); v = await bola(1); await tira('pino0-%d' % giro)
            await dedo('touchStart', (v[0], v[1])); await esp(60); await dedo('touchMove', (v[0]+20, v[1]+15)); await dedo('touchMove', (v[0]+40, v[1]+30)); await esp(250)
            pn = await g.evaluate("()=>{let e=document.querySelector('.rx-segura .rx-pino');if(!e)return null;let r=e.getBoundingClientRect();return [r.x+r.width/2,r.bottom,r.height]}"); await tira('pino1-%d' % giro); await dedo('touchEnd'); await esp(400); w = await bola(1); await tira('pino2-%d' % giro)
            ok('E47', pn and abs(pn[0]-v[0]-40) < 3 and abs(pn[1]-(v[1]+30-52)) < 3 and pn[2] < 60 and v[2] <= 24 and not await g.query_selector('.rx-segura') and abs(w[3]-pn[0]) < 3 and abs(w[4]-pn[1]) < 3, [giro, v, pn, w])
            n = await g.evaluate("RAIOX.ui.estado.vertices.length"); await dedo('touchStart', (w[0], w[1])); await dedo('touchEnd'); await esp(300); z = await bola(1); ok('E47', n == 2 and abs(z[0]-w[0]) < 1 and await g.evaluate("RAIOX.ui.estado.vertices.length") == 2, 'toque simples mexeu no ponto')
            await g.click('#med-sair'); await esp(300)
        await g.evaluate("()=>{let u=RAIOX.ui;u.estado.rotacao=0;u.mapa.fire('move')}")
        await g.evaluate("localStorage.removeItem('raiox.v1.consultas')"); await g.reload(); await esp(900); await g.evaluate("Object.defineProperty(navigator,'onLine',{get:()=>false,configurable:true})"); await aba('Consultas'); await g.click('[data-uabrir]'); await esp(1000); ok('E26', await g.evaluate("RAIOX.ui.estado.atual.uso.feicoes.length") == 4)
        await g.reload(); await esp(900); B.area = 300.0; B.atualizado = '2031-02-01T00:00:00Z'; await aba('Consultas'); await g.click('#usos-conferir'); await esp(2500); t = await txt('#usos-lista'); ok('E27', 'O CAR mudou' in t and '01/02/2031' in t and '300,00' in t, t)

        # ---- área importada vira medida
        nm = len(await ls('medidas')); np = len(await ls('propriedades')); await aba('Mapa'); await g.set_input_files('#i-arq', kml()); await esp(900); await g.click('#cf-salvar'); await g.fill('#ub-nome', 'Sítio Importado'); await g.select_option('#ub-prop', 'nova'); await g.click('#ub-ok'); await esp(400)
        m = (await ls('medidas'))[0]; f = (await ls('propriedades'))[0]; ok('E41', len(await ls('medidas')) == nm + 1 and m['nome'] == 'Sítio Importado' == f['nome'] and m['propriedadeId'] == f['id'] and abs(m['area_ha'] - 30.8) < .2 and 'arquivo sitio.kml' in m['origem'] and await g.is_disabled('#cf-salvar'), [m, f]); await tira('area1')
        await g.click('#cf-x'); await aba('Medidas'); ok('E41', 'Sítio Importado' in await txt('#medidas-lista') and m['geom']['type'] == 'Polygon' and await g.evaluate("document.querySelectorAll('#medidas-lista .hitem')[0].innerText.includes('Editar forma')")); await g.evaluate("()=>{let k='raiox.v1.medidas',l=JSON.parse(localStorage.getItem(k));l[0].geom={...l[0].geom,coordinates:[l[0].geom.coordinates[0].map(p=>[p[0]+1e-5,p[1]])]};localStorage.setItem(k,JSON.stringify(l))}")
        await aba('Mapa'); await g.set_input_files('#i-arq', kml()); await esp(900); await g.click('#cf-ok'); await resultado(); await tira('area2'); await g.click('.acoes [data-salvar-area]'); await tira('area3'); ok('E41', await g.input_value('#ub-prop') == f['id'], 'não reconheceu a fazenda pela área'); await g.click('#ub-x')
        await g.click('[data-acao=mapa]'); await fecha('#b-sair-cheia'); await toque(.032, .002); await tira('area4'); await g.click('[data-idt=salvararea]'); await g.fill('#ub-nome', 'Pasto do mapa'); await g.click('#ub-ok'); await esp(400); await aba('Resultado'); ok('E42', (await ls('medidas'))[0]['nome'] == 'Pasto do mapa' and await g.is_disabled('.acoes [data-salvar-area]') and 'Sítio Importado' in await txt('.acoes [data-salvar-area]'))
        x0 = lambda a, c: {'name': 'a.geojson', 'mimeType': 'application/json', 'buffer': json.dumps({'type': 'Feature', 'properties': {'name': 'Teste'}, 'geometry': poligono(ret(a, .002, c, .008))}).encode()}
        await aba('Mapa'); await g.set_input_files('#i-arq', x0(.018, .030)); await esp(900); await g.click('#cf-ok'); await resultado(); fora = await g.evaluate("!!RAIOX.ui.estado.atual.uso"); await aba('Mapa'); await g.set_input_files('#i-arq', x0(.004, .015)); await esp(900); await g.click('#cf-ok'); await resultado(); await esp(1500); ok('E43', not fora and await g.evaluate("!!RAIOX.ui.estado.atual.uso") and 'CAR …ABCD' in await txt('#mud-car'), [fora, await txt('#mud-car')])

        # ---- desenho, campo e dados
        await g.evaluate("localStorage.setItem('raiox.v1.legmin','true')"); await g.reload(); await esp(900)
        await aba('Mapa'); await fecha('#mais-op summary'); await fecha('#b-desenhar'); await risca(((120, 250), (260, 250), (260, 380))); await g.click('#b-anal-area'); await resultado(); ok('E19', 'desenhada' in (await ls('consultas'))[0]['entrada']['origem'])
        await g.context.set_geolocation({'latitude': Y+.005, 'longitude': X+.0101, 'accuracy': 5}); await esp(500); await aba('Campo'); n = len(await ls('pontos')); await g.click('#campo-bater'); await esp(400); ok('E35', len(await ls('pontos')) == n + 1)
        await g.click('[data-ck][data-v=sim] >> nth=0'); await g.fill('#notas', 'Cerca caída'); await esp(200); await g.reload(); await esp(900); ok('E36', 'Cerca caída' in json.dumps(await ls('notas'), ensure_ascii=False) and 'sim' in json.dumps(await ls('vistoria')))
        await aba('Consultas')
        async with g.expect_download() as d: await g.click('#b-exportar')
        j = json.load(open(await (await d.value).path(), encoding='utf-8')); ok('E37', len(j['usosDaTerra']) == 1 and j['propriedades'] and j['medidas'] and j['pontos'])
        await g.click('#nv-det summary'); await g.fill('#nv-login', 'alguem'); await g.fill('#nv-senha', 'qualquer-coisa'); await g.click('#nv-form [type=submit]'); await esp(800); ok('E39', 'não respondeu' in await txt('#nv-erro'), await txt('#nv-erro'))
        await aba('Medidas')
        async with g.expect_download() as d: await g.click('#med-backup')
        j = json.load(open(await (await d.value).path(), encoding='utf-8')); ok('E38', j['formato'] == 'raiox-terra-backup' and j['propriedades'] and j['medidas'])
        a = await g.evaluate("JSON.stringify(['propriedades','medidas','pontos','notas'].map(k=>localStorage.getItem('raiox.v1.'+k)))"); await g.evaluate("localStorage.setItem('raiox.versao','\"0.1.0\"')"); await g.reload(); await esp(900); ok('E40', a == await g.evaluate("JSON.stringify(['propriedades','medidas','pontos','notas'].map(k=>localStorage.getItem('raiox.v1.'+k)))"))
        # ---- fechar a área
        desenhos = lambda pg: pg.evaluate("document.querySelectorAll('#mapa .leaflet-overlay-pane path').length")
        f = await aparelho(b, B, url, er); fe = f.wait_for_timeout; ok('E48', not await f.is_visible('#b-fechar'))
        await f.set_input_files('#i-arq', zip_car()); await fe(1200); await f.click('#cf-ok'); await f.wait_for_selector('#resultado .rsec', timeout=60000); await fe(1500); await f.click('nav >> text=Mapa'); await fe(500); d1 = await desenhos(f); await tira('fecha1', f)
        await f.set_input_files('#i-arq', kml()); await fe(900); d2 = await f.evaluate("[...document.querySelectorAll('.leaflet-pane path')].map(p=>p.getAttribute('stroke'))"); await tira('fecha2', f); await f.click('#cf-x'); await fe(400); ok('E50', '#d97706' not in d2 and '#f97316' in d2 and await desenhos(f) >= d1 and not await f.evaluate("RAIOX.ui.estado.oculto"), [d1, d2])
        await f.click('#b-fechar'); await fe(200); v = await f.is_visible('#fechar-box'); await tira('fecha3', f); await f.click('#fx-voltar'); v2 = await f.evaluate("!!RAIOX.ui.estado.atual"); await f.click('#b-fechar'); await f.click('#fx-salvar'); await fe(300); await f.click('#ub-x'); v3 = await f.evaluate("!!RAIOX.ui.estado.atual"); await f.click('#b-fechar'); await f.click('#fx-salvar'); await fe(300); await f.fill('#ub-nome', 'Fazenda Fechada'); await f.click('#ub-ok'); await fe(1200); await tira('fecha4', f)
        av = await f.inner_text('#aviso'); ok('E49', v and v2 and v3 and not await f.evaluate("!!RAIOX.ui.estado.atual") and 'Fazenda Fechada' in av, [v, v2, v3, av])
        n = await f.evaluate("document.querySelectorAll('.leaflet-overlay-pane path').length"); d0 = await f.evaluate("[...document.querySelectorAll('.leaflet-overlay-pane path')].map(p=>p.getAttribute('stroke')+p.getAttribute('fill'))"); lim = '#d97706' not in str(d0) and '#15803d' not in str(d0) and n <= 2
        await fe(300); esc1 = await f.is_visible('#b-fechar'); await f.reload(); await fe(1200); cont = await f.evaluate("!RAIOX.ui.estado.atual"); vz = await f.inner_text('#resultado') if False else await f.evaluate("document.querySelector('#resultado').innerText")
        await f.click('nav >> text=Consultas'); await fe(300); nc = await f.evaluate("document.querySelectorAll('#hist-lista [data-abrir]').length"); await f.click('[data-uabrir]'); await fe(1000); re1 = await f.evaluate("RAIOX.ui.estado.atual&&RAIOX.ui.estado.atual.uso.feicoes.length"); await f.reload(); await fe(1000); re2 = await f.evaluate("!!RAIOX.ui.estado.atual")
        ok('E48', lim and not esc1 and cont and 'Faça uma consulta' in vz and nc == 1 and re1 == 4 and re2, [d0, esc1, cont, vz[:40], nc, re1, re2])
        await f.click('nav >> text=Resultado'); await f.click('[data-fechar]'); await fe(400); ok('E48', await f.is_visible('#i-busca') and not await f.evaluate("!!RAIOX.ui.estado.atual"), 'fechar pelo Resultado')
        await f.evaluate("p=>RAIOX.ui.identificar(p[1],p[0])", [X+.0075, Y+.005]); await f.wait_for_selector('.faixa .idt-bt', timeout=20000); await fe(700); await f.evaluate("RAIOX.ui.mapa.closePopup()"); await fe(400); t = await f.inner_text('#b-fechar'); await f.click('#b-fechar'); await fe(400); ok('E48', 'Limpar mapa' in t and not await f.is_visible('#b-fechar'), t); await f.context.close()
        # ---- segurar para consultar
        f = await aparelho(b, B, url, er); fe = f.wait_for_timeout; pedidos = []; f.on('request', lambda r: pedidos.append(r.url) if 'geoserver' in r.url or 'iterpa' in r.url or 'incra' in r.url else None)
        cd = await f.context.new_cdp_session(f); dd = lambda tp, *ps: cd.send('Input.dispatchTouchEvent', {'type': tp, 'touchPoints': [{'x': a, 'y': c} for a, c in ps]})
        aberta = lambda: f.evaluate("!!document.querySelector('.pop-idt')"); onde = lambda: f.evaluate("(()=>{let i=RAIOX.ui.mapa._popup;return i&&i._latlng?[i._latlng.lng,i._latlng.lat]:null})()")
        await f.fill('#i-busca', CAR); await f.click('#b-busca'); await f.wait_for_selector('#resultado .rsec', timeout=60000); await fe(900); await f.click('nav >> text=Mapa'); await fe(700)
        pt = lambda x, y: f.evaluate("p=>{let u=RAIOX.ui.mapa.latLngToContainerPoint([p[1],p[0]]),r=document.querySelector('#mapa').getBoundingClientRect();return [u.x+r.x,u.y+r.y]}", [X+x, Y+y])
        fora, dentro = await pt(.01, .016), await pt(.004, .005); n = len(pedidos)
        await dd('touchStart', fora); await fe(60); await dd('touchEnd'); await fe(700); r1 = [await aberta(), len(pedidos) - n, await f.inner_text('#aviso')]
        await dd('touchStart', dentro); await fe(60); await dd('touchEnd'); await fe(900); r2 = await aberta(); await dd('touchStart', fora); await fe(60); await dd('touchEnd'); await fe(600); r3 = await aberta(); await fe(400)
        n = len(pedidos); await dd('touchStart', fora); await fe(720); await tira('segura1', f); an = await f.is_visible('#anel'); antes = await aberta(); await dd('touchEnd'); await fe(1200); w = await onde(); await tira('segura2', f); r4 = [an, antes, await aberta(), len(pedidos) - n, w, await f.is_visible('#anel')]
        await f.evaluate("RAIOX.ui.mapa.closePopup()"); await fe(500); await dd('touchStart', (100, 420)); await fe(720); await dd('touchMove', (106, 424)); g0 = await f.evaluate("RAIOX.ui.estado.rotacao")
        for k in range(1, 8): await dd('touchMove', (100+k*4, 420-k*18)); await fe(30)
        g1 = await f.evaluate("RAIOX.ui.estado.rotacao"); await dd('touchEnd'); await fe(600); r5 = [g0, g1, await aberta()]
        await f.evaluate("()=>{let u=RAIOX.ui;u.estado.rotacao=40;u.mapa.fire('move')}"); await dd('touchStart', (206, 300)); await fe(720); await dd('touchEnd'); await fe(900); w2 = await onde(); q = await f.evaluate("()=>{let e=[...document.querySelectorAll('.leaflet-overlay-pane path')].map(p=>p.getBoundingClientRect()).filter(r=>r.width<60&&Math.abs(r.x+r.width/2-206)<5&&Math.abs(r.y+r.height/2-300)<5);return e.length}")
        await f.evaluate("()=>{let u=RAIOX.ui;u.mapa.closePopup();u.estado.rotacao=0;u.mapa.fire('move')}"); await fe(500); await dd('touchStart', (200, 350)); await fe(80)
        for k in range(1, 6): await dd('touchMove', (200+k*12, 350)); await fe(25)
        await fe(700); await dd('touchEnd'); await fe(500); r6 = await aberta()
        ok('E55', not r1[0] and r1[1] == 0 and 'segure o dedo' in r1[2] and r2 and not r3 and r4[0] and not r4[1] and r4[2] and r4[3] > 0 and w and abs(w[0]-X-.01) < 3e-4 and abs(w[1]-Y-.016) < 3e-4 and not r4[5] and g0 == 0 and abs(g1) > 5 and not r5[2] and w2 and q and not r6, [r1, r2, r3, r4, r5, w2, q, r6]); await f.context.close()
        # ---- filtro em volta da propriedade
        B2 = Bases(); B2.vizinhos = [('B', ret(.015, .002, .028, .008)), ('C', ret(.0, .01, .02, .018)), ('D', ret(-.012, 0, -.00055, .01)), ('E', ret(.0245, -.012, .035, -.0045))]
        f = await aparelho(b, B2, url, er); fe = f.wait_for_timeout
        await f.fill('#i-busca', CAR); await f.click('#b-busca'); await f.wait_for_selector('#resultado .rsec', timeout=60000); await fe(900); await f.click('nav >> text=Mapa'); await fe(500)
        verdes = lambda: f.evaluate("[...document.querySelectorAll('.leaflet-overlay-pane path')].filter(p=>p.getAttribute('stroke')=='#22c55e').length"); vd = {}
        for k in ('so', 'sobre', '100', 'tudo'): await f.select_option('#f-sel', k); await fe(250); vd[k] = await verdes(); await tira('filtro-' + k, f)
        op = await f.inner_text('#f-sel'); ok('E51', 'Com sobreposição (1)' in op, op); ok('E51', vd['so'] == 0 and vd['sobre'] == 1 and vd['100'] == 3 and vd['tudo'] == 4, vd); await f.select_option('#f-sel', 'so'); await f.click('[data-tema=amb]'); await fe(1200); await f.click('nav >> text=Resultado'); await f.click('nav >> text=Mapa'); await fe(300); cx = await f.evaluate("['#temas','#filtro','#leg-uso'].map(k=>{let r=document.querySelector(k).getBoundingClientRect();return [r.top,r.bottom]})"); ok('E51', cx[0][1] <= cx[1][0] and cx[1][1] <= cx[2][0] and cx[2][1] > cx[2][0], ['um por cima do outro', cx]); await f.click('[data-tema=tudo]')
        tema = lambda: f.evaluate("RAIOX.ui.mapa&&[...document.querySelectorAll('.leaflet-overlay-pane path')].filter(p=>p.getAttribute('stroke-width')=='2').length"); vt = {}
        await f.click('[data-tema=amb]'); await fe(2500); vt['ini'] = await f.input_value('#f-sel')
        for k in ('sobre', '100', 'tudo'): await f.select_option('#f-sel', k); await fe(1500); vt[k] = await tema(); await tira('tema-' + k, f)
        await f.click('#b-fechar'); await fe(400); esc = await f.is_visible('#filtro'); await f.click('[data-tema=amb]'); await fe(2500); vt['livre'] = await tema(); ok('E52', vt['ini'] == 'sobre' and vt['sobre'] < vt['100'] < vt['tudo'] and vt['livre'] == vt['tudo'] and not esc and not await f.is_visible('#filtro'), [vt, esc]); await f.click('[data-tema=tudo]')
        # ---- minhas propriedades
        await f.set_input_files('#i-arq', kml()); await fe(900); await f.click('#cf-salvar'); await f.fill('#ub-nome', 'Sítio Dois'); await f.select_option('#ub-prop', 'nova'); await f.click('#ub-ok'); await fe(400); await f.click('#cf-x')
        await f.set_input_files('#i-arq', zip_car()); await fe(1200); await f.click('#cf-ok'); await f.wait_for_selector('#resultado .rsec', timeout=60000); await fe(1200); await f.click('.acoes [data-uso-salvar]'); await fe(300); await f.fill('#ub-nome', 'Fazenda Um'); await f.select_option('#ub-prop', 'nova'); await f.click('#ub-ok'); await fe(900)
        await f.click('nav >> text=Mapa'); await fe(300); await f.click('#b-recolher') if not await f.is_visible('#b-minhas') else None; await f.click('#b-minhas'); await fe(300); t = await f.inner_text('#busca'); await tira('minhas1', f); await f.click('.bus-i:has-text("Sítio Dois")'); await fe(1200); c1 = await f.evaluate("[...document.querySelectorAll('.leaflet-overlay-pane path')].map(p=>p.getAttribute('stroke'))"); a1 = await f.evaluate("!!RAIOX.ui.estado.atual"); await tira('minhas2', f)
        await f.evaluate("document.querySelector('#b-minhas').click()"); await f.click('.bus-i:has-text("Fazenda Um")'); await fe(1500); c2 = await f.evaluate("[...document.querySelectorAll('.leaflet-overlay-pane path')].map(p=>p.getAttribute('stroke'))"); await tira('minhas3', f); await f.evaluate("document.querySelector('#b-minhas').click()"); await f.click('.bus-r'); await fe(900); r = await f.is_visible('#resultado .sit')
        ok('E53', 'Sítio Dois' in t and 'uso da terra' in t and '#fbb52b' in c1 and '#d97706' not in c1 and not a1 and '#d97706' in c2 and r, [t, c1, a1, c2, r]); await f.context.close()
        # ---- arquivo mandado por outro aplicativo
        f = await aparelho(b, B, url, er, sw='allow'); await f.evaluate("navigator.serviceWorker.ready"); await f.reload(); await f.wait_for_timeout(1500); await f.wait_for_function('navigator.serviceWorker.controller', timeout=20000)
        await f.evaluate("([n,t])=>{let d=new DataTransfer(),i=document.createElement('input'),o=document.createElement('form');d.items.add(new File([t],n,{type:'application/octet-stream'}));i.type='file';i.name='arquivo';i.files=d.files;o.method='POST';o.enctype='multipart/form-data';o.action='./receber';o.append(i);document.body.append(o);o.submit()}", ['Sítio do Zé.kml', kml()['buffer'].decode()]); await f.wait_for_timeout(3500)
        t = await f.inner_text('#modo-conferir'); await tira('recebe', f); u = f.url; await f.reload(); await f.wait_for_timeout(1200); ok('E54', 'Sítio do Zé.kml' in t and '1 área' in t and 'arquivo=' not in u and not await f.is_visible('#modo-conferir'), [t, u]); await f.context.close()
        q = await aparelho(b, B, url + '#convite=ABCD-EFGH-2345', er); v = await q.is_visible('#convite'); await tira('conv1', q); await q.fill('#cv-nome', 'José da Conceição'); await q.fill('#cv-senha', '123'); await q.click('#cv-ok'); t1 = await q.inner_text('#cv-erro'); await q.fill('#cv-senha', 'senha-boa-1'); await q.click('#cv-ok'); await q.wait_for_timeout(800); t2 = await q.inner_text('#cv-erro'); await q.click('#cv-pular')
        ok('E44', v and '8 caracteres' in t1 and 'não respondeu' in t2 and not await q.is_visible('#convite') and '#' not in q.url and await q.is_visible('#i-busca'), [v, t1, t2, q.url])
        cd = await q.context.new_cdp_session(q); mf = await cd.send('Page.getAppManifest'); ok('E45', mf['url'].endswith('manifest.webmanifest') and not mf['errors'] and 'Raio-X' in mf['data'], mf)
        ok('E01', not er, er); await b.close()
    for c in LISTA:
        if c not in FEITO: FALHAS.append(c); print('SEM TESTE', c, LISTA[c])
    print('%d de %d itens essenciais funcionando' % (sum(FEITO.get(c, False) for c in LISTA), len(LISTA))); sys.exit(1 if FALHAS else 0)
asyncio.run(main())
