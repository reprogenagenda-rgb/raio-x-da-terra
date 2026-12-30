"""Ensaio adicional da versão 0.22.0. Nenhuma chamada a serviços reais."""
from base import *

async def main():
    async with async_playwright() as p:
        browser = await navegador(p)
        bases = Bases()
        erros = []
        g = await aparelho(browser, bases, servidor(), erros)
        g.set_default_timeout(4500)
        click, js, wait = g.click, g.evaluate, g.wait_for_timeout
        await g.context.set_offline(True)
        await click('#b-cidades')
        assert await g.locator('#cid-list button').count() == 144
        await g.fill('#cid-q', 'belem')
        assert 'Belém' in await g.inner_text('#cid-list')
        await g.fill('#cid-q','1503507')
        assert 'Irituia' in await g.inner_text('#cid-list')
        await click('#cid-list button')
        await wait(500)
        assert 'Irituia' in await g.inner_text('.leaflet-popup')
        assert await js("RAIOX.ui.mapa.getCenter().distanceTo([-1.76984,-47.446])<100")
        assert not await js("localStorage.getItem('raiox.v1.pontos')")
        if os.getenv('FOTOS'): await g.screenshot(path=os.environ['FOTOS']+'/cidade.png')
        await click('.leaflet-popup-close-button')
        await g.fill('#i-busca','castanhal')
        await click('#cid-sug')
        assert 'Castanhal' in await g.inner_text('#cid-list')
        await click('#cid-on')
        await click('#cid-x')
        await g.context.set_offline(False)
        print('OK cidades offline, código, acentos, posição, busca e separação dos pontos')
        await click('nav >> text=Medidas')
        await click('[data-abrir-med=gps]')
        await click('#gps-iniciar')
        for i in range(3):
            await g.context.set_geolocation(dict(latitude=Y+.005,longitude=X+.011+i*.0001,accuracy=5))
            await wait(300)
        await g.reload()
        await wait(600)
        await click('nav >> text=Medidas')
        key="localStorage.getItem('raiox.v1.rascunho.medicao')"
        before=await js(key)
        assert len(json.loads(before)['gps']['segs'][0])==3
        await click('[data-abrir-med=linha]')
        await click('#med-sair')
        assert await js(key)==before
        await click('[data-abrir-med=linha]')
        await wait(450)
        for x,y in [(130,300),(210,350)]:
            await g.mouse.click(x,y)
            await wait(400)
        await g.reload()
        await wait(600)
        await click('nav >> text=Medidas')
        assert await js(key)==before
        assert await g.locator('#med-antigas button').count()==1
        await click('#med-antigas button')
        assert 'pausado' in await g.inner_text('#gps-status')
        print('OK GPS protegido, dois rascunhos após recarga e retomada pausada')
        await g.reload()
        await wait(600)
        calls=[]
        async def rpc(r,j):
            if r.request.url.endswith('enviar'):
                calls.append(status)
                return await j({'itens':[{'versao':1}],'antes':0},status)
            return await j({'itens':[],'erro':False})
        bases.nuvem=rpc
        await js("""()=>{localStorage.clear();localStorage.setItem('raiox.v1.nuvem',JSON.stringify({login:'teste',token:'fake'}));localStorage.setItem('raiox.v1.notas',JSON.stringify({teste:'a'.repeat(1200000)}));window.delays=[];let orig=window.setTimeout;window.setTimeout=(f,t,...a)=>{if(t>=300000)delays.push(t);return orig(f,t,...a)}}""")
        async def sync(manual):
            return await js("m=>new Promise(done=>RAIOX.ui.sincronizar(m,(e,c)=>done([e,c.foi,document.querySelector('#aviso').textContent,delays])))",manual)
        status=413
        result=await sync(True)
        assert 'recusado' in result[2] and 'em dia' not in result[2],result
        status=503
        result=await sync(False)
        assert result[0]=='fora' and 300000 in result[3],result
        status=200
        assert (await sync(False))[1]==1 and calls==[413,503,200]
        assert not erros,erros
        print('OK aviso de recusa, agendamento em 5 minutos e reenvio após recuperação')
        await browser.close()
asyncio.run(main())
