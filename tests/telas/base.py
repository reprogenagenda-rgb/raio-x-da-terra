"""Apoio dos testes de tela. Todos os dados são inventados: nenhum imóvel real entra aqui."""
import asyncio, base64, functools, http.server, io, json, os, sys, threading, zipfile
import shapefile
from playwright.async_api import async_playwright

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CAR = 'PA-1503507-' + 'ABCD' * 8
X, Y = -47.30, -1.90                       # canto do imóvel fictício
def ret(x0, y0, x1, y1): return [[X+x0, Y+y0], [X+x0, Y+y1], [X+x1, Y+y1], [X+x1, Y+y0], [X+x0, Y+y0]]
IMOVEL = ret(0, 0, .02, .01)
def poligono(anel): return {'type': 'Polygon', 'coordinates': [anel]}

def zip_car():
    z = io.BytesIO(); arq = zipfile.ZipFile(z, 'w')
    for nome, tema, anel in (('Area_do_Imovel', 'Area do Imovel', IMOVEL), ('Reserva_Legal', 'Reserva Legal Proposta', ret(0, 0, .006, .01)),
                             ('APP', 'Area de Preservacao Permanente Total', ret(.009, 0, .010, .01)), ('Vegetacao', 'Remanescente de Vegetacao Nativa', ret(0, 0, .005, .01)),
                             ('Consolidada', 'Area Consolidada', ret(.006, 0, .02, .01))):
        s, x, d = io.BytesIO(), io.BytesIO(), io.BytesIO(); w = shapefile.Writer(shp=s, shx=x, dbf=d)
        w.field('cod_imovel', 'C', 60); w.field('nom_tema', 'C', 80); w.poly([anel]); w.record(CAR, tema); w.close()
        for e, b in (('shp', s), ('shx', x), ('dbf', d)): arq.writestr(nome + '.' + e, b.getvalue())
    arq.close(); return {'name': 'Feicoes.zip', 'mimeType': 'application/zip', 'buffer': z.getvalue()}

def kml():
    c = ' '.join('%f,%f,0' % tuple(p) for p in ret(.03, 0, .035, .005))
    t = ('<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document><Placemark><name>Pasto</name><Polygon><outerBoundaryIs><LinearRing><coordinates>%s'
         '</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark><Placemark><name>Porteira</name><Point><coordinates>%f,%f,0</coordinates></Point></Placemark></Document></kml>') % (c, X+.03, Y)
    return {'name': 'sitio.kml', 'mimeType': 'application/vnd.google-earth.kml+xml', 'buffer': t.encode()}

PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==')
class Bases:
    """Imita as bases oficiais."""
    fora = False; vizinhos = []; area = 247.0; atualizado = '2026-01-10T00:00:00Z'; nuvem = None
    async def rota(self, r):
        u = r.request.url; H = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*'}
        async def j(d, st=200): await r.fulfill(status=st, content_type='application/json', headers=H, body=json.dumps(d))
        try:
            if '127.0.0.1' in u: return await r.continue_()
            if 'supabase.co' in u:
                if r.request.method == 'OPTIONS': return await r.fulfill(status=200, headers=H)
                return await self.nuvem(r, j) if self.nuvem else await r.abort()
            if '/tile' in u or 'openstreetmap' in u: return await r.fulfill(status=200, content_type='image/png', headers=H, body=PNG)
            if self.fora: return await r.abort()
            if 'geoserver.car.gov.br' in u:
                if 'historico' in u: return await j({'features': []})
                return await j({'type': 'FeatureCollection', 'features': [{'type': 'Feature', 'geometry': poligono(IMOVEL), 'properties': {'cod_imovel': CAR, 'status_imovel': 'AT', 'area': self.area, 'm_fiscal': 4.4, 'tipo_imovel': 'IRU', 'municipio': 'Irituia', 'condicao': 'Aguardando', 'data_atualizacao': self.atualizado}}] + [{'type': 'Feature', 'geometry': poligono(a), 'properties': {'cod_imovel': 'PA-1503507-' + c * 32, 'status_imovel': 'AT', 'area': 50.0, 'm_fiscal': 1.0, 'tipo_imovel': 'IRU', 'municipio': 'Irituia'}} for c, a in self.vizinhos if CAR not in u + (r.request.post_data or '')]})
            if 'yearly_deforestation' in u: return await j({'type': 'FeatureCollection', 'features': [{'type': 'Feature', 'geometry': poligono(ret(.012, .002, .015, .005)), 'properties': {'year': 2015, 'class_name': 'd2015', 'image_date': '2015-07-01', 'area_km': .1}}]})
            if 'consulta.car.gov.br/api' in u: return await r.abort()
            if 'consulta.car.gov.br' in u: return await r.fulfill(status=200, content_type='text/html', body='CAR')
            await j({'type': 'FeatureCollection', 'features': []})
        except Exception: pass

def servidor():
    H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=os.environ.get('APP', RAIZ)); http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=s.serve_forever, daemon=True).start(); return 'http://127.0.0.1:%d/' % s.server_port

async def navegador(p):
    c = os.environ.get('CHROME', '/usr/bin/google-chrome')
    return await p.chromium.launch(executable_path=c if os.path.exists(c) else None, args=['--no-sandbox'])

async def aparelho(b, bases, url, erros, resposta='Teste', sw='block'):
    c = await b.new_context(viewport={'width': 412, 'height': 880}, device_scale_factor=1, service_workers=sw, accept_downloads=True,
                            geolocation={'latitude': Y+.005, 'longitude': X+.01, 'accuracy': 5}, permissions=['geolocation', 'clipboard-read', 'clipboard-write'])
    await c.route('**/*', bases.rota); g = await c.new_page(); g.perguntas = []
    g.on('pageerror', lambda e: erros.append(str(e)))
    async def dlg(d): g.perguntas.append(d.message); await d.accept(resposta if d.type == 'prompt' else '')
    g.on('dialog', lambda d: asyncio.ensure_future(dlg(d))); await g.goto(url); await g.wait_for_timeout(900); return g
