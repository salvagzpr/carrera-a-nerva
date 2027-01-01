"""Una tele y dos móviles en una sala: pantalla partida, retransmisión, móviles de mando y tele que entra tarde."""
from base import *
INI="window.__BROKERS=['ws://localhost:9001/mqtt','ws://localhost:9002/mqtt'];localStorage.setItem('nerva-ajustes','{\"cal\":\"baja\",\"mudo\":1}');"
def ini(i):return INI+f"localStorage.setItem('nerva-nombre','\"J{i}\"');localStorage.setItem('nerva-coche','\"{['406','berlingo'][i]}\"');localStorage.setItem('nerva-salida','\"jul\"');localStorage.setItem('nerva-reco','3');"
def ok(c,t):print('bien ' if c else 'MAL  ',t,flush=True);ok.m+=not c
ok.m=0
tv=J(960,540,pinta=False,init=INI,q='?tele&sala=TVTV');b=tv.b;m=[J(500,240,pinta=False,init=ini(i),b=b) for i in range(2)]
tv.g.wait_for_function("JUEGO.sala");time.sleep(1);tv.foto('/tmp/vh_0.png')
for j in m:j.js("JUEGO.entraSala('TVTV')")
time.sleep(7);ok(tv.js("JUEGO.pil.size")==2,'la tele ve a los dos');ok(all(j.js("JUEGO.pil.size")==1 and j.js("!!JUEGO.sala.tele") for j in m),'la tele no cuenta como piloto')
je=[j for j in m if j.js("JUEGO.sala.jefe()==JUEGO.sala.id")];ok(len(je)==1,'organiza un móvil');je[0].g.evaluate("document.querySelector('#bYa').click()")
for j in m:j.g.wait_for_function("JUEGO.modo=='carrera'&&JUEGO.reloj>1",timeout=300000);j.js("JUEGO.carr.auto=1")
tv.g.wait_for_function("JUEGO.modo=='tele'",timeout=300000);time.sleep(14);tv.foto('/tmp/vh_1.png');ok(m[0].js("document.body.classList.contains('mando')"),'el móvil queda de mando');m[0].foto('/tmp/vh_2.png')
p=m[1].js("[JUEGO.mio.x,JUEGO.mio.z]");i=m[1].js("JUEGO.sala.id");q=tv.js(f"(()=>{{const p=JUEGO.pil.get('{i}').f;return[p.x,p.z]}})()");d=((p[0]-q[0])**2+(p[1]-q[1])**2)**.5;print('separación',round(d,1));ok(d<30,'posición al día en la tele')
m[0].js("JUEGO.sala.manda('tvm',0)");time.sleep(8);tv.foto('/tmp/vh_3.png');ok(not m[0].js("document.body.classList.contains('mando')"),'al pasar a retransmisión, el móvil vuelve a dibujar');time.sleep(7);tv.foto('/tmp/vh_4.png')
t2=J(960,540,pinta=False,init=INI,q='?tele&sala=TVTV',b=b);t2.g.wait_for_function("JUEGO.modo=='tele'",timeout=300000);ok(True,'una tele que llega tarde entra sola');t2.c.close()
for j in m:j.js("(()=>{const J=JUEGO,r=J.ruta(J.via(J.mio.x,J.mio.z,60),1e5),k=r.length-14;J.mio.coloca(r[k][0],r[k][1],Math.atan2(r[k+1][0]-r[k][0],r[k+1][1]-r[k][1]))})()")
for j in m:j.js("(()=>{for(let k=0;k<9&&!JUEGO.carr.yo.fin;k++)JUEGO.avanza(5)})()")
for j in m:j.g.wait_for_function("JUEGO.carr.yo.fin>0",timeout=90000)
time.sleep(12);tv.foto('/tmp/vh_5.png');ok(tv.js("!document.querySelector('#fin').hidden"),'clasificación final en la tele')
print('errores',[e for j in[tv]+m for e in j.err if '404' not in e]);print('FALLOS',ok.m)
