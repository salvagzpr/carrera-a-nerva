// Comprueba los circuitos de La Puebla sin navegador: node pruebas/puebla.mjs
import fs from 'fs';globalThis.MAPA_PRUEBA='puebla';const H=new URL('../',import.meta.url).pathname;globalThis.fetch=async u=>{const b=fs.readFileSync(H+u.split('?')[0]);return{json:async()=>JSON.parse(b),arrayBuffer:async()=>b.buffer.slice(b.byteOffset,b.byteOffset+b.length)}};globalThis.document={createElement:()=>({getContext:()=>({})})};
const m=await import(H+'js/mapa.js');await m.carga();const{M,puntoC,ponCircuito,enCircuito,via,base,dentro,casasCerca,borde}=m;let mal=0;const ok=(b,t)=>{console.log(b?'bien ':'MAL  ',t);mal+=!b};
for(let i=0;i<M.cir.length;i++){const C=ponCircuito(i);let e=0,ob=0,fu=0,gm=0,pm=0,pe=0,an=99;for(let s=0;s<C.L;s+=2){const[x,z,a]=puntoC(s),v=via(x,z,20);if(!v||v.d>.3)fu++;an=Math.min(an,v.c.w);if(Math.abs(enCircuito(x,z,s).s-s)>1.5&&s>2&&s<C.L-2)e++;for(const u of[-1,0,1]){const X=x+Math.cos(a)*u*(v.c.w-.3),Z=z-Math.sin(a)*u*(v.c.w-.3);if(dentro(X,Z))ob++;for(const o of casasCerca(X,Z)){const dx=X-o.x,dz=Z-o.z;if(Math.abs(dx*o.c+dz*o.n)<o.w/2+.2&&Math.abs(-dx*o.n+dz*o.c)<o.d/2+.2){ob++;break}}}
    const y=[-6,0,6].map(k=>base(...puntoC(s+k)));pm=Math.max(pm,Math.abs(y[2]-y[0])/12);const q=v.c.w,L=base(x+Math.cos(a)*q,z-Math.sin(a)*q),R=base(x-Math.cos(a)*q,z+Math.sin(a)*q);pe=Math.max(pe,Math.abs(L-R)/(2*q))}
  ok(!fu&&!e&&!ob&&an>=2.4,`${C.n}: ${C.L|0} m, ${C.p.length} puntos, ancho mínimo ${(an*2).toFixed(1)} m, ${ob} obstáculos, ${fu} huecos, ${e} errores de posición; cuesta máxima ${(pm*100).toFixed(0)} %, peralte máximo ${(pe*100).toFixed(0)} %`);
  // de la línea a la línea siguiendo la guía
  const r=m.ruta({sC:0},C.L);ok(Math.hypot(r.at(-1)[0]-puntoC(0)[0],r.at(-1)[1]-puntoC(0)[1])<8,'la guía da la vuelta entera')}
process.exit(mal?1:0)
