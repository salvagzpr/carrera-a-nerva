// El mapa: carreteras reales de OpenStreetMap a escala reducida, relieve y consultas rápidas (altura, carretera más próxima, distancia a la meta).
export const M={};
const CEL=48;                         // lado de la casilla para buscar carreteras
export const azar=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
export const mezcla=(...n)=>{let h=2166136261;for(const v of n)h=Math.imul(h^(v|0),16777619)^(h>>>13);return h|0};
export const lim=(v,a,b)=>v<a?a:v>b?b:v,suave=(a,b,v)=>{v=lim((v-a)/(b-a),0,1);return v*v*(3-2*v)};
export async function carga(avisa=()=>{}){
  const [j,b]=await Promise.all([fetch('datos/mapa.json?v=1').then(r=>r.json()),fetch('datos/suelo.bin?v=1').then(r=>r.arrayBuffer())]);avisa(.5);
  const n=j.gx*j.gz;Object.assign(M,j,{H:new Int16Array(b,0,n),Z:new Uint8Array(b,2*n,n)});
  // Caminos: puntos cada 5 m como mucho, con longitud acumulada
  M.cam=j.cam.map(([c,w,nom,ref,fl,a,b,m,f],id)=>{const p=[f[0]/10,f[1]/10];let x=f[0],z=f[1],X=p[0],Z=p[1];for(let i=2;i<f.length;i+=2){x+=f[i];z+=f[i+1];const nx=x/10,nz=z/10,k=Math.max(1,Math.ceil(Math.hypot(nx-X,nz-Z)/5.5));for(let q=1;q<=k;q++)p.push(X+(nx-X)*q/k,Z+(nz-Z)*q/k);X=nx;Z=nz}
    const s=[0];for(let i=2;i<p.length;i+=2)s.push(s.at(-1)+Math.hypot(p[i]-p[i-2],p[i+1]-p[i-1]));return{id,c,w,nom:j.nom[nom],ref:j.nom[ref],anillo:!!(fl&1),uno:!!(fl&2),enlace:!!(fl&8),a,b,m,p:Float32Array.from(p),s,L:s.at(-1)}});
  M.grado=new Uint8Array(j.nod.length/3);M.sale=Array.from(M.grado,()=>[]);for(const c of M.cam){M.grado[c.a]++;M.grado[c.b]++;M.sale[c.a].push([c,c.b]);M.sale[c.b].push([c,c.a])}
  M.dn=i=>M.nod[i*3+2];M.reja=new Map();
  for(const c of M.cam)for(let i=0;i<c.s.length-1;i++){const x0=c.p[i*2],z0=c.p[i*2+1],x1=c.p[i*2+2],z1=c.p[i*2+3],m=6;for(let a=Math.floor((Math.min(x0,x1)-m)/CEL);a<=Math.floor((Math.max(x0,x1)+m)/CEL);a++)for(let b=Math.floor((Math.min(z0,z1)-m)/CEL);b<=Math.floor((Math.max(z0,z1)+m)/CEL);b++){const k=a*4096+b;let l=M.reja.get(k);if(!l)M.reja.set(k,l=[]);l.push(c,i)}}
  // Casas: rectángulos con los que se puede chocar
  M.casas=[];M.rcas=new Map();const h=j.casas;for(let i=0;i<h.length;i+=7){const o={x:h[i]/10,z:h[i+1]/10,a:h[i+2]/1000,w:h[i+3]/10,d:h[i+4]/10,f:h[i+5],s:h[i+6]};M.casas.push(o);tapa(o)}
  avisa(1);return M}
/** Registra un obstáculo rectangular. */
export function tapa(o){o.c=Math.cos(o.a);o.n=Math.sin(o.a);const r=Math.hypot(o.w,o.d)/2+3;for(let a=Math.floor((o.x-r)/32);a<=Math.floor((o.x+r)/32);a++)for(let b=Math.floor((o.z-r)/32);b<=Math.floor((o.z+r)/32);b++){const k=a*4096+b;let l=M.rcas.get(k);if(!l)M.rcas.set(k,l=[]);l.push(o)}}
export const casasCerca=(x,z)=>M.rcas.get(Math.floor(x/32)*4096+Math.floor(z/32))||[];
/** Relieve suave (spline cuadrática sobre la rejilla de 24 m). */
export function base(x,z){const u=(x-M.lo[0])/M.ce,v=(z-M.lo[1])/M.ce,i=lim(Math.round(u),1,M.gx-2),j=lim(Math.round(v),1,M.gz-2),a=lim(u-i,-.5,.5),b=lim(v-j,-.5,.5),x0=.5*(.5-a)**2,x1=.75-a*a,x2=.5*(.5+a)**2,z0=.5*(.5-b)**2,z1=.75-b*b,z2=.5*(.5+b)**2,H=M.H,g=M.gx,q=(j-1)*g+i,f=k=>x0*H[k-1]+x1*H[k]+x2*H[k+1];return(z0*f(q)+z1*f(q+g)+z2*f(q+2*g))/50}
export const zona=(x,z)=>M.Z[lim(Math.round((z-M.lo[1])/M.ce),0,M.gz-1)*M.gx+lim(Math.round((x-M.lo[0])/M.ce),0,M.gx-1)];
const sen=Math.sin;const ruido=(x,z)=>sen(x*.031+1.3*sen(z*.017))*sen(z*.029+1.7*sen(x*.013))+.5*sen(x*.083+z*.041)*sen(z*.077-x*.029);
const AMP=[1.2,2.2,4.2,5.5,4.5,0,0,0,.2];
/** Carretera más próxima. R: radio de búsqueda. Devuelve {c,i,t,d,x,z} o null; d es la distancia al eje. */
export function via(x,z,R=60,vale){let m=R*R,r=null,k=Math.ceil(R/CEL);const a0=Math.floor(x/CEL),b0=Math.floor(z/CEL);if(R<=6)k=0;for(let a=a0-k;a<=a0+k;a++)for(let b=b0-k;b<=b0+k;b++){const l=M.reja.get(a*4096+b);if(!l)continue;for(let q=0;q<l.length;q+=2){const c=l[q],i=l[q+1],p=c.p;if(vale&&!vale(c))continue;const ax=p[i*2],az=p[i*2+1],dx=p[i*2+2]-ax,dz=p[i*2+3]-az;let t=((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz||1);t=t<0?0:t>1?1:t;const ex=x-ax-dx*t,ez=z-az-dz*t,d=ex*ex+ez*ez;if(d<m){m=d;r=r||{};r.c=c;r.i=i;r.t=t}}}
  if(r){const p=r.c.p,i=r.i;r.d=Math.sqrt(m);r.x=p[i*2]+(p[i*2+2]-p[i*2])*r.t;r.z=p[i*2+1]+(p[i*2+3]-p[i*2+1])*r.t;r.s=r.c.s[i]+(r.c.s[i+1]-r.c.s[i])*r.t;r.a=Math.atan2(p[i*2+3]-p[i*2+1],p[i*2+2]-p[i*2])}return r}
/** Distancia al borde del asfalto más próximo (negativa dentro). */
export function borde(x,z,R=60){let m=R;const k=R<=6?0:Math.ceil(R/CEL),a0=Math.floor(x/CEL),b0=Math.floor(z/CEL);for(let a=a0-k;a<=a0+k;a++)for(let b=b0-k;b<=b0+k;b++){const l=M.reja.get(a*4096+b);if(!l)continue;for(let q=0;q<l.length;q+=2){const c=l[q],i=l[q+1],p=c.p,ax=p[i*2],az=p[i*2+1],dx=p[i*2+2]-ax,dz=p[i*2+3]-az;let t=((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz||1);t=t<0?0:t>1?1:t;const d=Math.hypot(x-ax-dx*t,z-az-dz*t)-c.w;if(d<m)m=d}}return m}
/** Altura del terreno, con lomas lejos de la carretera. bd: distancia al borde, si ya se conoce. */
export function alto(x,z,bd){const h=base(x,z),A=AMP[zona(x,z)];if(!A)return h;bd??=borde(x,z);if(bd<10)return h;return h+A*(ruido(x,z)+.35)*suave(10,60,bd)}
/** Metros que faltan hasta la meta por carretera. */
export function falta(v){return v?Math.min(M.dn(v.c.a)+v.s,M.dn(v.c.b)+v.c.L-v.s)+v.d:null}
/** Puntos del camino más corto a la meta desde una posición de carretera. */
export function ruta(v,largo=600){if(!v)return[];const o=[[v.x,v.z]];let c=v.c,hacia=M.dn(c.a)+v.s<M.dn(c.b)+c.L-v.s?-1:1,i=hacia<0?v.i:v.i+1,L=0,n=0;const nombres=[];let x=v.x,z=v.z;
  while(L<largo&&n++<400){for(;hacia<0?i>=0:i<c.s.length;i+=hacia){const a=c.p[i*2],b=c.p[i*2+1];L+=Math.hypot(a-x,b-z);o.push([a,b]);x=a;z=b;if(L>=largo)break}if(L>=largo)break;const nd=hacia<0?c.a:c.b;if(nd==M.meta)break;let mj=null,md=1e9;for(const[q,f]of M.sale[nd]){const d=q.L+M.dn(f);if(d<md){md=d;mj=q}}if(!mj||M.dn(nd)<md-.5&&mj==c)break;c=mj;hacia=c.a==nd&&(c.b!=nd)?1:-1;i=hacia>0?1:c.s.length-2;nombres.push([L,c])}o.nom=nombres;return o}
