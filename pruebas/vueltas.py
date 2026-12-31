"""Carreras por vueltas en La Puebla con piloto automático y tres rivales, sin dibujar: se llega, cuenta bien las vueltas y nadie se queda atascado."""
from base import *
import json
j=J(q='?tactil&mapa=puebla');mal=0
for cir in (map(int,sys.argv[1].split(',')) if len(sys.argv)>1 else range(6)):
    j.js("JUEGO.yo.coche='%s'"%['406','p208','caddy','berlingo','406','expert'][cir]);j.js("JUEGO.empieza(%d,{comp:1,igual:0,riv:1,cir:%d,v:2},true)"%(cir+3,cir));j.g.wait_for_function("JUEGO.modo=='carrera'",timeout=120000);j.js("JUEGO.carr.auto=1")
    r=j.js("""(()=>{const J=JUEGO,o={L:J.M.C.L|0,saltos:0,gruas:0,vmax:0,fuera:0,n:0,aire:0,muertes:0,sube:0};let px=J.mio.x,pz=J.mio.z,fa=1e9,mu=0,ai=0;const max=J.M.C.L*(J.M.C.ab?1:2)/6;for(let k=0;k<max/5&&!J.carr.yo.fin;k++)J.avanza(5,()=>{const f=J.mio,y=J.carr.yo;o.n++;o.vmax=Math.max(o.vmax,f.vx*3.6);if(f.bd>1.7)o.fuera++;if(f.aire){o.aire++;if(!ai)o.saltos++}ai=f.aire;if(Math.hypot(f.x-px,f.z-pz)>6)o.gruas++;if(y.falta>fa+40)o.sube++;fa=y.falta;if(y.muerto&&!mu)o.muertes++;mu=y.muerto;px=f.x;pz=f.z});o.t=J.carr.yo.fin|0;o.vt=J.mio.vt;o.falta=J.carr.yo.falta|0;o.mejor=+(J.carr.yo.mv||0).toFixed(1);for(const k of['fuera','aire'])o[k]=+(o[k]/o.n*100).toFixed(1);o.vmax|=0;o.riv=[...J.pil.values()].map(p=>p.coche+' '+(p.fin|0)+' '+(p.falta|0)).join('; ');return o})()""")
    print(cir,json.dumps(r,ensure_ascii=False),flush=True);mal+=not r['t'] or r['sube']>0
print('errores',[e for e in j.err if '404' not in e and 'TUNNEL' not in e]);sys.exit(1 if mal else 0)
