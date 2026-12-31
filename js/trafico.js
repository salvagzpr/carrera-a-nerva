// Tráfico igual en todos los móviles sin mandar nada por la red: la posición de cada vehículo depende solo del reloj de la carrera.
// Todos los de un mismo sentido llevan la velocidad que pide el sitio, así que nunca se atraviesan. Si uno te encuentra parado delante, frena y pita solo en tu móvil.
import {M,base,rampa,via,ruta,azar,lim,zona} from './mapa.js';
const PI=Math.PI,LI=[];
/** Prepara las líneas: cada salida hasta Nerva, ida y vuelta. */
function lineas(){for(const s in M.sal){const i=M.sal[s],r=ruta(via(M.nod[i*3],M.nod[i*3+1],20),1e6),n=r.length,S=[0],W=[],V=[];for(let k=1;k<n;k++)S.push(S[k-1]+Math.hypot(r[k][0]-r[k-1][0],r[k][1]-r[k-1][1]));
    for(let k=0;k<n;k++){const v=via(r[k][0],r[k][1],5);W.push(v?v.c.w:3.6);const a=Math.max(0,k-3),b=Math.min(n-1,k+3),h1=Math.atan2(r[k][0]-r[a][0],r[k][1]-r[a][1]),h2=Math.atan2(r[b][0]-r[k][0],r[b][1]-r[k][1]),g=Math.abs(Math.atan2(Math.sin(h2-h1),Math.cos(h2-h1)));let q=zona(...r[k])==5?10:v&&v.c.c<=1?24:18;q=Math.min(q,Math.sqrt(3.4/Math.max(.0004,g/((S[b]-S[a])/2||8))),v?.c.anillo?8:99);V.push(Math.max(5.5,q))}
    for(let p=0;p<2;p++){for(let k=1;k<n;k++)V[k]=Math.min(V[k],Math.sqrt(V[k-1]**2+3*(S[k]-S[k-1])));for(let k=n-2;k>=0;k--)V[k]=Math.min(V[k],Math.sqrt(V[k+1]**2+4*(S[k+1]-S[k])))}
    const Ta=[0];for(let k=1;k<n;k++)Ta.push(Ta[k-1]+(S[k]-S[k-1])*2/(V[k]+V[k-1]));LI.push({r,S,W,V,Ta,T:Ta[n-1],n})}}
export const TIPO={turismo:{l:4.2,w:1.75,h:1.5,m:1300},furgon:{l:5.2,w:1.95,h:2.3,m:2100},camion:{l:10.6,w:2.45,h:3.8,m:9000},bus:{l:10.4,w:2.45,h:3,m:9000},tractor:{l:6.4,w:1.9,h:2.8,m:3500}};
let sem0=null,flota=[],lis=0;export const cerca=[];
export function empieza(sem){if(!LI.length)lineas();if(!LI.length)sem=null;sem0=sem;flota=[];const r=azar(sem^0x5a5a);LI.forEach((L,j)=>{for(const s of[1,-1]){let t=r()*30;while(t<L.T){const q=r();flota.push({j,s,t0:t,tipo:q<.62?'turismo':q<.8?'furgon':q<.93?'camion':'bus',col:2+(r()*10|0),ret:0,g:0,pita:0,id:flota.length});t+=22+r()*46}
    // tractores, despacio y medio en el arcén
    for(let k=0;k<2;k++)flota.push({j,s,t0:r()*L.T,tipo:'tractor',col:r()<.5?2:6,ret:0,g:0,lento:.36,id:flota.length})}});cerca.length=0}
/** Lugar de un vehículo en el segundo t. */
function donde(o,t,q){const L=LI[o.j];let u=((o.t0+(t-o.ret)*(o.lento||1))%L.T+L.T)%L.T;if(o.s<0)u=L.T-u;let a=0,b=L.n-1;while(b-a>1){const m=(a+b)>>1;L.Ta[m]<=u?a=m:b=m}const k=(u-L.Ta[a])/(L.Ta[b]-L.Ta[a]||1),A=L.r[a],B=L.r[b],hx=B[0]-A[0],hz=B[1]-A[1],l=Math.hypot(hx,hz)||1,dx=hx/l*o.s,dz=hz/l*o.s,w=L.W[a]+(L.W[b]-L.W[a])*k,of=o.lento?w+.15:w>4.9?w*.62:w*.52;q.x=A[0]+hx*k-dz*of;q.z=A[1]+hz*k+dx*of;q.yaw=Math.atan2(dx,dz);q.v=(L.V[a]+(L.V[b]-L.V[a])*k)*(o.lento||1);q.fin=Math.min(L.S[a],L.S[L.n-1]-L.S[a])<170;return q}
const Q={};
/** Actualiza los que están a la vista de los focos [[x,z],...]. mio: coche del jugador, o null en la televisión. */
export function mueve(t,dt,fs,mio,suena){if(sem0==null)return;t=Math.max(0,t);if((lis-=dt)<0){lis=.3;cerca.length=0;for(const o of flota){donde(o,t,Q);if(Q.fin||t<8&&Q.fin)continue;if(fs.some(([x,z])=>Math.abs(Q.x-x)<430&&Math.abs(Q.z-z)<430)){if(!o.ve){o.ve=1;o.yaw=Q.yaw;o.y=null}cerca.push(o)}else o.ve=0}}
  for(const o of cerca){donde(o,t,o.q??={});const q=o.q;let fre=false;o.toca=Math.max(0,(o.toca||0)-dt);
    if(mio){const dx=mio.x-q.x,dz=mio.z-q.z,s=Math.sin(q.yaw),c=Math.cos(q.yaw),al=dx*s+dz*c,la=dx*c-dz*s,d=Math.hypot(dx,dz);if(d<60){const mv=(Math.sin(mio.yaw)*s+Math.cos(mio.yaw)*c)*mio.vx,L=TIPO[o.tipo].l/2+2.4,rs=Math.abs(Math.sin(mio.yaw-q.yaw)),rc=Math.abs(Math.cos(mio.yaw-q.yaw)),K=mio.e.caja,/* lo que ocupa el coche visto desde este vehículo: cruzado ocupa mucho más */an=TIPO[o.tipo].w/2+(rs*K[1]+rc*K[0])/2+.12;if(o.toca>0||al>0&&al<L+4+q.v*.7&&Math.abs(la)<an&&mv<q.v-(al<L+2.5?.2:1.5)){fre=true;if(!o.pita&&al<L+9&&!o.toca){o.pita=1;suena?.('pita',d)}}else if(al<-20)o.pita=0;
        // soplido al cruzarse
        const lado=al>0;if(o.lado!=null&&o.lado!=lado&&Math.abs(la)<9&&Math.abs(mio.vx*(Math.sin(mio.yaw)*s+Math.cos(mio.yaw)*c)-q.v)>12){suena?.('cruce',d,Math.abs(mio.vx)+q.v);if(Math.abs(la)<TIPO[o.tipo].w/2+1.75&&!o.toca&&Math.abs(mio.vx)>19)suena?.('roce',d)}o.lado=lado}else o.lado=null;
      // si os quedáis morro con morro, desaparece hasta que te alejes: nadie se queda encerrado
      if(d<9&&Math.abs(mio.vx)<3&&o.fr>.6){if((o.harto=(o.harto||0)+dt)>2)o.fan=1}else if(d>45){o.harto=0;o.fan=0}}
    // el parón local se recupera después poco a poco, sin que se note
    o.fr=lim((o.fr||0)+(fre?4.5:-1.6)*dt,0,1);o.ret+=o.fr*dt*(o.lento||1);if(!fre&&o.ret>0&&o.fr==0)o.ret=Math.max(0,o.ret-dt*.22);
    o.x=q.x;o.z=q.z;const y=base(q.x,q.z)+rampa(q.x,q.z);o.y=o.y==null?y:o.y+(y-o.y)*Math.min(1,dt*12);const g=Math.atan2(Math.sin(q.yaw-o.yaw),Math.cos(q.yaw-o.yaw));o.yaw+=g*Math.min(1,dt*7);const l=TIPO[o.tipo].l*.32,s=Math.sin(o.yaw),c=Math.cos(o.yaw);o.pit=Math.atan2(base(q.x-s*l,q.z-c*l)-base(q.x+s*l,q.z+c*l),2*l);o.vx=q.v*(1-o.fr);o.frena=fre}}
/** Vehículos con la forma que entiende Fisica.choca. */
export function solidos(f){const l=[];for(const o of cerca){if(o.x==null||o.fan||Math.abs(o.x-f.x)>16||Math.abs(o.z-f.z)>16)continue;const t=TIPO[o.tipo],n=t.l>7?[-t.l/2+2.2,0,t.l/2-2.2]:[0];for(const u of n)l.push({x:o.x+Math.sin(o.yaw)*u,z:o.z+Math.cos(o.yaw)*u,y:o.y,yaw:o.yaw,vx:o.vx||0,e:{caja:[t.w,Math.min(4.4,t.l),t.h],m:t.m},tr:o})}return l}
/** Desvío lateral que pide el tráfico de delante, para los pilotos automáticos: -1 a 1. */
export function esquiva(f){const s=Math.sin(f.yaw),c=Math.cos(f.yaw);let q=0;for(const o of cerca){if(o.x==null||o.fan)continue;const dx=o.x-f.x,dz=o.z-f.z,al=dx*s+dz*c;if(al<-3||al>34)continue;const la=dx*c-dz*s,m=TIPO[o.tipo].w/2+f.e.caja[0]/2+.75;if(Math.abs(la)<m)q-=(la>=0?1:-1)*(m-Math.abs(la))*(1.1-al/40)}return lim(q,-1.6,1.6)}
export const golpeado=o=>{o.toca=4.5;o.fr=1};
// ---------- Persecución ----------
/** Patrulla que sigue la estela del jugador. Cada móvil lleva la suya y manda a los demás dónde está. */
export class Patrulla{constructor(x,z,yaw){Object.assign(this,{x,z,yaw,y:base(x,z),v:0,t:0,pillo:0,est:[],d:0,lejos:0,k:0})}
  paso(dt,f){this.t+=dt;const u=this.est.at(-1);if(!u||Math.hypot(u[0]-f.x,u[1]-f.z)>2.2)this.est.push([f.x,f.z]);const d=this.d=Math.hypot(f.x-this.x,f.z-this.z),vj=Math.hypot(f.vx,f.vy);
    // corre algo más que tú si está lejos; de cerca se queda a tu cola hasta que aflojes
    const ob=d>70?Math.max(24,vj*1.16+3):d>16?vj*1.05+1.6:d>8.5?vj+.4:Math.max(0,vj-1.5);this.v+=lim(lim(ob,0,41)-this.v,-13*dt,(this.t<2?4:8.5)*dt);let L=this.v*dt;while(L>0&&this.est.length){const[a,b]=this.est[0],dx=a-this.x,dz=b-this.z,q=Math.hypot(dx,dz);if(q<=L){this.x=a;this.z=b;this.est.shift();L-=q}else{this.x+=dx/q*L;this.z+=dz/q*L;const g=Math.atan2(dx,dz);this.yaw+=Math.atan2(Math.sin(g-this.yaw),Math.cos(g-this.yaw))*Math.min(1,dt*7);L=0}}
    const y=base(this.x,this.z);this.y+=(y-this.y)*Math.min(1,dt*12);this.lejos=d>230?this.lejos+dt:0;this.pillo=d<11&&vj<9?this.pillo+dt:Math.max(0,this.pillo-dt*.7);return this.pillo>1.6?'multa':this.lejos>1.2||this.t>50?'libre':null}}
