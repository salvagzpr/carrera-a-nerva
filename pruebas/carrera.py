"""Corre carreras completas con piloto automático, sin dibujar, con cada coche y cada salida. Comprueba que se llega, el tiempo y el gasto."""
from base import *
import json
j=J(q='?tactil');mal=0
for coche,sal in [('406','jul'),('p208','pez'),('expert','can'),('berlingo','gan'),('caddy','jul')]:
    j.js(f"JUEGO.yo.coche='{coche}';JUEGO.yo.sal='{sal}'");j.js("JUEGO.empieza(%d,{comp:1,igual:0,riv:1,et:0},true)"%hash(coche));j.g.wait_for_function("JUEGO.modo=='carrera'",timeout=120000);j.js("JUEGO.carr.auto=1")
    r=j.js("""(()=>{const J=JUEGO,o={gruas:0,vmax:0,fuera:0,n:0,repos:0,nan:0,aire:0};let px=J.mio.x,pz=J.mio.z,bajo=false;for(let k=0;k<110&&!J.carr.yo.fin;k++)J.avanza(10,()=>{const f=J.mio;o.n++;o.vmax=Math.max(o.vmax,f.vx*3.6);if(f.bd>1.7)o.fuera++;if(f.aire)o.aire++;if(!Number.isFinite(f.x+f.y+f.vx))o.nan++;if(Math.hypot(f.x-px,f.z-pz)>6)o.gruas++;px=f.x;pz=f.z;if(f.gas<.06){f.gas=.6;o.repos++}});o.t=J.carr.yo.fin|0;o.falta=J.carr.yo.falta|0;o.fuera=+(o.fuera/o.n*100).toFixed(1);o.aire=+(o.aire/o.n*100).toFixed(1);o.vmax|=0;o.gas=+J.mio.gas.toFixed(2);o.riv=[...J.pil.values()].map(p=>p.coche+' '+(p.fin|0)+' '+(p.falta|0)).join('; ');return o})()""")
    print(coche,sal,json.dumps(r,ensure_ascii=False),flush=True);mal+=not r['t'] or r['nan']
print('errores',[e for e in j.err if '404' not in e]);sys.exit(1 if mal else 0)
