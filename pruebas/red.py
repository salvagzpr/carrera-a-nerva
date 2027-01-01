"""Cuatro móviles en una sala: salida común, posiciones, objetos, corte de red, quien organiza se va, entrada tardía y llegada."""
from base import *
INI="window.__BROKERS=['ws://localhost:9001/mqtt','ws://localhost:9002/mqtt'];localStorage.setItem('nerva-ajustes','{\"cal\":\"baja\",\"mudo\":1}');"
CO=['406','p208','expert','berlingo'];SA=['jul','pez','can','gan'];J_=[]
sinrtc='sinrtc' in sys.argv
def ini(i):return INI+("delete window.RTCPeerConnection;" if sinrtc else "")+f"localStorage.setItem('nerva-nombre','\"J{i}\"');localStorage.setItem('nerva-coche','\"{CO[i]}\"');localStorage.setItem('nerva-salida','\"{SA[i]}\"');"
def ok(c,t):print('bien ' if c else 'MAL  ',t,flush=True);ok.m+=not c
ok.m=0
b=None
for i in range(3):
    j=J(500,240,pinta=False,init=ini(i),b=b);b=j.b;J_.append(j)
for j in J_:j.js("JUEGO.entraSala('ABCD')")
time.sleep(7)
print([j.js("[JUEGO.sala.gente.size,JUEGO.sala.estado(),JUEGO.sala.jefe()==JUEGO.sala.id]") for j in J_]);ok(all(j.js("JUEGO.sala.gente.size")==2 for j in J_),'los tres se ven');ok(sum(j.js("JUEGO.sala.jefe()==JUEGO.sala.id") for j in J_)==1,'un solo organizador')
je=[j for j in J_ if j.js("JUEGO.sala.jefe()==JUEGO.sala.id")][0];je.g.evaluate("document.querySelector('#bYa').click()")
for j in J_:j.g.wait_for_function("JUEGO.modo=='carrera'&&JUEGO.reloj>1",timeout=300000)
rl=[j.js("JUEGO.reloj+performance.timeOrigin/1000*0") for j in J_];print('relojes',rl);ok(len({j.js("JUEGO.carr.sem") for j in J_})==1,'misma semilla')
for j in J_:j.js("JUEGO.carr.auto=1")
time.sleep(12)
A,B=J_[0],J_[1];ib=B.js("JUEGO.sala.id");print(A.js("JUEGO.sala.estado()"))
p=B.js("[JUEGO.mio.x,JUEGO.mio.z]");q=A.js(f"(()=>{{const p=JUEGO.pil.get('{ib}');return [p.f.x,p.f.z,p.buf.length,p.falta]}})()");d=((p[0]-q[0])**2+(p[1]-q[1])**2)**.5;print('separación',round(d,1),q);ok(d<25 and q[2]>0,'posición del rival al día')
# objeto: A suelta una vaca junto a B
B.js("JUEGO.carr.auto=0");A.js("JUEGO.mio.coloca(JUEGO.mio.x,JUEGO.mio.z,JUEGO.mio.yaw)");x=B.js("[JUEGO.mio.x,JUEGO.mio.z,JUEGO.mio.yaw]")
A.js(f"(()=>{{const J=JUEGO,f=J.mio;J.carr.auto=0;f.coloca({x[0]}+Math.sin({x[2]})*4,{x[1]}+Math.cos({x[2]})*4,{x[2]});J.suelta(J.carr.yo,'vaca')}})()");time.sleep(1.5);n=B.js("JUEGO.objs.length");g=B.js("JUEGO.mio.giro>0||JUEGO.mio.golpe>0");print('objetos en B',n,'golpe',g);time.sleep(1.5);print('puntos de A',A.js("JUEGO.carr.yo.pts"));ok(A.js("JUEGO.carr.yo.pts")>=150,'la vaca da puntos a quien la soltó')
# corte de red del organizador
je.js("JUEGO.sala.b.forEach(b=>b.w.close())");t=time.time()
while time.time()-t<20 and not je.js("JUEGO.sala.estado().ok"):time.sleep(.3)
print('reconexión',round(time.time()-t,1),'s; un fotograma tarda',je.js("new Promise(r=>{let n=0,t=performance.now();const f=()=>++n>8?r(Math.round((performance.now()-t)/8)):requestAnimationFrame(f);f()})"),'ms');ok(je.js("JUEGO.sala.estado().ok"),'se reconecta sola')
# entrada tardía
j=J(500,240,pinta=False,init=ini(3),b=b,q='?sala=ABCD');J_.append(j);ok('ABCD' in j.js("document.querySelector('#bAmigos').textContent"),'el enlace propone la sala');j.js("JUEGO.entraSala('ABCD')");time.sleep(6);ok(not j.js("document.querySelector('#bTarde').hidden"),'puede entrar en la carrera empezada');j.js("document.querySelector('#bTarde').click()");j.g.wait_for_function("JUEGO.modo=='carrera'&&JUEGO.reloj>3",timeout=300000);time.sleep(3)
HZ="[JUEGO.inicio,JUEGO.carr.sem]";a=j.js(HZ);c=B.js(HZ);print(a,c);ok(abs(a[0]-c[0])<1.5 and a[1]==c[1],'mismo reloj y semilla al entrar tarde')
# se va quien organiza
R=[k for k in J_ if k is not je];je.g.close();time.sleep(17);ok(all(k.js("JUEGO.sala.gente.size")==2 for k in R),'se detecta que se ha ido');ok(sum(k.js("JUEGO.sala.jefe()==JUEGO.sala.id") for k in R)==1,'otro pasa a organizar')
# llegada
k=R[0];k.js("(()=>{const M=JUEGO.M,i=M.meta;JUEGO.mio.coloca(M.nod[i*3],M.nod[i*3+1],0)})()");time.sleep(4);ok(k.js("JUEGO.carr.yo.fin>0"),'llega a la meta');ik=k.js("JUEGO.sala.id");time.sleep(1);ok(all(r.js(f"JUEGO.pil.get('{ik}').fin>0") for r in R[1:]),'los demás lo ven llegar');k.foto('/tmp/fin.png')
# basura
R[1].js("(()=>{const s=JUEGO.sala;for(const m of ['{','[]','[1,2,3,4]','[\"zz\",1,\"hola\",{\"nom\":\"<img src=x onerror=alert(1)>\",\"coche\":\"__proto__\",\"tun\":{\"col\":\"red\"}}]','[\"zz\",2,\"p\",[null,1]]','[\"zz\",3,\"obj\",[\"a\",\"constructor\",1,2,3,4]]','[\"zz\",4,\"ya\",{\"sem\":1}]','[\"zz\",5,\"p\",[1,1e99,1,1,1,1,1,1,1,1,1,0]]'])s.llega(m)})()");time.sleep(3);ok(R[1].js("JUEGO.modo=='carrera'&&Number.isFinite(JUEGO.mio.x)"),'aguanta mensajes basura')
er=[e for x in J_ if x is not je for e in x.err if '404' not in e];print('errores',er);ok(not er,'sin errores');print('FALLOS',ok.m);sys.exit(ok.m>0)
