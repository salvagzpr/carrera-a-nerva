"""Contrarreloj: mismos duros y tráfico para todos, recuento, medallas, tabla común, sombra y reto por enlace. Necesita node pruebas/intermediario.mjs"""
from base import *
import json
mal=0
def ok(c,t):
    global mal;print('bien ' if c else 'MAL  ',t,flush=True);mal+=not c
def ini(i,o):return "window.__BROKERS=['ws://localhost:9001/mqtt'];window.addEventListener('unhandledrejection',e=>console.error('sin atender '+e.reason));try{localStorage.setItem('nerva-ajustes','{\"cal\":\"baja\",\"mudo\":1}');localStorage.setItem('nerva-modo','3');if(!localStorage.getItem('nerva-crono'))localStorage.setItem('nerva-crono',JSON.stringify({id:'%s',nom:'%s',l:{},g:'',o:{}}))}catch{}"%(i,o)
import random;s=''.join(random.choice('abcdefghij') for _ in range(6));A=J(844,390,pinta=False,init=ini(s+'a1','Uno'));B=J(844,390,pinta=False,init=ini(s+'b2','Dos'),b=A.b)
def corre(j,ruta,t,duros,golpes,coche='406'):
    j.js("([r,c])=>{JUEGO.yo.ruta=r;JUEGO.yo.coche=c;document.querySelector('#bSolo').click()}",[ruta,coche]);j.g.wait_for_function("JUEGO.modo=='carrera'&&JUEGO.reloj>.5",timeout=200000);d=j.js("[JUEGO.carr.sem,JUEGO.carr.op.ruta,Math.round(JUEGO.carr.tot),JSON.stringify(JUEGO.CR.totales()),[...JUEGO.carr.cosas.du.values()].flat().slice(0,40).map(o=>Math.round(o.x+o.z)).join()]")
    # se conduce un rato solo, para tener recorrido, y se salta al final
    j.js("()=>{JUEGO.carr.auto=1;JUEGO.avanza(90)}");j.js("""([t,m,c])=>{const J=JUEGO,M=J.M;J.carr.auto=0;const k=J.CR.cuenta();k.m=m;k.c=c;J.reloj=t-.6;const R=J.ruta(J.via(M.nod[M.sal.gan*3],M.nod[M.sal.gan*3+1],20),1e6),i=R.length-3;J.carr.yo.muerto=0;J.mio.coloca(R[i][0],R[i][1],Math.atan2(R[i+1][0]-R[i][0],R[i+1][1]-R[i][1]));J.mio.vx=9}""",[t,duros,golpes])
    j.g.wait_for_function("JUEGO.carr.marca&&!document.querySelector('#fin').hidden",timeout=60000);return d
a=corre(A,0,431.2,80,2);print(a[:4]);ok(a[2]==9119,'por la Venta, 92 km');t=A.js("document.querySelector('#fin').innerText").replace('\n',' | ');print(t);ok('por la venta del alto' in t.lower() and 'Primera marca' in t,'resultado a la vista')
b=corre(B,1,447.5,150,0,'caddy');ok(b[2]==10863,'por Berrocal, 110 km');ok(a[4]==b[4] and a[0]==b[0],'los mismos duros y el mismo tráfico para los dos')
for j in(A,B):j.js("document.querySelector('#fin .aMenu').click()")
time.sleep(7);r=[j.js("s=>['t','m','c','g'].map(k=>JUEGO.CR.orden(k).filter(o=>o.id.startsWith(s)).map(o=>o.nom).join(' '))",s) for j in(A,B)];print(r);ok(r[0]==r[1]==['Uno Dos','Dos Uno','Dos Uno',r[0][3]],'la tabla común llega a los dos y cada categoría tiene su orden')
ok(B.js("i=>JUEGO.CR.orden('t').find(o=>o.id==i).g.length",s+'a1')>100,'con el recorrido del otro');A.g.set_viewport_size({'width':844,'height':390})
# sombra
B.js("i=>{JUEGO.CR.ponSombra(i)}",s+'a1');B.js("document.querySelector('#bSolo').click()");B.g.wait_for_function("JUEGO.modo=='carrera'&&JUEGO.CR.cuenta()?.s",timeout=200000);ok(B.js("JUEGO.CR.cuenta().s.o.nom")=='Uno','corre contra la sombra elegida')
q=B.js("()=>{JUEGO.carr.auto=1;JUEGO.avanza(40);const s=JUEGO.CR.cuenta().s;return[Math.hypot(s.f.x-JUEGO.mio.x,s.f.z-JUEGO.mio.z),document.querySelector('#dif').textContent,s.P.length]}");print('sombra',q);time.sleep(.5);ok(B.js("/^[+−]\\d/.test(document.querySelector('#dif').textContent)"),'y sale la diferencia: '+B.js("document.querySelector('#dif').textContent"))
# coger un duro de verdad y contar un golpe
q=B.js("""()=>{const J=JUEGO,c=J.CR.cuenta(),o=[...J.carr.cosas.du.values()].flat().find(o=>!o.n),m=c.m;J.carr.auto=0;const v=J.via(o.x,o.z,12);J.mio.coloca(o.x,o.z-3,0);J.mio.vx=12;J.pone();for(let i=0;i<12;i++){J.avanza(.05);J.pinta(.05)}return c.m-m}""");ok(q>=1,'los duros se cogen al pasar')
# enlace
u=A.js("JUEGO.CR.enlace()");print('enlace de',len(u),'letras');ok(len(u)<2000,'el reto cabe en un mensaje');C=J(844,390,pinta=False,init=ini(s+'c3','Tres').replace("'nerva-modo','3'","'nerva-modo','0'"),b=A.b,q=u.split('/')[-1]);time.sleep(2);ok(C.js("JUEGO.yo.modo")==3 and C.js("JUEGO.CR.rival()?.nom")=='Uno' and 'reto' not in C.js("location.href"),'quien abre el enlace entra retado: '+C.js("document.querySelector('#aviso').innerText").replace('\n',' '))
ok(C.js("()=>{location.hash='#reto=basura.0xx';return JUEGO.CR.recibeReto()===null}"),'un enlace roto no hace nada')
# el resto de modos, sin restos del contrarreloj
B.js("document.querySelector('#pausa .aMenu')?.click()");time.sleep(1);B.js("()=>{JUEGO.yo.modo=0;JUEGO.empieza(7,{comp:1,riv:1,obj:0},true)}");B.g.wait_for_function("JUEGO.modo=='carrera'&&JUEGO.reloj>.5",timeout=200000);ok(B.js("!document.body.classList.contains('crono')&&!JUEGO.CR.cuenta()&&!JUEGO.carr.cosas.du"),'una carrera normal después no arrastra nada')
e=[x for j in(A,B,C) for x in j.err if '404' not in x];print('errores',e);ok(not e,'sin errores');print('FALLOS',mal);sys.exit(mal>0)
