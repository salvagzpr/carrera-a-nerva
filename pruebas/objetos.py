"""Dados y objetos: se cogen aunque la imagen vaya a tirones, se ve qué ha tocado, el segundo queda en reserva y cada objeto hace lo suyo."""
from base import *
j=J(844,390,q='?tactil',init="try{localStorage.setItem('nerva-ajustes','{\"cal\":\"baja\",\"mudo\":1}')}catch{}",tactil=True);mal=0
def ok(c,t):
    global mal;print('bien ' if c else 'MAL  ',t,flush=True);mal+=not c
j.js("JUEGO.empieza(5,{comp:1,igual:0,riv:1,tra:0},true)");j.g.wait_for_function("JUEGO.modo=='carrera'&&JUEGO.reloj>1",timeout=150000)
# coger: se cruza una fila de dados a 100 km/h, con pasos de una décima
r=j.js("""(()=>{const J=JUEGO,f=J.mio,C=J.carr.cosas;const l=[...C.cj.values()].flat();let n=0,t=0;for(const o of l.slice(0,40)){J.carr.yo.it=J.carr.yo.res=null;for(const q of l)q.n=0;const a=o.x*7%6.28;for(let k=-3;k<=3;k++){f.x=o.x+Math.sin(a)*(k*2.8+1.3);f.z=o.z+Math.cos(a)*(k*2.8+1.3);f.y=o.y-1;J.pinta(.1)}t++;if(J.carr.yo.it)n++}return [n,t]})()""");print('dados cogidos',r);ok(r[0]==r[1],'ningún dado se atraviesa sin cogerlo')
j.js("(()=>{const J=JUEGO,y=J.carr.yo;y.it=y.res=null;J.grua();J.coge(y)})()");j.g.wait_for_function("document.querySelector('#premio').className.startsWith('sale')",timeout=9000);ok(j.js("!document.querySelector('#premio').hidden&&document.querySelector('#premio b').textContent.length>3"),'se ve el nombre de lo que ha tocado');j.foto('/tmp/o1.png')
time.sleep(2.6);ok(j.js("document.querySelector('#bObjeto').classList.contains('lleno')"),'queda en el botón');j.js("JUEGO.coge(JUEGO.carr.yo)");time.sleep(3);ok(j.js("!!JUEGO.carr.yo.res&&!document.querySelector('#obRes').hidden"),'el segundo queda en reserva');j.foto('/tmp/o2.png')
j.js("(()=>{const J=JUEGO,y=J.carr.yo;y.it.n=1;J.usa(y)})()");ok(j.js("!!JUEGO.carr.yo.it&&!JUEGO.carr.yo.res"),'al usar uno, pasa el de reserva')
PON="t=>{const J=JUEGO,y=J.carr.yo;J.objs.length=0;y.it={t,n:t=='naranja'?3:1};y.res=null;J.usa(y)}"
for t,c,d in [('milano',"JUEGO.carr.yo.mil>0",'empuja'),('abanico',"JUEGO.carr.yo.aba>0",'protege'),('vaca',"JUEGO.objs.some(o=>o.t=='vaca')",'queda en la calzada'),('platano',"JUEGO.objs.some(o=>o.t=='platano')",'queda en la calzada'),('aceite',"JUEGO.objs.some(o=>o.t=='aceite')",'queda en la calzada'),('manzana',"JUEGO.objs.some(o=>o.t=='manzana')",'sale'),('naranja',"JUEGO.objs.some(o=>o.t=='naranja')&&JUEGO.carr.yo.it.n==2",'sale y quedan dos'),('toro',"JUEGO.objs.some(o=>o.t=='toro')",'sale')]:
    j.js(PON,t);ok(j.js(c),t+' '+d);ok(len(j.js("document.querySelector('#aviso b').textContent"))>3,t+' avisa de lo que hace')
j.js("JUEGO.mio.gas=.3");j.js(PON,'garrafa');ok(j.js("JUEGO.mio.gas>.5"),'garrafa llena un cuarto')
v=j.js("(()=>{const J=JUEGO,f=J.mio;J.objs.length=0;J.grua();J.carr.congela=0;f.vx=10;f.mar=2;J.carr.yo.it={t:'milano',n:1};J.usa(J.carr.yo);J.carr.auto=1;const a=f.vx;J.avanza(2.5);return[a,f.vx]})()");print('milano: de',round(v[0]*3.6),'a',round(v[1]*3.6),'km/h');ok(v[1]>v[0]+6,'con el milano se nota el empujón')
j.js("JUEGO.carr.yo.mil=0;JUEGO.carr.yo.it={t:'milano',n:1};JUEGO.usa(JUEGO.carr.yo)");time.sleep(.5);j.foto('/tmp/o3.png')
# mirar atrás
j.g.evaluate("document.querySelector('#bAtras').dispatchEvent(new PointerEvent('pointerdown',{pointerId:9,bubbles:true}))");time.sleep(.8);j.foto('/tmp/o4.png');j.g.evaluate("document.querySelector('#bAtras').dispatchEvent(new PointerEvent('pointerup',{pointerId:9,bubbles:true}))")
# flecha: en el campo y al revés
j.js("(()=>{const J=JUEGO,f=J.mio;J.carr.auto=0;f.coloca(f.x+Math.cos(f.yaw)*60,f.z-Math.sin(f.yaw)*60,f.yaw);J.pone()})()");time.sleep(5);ok(j.js("!document.querySelector('#flecha').hidden"),'fuera del camino sale la flecha: '+j.js("document.querySelector('#flecha b').textContent"));j.foto('/tmp/o5.png')
j.js("(()=>{const J=JUEGO,f=J.mio;J.grua();f.yaw+=Math.PI;J.pone()})()");time.sleep(6);ok(j.js("!document.querySelector('#flecha').hidden"),'al revés sale la flecha: '+j.js("document.querySelector('#flecha b').textContent"));j.js("JUEGO.grua()");time.sleep(4);ok(j.js("document.querySelector('#flecha').hidden"),'y se quita al retomar el camino')
e=[x for x in j.err if '404' not in x and 'TUNNEL' not in x];print('errores',e);ok(not e,'sin errores');print('FALLOS',mal);sys.exit(mal>0)
