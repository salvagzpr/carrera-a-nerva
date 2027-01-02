// Policía y ladrones: zona de juego, sitios de salida, cuándo se pilla a alguien y por dónde van los coches de la máquina. Sin pantalla, para probarlo con Node (pruebas/caza.mjs).
import {M,via,lim,azar,dentro,casasCerca} from './mapa.js';import {APP} from './edicion.js';
/** Segundos que dura, segundos para volver a la zona y ventaja de velocidad de la policía. */
export const DURA=180,VUELVE=8,VENTAJA=1.1;
/** Para pillar hay que aguantar pegado: metros entre los dos coches, segundos seguidos y segundos que tarda en vaciarse la barra al escaparse. */
export const PEGADO=5.5,AGUANTA=3.5,VACIA=4.5;
let Z,R;
/** El casco de Nerva o el del pueblo (js/edicion.js). Fuera de aquí, la persecución sería una recta sin fin. */
export const zona=()=>Z??=APP.zona?APP.zona:{x:M.cen[0][0],z:M.cen[0][1],r:470,n:'Nerva'};
/** Metros que alguien se ha salido; negativo, dentro. */
export const fuera=(x,z)=>{const o=zona();return Math.hypot(x-o.x,z-o.z)-o.r};
/** ¿Cabe aquí un coche? r: lo que tiene que haber libre alrededor. */
const despeja=(x,z,r)=>!dentro(x,z)&&!casasCerca(x,z).some(o=>{const dx=x-o.x,dz=z-o.z;return!o.roto&&Math.abs(dx*o.c+dz*o.n)<o.w/2+r&&Math.abs(-dx*o.n+dz*o.c)<o.d/2+r});
/** Hay cuatro calles de Nerva que un edificio corta: por ahí no se pasa. */
const abierta=c=>{for(let i=1;i<c.s.length;i++){const n=Math.ceil((c.s[i]-c.s[i-1])/1.2);for(let k=0;k<n;k++){const m=c.s[i-1]+(c.s[i]-c.s[i-1])*k/n,t=k/n;if(m>1&&m<c.L-1&&!despeja(c.p[i*2-2]+(c.p[i*2]-c.p[i*2-2])*t,c.p[i*2-1]+(c.p[i*2+1]-c.p[i*2-1])*t,.95))return false}}return true};
/** Calles de la zona unidas entre sí, sin caminos de tierra. */
export function red(){if(R)return R;const o=zona(),en=i=>Math.hypot(M.nod[i*3]-o.x,M.nod[i*3+1]-o.z)<o.r-12,l=M.cam.filter(c=>!c.tierra&&c.w>=2.3&&en(c.a)&&en(c.b)&&abierta(c)),sale=new Map();for(const c of l)for(const[n,m]of[[c.a,c.b],[c.b,c.a]])(sale.get(n)||sale.set(n,[]).get(n)).push([c,m]);
  let mj=new Set();const vis=new Set();for(const n of sale.keys()){if(vis.has(n))continue;const g=new Set([n]),q=[n];vis.add(n);while(q.length)for(const[,m]of sale.get(q.pop()))if(!vis.has(m)){vis.add(m);g.add(m);q.push(m)}if(g.size>mj.size)mj=g}
  return R={sale,nod:mj,cam:new Set(l.filter(c=>mj.has(c.a)))}}
const enRed=(x,z,r=90)=>{const g=red().cam;return via(x,z,r,c=>g.has(c))||via(x,z,400,c=>g.has(c))};
/** Metros por calle desde un punto a cada cruce. yaw: dar la vuelta cuesta. vale(nodo, metros): por dónde se puede pasar. */
export function lejos(v,yaw,vale){const d=new Map(),de=new Map(),{sale}=red(),h=[];const mete=(n,m,c,p)=>{if(m>=(d.get(n)??1e9)||vale&&!vale(n,m))return;d.set(n,m);de.set(n,[c,p]);let i=h.length;h.push([m,n]);while(i){const k=(i-1)>>1;if(h[k][0]<=h[i][0])break;[h[k],h[i]]=[h[i],h[k]];i=k}};
  const k=yaw==null?0:Math.cos(yaw-Math.PI/2+v.a);mete(v.c.a,v.s+(k>0?45*k:0),v.c,-1);mete(v.c.b,v.c.L-v.s+(k<0?-45*k:0),v.c,-1);
  while(h.length){const[m,n]=h[0],u=h.pop();if(h.length){h[0]=u;let i=0;for(;;){let j=i*2+1;if(j>=h.length)break;if(j+1<h.length&&h[j+1][0]<h[j][0])j++;if(h[i][0]<=h[j][0])break;[h[i],h[j]]=[h[j],h[i]];i=j}}if(m>d.get(n))continue;for(const[c,q]of sale.get(n)||[])mete(q,m+c.L,c,n)}return{d,de,v}}
/** Puntos del camino hasta un cruce. */
function camino(D,n){const l=[];for(let k=n;k!=-1;){const[c,p]=D.de.get(k);l.push([c,k]);k=p}l.reverse();const o=[[D.v.x,D.v.z]];l.forEach(([c,k],j)=>{const ad=c.b==k&&(c.a!=k||j>0&&l[j-1][1]==c.a),N=c.s.length;if(ad)for(let i=j?1:D.v.i+1;i<N;i++)o.push([c.p[i*2],c.p[i*2+1]]);else for(let i=j?N-2:D.v.i;i>=0;i--)o.push([c.p[i*2],c.p[i*2+1]])});return o}
const hasta=(D,v)=>D.v.c==v.c?Math.abs(D.v.s-v.s):Math.min((D.d.get(v.c.a)??1e9)+v.s,(D.d.get(v.c.b)??1e9)+v.c.L-v.s);
/** Camino de la policía de la máquina hacia el que tenga más cerca. l: coches que huyen. Cambia de presa solo si otra queda bastante más a mano. */
export function persigue(p,l){const f=p.f;if(!l.length)return[];const D=lejos(enRed(f.x,f.z),f.yaw);let mj=null,md=1e9;for(const q of l){const v=enRed(q.x,q.z),m=Math.max(hasta(D,v),Math.hypot(q.x-f.x,q.z-f.z))*(q==p.presa?.65:1);if(m<md){md=m;mj=[q,v]}}p.presa=mj[0];const[q,v]=mj,X=q.x+Math.sin(q.yaw)*q.vx*.3,Z=q.z+Math.cos(q.yaw)*q.vx*.3,e=Math.hypot(X-f.x,Z-f.z)||1;
  /* a la vista: derecho a por él */if(e<26||D.v.c==v.c)return[[f.x,f.z],[X,Z],[X+(X-f.x)/e*14,Z+(Z-f.z)/e*14]];
  const da=(D.d.get(v.c.a)??1e9)+v.s,db=(D.d.get(v.c.b)??1e9)+v.c.L-v.s,o=camino(D,da<db?v.c.a:v.c.b);if(da<db)for(let i=1;i<=v.i;i++)o.push([v.c.p[i*2],v.c.p[i*2+1]]);else for(let i=v.c.s.length-2;i>v.i;i--)o.push([v.c.p[i*2],v.c.p[i*2+1]]);o.push([v.x,v.z],[X,Z]);return o}
/** Camino de quien huye: el cruce más alejado de la policía al que se llega antes que ella. Mantiene el plan mientras valga. */
export function huye(p,po){const f=p.f,v=enRed(f.x,f.z),P=lejos(enRed(po.x,po.z),null).d,g=x=>P.get(x)??900;let D=lejos(v,f.yaw,(n,m)=>m<620&&m<g(n)-9);if(!D.d.size)D=lejos(v,f.yaw);p.gus??=Math.random()*9;
  let mj=null,mv=-1e9;for(const[n,m]of D.d){if(m<45)continue;const s=red().sale.get(n)||[];let w=Math.min(g(n),640)-m*.42-(s.length<2?420:s.length<3?60:0)+Math.sin(n*12.9+p.gus)*55+(n==p.plan?90:0);if(w>mv){mv=w;mj=n}}if(mj==null)for(const[n]of D.d)if(mj==null||g(n)>g(mj))mj=n;p.plan=mj;return mj==null?[]:camino(D,mj)}
/** Cómo va la barra de uno que huye después de dt segundos. Pegado se llena; dándole, algo más deprisa; si se aleja, se vacía poco a poco. */
export function aprieta(q,po,f,dt){const d=Math.hypot(po.x-f.x,po.z-f.z)-(po.e.caja[1]+f.e.caja[1])/2;if(d<PEGADO&&Math.abs((po.y||0)-(f.y||0))<4)return Math.min(1,q+dt/AGUANTA*(toca(po,f)?1.35:1));return Math.max(0,q-dt/VACIA)}
/** ¿Toca el coche a al b? Cuenta lo que ocupa cada uno según cómo esté girado, con un palmo de margen: en línea, las posiciones llegan con un pelín de retraso. */
export function toca(a,b){const dx=b.x-a.x,dz=b.z-a.z;if(Math.abs(dx)+Math.abs(dz)>14||Math.abs((b.y||0)-(a.y||0))>3)return false;const s=Math.sin(b.yaw),c=Math.cos(b.yaw),S=Math.abs(Math.sin(a.yaw-b.yaw)),K=Math.abs(Math.cos(a.yaw-b.yaw)),A=a.e.caja,B=b.e.caja;return Math.abs(dx*s+dz*c)<(B[1]+A[1]*K+A[0]*S)/2+.7&&Math.abs(dx*c-dz*s)<(B[0]+A[0]*K+A[1]*S)/2+.45}
/** Sitios de salida: el primero, la policía; los demás, por las calles de alrededor, mirando hacia donde se escapa. Con la misma semilla salen iguales en todos los móviles. */
export function sitios(sem,n){const r=azar(sem^0x5ca1e),o=zona(),l=[];for(const c of[...red().cam].sort((a,b)=>a.id-b.id)){if(c.L<24||c.w<2.7||c.anillo)continue;let i=1;while(i<c.s.length-1&&c.s[i]<c.L/2)i++;const x=(c.p[i*2]+c.p[i*2-2])/2,z=(c.p[i*2+1]+c.p[i*2-1])/2;if(despeja(x,z,2.3))l.push({x,z,c,s:(c.s[i]+c.s[i-1])/2,a:Math.atan2(c.p[i*2]-c.p[i*2-2],c.p[i*2+1]-c.p[i*2-1])})}
  for(let i=l.length-1;i>0;i--){const j=r()*(i+1)|0;[l[i],l[j]]=[l[j],l[i]]}const q=l.find(p=>Math.hypot(p.x-o.x,p.z-o.z)<o.r*.5)||l[0],D=lejos(enRed(q.x,q.z),null),res=[[q.x,q.z,q.a]];
  for(const[mn,mx,en]of[[150,290,75],[120,380,45],[100,900,18]])for(const p of l){if(res.length>=n)return res;const da=D.d.get(p.c.a)??1e9,db=D.d.get(p.c.b)??1e9,m=Math.min(da+p.s,db+p.c.L-p.s);if(p==q||m<mn||m>mx||Math.hypot(p.x-q.x,p.z-q.z)<mn*.6||res.some(([x,z])=>Math.hypot(p.x-x,p.z-z)<en))continue;res.push([p.x,p.z,da<db?p.a:p.a+Math.PI])}return res}
