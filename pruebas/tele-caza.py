"""Policía y ladrones en la tele: pantalla partida y retransmisión, con dos móviles. Necesita node pruebas/intermediario.mjs"""
from base import *
I="window.__BROKERS=['ws://localhost:9001/mqtt'];localStorage.setItem('nerva-ajustes','{\"cal\":\"baja\",\"mudo\":1}');"
T=J(640,360,pinta=False,init=I,q='?tele&sala=TVCA&mapa=nerva');V=[J(320,180,pinta=False,init=I,q='?tactil&mapa=nerva',b=T.b) for _ in range(2)]
for v,c in zip(V,['caddy','406']):v.js("c=>{JUEGO.yo.coche=c;JUEGO.entraSala('TVCA')}",c);time.sleep(2)
for v in V:v.g.wait_for_function("JUEGO.pil.size==1&&JUEGO.sala.tele",timeout=120000)
A=V[0]
while not A.js("JUEGO.sala.op.caza"):A.js("document.querySelector('#oModo').click()")
time.sleep(3);A.js("document.querySelector('#bYa').click()")
for v in V:v.g.wait_for_function("JUEGO.modo=='carrera'&&JUEGO.reloj>2",timeout=240000)
T.g.wait_for_function("JUEGO.modo=='tele'&&JUEGO.carr?.op.caza&&[...JUEGO.pil.values()].every(p=>p.jug)",timeout=240000);time.sleep(6)
print('partida:',T.js("document.querySelector('#tVistas').innerText").replace('\n',' '),flush=True)
if '-f' in sys.argv:T.foto('/tmp/w/t1.png')
T.js("JUEGO.cambiaTele()");time.sleep(8);print('retransmisión:',T.js("document.querySelector('#tClas').innerText").replace('\n',' '),flush=True)
if '-f' in sys.argv:T.foto('/tmp/w/t2.png')
P=next(v for v in V if v.js("JUEGO.carr.op.pol==JUEGO.carr.yo.id"));P.js("()=>{const f=[...JUEGO.pil.values()][0].f,m=JUEGO.mio;m.coloca(f.x-Math.sin(f.yaw)*4.2,f.z-Math.cos(f.yaw)*4.2,f.yaw)}")
T.g.wait_for_function("JUEGO.carr.finC>0&&!document.querySelector('#fin').hidden",timeout=120000);r=T.js("document.querySelector('#fin h2').textContent");print('tele:',r);E=[e for v in[T,*V] for e in v.err if not any(k in e for k in('TUNNEL','404','Access is denied'))];print('errores',E[:4]);sys.exit(0 if r=='¡Todos pillados!' and not E else 1)
