// Calles levantadas a mano, mirando cómo son de verdad: la llegada en la calle Pizarro y el primer tramo de cada salida.
// El mapa abierto apenas trae edificios ahí. Las fachadas son dibujos propios inspirados en el aspecto de cada calle; no copian ninguna casa concreta ni llevan números.
/** Tramos: calle, centro, radio en metros de juego y qué hay a cada lado (N, S, E, O según hacia dónde mira). */
const PLAN=M=>{const n=i=>[M.nod[i*3],M.nod[i*3+1]],S=M.sal;return[
  {q:/^Calle Pizarro$/,c:n(M.meta),R:125,lado:o=>o[1]<0?'pizarro':'tapias',arbol:['naranjo',9.5,.8],suelo:[2.5,2.2,1.78]},
  {q:/Gañanes|Laureano Borrego/,c:n(S.gan),R:110,lado:()=>'gananes',arbol:null,coches:15,suelo:[1.25,1.22,1.15]},
  {q:/^Calle Canal$/,c:n(S.can),R:120,lado:o=>o[0]>0?'canal':'parque',arbol:['platanero',11,1.02],coches:12},
  {q:/San Juan de la Salle/,c:n(S.cad),R:120,lado:o=>o[0]>0?'salle':'sallew',arbol:['platanero',17,.78],coches:9},
  {q:/Pez Martillo|Esturión/,c:n(S.pez),R:95,lado:o=>o[1]<0||o[0]<0?'pez':'pezg',arbol:['naranjo',14,.9],coches:10},
  {q:/^Calle Julio César$/,c:n(S.jul),R:100,lado:()=>'julio',arbol:['naranjo',6.5,1.12],coches:7}]};
/** Tipos de casa. an: ancho; fo: fondo; f: alturas; b y a: franja de la planta baja y de las demás; u: trozo de la franja. */
const CASA={
  pizarro:[{an:7.6,fo:9,f:1,b:16,u:[0,.5],teja:1},{an:7.6,fo:9,f:1,b:16,u:[.5,1],moldura:1},{an:7.6,fo:9,f:1,b:17,u:[0,.5],teja:1},{an:7.6,fo:9,f:1,b:16,u:[0,.5],teja:1},{an:7.6,fo:9,f:1,b:16,u:[.5,1],teja:1}],
  tapias:[{an:11,fo:3.4,f:1,b:18,u:[0,.62],bajo:.95},{an:8,fo:7,f:1,b:18,u:[.5,1],teja:1},{an:11,fo:3.4,f:1,b:18,u:[0,.62],bajo:.95},{an:7.6,fo:9,f:1,b:17,u:[.5,1],teja:1}],
  gananes:[{an:8,fo:9,f:1,b:19,u:[0,.5],pretil:'#d08c30'},{an:8,fo:9,f:1,b:19,u:[.5,1]},{an:8,fo:9,f:2,b:19,a:20,u:[0,.5],pretil:'#d08c30'},{an:8,fo:9,f:2,b:19,a:20,u:[.5,1]},{an:8,fo:9,f:1,b:16,u:[0,.5],teja:1}],
  canal:[{an:15,fo:11,f:6,b:22,a:7,u:[0,1],col:'#fbf8ef'},{an:15,fo:11,f:5,b:22,a:13,u:[0,1],col:'#fffaf0'}],
  salle:[{an:15,fo:12,f:5,b:22,a:21,u:[0,1]},{an:15,fo:12,f:5,b:22,a:21,u:[0,1],col:'#fdf3de'}],
  sallew:[{an:15,fo:11,f:5,b:22,a:24,u:[0,1]},{an:11,fo:3.4,f:1,b:18,u:[0,.62],bajo:1.1},{an:15,fo:11,f:4,b:22,a:24,u:[0,1]}],
  pez:[{an:15,fo:11,f:4,b:23,a:24,u:[0,1]}],pezg:[{an:13,fo:11,f:4,b:12,a:12,u:[0,1],col:'#c9c9c6'},{an:15,fo:11,f:4,b:23,a:24,u:[0,1]}],
  julio:[{an:14,fo:11,f:7,b:22,a:21,u:[0,1],col:'#f6ead2'},{an:14,fo:11,f:8,b:22,a:7,u:[0,1],col:'#efe4cc'},{an:14,fo:11,f:6,b:22,a:24,u:[0,1]}]};
/** h: {borde,dentro,tapa,quita,registra,azar}. Añade casas a M.edif y árboles y coches a M.extra. */
export function levanta(M,h){M.extra=[];M.tinte=new Map();let n=0;const r=h.azar(5959);
  for(const pl of PLAN(M)){
    // a los edificios que sí están en el mapa se les respeta la planta y se les pone la fachada de su calle
    let ir=0;for(const o of M.edif){if(o.est||o.s>3||Math.hypot(o.x-pl.c[0],o.z-pl.c[1])>pl.R+15)continue;const v=h.via(o.x,o.z,40);if(!v||!pl.q.test(v.c.nom||''))continue;const tp=CASA[pl.lado([o.x-v.x,o.z-v.z])]?.filter(e=>!e.bajo);if(!tp?.length)continue;const e=tp[ir++%tp.length];o.f=e.f>2?Math.max(o.f,e.f-1):Math.min(o.f,2);o.est={...e,teja:0,moldura:e.moldura,a:e.a||(e.b==19?20:e.b)}}
    for(const c of M.cam){if(!pl.q.test(c.nom||'')||c.anillo)continue;const p=c.p,k=p.length/2,cerca=i=>Math.hypot(p[i*2]-pl.c[0],p[i*2+1]-pl.c[1])<pl.R;if(![...Array(k).keys()].some(cerca))continue;if(pl.suelo)M.tinte.set(c.id,pl.suelo);
      const en=s=>{let i=0;while(i<k-2&&c.s[i+1]<s)i++;const t=Math.max(0,Math.min(1,(s-c.s[i])/(c.s[i+1]-c.s[i]||1))),dx=p[i*2+2]-p[i*2],dz=p[i*2+3]-p[i*2+1],l=Math.hypot(dx,dz)||1;return[p[i*2]+dx*t,p[i*2+1]+dz*t,dz/l,-dx/l]};
      for(const sg of[1,-1]){const q=(s,o)=>{const[x,z,nx,nz]=en(s);return[x+nx*sg*(c.w+o),z+nz*sg*(c.w+o)]};let s=0,j=r()*9|0;
        while(s<c.L-3){const m=en(s+3);if(Math.hypot(m[0]-pl.c[0],m[1]-pl.c[1])>pl.R){s+=4;continue}const tp=CASA[pl.lado([m[2]*sg,m[3]*sg])];if(!tp){s+=6;continue}const e=tp[j%tp.length];let an=e.an;if(s+an>c.L)an=c.L-s;if(an<3.5)break;
          const A=q(s,2.05),B=q(s+an,2.05),dx=B[0]-A[0],dz=B[1]-A[1],l=Math.hypot(dx,dz)||1;let ox=dz/l,oz=-dx/l;const mm=en(s+an/2);if(ox*mm[2]*sg+oz*mm[3]*sg<0){ox=-ox;oz=-oz}
          // no encima de otra calle ni de un edificio que ya existe
          let ok=false,fo=0;for(const k of l>3?[1,.75,.55,.4]:[]){fo=Math.max(2.6,e.fo*k);ok=true;for(let u=0;u<=4&&ok;u++)for(let v=0;v<=3&&ok;v++){const x=A[0]+dx*u/4+ox*fo*v/3,z=A[1]+dz*u/4+oz*fo*v/3;if(h.borde(x,z,6)<(v==3?1.3:1.1)||h.dentro(x,z))ok=false}if(ok)break}
          if(!ok){s+=2;continue}
          const Q=[B[0]+ox*fo,B[1]+oz*fo],R=[A[0]+ox*fo,A[1]+oz*fo];let po=[...A,...B,...Q,...R],ar=0;for(let i=0;i<4;i++){const w=(i+1)%4;ar+=po[i*2]*po[w*2+1]-po[w*2]*po[i*2+1]}if(ar<0)po=[...B,...A,...R,...Q];
          h.quita(o=>{const x=o.x-A[0]-dx/2-ox*fo/2,z=o.z-A[1]-dz/2-oz*fo/2,a=x*dx/l+z*dz/l,b=x*ox+z*oz;return Math.abs(a)<an/2+o.w*.5&&Math.abs(b)<fo/2+Math.max(o.d,o.w)*.5+.5});
          h.registra({s:e.f>2?3:1,f:e.f,fl:h.borde((Q[0]+R[0])/2,(Q[1]+R[1])/2,9)<7?'1010':'1020',p:Float64Array.from(po),est:e});n++;j++;s+=an+.02}
        // árboles en su alcorque y coches aparcados
        const pon=(paso,ini,f)=>{for(let u=ini;u<c.L-4;u+=paso){const m=en(u);if(Math.hypot(m[0]-pl.c[0],m[1]-pl.c[1])<pl.R)f(u,m)}};
        if(pl.arbol){const[t,d,es]=pl.arbol;pon(d,3+(sg>0?0:d/2),u=>{const[x,z]=q(u,.62);if(h.borde(x,z,3)>.35&&!h.dentro(x,z))M.extra.push([t,x,z,r()*6.28,es*(.9+r()*.2),.9+r()*.15,.22])})}
        if(pl.coches&&c.w>3)pon(pl.coches,6+(sg>0?0:pl.coches/2),(u,m)=>{if(Math.hypot(m[0]-pl.c[0],m[1]-pl.c[1])<26||r()<.35)return;const[x,z]=q(u,.35);if(h.borde(x,z,3)>.1&&!h.dentro(x,z))M.extra.push([['m406','mp208','mberlingo','mcaddy','mexpert'][r()*5|0],x,z,Math.atan2(-m[3],m[2])+(sg>0?0:Math.PI),1,2+(r()*10|0),1.0])})}}}
  return n}
