"""Presentación: en una sala la ven todos a la vez, solo quien organiza puede saltarla y la salida sigue siendo común. Contra la máquina, se salta con el botón."""
from base import *
INI="window.__BROKERS=['ws://localhost:9001/mqtt','ws://localhost:9002/mqtt'];try{localStorage.setItem('nerva-ajustes','{\"cal\":\"baja\",\"mudo\":1}');localStorage.setItem('nerva-coche','\"%s\"')}catch{}"
def ok(c,t):print('bien ' if c else 'MAL  ',t,flush=True);ok.m+=not c
ok.m=0
a=J(320,150,init=INI%'406');b=a.b;c=J(320,150,init=INI%'caddy',b=b)
for k in(a,c):k.js("JUEGO.entraSala('CINE')")
time.sleep(7);o,n=(a,c) if a.js("JUEGO.sala.jefe()==JUEGO.sala.id") else (c,a)
o.g.evaluate("document.querySelector('#bYa').click()")
for k in(a,c):k.g.wait_for_function("JUEGO.cin&&JUEGO.cin.k>=0",timeout=120000)
t=[k.js("Date.now()/1000-(performance.now()/1000-JUEGO.cin.t0)") for k in(a,c)];print('inicio de la presentación, diferencia',round(t[0]-t[1],2),'s');ok(abs(t[0]-t[1])<2.5,'la ven a la vez')
ok(a.js("JUEGO.cin.l.map(p=>p.coche).join()")==c.js("JUEGO.cin.l.map(p=>p.coche).join()"),'en el mismo orden');ok(n.js("document.querySelector('#cine button').hidden"),'quien no organiza no ve el botón de saltar')
time.sleep(3);o.g.evaluate("document.querySelector('#cine button').click()")
for k in(a,c):k.g.wait_for_function("JUEGO.modo=='carrera'",timeout=120000)
t=[k.js("JUEGO.inicio") for k in(a,c)];print('salida, diferencia',round(t[0]-t[1],2),'s');ok(abs(t[0]-t[1])<2.5,'tras saltarla, salen a la vez')
for k in(a,c):e=[x for x in k.err if '404' not in x and 'TUNNEL' not in x];ok(not e,'sin errores '+str(e[:2]))
c.c.close();a.js("(()=>{JUEGO.sala.cierra();return 0})()");s=J(480,225,init=INI%'p208',b=b);s.g.evaluate("document.querySelector('#bSolo').click()");s.g.wait_for_function("JUEGO.cin&&JUEGO.cin.k>=0",timeout=120000);time.sleep(2);s.g.evaluate("document.querySelector('#cine button').click()");s.g.wait_for_function("JUEGO.modo=='carrera'&&JUEGO.reloj>.5",timeout=120000);ok(s.js("!document.querySelector('#hud').hidden&&JUEGO.mio.gas>.2"),'contra la máquina, se salta y empieza');ok(not [x for x in s.err if '404' not in x and 'TUNNEL' not in x],'sin errores')
print('FALLOS',ok.m);sys.exit(ok.m>0)
