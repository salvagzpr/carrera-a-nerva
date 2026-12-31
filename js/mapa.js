// El mapa: carreteras reales de OpenStreetMap a escala reducida, relieve y consultas rápidas (altura, carretera más próxima, distancia a la meta).
import {reparte} from './frentes.js';
export const M={};
/** Mapa elegido: 'nerva' (carretera, de Sevilla a Nerva) o 'puebla' (La Puebla del Río entera, a tamaño real, con carreras por vueltas). Cambiarlo recarga la página. */
export const MAPA_=(()=>{try{const q=new URLSearchParams(location.search).get('mapa');if(q=='puebla'||q=='nerva'){localStorage.setItem('nerva-mapa',q);return q}return localStorage.getItem('nerva-mapa')=='puebla'?'puebla':'nerva'}catch{return globalThis.MAPA_PRUEBA||'nerva'}})();
const CEL=48;                         // lado de la casilla para buscar carreteras
export const azar=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
export const mezcla=(...n)=>{let h=2166136261;for(const v of n)h=Math.imul(h^(v|0),16777619)^(h>>>13);return h|0};
export const lim=(v,a,b)=>v<a?a:v>b?b:v,suave=(a,b,v)=>{v=lim((v-a)/(b-a),0,1);return v*v*(3-2*v)};
export async function carga(avisa=()=>{}){
  const [j,b,at]=await Promise.all([fetch(MAPA_=='puebla'?'datos/puebla.json?v=1':'datos/mapa.json?v=7').then(r=>r.json()),fetch(MAPA_=='puebla'?'datos/puebla.bin?v=1':'datos/suelo.bin?v=7').then(r=>r.arrayBuffer()),fetch(MAPA_=='puebla'?'datos/saltos-puebla.json?v=1':'datos/atajos.json?v=7').then(r=>r.json()).catch(()=>({cam:[],sal:[],tur:[]}))]);avisa(.5);
  const n=j.gx*j.gz;Object.assign(M,j,{H:new Int16Array(b,0,n),Z:new Uint8Array(b,2*n,n),BZ:b.byteLength<4*n?new Float32Array(n):Float32Array.from(new Int8Array(b,3*n,n),v=>v/100)});
  // Caminos: puntos cada 5 m como mucho, con longitud acumulada
  M.cam=j.cam.map(([c,w,nom,ref,fl,a,b,m,f],id)=>{const p=[f[0]/10,f[1]/10];let x=f[0],z=f[1],X=p[0],Z=p[1];for(let i=2;i<f.length;i+=2){x+=f[i];z+=f[i+1];const nx=x/10,nz=z/10,k=Math.max(1,Math.ceil(Math.hypot(nx-X,nz-Z)/5.5));for(let q=1;q<=k;q++)p.push(X+(nx-X)*q/k,Z+(nz-Z)*q/k);X=nx;Z=nz}
    const s=[0];for(let i=2;i<p.length;i+=2)s.push(s.at(-1)+Math.hypot(p[i]-p[i-2],p[i+1]-p[i-1]));return{id,c,w,nom:j.nom[nom],ref:j.nom[ref],anillo:!!(fl&1),uno:!!(fl&2),enlace:!!(fl&8),a,b,m,p:Float32Array.from(p),s,L:s.at(-1)}});
  M.grado=new Uint8Array(j.nod.length/3);M.sale=Array.from(M.grado,()=>[]);for(const c of M.cam){M.grado[c.a]++;M.grado[c.b]++;M.sale[c.a].push([c,c.b]);M.sale[c.b].push([c,c.a])}
  M.dn=i=>M.nod[i*3+2];M.reja=new Map();
  // Atajos: caminos de tierra. No entran en M.sale, así que la guía nunca manda por ellos; la distancia a meta sí cuenta
  for(const o of at.cam){const n=M.nod.length/3,p=o.p,s=[0];for(let i=2;i<p.length;i+=2)s.push(s.at(-1)+Math.hypot(p[i]-p[i-2],p[i+1]-p[i-1]));M.nod.push(p[0],p[1],o.da,p.at(-2),p.at(-1),o.db);M.cam.push({id:M.cam.length,c:9,w:o.w,nom:'',ref:'',anillo:false,uno:false,enlace:false,tierra:true,a:n,b:n+1,m:0,p:Float32Array.from(p),s,L:s.at(-1)})}
  {const g=new Uint8Array(M.nod.length/3);g.set(M.grado);g.fill(1,M.grado.length);M.grado=g;while(M.sale.length<g.length)M.sale.push([])}
  const enReja=l=>{const r=new Map();for(const o of l){o.c=Math.cos(o.a);o.s=Math.sin(o.a);for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++){const k=(Math.floor(o.x/32)+a)*4096+Math.floor(o.z/32)+b;(r.get(k)||r.set(k,[]).get(k)).push(o)}}return r};M.saltos=at.sal;M.rsal=enReja(at.sal);M.placas=at.tur||[];M.rpla=enReja(M.placas)
  campos();
  for(const c of M.cam)for(let i=0;i<c.s.length-1;i++){const x0=c.p[i*2],z0=c.p[i*2+1],x1=c.p[i*2+2],z1=c.p[i*2+3],m=6;for(let a=Math.floor((Math.min(x0,x1)-m)/CEL);a<=Math.floor((Math.max(x0,x1)+m)/CEL);a++)for(let b=Math.floor((Math.min(z0,z1)-m)/CEL);b<=Math.floor((Math.max(z0,z1)+m)/CEL);b++){const k=a*4096+b;let l=M.reja.get(k);if(!l)M.reja.set(k,l=[]);l.push(c,i)}}
  // Casas: rectángulos con los que se puede chocar
  M.casas=[];M.rcas=new Map();const h=j.casas;for(let i=0;i<h.length;i+=7){const o={x:h[i]/10,z:h[i+1]/10,a:h[i+2]/1000,w:h[i+3]/10,d:h[i+4]/10,f:h[i+5],s:h[i+6]};M.casas.push(o);tapa(o)}
  // Edificios con su planta real: cada pared es un obstáculo fino, y dentro no se planta nada
  M.rpol=new Map();const pol=f=>{const p=[f[0]/10,f[1]/10];let x=f[0],z=f[1];for(let i=2;i<f.length;i+=2)p.push((x+=f[i])/10,(z+=f[i+1])/10);return p};
  M.edif=(j.edif||[]).map(([s,f,fl,d])=>{const p=pol(d),n=p.length/2;let x=0,z=0,a=1e9,b=1e9,c=-1e9,e=-1e9;for(let i=0;i<n;i++){x+=p[i*2]/n;z+=p[i*2+1]/n;a=Math.min(a,p[i*2]);c=Math.max(c,p[i*2]);b=Math.min(b,p[i*2+1]);e=Math.max(e,p[i*2+1])}const o={s,f,fl,p,x,z,bb:[a,b,c,e]};
    for(let i=0;i<n;i++){const k=(i+1)%n,X=p[i*2],Z=p[i*2+1],dx=p[k*2]-X,dz=p[k*2+1]-Z,L=Math.hypot(dx,dz);if(L>.3)tapa({x:X+dx/2,z:Z+dz/2,a:Math.atan2(dz,dx),w:L,d:.3,f,s:9})}
    for(let u=Math.floor(a/32);u<=Math.floor(c/32);u++)for(let v=Math.floor(b/32);v<=Math.floor(e/32);v++){const k=u*4096+v;(M.rpol.get(k)||M.rpol.set(k,[]).get(k)).push(o)}return o});
  M.verde=(j.verde||[]).map(([t,...l])=>({t,l:l.map(pol)}));M.val=(j.val||[]).map(([t,d])=>({t,p:pol(d)}));for(const v of M.val)for(let i=0;i<v.p.length-2;i+=2){const dx=v.p[i+2]-v.p[i],dz=v.p[i+3]-v.p[i+1],L=Math.hypot(dx,dz);if(L>.2)tapa({x:v.p[i]+dx/2,z:v.p[i+1]+dz/2,a:Math.atan2(dz,dx),w:L,d:v.t==2?.5:.2,f:1,s:9})}
  M.rver=new Map();for(const v of M.verde){let a=1e9,b=1e9,c=-1e9,e=-1e9;const p=v.l[0];for(let i=0;i<p.length;i+=2){a=Math.min(a,p[i]);c=Math.max(c,p[i]);b=Math.min(b,p[i+1]);e=Math.max(e,p[i+1])}v.p=p;v.bb=[a,b,c,e];v.x=(a+c)/2;v.z=(b+e)/2;for(let i=Math.floor(a/32);i<=Math.floor(c/32);i++)for(let q=Math.floor(b/32);q<=Math.floor(e/32);q++){const k=i*4096+q;(M.rver.get(k)||M.rver.set(k,[]).get(k)).push(v)}}
  // calles hechas a mano
  M.nCalles=reparte(M,{via,borde,base,dentro,azar,tapa,registra:ponEdif,quita:vale=>{const f=M.casas.filter(vale);if(!f.length)return;M.casas=M.casas.filter(o=>!f.includes(o));for(const l of M.rcas.values())for(let i=l.length-1;i>=0;i--)if(f.includes(l[i]))l.splice(i,1)}});
  avisa(1);return M}
/** Registra un edificio de planta real: paredes que chocan, caja y rejilla. */
function ponEdif(o){const p=o.p,n=p.length/2;let x=0,z=0,a=1e9,b=1e9,c=-1e9,e=-1e9;for(let i=0;i<n;i++){x+=p[i*2]/n;z+=p[i*2+1]/n;a=Math.min(a,p[i*2]);c=Math.max(c,p[i*2]);b=Math.min(b,p[i*2+1]);e=Math.max(e,p[i*2+1])}Object.assign(o,{x,z,bb:[a,b,c,e]});for(let i=0;i<n;i++){const k=(i+1)%n,X=p[i*2],Z=p[i*2+1],dx=p[k*2]-X,dz=p[k*2+1]-Z,L=Math.hypot(dx,dz);if(L>.3)tapa({x:X+dx/2,z:Z+dz/2,a:Math.atan2(dz,dx),w:L,d:.3,f:o.f,s:9})}for(let u=Math.floor(a/32);u<=Math.floor(c/32);u++)for(let v=Math.floor(b/32);v<=Math.floor(e/32);v++){const k=u*4096+v;(M.rpol.get(k)||M.rpol.set(k,[]).get(k)).push(o)}M.edif.push(o)}
const enPol=(p,x,z)=>{let d=false;for(let i=0,j=p.length-2;i<p.length;j=i,i+=2)if(p[i+1]>z!=p[j+1]>z&&x<(p[j]-p[i])*(z-p[i+1])/(p[j+1]-p[i+1])+p[i])d=!d;return d};
/** ¿Está este punto dentro de un edificio de planta real? */
export const dentro=(x,z)=>{for(const o of M.rpol.get(Math.floor(x/32)*4096+Math.floor(z/32))||[])if(enPol(o.p,x,z))return o;return null};
/** Zona verde o deportiva en un punto: 0 parque, 1 pradera, 2 solar, 3 juegos, 4 pista, 5 piscina; -1 si no hay. */
export const verdeEn=(x,z)=>{for(const o of M.rver.get(Math.floor(x/32)*4096+Math.floor(z/32))||[])if(enPol(o.p,x,z))return o.t;return -1};
/** Registra un obstáculo rectangular. */
export function tapa(o){o.c=Math.cos(o.a);o.n=Math.sin(o.a);const r=Math.hypot(o.w,o.d)/2+3;for(let a=Math.floor((o.x-r)/32);a<=Math.floor((o.x+r)/32);a++)for(let b=Math.floor((o.z-r)/32);b<=Math.floor((o.z+r)/32);b++){const k=a*4096+b;let l=M.rcas.get(k);if(!l)M.rcas.set(k,l=[]);l.push(o)}}
export const casasCerca=(x,z)=>M.rcas.get(Math.floor(x/32)*4096+Math.floor(z/32))||[];
/** Relieve suave (spline cuadrática sobre la rejilla de 24 m). */
export function base(x,z){const u=(x-M.lo[0])/M.ce,v=(z-M.lo[1])/M.ce,i=lim(Math.round(u),1,M.gx-2),j=lim(Math.round(v),1,M.gz-2),a=lim(u-i,-.5,.5),b=lim(v-j,-.5,.5),x0=.5*(.5-a)**2,x1=.75-a*a,x2=.5*(.5+a)**2,z0=.5*(.5-b)**2,z1=.75-b*b,z2=.5*(.5+b)**2,H=M.H,g=M.gx,q=(j-1)*g+i,f=k=>x0*H[k-1]+x1*H[k]+x2*H[k+1];return(z0*f(q)+z1*f(q+g)+z2*f(q+2*g))/50}
export const zona=(x,z)=>M.Z[lim(Math.round((z-M.lo[1])/M.ce),0,M.gz-1)*M.gx+lim(Math.round((x-M.lo[0])/M.ce),0,M.gx-1)];
const sen=Math.sin;const ruido=(x,z)=>sen(x*.031+1.3*sen(z*.017))*sen(z*.029+1.7*sen(x*.013))+.5*sen(x*.083+z*.041)*sen(z*.077-x*.029);
// Lomas cerca de la carretera y montes lejos, por zona. Se difuminan para que no haya escalones entre zonas ni junto al agua
const AMP=[1.2,2.4,6,9,10,0,0,0,.1],MON=[3,7,30,42,46,0,0,0,0];let DI,A1,A2,AM;
function campos(){const g=M.gx,h=M.gz,n=g*h,ce=M.ce;DI=new Float32Array(n).fill(1e4);A1=new Float32Array(n);A2=new Float32Array(n);AM=new Float32Array(n);
  for(const c of M.cam)for(let i=0;i<c.p.length;i+=2){const a=Math.round((c.p[i]-M.lo[0])/ce),b=Math.round((c.p[i+1]-M.lo[1])/ce);if(a>=0&&b>=0&&a<g&&b<h)DI[b*g+a]=0}
  const r2=Math.SQRT2*ce;for(let j=1;j<h;j++)for(let i=1;i<g-1;i++){const k=j*g+i;DI[k]=Math.min(DI[k],DI[k-1]+ce,DI[k-g]+ce,DI[k-g-1]+r2,DI[k-g+1]+r2)}for(let j=h-2;j>=0;j--)for(let i=g-2;i>0;i--){const k=j*g+i;DI[k]=Math.min(DI[k],DI[k+1]+ce,DI[k+g]+ce,DI[k+g+1]+r2,DI[k+g-1]+r2)}
  for(let k=0;k<n;k++){const z=M.Z[k];A1[k]=AMP[z];A2[k]=MON[z];AM[k]=z==4?1:0}
  // alrededor de las salidas y en Nerva no hay lomas: las calles y las casas van sobre el relieve real
  for(const[x,z,R]of[...Object.values(M.sal).map(i=>[M.nod[i*3],M.nod[i*3+1],230]),[M.cen[0][0],M.cen[0][1],M.pueblo?3000:560]]){const i0=Math.round((x-M.lo[0])/ce),j0=Math.round((z-M.lo[1])/ce),q=Math.ceil(R/ce);for(let j=-q;j<=q;j++)for(let i=-q;i<=q;i++){const a=i0+i,b=j0+j;if(a>=0&&b>=0&&a<g&&b<h&&Math.hypot(i,j)<=q)A1[b*g+a]=0}}
  // junto al agua y las casas, el monte baja a cero
  const q=A2.slice();for(let j=2;j<h-2;j++)for(let i=2;i<g-2;i++){const k=j*g+i,z=M.Z[k];if(z>4&&z<8)for(let a=-2;a<=2;a++)for(let b=-2;b<=2;b++)q[k+a*g+b]=0}A2=q;
  const bo=(A,R)=>{const B=new Float32Array(n),w=2*R+1;for(let j=0;j<h;j++){let s=0;for(let i=-R;i<=R;i++)s+=A[j*g+lim(i,0,g-1)];for(let i=0;i<g;i++){B[j*g+i]=s/w;s+=A[j*g+Math.min(g-1,i+R+1)]-A[j*g+Math.max(0,i-R)]}}for(let i=0;i<g;i++){let s=0;for(let j=-R;j<=R;j++)s+=B[lim(j,0,h-1)*g+i];for(let j=0;j<h;j++){A[j*g+i]=s/w;s+=B[Math.min(h-1,j+R+1)*g+i]-B[Math.max(0,j-R)*g+i]}}};
  bo(A1,1);bo(A2,3);bo(A2,2);bo(AM,1)}
const bil=(A,x,z)=>{const g=M.gx,u=lim((x-M.lo[0])/M.ce,0,g-1.001),v=lim((z-M.lo[1])/M.ce,0,M.gz-1.001),i=u|0,j=v|0,a=u-i,b=v-j,k=j*g+i;return(A[k]*(1-a)+A[k+1]*a)*(1-b)+(A[k+g]*(1-a)+A[k+g+1]*a)*b};
/** Distancia aproximada a la carretera más cercana, sin límite, y cuánto hay de mina en un punto. */
export const lejania=(x,z)=>bil(DI,x,z),mina=(x,z)=>bil(AM,x,z);
/** Carretera más próxima. R: radio de búsqueda. Devuelve {c,i,t,d,x,z} o null; d es la distancia al eje. */
export function via(x,z,R=60,vale){let m=R*R,r=null,k=Math.ceil(R/CEL);const a0=Math.floor(x/CEL),b0=Math.floor(z/CEL);if(R<=6)k=0;for(let a=a0-k;a<=a0+k;a++)for(let b=b0-k;b<=b0+k;b++){const l=M.reja.get(a*4096+b);if(!l)continue;for(let q=0;q<l.length;q+=2){const c=l[q],i=l[q+1],p=c.p;if(vale&&!vale(c))continue;const ax=p[i*2],az=p[i*2+1],dx=p[i*2+2]-ax,dz=p[i*2+3]-az;let t=((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz||1);t=t<0?0:t>1?1:t;const ex=x-ax-dx*t,ez=z-az-dz*t,d=ex*ex+ez*ez;if(d<m){m=d;r=r||{};r.c=c;r.i=i;r.t=t}}}
  if(r){const p=r.c.p,i=r.i;r.d=Math.sqrt(m);r.x=p[i*2]+(p[i*2+2]-p[i*2])*r.t;r.z=p[i*2+1]+(p[i*2+3]-p[i*2+1])*r.t;r.s=r.c.s[i]+(r.c.s[i+1]-r.c.s[i])*r.t;r.a=Math.atan2(p[i*2+3]-p[i*2+1],p[i*2+2]-p[i*2])}return r}
/** Distancia al borde del asfalto más próximo (negativa dentro). */
export function borde(x,z,R=60){let m=R;const k=R<=6?0:Math.ceil(R/CEL),a0=Math.floor(x/CEL),b0=Math.floor(z/CEL);for(let a=a0-k;a<=a0+k;a++)for(let b=b0-k;b<=b0+k;b++){const l=M.reja.get(a*4096+b);if(!l)continue;for(let q=0;q<l.length;q+=2){const c=l[q],i=l[q+1],p=c.p,ax=p[i*2],az=p[i*2+1],dx=p[i*2+2]-ax,dz=p[i*2+3]-az;let t=((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz||1);t=t<0?0:t>1?1:t;const d=Math.hypot(x-ax-dx*t,z-az-dz*t)-c.w;if(d<m)m=d}}return m}
/** Barranco de la sierra: negativo en el lado que cae, positivo en el de la ladera. */
export const barranco=(x,z)=>bil(M.BZ,x,z);
/** Altura del terreno, con lomas lejos de la carretera. bd: distancia al borde, si ya se conoce. */
export function alto(x,z,bd){const h=base(x,z),A=bil(A1,x,z),D=bil(DI,x,z),B=D>70?bil(A2,x,z)*suave(70,420,D):0,bz=D<200?bil(M.BZ,x,z):0,sie=bz<-.2||bz>.2;if(A<.02&&!B&&!sie)return h;bd??=D>96?60:borde(x,z);if(bd<3.2||bd<10&&!sie)return h;let q=bd<10?0:A*(ruido(x,z)+.35)*suave(10,60,bd);if(B)q+=B*(.55+.45*sen(x*.0071+1.7*sen(z*.0053))*sen(z*.0083+1.3*sen(x*.0047))+.10*sen(x*.023+z*.017)*sen(z*.021-x*.019));
  const m=bil(AM,x,z);if(m>.02&&q>0&&!sie){/* bancales de mina */const P=4.6,t=q/P,f=t-Math.floor(t);q+=(P*(Math.floor(t)+suave(.62,1,f))-q)*m*suave(18,60,bd)}
  if(sie){const lej=suave(185,95,D),rg=.5+.5*sen(x*.19+1.4*sen(z*.13))*sen(z*.21+x*.05);if(bz<0){const k=suave(.2,.62,-bz)*lej;q=q*(1-k)-k*(23*suave(3.6,19,bd)+9*suave(19,48,bd)+2.4*rg*suave(5,14,bd))}else{const k=suave(.2,.62,bz)*lej;q=q*(1-.4*k)+k*(6.5*suave(4.2,12,bd)+15*suave(12,58,bd)+1.8*rg*suave(5,11,bd))}}return h+q}
// ---------- Malla del suelo: la misma para dibujar y para apoyar el coche ----------
const LM=128,mallas=new Map();/** Divisiones de la parcela: más finas donde hay barrancos. */
export const divide=(cx,cz)=>{if(M.pueblo)return 32;for(let i=0;i<=4;i++)for(let j=0;j<=4;j++)if(Math.abs(barranco(cx*LM+i*32,cz*LM+j*32))>.15)return 32;return 16};
/** Cuánto se baja la malla cerca del asfalto para que no asome por encima. */
export const holgura=b=>b<3?.2:b<14?.1:0;
function vert(cx,cz,i,j){const k=cx*4096+cz;let m=mallas.get(k);if(!m){if(mallas.size>40)mallas.delete(mallas.keys().next().value);const N=divide(cx,cz);mallas.set(k,m={N,h:new Float32Array((N+1)*(N+1)).fill(NaN)})}const q=j*(m.N+1)+i;let v=m.h[q];if(v!==v){const x=cx*LM+i*LM/m.N,z=cz*LM+j*LM/m.N,b=borde(x,z);v=m.h[q]=alto(x,z,b)-holgura(b)}return v}
/** Altura exacta de la malla dibujada. */
export function malla(x,z){const cx=Math.floor(x/LM),cz=Math.floor(z/LM);vert(cx,cz,0,0);const N=mallas.get(cx*4096+cz).N,u=(x/LM-cx)*N,w=(z/LM-cz)*N,i=Math.min(N-1,Math.floor(u)),j=Math.min(N-1,Math.floor(w)),a=u-i,b=w-j,p=vert(cx,cz,i+1,j),q=vert(cx,cz,i,j+1);return a+b<=1?vert(cx,cz,i,j)*(1-a-b)+p*a+q*b:vert(cx,cz,i+1,j+1)*(a+b-1)+q*(1-a)+p*(1-b)}
/** Suelo que se pisa: calzada, cuneta o campo, tal como se ven. bd: distancia al borde del asfalto. */
export function suelo(x,z,bd){bd??=borde(x,z);if(bd<=.2)return base(x,z)+.05;const m=malla(x,z);if(bd>=3.4)return m;const k=suave(.2,3.4,bd);return(base(x,z)+.05)*(1-k)+m*k}
/** Altura de las rampas de salto sobre el terreno. */
export function rampa(x,z){const l=M.rsal?.get(Math.floor(x/32)*4096+Math.floor(z/32));if(!l)return 0;for(const o of l){const dx=x-o.x,dz=z-o.z,u=dx*o.s+dz*o.c,v=dx*o.c-dz*o.s;if(u>=0&&u<=o.l&&Math.abs(v)<=o.w/2)return o.h*(u/o.l)**1.25}return 0}
/** Rampa sobre la que está un punto, o nada. */
export function rampaEn(x,z){const l=M.rsal?.get(Math.floor(x/32)*4096+Math.floor(z/32));if(l)for(const o of l){const dx=x-o.x,dz=z-o.z,u=dx*o.s+dz*o.c;if(u>=0&&u<=o.l&&Math.abs(dx*o.c-dz*o.s)<=o.w/2)return o}return null}
/** Placa de turbo que hay en un punto, o nada. */
export function placa(x,z){const l=M.rpla?.get(Math.floor(x/32)*4096+Math.floor(z/32));if(l)for(const o of l){const dx=x-o.x,dz=z-o.z,u=dx*o.s+dz*o.c,v=dx*o.c-dz*o.s;if(u>=-.6&&u<=o.l+.6&&Math.abs(v)<=o.w/2+.35)return o}return null}
// ---------- Circuitos por vueltas ----------
/** Elige circuito: M.C lleva sus puntos (p), los metros acumulados (s) desde la línea de salida, la longitud (L) y por qué calles va (tr: [metro, calle]). Marca c.ci en las calles por las que pasa. */
export function ponCircuito(i){const d=M.cir?.[i]||M.cir?.[0];if(!d)return M.C=null;i=M.cir.indexOf(d);if(M.C?.i===i)return M.C;const P=[],tr=[];for(const c of M.cam)c.ci=0;for(const q of d.r){const c=M.cam[Math.abs(q)-1],n=c.s.length;c.ci=Math.sign(q);tr.push([P.length,c]);for(let k=0;k<n;k++){const j=q>0?k:n-1-k;if(k==n-1)continue;P.push([c.p[j*2],c.p[j*2+1]])}}
  const s=[0],N=P.length;for(let k=1;k<=N;k++)s.push(s[k-1]+Math.hypot(P[k%N][0]-P[k-1][0],P[k%N][1]-P[k-1][1]));const L=s[N];/* la línea parte un tramo en dos y pasa a ser el metro cero */let a=0;while(s[a+1]<=d.s0)a++;const t=(d.s0-s[a])/(s[a+1]-s[a]||1),A=P[a],B=P[(a+1)%N],p=[[A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t]],S=[0];for(let k=1;k<=N;k++){const j=(a+k)%N;p.push(P[j]);S.push((s[j]-d.s0+L)%L)}p.push(p[0]);S.push(L);
  const T=tr.map(([k,c])=>[(s[k]-d.s0+L)%L,c]).sort((x,y)=>x[0]-y[0]);if(T[0][0]>0)T.unshift([0,T.at(-1)[1]]);return M.C={i,n:d.n,d:d.d,v:d.v,L,p,s:S,tr:T}}
/** Metro del circuito más próximo a un punto. Con s0 solo mira alrededor de donde se iba, para no saltar a la calle de al lado: así nadie gana metros por un atajo. */
export function enCircuito(x,z,s0){const{p,s,L}=M.C;let md=1e18,r=0,X=0,Z=0;for(let k=0;k<p.length-1;k++){if(s0!=null){const m=((s[k]+s[k+1])/2-s0+L*1.5)%L-L/2;if(m<-110||m>150)continue}const ax=p[k][0],az=p[k][1],dx=p[k+1][0]-ax,dz=p[k+1][1]-az,q=dx*dx+dz*dz||1,t=lim(((x-ax)*dx+(z-az)*dz)/q,0,1),ex=x-ax-dx*t,ez=z-az-dz*t,d=ex*ex+ez*ez;if(d<md){md=d;r=s[k]+(s[k+1]-s[k])*t;X=ax+dx*t;Z=az+dz*t}}return{s:r%L,d:Math.sqrt(md),x:X,z:Z}}
/** Punto y rumbo a tantos metros de la línea de salida. */
export function puntoC(m){const{p,s,L}=M.C;m=(m%L+L)%L;let a=0,b=s.length-1;while(b-a>1){const k=(a+b)>>1;s[k]<=m?a=k:b=k}const t=(m-s[a])/(s[b]-s[a]||1),A=p[a],B=p[b];return[A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t,Math.atan2(B[0]-A[0],B[1]-A[1])]}
function rutaC(v,largo){const C=M.C,q=v.sC!=null?{s:v.sC}:enCircuito(v.x,v.z),o=[puntoC(q.s).slice(0,2)],nom=[];let k=0;while(k<C.s.length-1&&C.s[k]<=q.s+.01)k++;const n=C.p.length-1;let vu=0;for(let i=0;i<n*2;i++){if(k>=n){k=0;vu+=C.L;continue}const l=C.s[k]+vu-q.s;if(l>0){o.push(C.p[k]);if(l>=largo)break}k++}for(let u=0;u<2;u++)for(const[m,c]of C.tr){const l=m+u*C.L-q.s;if(l>1&&l<largo)nom.push([l,c])}o.nom=nom;return o}
/** Metros que faltan hasta la meta por carretera; en un circuito, lo que queda de vuelta. */
export function falta(v){if(M.C&&v)return M.C.L-(v.sC??enCircuito(v.x,v.z).s);return v?Math.min(M.dn(v.c.a)+v.s,M.dn(v.c.b)+v.c.L-v.s)+v.d:null}
/** Puntos del camino más corto a la meta desde una posición de carretera. */
export function ruta(v,largo=600){if(!v)return[];if(M.C)return rutaC(v,Math.min(largo,M.C.L*1.2));const o=[[v.x,v.z]];let c=v.c,hacia=M.dn(c.a)+v.s<M.dn(c.b)+c.L-v.s?-1:1,i=hacia<0?v.i:v.i+1,L=0,n=0;const nombres=[];let x=v.x,z=v.z;
  while(L<largo&&n++<400){for(;hacia<0?i>=0:i<c.s.length;i+=hacia){const a=c.p[i*2],b=c.p[i*2+1];L+=Math.hypot(a-x,b-z);o.push([a,b]);x=a;z=b;if(L>=largo)break}if(L>=largo)break;const nd=hacia<0?c.a:c.b;if(nd==M.meta)break;let mj=null,md=1e9;for(const[q,f]of M.sale[nd]){const d=q.L+M.dn(f);if(d<md){md=d;mj=q}}if(!mj||M.dn(nd)<md-.5&&mj==c)break;c=mj;hacia=c.a==nd&&(c.b!=nd)?1:-1;i=hacia>0?1:c.s.length-2;nombres.push([L,c])}o.nom=nombres;return o}
