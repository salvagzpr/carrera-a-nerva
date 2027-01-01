// Cuánto se aparta lo que ve un móvil de dónde está de verdad el otro coche: antes (retraso fijo) y ahora (adelantado al presente).
import {Lejano,Reloj,Mide} from '../js/rival.js';
let sem=7;const az=()=>{sem=(sem*16807)%2147483647;return sem/2147483647};let mal=0;const ok=(c,t)=>{console.log(c?'bien ':'MAL  ',t);mal+=!c};
// coche que acelera, frena y toma curvas de hasta 1 g
const coche=()=>{let x=0,z=0,a=0,v=20,w=0;return(t,dt)=>{const q=Math.sin(t*.9)+Math.sin(t*.37+1),fr=Math.sin(t*.53)<-.6?-8:Math.sin(t*.53)>0?3:0;v=Math.min(45,Math.max(5,v+fr*dt));w+=((9/v)*Math.max(-1,Math.min(1,q))-w)*Math.min(1,dt*8);a+=w*dt;x+=Math.sin(a)*v*dt;z+=Math.cos(a)*v*dt;return{x,z,yaw:a,w,v}}};
for(const[nom,lat,baile,hz]of[['wifi directo',.006,.006,30],['por internet, medido en casa de Salvador',.029,.006,15],['datos móviles flojos',.09,.05,15]]){
  const f=coche(),m=new Mide(),L=new Lejano(),R=new Reloj(),dif=(az()-.5)*9e5,cola=[],buf=[];let tp=0,ea=[],en=[],esp=.13,df=null;
  for(let i=0;i<8;i++){const ida=lat+az()*baile,vu=lat+az()*baile,h=i*600;R.mide(h,h+ida*1000+dif,h+(ida+vu)*1000)}
  for(let t=0;t<60;t+=1/60){const o=f(t,1/60);m.sigue(o.x,o.z,1/60);if(t>=tp){tp=t+1/hz;if(az()>.02)cola.push({en:t+lat+az()*baile,ts:t*1000+dif,...o,X:m.X,Z:m.Z,aX:m.aX,aZ:m.aZ})}
    for(let i=0;i<cola.length;i++)if(cola[i].en<=t){const q=cola.splice(i--,1)[0];L.recibe({...q,t:(q.ts-R.d)/1000},t);/* antes */const d=t-(q.ts-dif)/1000;df=df==null?d:Math.min(df+.0006,d);buf.push({...q,t:(q.ts-dif)/1000});if(buf.length>24)buf.shift()}
    if(t<2)continue;const a=L.en(t);en.push(Math.hypot(a.x-o.x,a.z-o.z));const T=t-df-Math.max(.055,1/hz+.012+baile*.5);let i=buf.length-1;while(i>0&&buf[i].t>T)i--;const A=buf[i],B=buf[i+1]||A,k=B==A?0:Math.max(0,Math.min(1,(T-A.t)/(B.t-A.t)));ea.push(Math.hypot(A.x+(B.x-A.x)*k-o.x,A.z+(B.z-A.z)*k-o.z))}
  const p=(l,q)=>{l=[...l].sort((a,b)=>a-b);return l[l.length*q|0].toFixed(2)};console.log(`${nom}: antes ${p(ea,.5)} m (9 de cada 10, menos de ${p(ea,.9)}); ahora ${p(en,.5)} m (menos de ${p(en,.9)})`);
  ok(+p(en,.9)<(lat>.05?1.2:.35),'los dos ven el coche en el mismo sitio')}
process.exit(mal)
