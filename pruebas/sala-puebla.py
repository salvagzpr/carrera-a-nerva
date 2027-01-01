"""Sala en La Puebla: quien entra con el otro mapa puesto recarga solo y vuelve a la sala. Necesita node pruebas/intermediario.mjs"""
from base import *
I="window.__BROKERS=['ws://localhost:9001/mqtt'];localStorage.setItem('nerva-ajustes','{\"cal\":\"baja\",\"mudo\":1}');"
A=J(320,180,pinta=False,init=I,q='?mapa=puebla');A.js("JUEGO.yo.cir=2");A.js("JUEGO.eligeCircuito(2);JUEGO.entraSala('PBLA')");time.sleep(4);print('A en sala, circuito',A.js("JUEGO.sala.op.cir"),flush=True)
B=J(320,180,pinta=False,init=I,b=A.b);print('B empieza en',B.js("JUEGO.M.pueblo||'Nerva'"),flush=True);B.js("JUEGO.entraSala('PBLA')")
B.g.wait_for_function("window.JUEGO&&JUEGO.M&&JUEGO.M.pueblo&&JUEGO.sala&&JUEGO.sala.gente.size>0",timeout=200000);print('B ahora en',B.js("[JUEGO.M.pueblo,JUEGO.sala.cod,JUEGO.sala.op.cir,JUEGO.M.C.i,location.search]"),flush=True)
A.js("document.querySelector('#bYa').click()");
for p in(A,B):p.g.wait_for_function("JUEGO.modo=='carrera'&&JUEGO.reloj>3",timeout=200000)
q="[JUEGO.carr.sem,JUEGO.M.C.n,JUEGO.carr.op.v,JUEGO.mio.x|0,JUEGO.mio.z|0,JUEGO.pil.size]";a,b=A.js(q),B.js(q);print(a,b);ok=a[:3]==b[:3] and a[3:5]!=b[3:5]
# A termina: se le lleva al final de la última vuelta
A.js("(()=>{const J=JUEGO,m=J.mio,[x,z,a]=J.puntoC(-6);m.coloca(x,z,a);m.sC=J.M.C.L-6;m.vt=J.carr.op.v||J.M.C.v;m.vx=9;return 0})()");A.g.wait_for_function("JUEGO.carr.yo.fin>0",timeout=60000);time.sleep(4)
f=B.js("[...JUEGO.pil.values()].map(p=>p.fin)");print('A llega en',A.js("JUEGO.carr.yo.fin"),'B lo ve:',f);ok=ok and f[0]>0
E=[e for p in(A,B) for e in p.err if not any(k in e for k in('TUNNEL','404','Access is denied'))];print('errores',E[:4]);sys.exit(0 if ok and not E else 1)
