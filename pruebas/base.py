"""Utilidades comunes de las pruebas: abre el juego en Chrome sin pantalla."""
import time,sys,os,re
from playwright.sync_api import sync_playwright
URL='http://localhost:%s/'%os.environ.get('PUERTO','8124')
# cada aplicación guarda con su principio (js/edicion.js): las pruebas están escritas con el de la carrera a Nerva
GU=re.search(r"GUARDA='([^']*)'",open(os.path.dirname(os.path.abspath(__file__))+'/../js/edicion.js').read())[1]
ARGS=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']
class J:
    def __init__(s,ancho=844,alto=390,q='',init='',b=None,tactil=False,pinta=True):
        s.p=None if b else sync_playwright().start();s.b=b or s.p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS)
        s.c=s.b.new_context(viewport={'width':ancho,'height':alto},has_touch=tactil,is_mobile=tactil,device_scale_factor=1);s.g=s.c.new_page();s.err=[]
        s.g.on('pageerror',lambda e:None if 'localStorage' in str(e) else s.err.append((str(e)+' '+(e.stack or ''))[:400]));s.g.on('console',lambda m:s.err.append(m.text) if m.type in('error',) and 'favicon' not in m.text and 'WebSocket' not in m.text and 'TUNNEL' not in m.text else None)
        if init:s.g.add_init_script(init.replace("'nerva-","'"+GU))
        s.g.goto(URL+q);s.g.wait_for_function('window.JUEGO||/No se ha/.test(document.querySelector("#carga b").textContent)',timeout=420000)
        # sin dibujar, las pruebas de varias ventanas van a 60 imágenes por segundo en vez de a 3
        if not pinta:s.g.evaluate('window.JUEGO&&(JUEGO.ren.render=()=>{})')
    def js(s,t,*a):return s.g.evaluate(t,*a)
    def foto(s,n):s.g.screenshot(path=n,timeout=120000)
