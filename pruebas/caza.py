"""Policía y ladrones contra la máquina, sin dibujar: rondas enteras de policía y huyendo, con piloto automático. python3 pruebas/caza.py nerva|puebla [rondas]"""
from base import *
import json
mapa=sys.argv[1] if len(sys.argv)>1 else 'nerva';N=int(sys.argv[2]) if len(sys.argv)>2 else 4
j=J(q='?tactil&mapa='+mapa,init="localStorage.setItem('nerva-ajustes','{\"cal\":\"baja\",\"mudo\":1}')");mal=0
for i in range(N):
    tuyo=i%2==0;j.js("([t,c])=>{JUEGO.yo.tuyo=t;JUEGO.yo.coche=c}",[int(tuyo),['406','p208','caddy','berlingo','expert'][i%5]]);j.js("JUEGO.empieza(%d,{caza:1,riv:1},true)"%(i*37+5));j.g.wait_for_function("s=>JUEGO.modo=='carrera'&&JUEGO.carr?.sem==s&&JUEGO.reloj>-3.7&&!JUEGO.carr.finC",arg=i*37+5,timeout=120000);j.js("JUEGO.carr.auto=1")
    r=j.js("""(()=>{const J=JUEGO,c=J.carr,o={n:0,vmed:0,quieto:0,atascos:{},muertes:0,gruas:0},pq={};o.d0=[...J.pil.values()].map(p=>Math.hypot(p.f.x-J.mio.x,p.f.z-J.mio.z)|0);let px=J.mio.x,pz=J.mio.z,mu=0;for(let k=0;k<40&&!c.finC;k++)J.avanza(5,()=>{if(J.reloj<0||c.finC)return;for(const p of[...J.pil.values()]){if(p.preso)continue;if(Math.abs(p.f.vx)<1)pq[p.id]=(pq[p.id]||0)+1/30;else{if(pq[p.id]>2.4)o.atascos[p.id]=(o.atascos[p.id]||0)+1;pq[p.id]=0}}if(c.yo.preso)return;if(Math.abs(J.mio.vx)<1)o.quieto+=1/30;o.n++;o.vmed+=Math.abs(J.mio.vx)*3.6;if(Math.hypot(J.mio.x-px,J.mio.z-pz)>5)o.gruas++;px=J.mio.x;pz=J.mio.z;if(c.yo.muerto&&!mu)o.muertes++;mu=c.yo.muerto});o.vmed=o.vmed/o.n|0;o.quieto|=0;o.fin=c.finC;o.pol=c.op.pol;o.pillados=[c.yo,...J.pil.values()].filter(p=>p.preso).map(p=>p.id+' '+p.preso.toFixed(0));o.texto=document.querySelector('#cuenta').textContent;return o})()""")
    print(mapa,'policía' if tuyo else 'huye',json.dumps(r,ensure_ascii=False),flush=True);mal+=not r['fin'] or r['fin']>181
    j.js("new Promise(r=>setTimeout(r,2900))")
print('errores',[e for e in j.err if '404' not in e and 'TUNNEL' not in e]);sys.exit(1 if mal or j.err and any('404' not in e and 'TUNNEL' not in e for e in j.err) else 0)
