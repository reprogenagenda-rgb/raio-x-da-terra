from base import *
async def check():
 async with async_playwright() as p:
  b=await navegador(p)
  url=servidor()
  c=await b.new_context(viewport={'width':390,'height':800},service_workers='block',geolocation=dict(latitude=Y,longitude=X,accuracy=5),permissions=['geolocation'])
  bases=Bases()
  old=True
  async def route(r):
   if old and r.request.url==url: return await r.fulfill(path=os.environ['HTML_ANTERIOR'],content_type='text/html')
   await bases.rota(r)
  await c.route('**/*',route)
  g=await c.new_page();g.set_default_timeout(5500)
  await g.goto(url); await g.wait_for_timeout(600)
  assert await g.evaluate("RAIOX.VERSAO")=='0.21.1'
  await g.click('nav >> text=Medidas');await g.click('[data-abrir-med=gps]');await g.click('#gps-iniciar')
  for i in range(1,5):
   await c.set_geolocation(dict(latitude=Y+i*.0001,longitude=X,accuracy=5))
   await g.wait_for_timeout(350)
  old=False
  await g.reload()
  await g.wait_for_timeout(600)
  assert await g.evaluate("RAIOX.VERSAO")=='0.22.0'
  await g.click('nav >> text=Medidas')
  await g.click('[data-abrir-med=linha]')
  await g.click('#med-sair')
  await g.click('#med-recuperar')
  await g.wait_for_timeout(500)
  print(await g.inner_text('#gps-status'))
  assert 'pausado' in await g.inner_text('#gps-status')
  assert await g.evaluate("JSON.parse(localStorage.getItem('raiox.v1.rascunho.medicao')).gps.segs[0].length")==4
  print('0.21.1 -> 0.22.0, 4 pontos preservados')
  await b.close()
asyncio.run(check())
