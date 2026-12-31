// Cámaras de retransmisión, cinta para la repetición y persecución por coche para la pantalla partida.
import * as T from '../vendor/three.min.js';import {M,via,ruta,alto,base,lim,casasCerca} from './mapa.js';
const V=new T.Vector3(),PI=Math.PI;
const libre=(x,z)=>!casasCerca(x,z).some(o=>{const dx=x-o.x,dz=z-o.z;return Math.abs(dx*o.c+dz*o.n)<o.w/2+1.2&&Math.abs(-dx*o.n+dz*o.c)<o.d/2+1.2});
/** Realizador: elige planos de carretera, helicóptero, rueda, morro o lateral, y sabe cuándo cortar. */
export class Realizador{constructor(){this.t=0;this.tipo=null;this.p=new T.Vector3();this.m=new T.Vector3();this.n=0}
  corta(f,tipo){this.t=0;this.n++;const L=tipo?[tipo]:['poste','heli','poste','rueda','poste','morro','lateral'];this.tipo=L[this.n%L.length];this.lado=Math.random()<.5?1:-1;this.dur=this.tipo=='poste'?9:4.5+Math.random()*2.5;this.dura=0;
    if(this.tipo=='poste'){const v=via(f.x,f.z,60),r=v?ruta(v,42+Math.abs(f.vx)*2.1):[];const q=r.at(-1),a=r.at(-2);if(!q||!a||r.length<4){this.tipo='heli'}else{const h=Math.atan2(q[0]-a[0],q[1]-a[1]);let ok=false;for(const l of[this.lado,-this.lado]){const d=(via(q[0],q[1],9)?.c.w||4)+2.4,x=q[0]+Math.cos(h)*l*d,z=q[1]-Math.sin(h)*l*d;if(libre(x,z)){this.p.set(x,alto(x,z)+[.7,1.7,4.2][this.n%3],z);ok=true;break}}if(!ok)this.tipo='heli'}}
    this.m.set(f.x,f.y+.8,f.z);this.fresco=true}
  /** Coloca la cámara para seguir a f. Devuelve el campo de visión. */
  pon(cam,f,dt){this.t+=dt;const s=Math.sin(f.yaw),c=Math.cos(f.yaw),D=Math.hypot(this.p.x-f.x,this.p.z-f.z);if(!this.tipo||this.t>this.dur||this.tipo=='poste'&&(this.t>1&&D>75&&(f.x-this.p.x)*s+(f.z-this.p.z)*c>0||D>230))this.corta(f);
    const t=this.t,l=this.lado,k=this.fresco?1:Math.min(1,dt*10);let fov=46;const p=V;if(this.tipo=='poste'){p.copy(this.p);fov=lim(2*Math.atan(3.6/Math.max(4,D))*180/PI,9,64)}
    else if(this.tipo=='heli'){const a=f.yaw+PI+l*(.7+t*.13);p.set(f.x+Math.sin(a)*19,f.y+11,f.z+Math.cos(a)*19);const g=alto(p.x,p.z)+3;if(p.y<g)p.y=g;fov=42}
    else if(this.tipo=='rueda'){p.set(f.x-s*3.4+c*l*1.75,f.y+.55,f.z-c*3.4-s*l*1.75);fov=58}
    else if(this.tipo=='morro'){p.set(f.x+s*6.2+c*l*1.1,f.y+1.15,f.z+c*6.2-s*l*1.1);fov=48}
    else{p.set(f.x+c*l*6.4+s*(1.5-t*.5),f.y+1.5,f.z-s*l*6.4+c*(1.5-t*.5));const g=alto(p.x,p.z)+.6;if(p.y<g)p.y=g;fov=50}
    if(this.tipo=='rueda'){this.m.set(f.x+s*9,f.y+.7,f.z+c*9)}else{const q=this.tipo=='poste'?1:k;this.m.x+=(f.x-this.m.x)*q;this.m.y+=(f.y+.75-this.m.y)*q;this.m.z+=(f.z-this.m.z)*q}
    this.fresco=false;cam.position.copy(p);cam.up.set(0,1,0);cam.lookAt(this.m);if(Math.abs(cam.fov-fov)>.05){cam.fov=this.tipo=='poste'&&t>.05?cam.fov+(fov-cam.fov)*Math.min(1,dt*7):fov;cam.updateProjectionMatrix()}}}
/** Cámara de persecución independiente, una por coche. */
export class Cola{constructor(){this.y=null}
  pon(cam,f,dt){const v=Math.hypot(f.vx,f.vy);if(this.y==null){this.y=f.yaw;this.h=f.y+2.4}const va=f.yaw+(f.vx>3?Math.atan2(f.vy,f.vx)*.5:0);this.y+=Math.atan2(Math.sin(va-this.y),Math.cos(va-this.y))*Math.min(1,dt*6);const L=f.e.caja[1],H=f.e.caja[2],D=6+L*.22+v*.02,s=Math.sin(this.y),c=Math.cos(this.y),x=f.x-s*D,z=f.z-c*D;let y=f.y+1.5+H*.62;const g=alto(x,z)+.8;if(y<g)y=g;this.h+=(y-this.h)*Math.min(1,dt*9);if(Math.abs(this.h-y)>10)this.h=y;cam.position.set(x,this.h,z);cam.up.set(0,1,0);cam.lookAt(f.x+s*5,f.y+H*.62+.3,f.z+c*5);const fov=60+lim(v/50,0,1)*13;if(Math.abs(cam.fov-fov)>.05){cam.fov=fov;cam.updateProjectionMatrix()}}}
/** Cinta: diez posiciones por segundo de cada coche. */
const NC=12;export class Cinta{constructor(){this.a=new Float32Array(NC*1200);this.n=0}
  graba(t,f,fre){if((this.n+1)*NC>this.a.length){const b=new Float32Array(this.a.length*2);b.set(this.a);this.a=b}this.a.set([t,f.x,f.y,f.z,f.yaw,f.vx,f.vy,f.dir,f.pit,f.rol,f.barro||0,fre?1:0],NC*this.n++)}
  lee(t,o){const a=this.a;if(!this.n)return null;let i=0,j=this.n-1;while(j-i>1){const m=(i+j)>>1;a[m*NC]<=t?i=m:j=m}const A=i*NC,B=j*NC,k=lim((t-a[A])/(a[B]-a[A]||1),0,1),q=n=>a[A+n]+(a[B+n]-a[A+n])*k;const salto=Math.hypot(a[B+1]-a[A+1],a[B+3]-a[A+3])>25;if(salto){o.x=a[A+1];o.y=a[A+2];o.z=a[A+3];o.yaw=a[A+4]}else{o.x=q(1);o.y=q(2);o.z=q(3);o.yaw=a[A+4]+Math.atan2(Math.sin(a[B+4]-a[A+4]),Math.cos(a[B+4]-a[A+4]))*k}o.vx=q(5);o.vy=q(6);o.dir=q(7);o.pit=q(8);o.rol=q(9);o.barro=a[A+10];o.fre=a[A+11];o.vRue=o.vTras=o.vx/o.e.ru[1];o.sPit=0;o.sRol=lim(-o.vx*o.dir*.02,-.08,.08);return o}}
/** Los mejores momentos: los de más peso, sin pisarse, y siempre la llegada. */
export function elige(mom,fin,n=4){const l=[];for(const m of[...mom].sort((a,b)=>b.p-a.p)){if(l.length>=n)break;if(m.t<3||fin&&m.t>fin-5||l.some(q=>Math.abs(q.t-m.t)<7||q.q==m.q&&l.filter(z=>z.q==m.q).length>1))continue;l.push(m)}l.sort((a,b)=>a.t-b.t);if(fin)l.push({t:fin,q:'meta'});return l}
/** Revoluciones aproximadas de un coche visto desde fuera, para su sonido. */
export function vueltas(f){const e=f.e,v=Math.abs(f.vx);for(let m=0;m<e.mar.length;m++){const r=v/e.ru[1]*e.mar[m]*e.gf*9.549;if(r<e.sube||m==e.mar.length-1)return lim(r,e.ral,e.max)}}
