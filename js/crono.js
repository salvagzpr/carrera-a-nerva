// Contrarreloj: de La Puebla a Nerva, solo contra el reloj. Lo mismo para todos: mismo tráfico, mismas monedas y motores igualados. Se compite en tiempo, en duros y en golpes.
import {M,via,ruta,falta,ponRuta,azar,lim,base,suelo} from './mapa.js';import {COCHES,Fisica,crea,tunBase} from './coche.js';import {Mqtt} from './red.js';import {APP,GUARDA} from './edicion.js';
/** Semilla fija: si se cambia, cambian el tráfico y los duros, y las marcas dejan de ser comparables: subir también TEMA. */
export const SEM=2027,RUTAS=[['Por la Venta del Alto','La corta, con tráfico'],['Por Berrocal','La larga, sin un alma']],SAL='gan';
const TEMA=APP.red+'/v1/crono-1',CAT=['t','m','c'];
/** Medallas: oro, plata y bronce. Tiempo en segundos, parte de los duros de la ruta y golpes. */
export const MED={t:[405,450,510],m:[.9,.7,.45],c:[0,3,8]};
const $=s=>document.querySelector(s),num=(...a)=>a.every(Number.isFinite);
const lee=(k,d)=>{try{return JSON.parse(localStorage.getItem(GUARDA+k))??d}catch{return d}},guarda=(k,v)=>{try{localStorage.setItem(GUARDA+k,JSON.stringify(v))}catch{}};
/** 6:42,3 */
export const reloj3=t=>{const d=Math.round(t*10);return`${Math.floor(d/600)}:${String(Math.floor(d/10)%60).padStart(2,'0')},${d%10}`};
// ---------- Duros ----------
let DU=null;
/** Duros de las dos rutas: filas de cuatro cada tantos metros, rectas, en zigzag o por el borde. tot: cuántos hay en cada ruta. */
function duros(){if(DU)return DU;const r=azar(SEM),L=[],tot=[0,0];for(const k of[0,1]){ponRuta(k);const n=M.sal[SAL],R=ruta(via(M.nod[n*3],M.nod[n*3+1],20),1e6),S=[0];for(let i=1;i<R.length;i++)S.push(S[i-1]+Math.hypot(R[i][0]-R[i-1][0],R[i][1]-R[i-1][1]));const fin=S.at(-1),en=s=>{let a=0,b=S.length-1;while(b-a>1){const m=(a+b)>>1;S[m]<=s?a=m:b=m}const t=(s-S[a])/(S[b]-S[a]||1),A=R[a],B=R[b],l=Math.hypot(B[0]-A[0],B[1]-A[1])||1;return[A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t,(B[0]-A[0])/l,(B[1]-A[1])/l]};
    for(let s=170;s<fin-70;s+=185+r()*110){const tipo=r(),u0=(r()*2-1)*.62,g=r()<.5?1:-1;for(let q=0;q<4;q++){const[x,z,dx,dz]=en(s+q*9),w=via(x,z,8)?.c.w??3.5,u=tipo<.45?u0*w:tipo<.8?(q%2?1:-1)*g*.5*w:g*(w-.55),X=x+dz*u,Z=z-dx*u;let o=L.find(o=>Math.hypot(o.x-X,o.z-Z)<7);if(!o)L.push(o={x:X,z:Z,y:base(X,Z)+.95,n:0,r:0});if(!(o.r&1<<k)){o.r|=1<<k;tot[k]++}}}}ponRuta(0);const m=new Map();for(const o of L){const k=Math.floor(o.x/160)*4096+Math.floor(o.z/160);(m.get(k)||m.set(k,[]).get(k)).push(o)}return DU={m,tot,l:L}}
export const cosas=()=>{const d=duros();for(const o of d.l)o.n=0;return d.m};
export const totales=()=>duros().tot;
// ---------- Recorrido guardado: un punto por segundo, en cuartos de metro, comprimido ----------
const B64=u=>btoa(String.fromCharCode(...u)).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,''),DE64=s=>Uint8Array.from(atob(s.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0));
const pasa=async(u,C,t)=>new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new C(t))).arrayBuffer());
export async function cifra(P){const b=[],mete=v=>{let u=v<0?-v*2-1:v*2;do{b.push(u>127?u&127|128:u);u>>>=7}while(u)};let a=[0,0],v=[0,0];for(const p of P)for(const i of[0,1]){const q=Math.round(p[i]*4),d=q-a[i];mete(d-v[i]);v[i]=d;a[i]=q}const u=new Uint8Array(b);try{const z=await pasa(u,CompressionStream,'deflate-raw');if(z.length<u.length)return'1'+B64(z)}catch{}return'0'+B64(u)}
export async function descifra(s){try{let u=DE64(s.slice(1));if(s[0]=='1')u=await pasa(u,DecompressionStream,'deflate-raw');if(u.length>9000)return null;const P=[],l=[];let n=0,k=0;for(const c of u){n|=(c&127)<<k;k+=7;if(!(c&128)){l.push(n&1?-(n+1)/2:n/2);n=k=0}}let a=[0,0],v=[0,0];for(let i=0;i+1<l.length;i+=2){const p=[];for(const j of[0,1]){v[j]+=l[i+j];a[j]+=v[j];p.push(a[j]/4)}if(!num(...p))return null;P.push(p)}return P.length>60?P:null}catch{return null}}
/** Sitio en el segundo t, con curva entre puntos. */
export function enPunto(P,t){const i=lim(Math.floor(t),0,P.length-2),u=lim(t-i,0,1),q=k=>P[lim(k,0,P.length-1)],A=q(i-1),B=q(i),C=q(i+1),D=q(i+2),f=j=>.5*(2*B[j]+(C[j]-A[j])*u+(2*A[j]-5*B[j]+4*C[j]-D[j])*u*u+(3*B[j]-A[j]-3*C[j]+D[j])*u**3),g=j=>.5*((C[j]-A[j])+2*(2*A[j]-5*B[j]+4*C[j]-D[j])*u+3*(3*B[j]-A[j]-3*C[j]+D[j])*u*u);return[f(0),f(1),g(0),g(1)]}
// ---------- Tabla: marcas propias y las que llegan de los demás ----------
const E=lee('crono',null)||{id:Math.random().toString(36).slice(2,10).padEnd(8,'0'),nom:'',l:{},g:'',o:{}};
const limpiaNom=s=>String(s??'').replace(/[^\p{L}\p{N} ._-]/gu,'').trim().slice(0,14);
const marca=q=>q&&num(q.t,q.m,q.c)&&q.t>=200&&q.t<3600&&q.m>=0&&q.m<=400&&q.c>=0&&q.c<1000&&typeof q.k=='string'&&Object.hasOwn(COCHES,q.k)?{t:Math.round(q.t*10)/10,m:q.m|0,c:q.c|0,r:q.r?1:0,k:q.k,d:lim(q.d|0,0,99999)}:null;
/** Lo que llega de fuera, comprobado: {id, nom, l:{t,m,c}, g} o null. */
function limpia(o){if(!o||typeof o!='object'||!/^[a-z0-9]{8}$/.test(o.id))return null;if(o.x)return{id:o.id,x:1};const l={};for(const c of CAT){const q=marca(o.l?.[c]);if(q)l[c]=q}if(!l.t)return null;return{id:o.id,nom:limpiaNom(o.nom)||'Anónimo',l,g:typeof o.g=='string'&&o.g.length<5000&&/^[01][\w-]*$/.test(o.g)?o.g:''}}
const mejor={t:(a,b)=>a.t<b.t,m:(a,b)=>a.m>b.m||a.m==b.m&&a.t<b.t,c:(a,b)=>a.c<b.c||a.c==b.c&&a.t<b.t};
export const yo=()=>({id:E.id,nom:E.nom,l:E.l,g:E.g});
export const ponNom=s=>{E.nom=limpiaNom(s);graba();clearTimeout(ponNom.t);ponNom.t=setTimeout(()=>sube(true),1500)};
const graba=()=>guarda('crono',E);
/** Junta las marcas de otro con las que ya había suyas; se queda con la mejor de cada cosa. */
function junta(o){if(!o||o.id==E.id)return false;const a=E.o[o.id];if(o.x){E.o[o.id]={id:o.id,x:1};graba();return true}if(a?.x)return false;const n=a?{...a,nom:o.nom,l:{...a.l}}:o;let c=!a||a.nom!=o.nom;if(a)for(const k of CAT)if(o.l[k]&&(!n.l[k]||mejor[k](o.l[k],n.l[k]))){n.l[k]=o.l[k];c=true;if(k=='t')n.g=o.g}if(a&&!n.g&&o.g&&o.l.t.t==n.l.t.t){n.g=o.g;c=true}if(c){E.o[o.id]=n;const q=Object.keys(E.o);if(q.length>120)delete E.o[q[0]];graba()}return c}
const PC=[10,7,5,3,2,1];
/** Clasificación: 't', 'm', 'c' o 'g', la general, con puntos por el puesto en las otras tres. */
export function orden(k){const T=[{...yo(),yo:1,nom:E.nom||'Tú'},...Object.values(E.o).filter(o=>!o.x)];if(k!='g')return T.filter(o=>o.l[k]).sort((a,b)=>mejor[k](a.l[k],b.l[k])?-1:mejor[k](b.l[k],a.l[k])?1:0);const p=new Map();for(const c of CAT)orden(c).forEach((o,i)=>p.set(o.id,(p.get(o.id)||0)+(PC[i]||0)));return T.filter(o=>p.has(o.id)).map(o=>({...o,p:p.get(o.id)})).sort((a,b)=>b.p-a.p||a.l.t.t-b.l.t.t)}
// --- Tabla común, sin servidor propio: cada móvil deja sus marcas, retenidas, en los dos intermediarios de las salas, y repone las que falten de los demás
let red=null,visto=new Set(),cambia=()=>{},tApaga=0;
export function conecta(f){if(f)cambia=f;clearTimeout(tApaga);tApaga=setTimeout(desconecta,45000);if(red)return;visto=new Set();red=(window.__BROKERS||['wss://broker.emqx.io:8084/mqtt','wss://broker.hivemq.com:8884/mqtt']).map(u=>new Mqtt(u,TEMA,s=>{if(s.length>7000)return;let o;try{o=limpia(JSON.parse(s))}catch{}if(!o)return;visto.add(o.id+(o.x?'x':JSON.stringify(o.l)+o.nom));if(junta(o))cambia()},()=>{}));setTimeout(()=>{if(!red)return;sube();for(const o of Object.values(E.o))if(!visto.has(o.id+(o.x?'x':JSON.stringify(o.l)+o.nom)))for(const b of red)b.envia(o.id,JSON.stringify(o),true)},4000)}
export function desconecta(){clearTimeout(tApaga);if(red)for(const b of red)b.cierra();red=null}
/** Deja mis marcas en la tabla común. */
function sube(si){if(!E.l.t)return;if(!red){if(si)conecta();return}const o=limpia(yo());if(!o)return;let bien=false;for(const b of red)if(b.envia(E.id,JSON.stringify(o),true))bien=true;/* aún conectando: se intenta otra vez */clearTimeout(sube.t);if(!bien&&(sube.n=(sube.n||0)+1)<6)sube.t=setTimeout(sube,2500);else sube.n=0}
// ---------- Reto por enlace ----------
export const enlace=(o=yo())=>location.origin+location.pathname+'?mapa=nerva#reto='+B64(new TextEncoder().encode(JSON.stringify({id:o.id,nom:o.nom,l:o.l})))+'.'+o.g;
export function recibeReto(){const h=location.hash;if(!h.startsWith('#reto='))return null;history.replaceState(null,'',location.pathname+location.search);try{const[a,g]=h.slice(6).split('.'),o=limpia({...JSON.parse(new TextDecoder().decode(DE64(a))),g:g||''});if(!o||o.id==E.id)return null;delete E.o[o.id]?.x;junta(o);sombra=o.id;return o}catch{return null}}
/** Lo que se cuenta al retar. */
export const texto=q=>`He llegado a Nerva en ${reloj3(q.t)} ${q.r?'por Berrocal':'por la Venta del Alto'}, con ${q.m} duros y ${q.c==1?'un golpe':q.c?q.c+' golpes':'ni un golpe'}. A ver si me ganas:`;
// ---------- Carrera ----------
let sombra=null,C=null;
export const ponSombra=id=>sombra=sombra==id?null:id;
/** Contra quién se corre: el elegido; si no, el más rápido que tenga recorrido guardado. */
export const rival=()=>{const T=orden('t').filter(o=>o.g);return T.find(o=>o.id==sombra)||T[0]||null};
/** esc: escena. Prepara el recuento y la sombra del rival. */
export async function empieza(esc,r){acaba();const c=C={m:0,c:0,tg:-9,P:[],r,fin:0,s:null};const o=rival();if(!o)return;const P=await descifra(o.g);if(!P||C!=c)return;ponRuta(o.l.t.r);const F=P.map(([x,z])=>{const v=via(x,z,60);return v?falta(v):null});for(let i=1;i<F.length;i++)if(F[i]==null)F[i]=F[i-1];ponRuta(r);const m=await crea(o.l.t.k,tunBase());if(C!=c){m.fuera();return}for(const k in m.mats){const q=m.mats[k];q.transparent=true;q.opacity=k=='vidrio'?.15:.34;q.depthWrite=false}for(const q of[...m.de,...m.pi])q.visible=false;m.g.traverse(q=>{q.castShadow=false});const f=new Fisica(o.l.t.k,tunBase());f.coloca(...P[0],0);esc.add(m.g);c.s={o,P,F,m,f,F0:F.find(v=>v!=null)||1,T:o.l.t.t}}
/** En cada imagen: apunta el recorrido propio y mueve la sombra. */
export function cuadro(t,dt,f){if(!C)return;if(t>=0&&!C.fin)while(C.P.length<=t)C.P.push([f.x,f.z]);const s=C.s;if(!s)return;const T=Math.max(0,t),[x,z,vx,vz]=enPunto(s.P,T),g=s.f;g.x=x;g.z=z;if(Math.hypot(vx,vz)>1)g.yaw=Math.atan2(vx,vz);g.vx=Math.hypot(vx,vz);g.vRue=g.vTras=g.vx/g.e.ru[1];g.y=g.asienta(.5);s.m.g.visible=T<s.T+2&&Math.hypot(x-f.x,z-f.z)>3.2;s.m.pinta(g,dt,0,false)}
/** Segundos de ventaja (en negativo) o de retraso con la sombra, según la parte del camino que lleva cada uno. */
export function dif(t,fa,tot){const s=C?.s;if(!s||t<3||!(tot>0))return null;const p=fa/tot*s.F0,F=s.F;let i=0;while(i<F.length-1&&F[i]>p)i++;return t-(i?i-1+lim((F[i-1]-p)/((F[i-1]-F[i])||1),0,1):0)}
export const cuenta=()=>C;
export const coge=()=>{if(C&&!C.fin)C.m++};
export const golpe=(g,h)=>{if(!C||C.fin||g<3.5||h-C.tg<1.2)return false;C.tg=h;C.c++;return true};
/** Un siniestro total cuenta un golpe más, aparte del que lo causó. */
export const siniestro=()=>{if(C&&!C.fin)C.c++};
/** Cierra la carrera y guarda. Devuelve {q, mejor:{t,m,c}, antes:{t,m,c}, med:{t,m,c}}. */
export async function llega(t,coche){const c=C;if(!c||c.fin)return null;c.fin=t;const q=marca({t,m:c.m,c:c.c,r:c.r,k:coche,d:Math.floor(Date.now()/864e5)});if(!q)return null;const antes={...E.l},me={};for(const k of CAT)if(!E.l[k]||mejor[k](q,E.l[k])){E.l[k]=q;me[k]=1}if(me.t)E.g=await cifra(c.P);graba();sube(true);return c.res={q,mejor:me,antes,med:medallas(q)}}
/** 0 oro, 1 plata, 2 bronce, -1 nada. */
export const medallas=q=>{const t=MED.t.findIndex(v=>q.t<=v),p=q.m/totales()[q.r],m=MED.m.findIndex(v=>p>=v),c=MED.c.findIndex(v=>q.c<=v);return{t,m,c}};
export function acaba(){if(C?.s){C.s.m.fuera()}C=null}
/** Quita mis marcas de aquí y de la tabla común. */
export function borra(){if(red)for(const b of red)b.envia(E.id,JSON.stringify({id:E.id,x:1}),true);E.id=Math.random().toString(36).slice(2,10).padEnd(8,'0');E.l={};E.g='';graba();cambia()}
