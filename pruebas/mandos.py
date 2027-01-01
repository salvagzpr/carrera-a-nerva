"""Mandos táctiles: el derrape sale solo con la mano elegida, el freno y el lanzamiento siguen en su sitio y toda combinación de la hoja de controles funciona."""
from base import *
import json
mal=0
def ok(c,t):
    global mal;print('bien ' if c else 'MAL  ',t,flush=True);mal+=not c
j=J(844,390,q='?tactil',init="try{localStorage.setItem('nerva-ajustes','{\"cal\":\"baja\",\"mudo\":1}')}catch{}",tactil=True)
ok(j.js("JUEGO.yo.aj.v==4&&JUEGO.yo.aj.der=='izq'&&JUEGO.yo.aj.ped=='pulgar'"),'quien llega de antes empieza con el derrape en el volante')
j.js("document.querySelector('#bSolo').click()");time.sleep(1);ok(j.js("JUEGO.modo=='menu'&&!document.querySelector('#controles').hidden"),'la primera vez pregunta los controles');j.foto('/tmp/m1.png')
j.js("document.querySelector('#controles [data-cierra]').click()");time.sleep(1);ok(j.js("JUEGO.modo!='menu'"),'al aceptar, empieza');j.g.wait_for_function("JUEGO.modo=='carrera'||JUEGO.cin",timeout=150000)
j.js("JUEGO.empieza(5,{comp:1,igual:0,riv:0,tra:0,obj:0},true)");time.sleep(3);j.g.wait_for_function("JUEGO.modo=='carrera'&&JUEGO.reloj>1",timeout=150000)
# recta larga y ancha
j.js("""(()=>{window.EV=(q,t,id,x,y)=>document.querySelector(q).dispatchEvent(new PointerEvent(t,{pointerId:id,clientX:x,clientY:y,bubbles:true,cancelable:true}));
const c=JUEGO.M.cam.filter(c=>c.c<=1&&c.L>900).sort((a,b)=>b.L-a.L)[0],i=c.s.findIndex(v=>v>200);window.REC=[c.p[i*2],c.p[i*2+1],Math.atan2(c.p[i*2+2]-c.p[i*2],c.p[i*2+3]-c.p[i*2+1])];
window.PON=()=>{const f=JUEGO.mio;JUEGO.carr.auto=0;f.coloca(...REC);f.vx=22;f.mar=3;f.gas=1;JUEGO.carr.yo.muerto=0;JUEGO.carr.congela=0}})()""")
def caso(der,man,ped,gira,derrapa,nom,sen=1):
    """gira: qué hace la izquierda ('tope', 'fuera'); derrapa: qué hace la derecha ('gas', 'izq', 'boton')."""
    j.js("a=>{for(const[k,v]of Object.entries(a))document.querySelector(`#controles [data-a=\"${k}:${v}\"]`).click()}",{'der':der,'man':man,'ped':ped,'sen':sen})
    return j.js("""([gira,der])=>{PON();const R=document.querySelector('#aro').getBoundingClientRect(),cx=R.left+R.width/2,cy=R.top+R.height/2,f=JUEGO.mio,fu=R.width*76/181;let mx=0,mf=0,mv=0;
      if(der=='boton'){EV('#bGas','pointerdown',7,0,0);EV('#bMano','pointerdown',8,0,0)}else if(der=='pedal')EV('#bGas','pointerdown',7,0,0);else{EV('#zPal','pointerdown',7,700,300)}
      const h=getComputedStyle(document.querySelector('#volante')).display!='none';
      if(h){EV('#volante','pointerdown',5,cx,cy);EV('#volante','pointermove',5,cx-(gira=='fuera'?fu+6:fu-6),cy)}else{EV('.dir.izq','pointerdown',5,0,0);if(gira=='fuera'){EV('.dir.izq','pointerup',5,0,0);EV('.dir.izq','pointerdown',5,0,0)}}
      if(der=='izq')EV('#zPal','pointermove',7,655,306);
      let fin=0;JUEGO.avanza(1.4,()=>{mx=Math.max(mx,f.desl);mv=Math.max(mv,Math.abs(Math.atan2(f.vy,f.vx)))});const en=f.desl;
      if(der=='izq')EV('#zPal','pointermove',7,712,300);if(h)EV('#volante','pointermove',5,cx,cy);JUEGO.avanza(1.2);fin=f.desl;
      for(const[q,i]of[['#zPal',7],['#bGas',7],['#bMano',8],['#volante',5],['.dir.izq',5]])EV(q,'pointerup',i,0,0);return{mx,en,fin,grados:Math.round(mv*57.3)}}""",[gira,derrapa])
r=caso('izq','arrastre','pulgar','fuera','gas','');ok(r['mx']==1,f"izquierda: fuera del aro derrapa {r}");ok(not r['fin'],'y al enderezar termina')
r=caso('izq','arrastre','pulgar','tope','izq','');ok(r['mx']==0,f"izquierda: el pulgar derecho a la izquierda no hace nada {r}")
r=caso('der','arrastre','pulgar','tope','izq','');ok(r['mx']==1,f"derecha: el pulgar a la izquierda derrapa {r}");ok(not r['fin'],'y al volver termina')
r=caso('der','arrastre','pulgar','fuera','gas','');ok(r['mx']==0,f"derecha: salirse del aro no hace nada {r}")
r=caso('der','libre','pulgar','tope','izq','');ok(r['mx']==1,f"derecha, volante suelto {r}")
r=caso('der','flechas','pulgar','tope','izq','');ok(r['mx']==1,f"derecha, flechas {r}")
r=caso('der','flechas','pulgar','fuera','gas','');ok(r['mx']==0,f"derecha: dos toques en la flecha no hacen nada {r}")
r=caso('izq','flechas','pulgar','fuera','gas','');ok(r['mx']==1,f"izquierda, flechas: dos toques derrapan {r}")
r=caso('der','arrastre','botones','tope','boton','');ok(r['mx']==1,f"derecha, pedales: botón de derrape {r}")
r=caso('izq','arrastre','botones','fuera','pedal','');ok(r['mx']==1,f"izquierda, pedales: fuera del aro {r}");ok(j.js("getComputedStyle(document.querySelector('#bMano')).display=='none'"),'sin botón de derrape si va en la izquierda')
for s in(0,2):
    r=caso('izq','arrastre','pulgar','fuera','gas','',s);ok(r['mx']==1,f'giro {s}: fuera del aro derrapa {r}');r=caso('izq','arrastre','pulgar','tope','gas','',s);ok(r['mx']==0,f'giro {s}: dentro, no')
# freno y lanzamiento con la derecha
j.js("a=>{for(const[k,v]of Object.entries(a))document.querySelector(`#controles [data-a=\"${k}:${v}\"]`).click()}",{'der':'der','man':'arrastre','ped':'pulgar','sen':1})
r=j.js("(()=>{PON();EV('#zPal','pointerdown',7,700,260);EV('#zPal','pointermove',7,698,300);JUEGO.avanza(1);const v=JUEGO.mio.vx;EV('#zPal','pointerup',7,0,0);return v})()");ok(r<16,f'hacia abajo frena: de 79 a {round(r*3.6)} km/h')
r=j.js("(()=>{PON();const y=JUEGO.carr.yo;y.it={t:'platano',n:1};y.res=null;EV('#zPal','pointerdown',7,700,300);EV('#zPal','pointermove',7,702,262);const a=!y.it;y.it={t:'platano',n:1};EV('#zPal','pointerup',7,0,0);EV('#zPal','pointerdown',7,700,300);EV('#zPal','pointermove',7,650,266);const b=!y.it;EV('#zPal','pointerup',7,0,0);return[a,b]})()");ok(r[0],'golpe hacia arriba lanza');ok(not r[1],'hacia la izquierda y arriba derrapa sin lanzar')
e=[x for x in j.err if '404' not in x and 'TUNNEL' not in x and 'localStorage' not in x];print('errores',e);ok(not e,'sin errores');print('FALLOS',mal);sys.exit(mal>0)
