"""Sin cobertura: todo lo que pide el juego, en móvil y en ordenador, tiene que estar en la lista de sw.js con la misma versión. Un «?v=» cambiado en un sitio y no en el otro deja el juego sin abrir.
Una carrera empezada, para que pida también lo que se carga luego. PUERTO=… python3 pruebas/guardado.py"""
from base import *
import re,urllib.request
src=urllib.request.build_opener(urllib.request.ProxyHandler({})).open(URL+'sw.js').read().decode();F={('' if f=='./' else f) for f in re.findall(r"'([^']*)'",src[src.index('F=['):src.index(']',src.index('F=['))])};mal=0;b=None
for q in('?tactil',''):
    j=J(844,390,q=q,pinta=False,b=b);b=j.b;P=set();j.g.on('request',lambda r:P.add(r.url));j.g.reload();j.g.wait_for_function("window.JUEGO&&JUEGO.modo",timeout=300000);j.js("JUEGO.empieza(7,{comp:1,igual:0,riv:1,cir:0,v:2,tra:1,obj:1},true)");j.g.wait_for_function("JUEGO.modo=='carrera'&&JUEGO.reloj>1",timeout=200000)
    f=sorted(u[len(URL):].split('#')[0] for u in P if u.startswith(URL));f=[u for u in f if u.replace('?tactil','') not in F and u!='sw.js' and not u.startswith('voces/')];print('bien ' if not f else 'MAL  ',q or 'ordenador',len(P),'peticiones; fuera de la lista:',f,flush=True);mal+=bool(f);j.g.close()
b.close();sys.exit(1 if mal else 0)
