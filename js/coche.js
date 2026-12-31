// Los coches: ficha, física de conducción, modelo 3D y tuneo.
import * as T from '../vendor/three.min.js';import {alto,base,via,zona,lim,casasCerca,rampa} from './mapa.js';import {troncos} from './mundo.js';import {Pieza} from './piezas.js';import {Danos,embarra} from './danos.js';
// par: curva [rpm, Nm]. m: masa con conductor. cda: resistencia al aire. Lo confirmado y lo aproximado, en docs/coches.md
export const COCHES={
 '406':{n:'Peugeot 406',mo:'2.0 HDi, 90 CV',com:'diésel',col:0x9fd0e6,cv:90,par:[[800,90],[1300,150],[1900,205],[2500,200],[3200,180],[4000,158],[4600,105],[5000,0]],tn:.55,turbo:.55,ral:820,max:4700,sube:4100,baja:1650,mar:[3.45,1.87,1.16,.82,.66],gf:3.9,m:1490,cda:.66,L:2.845,a:1.15,h:.54,tr:1.50,dep:70,g:1.0,cil:4,caja:[1.78,4.6,1.4],ru:[.683,.318,1.33,-1.515],fa:[.66,.635,2.1],pi:[.66,.8,-2.32],te:[1.40,.45,-.75],al:[1.03,-2.02,1.3],pa:[.56,2.24],luz:0xffe6bd,nota:[415,523],car:'Larga y estable: la mejor en autovía.'},
 p208:{n:'Peugeot 208',mo:'1.0 PureTech, 64 CV',com:'gasolina',col:0xf1f3f3,cv:64,par:[[800,62],[1500,84],[2500,93],[3000,95],[4000,92],[5000,86],[5750,78],[6300,60],[6700,0]],tn:1,turbo:0,ral:850,max:6450,sube:5700,baja:2500,mar:[3.64,1.95,1.28,.98,.77],gf:4.5,m:1050,cda:.62,L:2.538,a:1.0,h:.52,tr:1.47,dep:50,g:1.05,cil:3,caja:[1.74,3.97,1.46],ru:[.735,.31,1.292,-1.262],fa:[.6,.735,1.98],pi:[.66,.9,-1.76],te:[1.46,.3,-.9],al:[1.42,-1.72,1.1],pa:[.5,2.16],luz:0xfff3dc,nota:[400,503],car:'Ligera y ágil: vuela en las curvas.'},
 expert:{n:'Peugeot Expert',mo:'2.0 16v, 136 CV',com:'gasolina',col:0xa81f2b,cv:136,par:[[800,120],[1500,155],[2500,178],[4100,190],[5000,182],[6000,160],[6400,125],[6800,0]],tn:1,turbo:0,ral:800,max:6600,sube:6000,baja:2700,mar:[3.42,1.95,1.36,1.05,.85],gf:4.53,m:1640,cda:1.06,L:2.824,a:1.24,h:.70,tr:1.57,dep:80,g:.93,cil:4,caja:[1.84,4.52,1.92],ru:[.79,.324,1.4,-1.42],fa:[.7,.842,2.2],pi:[.82,.98,-2.2],te:[1.89,.2,-1.5],al:[1.90,-1.98,1.4],pa:[.58,2.3],luz:0xffc22e,nota:[335,420],car:'La más potente, pero alta, pesada y sedienta.'},
 berlingo:{n:'Citroën Berlingo',mo:'1.9 D atmosférico, 69 CV',com:'diésel',col:0xaeb0b3,cv:69,par:[[800,92],[1500,115],[2500,125],[3500,119],[4600,105],[5000,70],[5300,0]],tn:1,turbo:0,ral:830,max:5000,sube:4550,baja:1950,mar:[3.45,1.87,1.28,.95,.76],gf:4.2,m:1250,cda:.95,L:2.693,a:1.13,h:.66,tr:1.42,dep:60,g:.93,cil:4,caja:[1.72,4.11,1.8],ru:[.716,.3,1.242,-1.424],fa:[.56,.712,2.0],pi:[.74,.8,-1.97],te:[1.80,.1,-1.4],al:[1.80,-1.86,1.25],pa:[.52,2.04],luz:0xffe6bd,nota:[405,0],car:'Sin turbo y sin prisa: noble y de poco gasto.'},
 caddy:{n:'Volkswagen Caddy',mo:'1.9 TDI, 105 CV',com:'diésel',col:0x5f7180,cv:105,par:[[800,100],[1400,190],[1900,250],[2500,240],[3200,212],[4000,184],[4500,125],[4900,0]],tn:.45,turbo:.7,ral:800,max:4650,sube:4050,baja:1700,mar:[3.78,2.06,1.35,.97,.74],gf:3.65,m:1600,cda:.99,L:2.682,a:1.16,h:.65,tr:1.53,dep:60,g:.95,cil:4,caja:[1.80,4.41,1.83],ru:[.768,.317,1.42,-1.262],fa:[.62,.78,2.14],pi:[.76,.92,-1.95],te:[1.80,0,-1.45],al:[1.80,-1.86,1.3],pa:[.57,2.26],luz:0xffe9c8,nota:[420,500],car:'Mucho par: empuja con ganas en las cuestas.'}};
export const GOMAS={calle:{n:'De calle',d:'Equilibradas',s:1,m:.74,t:.60},deporte:{n:'Deportivas',d:'Más agarre en seco, malas en mojado',s:1.12,m:.62,t:.52},lluvia:{n:'De lluvia',d:'Seguras cuando cae agua',s:.94,m:.88,t:.62},tierra:{n:'De rally',d:'Para atajar por el campo',s:.93,m:.76,t:.84}};
const curva=(c,r)=>{if(r<=c[0][0])return c[0][1];for(let i=1;i<c.length;i++)if(r<c[i][0]){const[a,b]=c[i-1],[d,e]=c[i];return b+(e-b)*(r-a)/(d-a)}return 0};
export const tunBase=()=>({col:null,gomas:'calle',aleron:0,baca:0,faros:0,rally:0,llanta:'#c4cacd',alt:0});
/** Estado y física. Paso fijo de 1/120 s. Modelo de dos ejes con reparto de pesos, círculo de rozamiento, motor, cambio y turbo. */
export class Fisica{
  constructor(id,tun){this.id=id;this.e=COCHES[id];this.t=tun;Object.assign(this,{x:0,y:0,z:0,yaw:0,vx:0,vy:0,r:0,vyy:0,pit:0,rol:0,sPit:0,sRol:0,wPit:0,wRol:0,dir:0,rpm:850,mar:1,cam:0,boost:0,ax:0,ay:0,gas:1,aire:false,rev:false,des:0,agarre:1,suelo:'asfalto',giro:0,golpe:0,k:1,pot:1,empuje:0,resb:0,xh:0,der:0,carga:0,turbo:0,avanza:0,ruedas:[0,0,0,0],vRue:0,vTras:0,pat:0,barro:0})}
  coloca(x,z,yaw){Object.assign(this,{x,z,yaw,y:alto(x,z),vx:0,vy:0,r:0,vyy:0,sPit:0,sRol:0,wPit:0,wRol:0,mar:1,cam:0,boost:0,ax:0,ay:0,dir:0,giro:0,resb:0,carga:0,turbo:0,empuje:0,aire:false,rev:false});this.asienta(1);this.fx=x;this.fz=z}
  asienta(k){const e=this.e,c=Math.cos(this.yaw),s=Math.sin(this.yaw),L=e.L/2,w=e.tr/2,A=(u,v)=>{const X=this.x+s*u+c*v,Z=this.z+c*u-s*v;return alto(X,Z,this.bd)+rampa(X,Z)},f=(A(L,w)+A(L,-w))/2,t=(A(-L,w)+A(-L,-w))/2,i=(A(L,w)+A(-L,w))/2,d=(A(L,-w)+A(-L,-w))/2;const p=Math.atan2(t-f,e.L),r=Math.atan2(i-d,e.tr);this.pit+=(p-this.pit)*k;this.rol+=(r-this.rol)*k;return(f+t)/2}
  /** m: {gas, freno, dir, mano} entre 0 y 1 (dir, entre -1 y 1). w: {mojado}. */
  paso(dt,m,w){dt*=this.k;const e=this.e,t=this.t,g=9.81;let gas=m.gas,fr=m.freno;const v=this.vx,av=Math.abs(v);
    // marcha atrás: frenar parado
    if(fr>.1&&v<.6&&gas<.1&&!this.sujeta)this.rev=true;if(this.sujeta&&v<.1&&this.rev&&fr>.1)this.rev=false;if(gas>.1&&v>-.6||(gas>.1&&this.rev)){if(v>-.6)this.rev=false}
    if(this.rev){const x=gas;gas=fr;fr=x}
    // terreno
    if((this.nq=(this.nq||0)+1)%4==1){const q=via(this.x,this.z,40);this.v=q;this.bd=q?q.d-q.c.w:40}const fuera=this.bd>1.7;const cam=!fuera&&this.v?.c.tierra;this.suelo=fuera||cam?'tierra':'asfalto';this.camino=cam;const G=GOMAS[t.gomas];
    let mu=1.02*e.g*(cam?Math.max(.7,G.t)*(1-.1*w.mojado):fuera?G.t*(1-.12*w.mojado):G.s+(G.m-G.s)*w.mojado);if(this.resb>0){this.resb-=dt;mu*=.22}if(this.aire)mu*=.02;this.mu=mu;
    // dirección: se cierra con la velocidad, como en un coche de verdad
    const dm=Math.min(.60,Math.atan(e.L*mu*g*1.18/Math.max(9,v*v))+.045);const dq=lim(m.dir,-1,1)*dm*(this.rev?1:1);
    // contravolante automático suave: ayuda a no hacer trompos sin querer
    const beta=av>4?Math.atan2(this.vy,av):0,ay=m.mano>.3?0:lim(beta*.62,-.32,.32);this.dir+=lim(dq+ay*(v>0?1:0)-this.dir,-3.2*dt,3.2*dt);const de=this.dir;
    // motor y cambio automático
    const R=e.ru[1]+(t.rally?.012:0),rel=(this.rev?-3.5:e.mar[this.mar-1])*e.gf,rw=av/R*Math.abs(rel)*9.549;if(this.cam>0)this.cam-=dt;
    const sin=this.gas<=0;let obj=Math.max(e.ral,rw,gas>.05&&av<6?e.ral+gas*(e.sube*.42-e.ral)*(1-av/6):0);this.rpm+=(obj-this.rpm)*Math.min(1,dt*(this.cam>0?9:16));
    if(!this.rev&&this.cam<=0&&!this.aire){const su=e.sube*(.62+.38*Math.max(.25,gas));if(rw>su&&this.mar<e.mar.length){this.mar++;this.cam=.26}else if(this.mar>1&&rw<e.baja*(.72+.42*gas)&&rw*e.mar[this.mar-2]/e.mar[this.mar-1]<e.sube*.93){this.mar--;this.cam=.18}}
    const oB=gas>.25?lim((this.rpm-e.ral*1.1)/(1900-e.ral),0,1)*gas:0;this.boost+=(oB-this.boost)*dt/(oB>this.boost?Math.max(.05,e.turbo):.18);
    let par=curva(e.par,this.rpm)*(e.tn+(1-e.tn)*(e.turbo?this.boost:1))*gas*this.pot;if(this.cam>0||rw>e.max||sin)par=0;if(gas<.05&&av>1&&!sin)par=-(14+this.rpm*.0075)*(e.com=='diésel'?1.15:1);
    let Fm=par*rel*.9/R;if(this.rev){Fm=v>-7?-Math.abs(Fm):0;if(gas<.05)Fm=0}else if(gas<.05)Fm=-Math.abs(Fm)*Math.sign(v);
    // gasolina: energía entregada, a escala del viaje
    const W=Math.max(0,par)*this.rpm/9.549+(sin?0:900);this.gas=Math.max(0,this.gas-W*dt/(e.com=='diésel'?35.8e6*.37:32.2e6*.285)*this.sed/e.dep);
    // cargas por eje
    const mg=e.m*g,b=e.L-e.a,h=e.h+(t.baca?.02:0)-(t.alt||0),down=(t.aleron?.32:0)*v*v,Nf=Math.max(250,mg*b/e.L-e.m*this.ax*h/e.L),Nt=Math.max(250,mg*e.a/e.L+e.m*this.ax*h/e.L+down),tl=1-.10*Math.min(1,Math.abs(this.ay)/9.8)*(h/.55);
    const Tf=mu*Nf*tl,Tt=mu*Nt*tl;let Xf=Fm,Xt=0;if(this.empuje>0&&!sin)Xf+=0;
    const sg=v>.05?1:v<-.05?-1:0;if(fr>.02){const F=fr*mg*1.02;Xf-=sg*F*.66;Xt-=sg*F*.34}if(m.mano>.1)Xt-=sg*Tt*.72*m.mano;
    this.pat=Math.abs(Xf)>Tf*1.02&&av<22&&gas>.5?1:0;Xf=lim(Xf,-Tf*.97,Tf*.97);Xt=lim(Xt,-Tt*.96,Tt*.96);
    // empuje de los objetos: no pasa por las ruedas
    let Fx0=0;if(this.empuje>0){Fx0=e.m*6.5*this.empuje}
    // deriva de los neumáticos
    const vl=Math.max(av,2.5),af=Math.atan2(this.vy+e.a*this.r,vl)-de*(v>=0?1:-1),at=Math.atan2(this.vy-b*this.r,vl),B=fuera?6.5:9.5,Cc=1.42;const mano=m.mano>.1&&av>4;const cr=(X,Tm)=>Math.sqrt(Math.max(.06,1-(X/Tm)**2));
    let Yf=-Tf*Math.sin(Cc*Math.atan(B*af))*cr(Xf,Tf),Yt=-Tt*Math.sin(Cc*Math.atan(B*at))*cr(Xt,Tt)*(mano?.62:1);
    const pend=-Math.sin(this.pit)*-1,cd=Math.cos(de),sd=Math.sin(de);// pit>0: morro abajo
    const res=.5*1.2*(e.cda*(1+(t.baca?.09:0)+(t.aleron?.04:0)+(t.faros?.02:0)))*v*av+(av>.2?sg*mg*(.013+(cam?.012:0)+(fuera?(.09+.0035*av)*(t.gomas=='tierra'?.74:1):0)):0);
    const Fx=Xf*cd-Yf*sd+Xt+Fx0-res+mg*Math.sin(this.pit),Fy=Yf*cd+Xf*sd+Yt+mg*Math.sin(this.rol)*.5*(av>1?1:0);
    let ax=Fx/e.m,ayy=Fy/e.m;const Iz=e.m*e.a*b*1.12;
    if(sin&&av<3.2&&gas>.1)ax=Math.max(ax,.9);                                  // sin gasolina: a empujar
    this.ax+=(ax-this.ax)*Math.min(1,dt*9);this.ay+=(ayy-this.ay)*Math.min(1,dt*9);
    let nvx=v+(ax+this.vy*this.r)*dt,nvy=this.vy+(ayy-v*this.r)*dt,nr=this.r+(Yf*cd*e.a+Xf*sd*e.a-Yt*b)/Iz*dt;
    nr-=nr*dt*(mano?.5:1.3);
    if(av<5){const q=lim((5-av)/3,0,1),rk=nvx*Math.tan(de)/e.L;nr+=(rk-nr)*q*Math.min(1,dt*18);nvy+=(b*rk*.5-nvy)*q*Math.min(1,dt*14)}
    if(sg&&fr>.02&&Math.sign(nvx)!=sg&&gas<.1)nvx=0;if(av<.35&&gas<.05&&fr<.05&&Math.abs(Math.sin(this.pit))<.16){nvx*=1-Math.min(1,dt*9)}
    if(this.giro>0){this.giro-=dt;nr=6.8*this.sg;nvx*=1-dt*1.5;nvy*=1-dt*3}
    if(!Number.isFinite(nvx+nvy+nr)){nvx=nvy=nr=0}this.vx=lim(nvx,-14,75);this.vy=lim(nvy,-22,22);this.r=lim(nr,-7,7);
    // avance (local: z adelante, x izquierda)
    this.yaw+=this.r*dt;const c=Math.cos(this.yaw),s=Math.sin(this.yaw);const dx=(s*this.vx+c*this.vy)*dt,dz=(c*this.vx-s*this.vy)*dt;this.x+=dx;this.z+=dz;this.avanza+=Math.hypot(dx,dz);
    // altura: apoyo en el terreno y vuelos en los cambios de rasante
    const ys=this.asienta(Math.min(1,dt*(this.aire?1.5:14))),vs=(ys-(this.ys??ys))/dt;this.ys=ys;if(this.aire){this.vyy-=g*dt;this.y+=this.vyy*dt;if(this.y<=ys){this.y=ys;this.aire=false;this.golpe=Math.max(this.golpe,lim(-(this.vyy-vs)/7,0,1));this.wPit+=.6*lim(-this.vyy/6,0,1);this.vyy=lim(vs,-20,20)}}else{const vn=lim(vs,-20,20);if(this.vyy-vn>g*dt*3.2&&av>17&&this.vyy>.8&&this.vyy-vn>.35){this.aire=true;this.y+=this.vyy*dt}else{this.y=ys;this.vyy+=(vn-this.vyy)*Math.min(1,dt*30)}}
    // balanceo de la carrocería: muelle y amortiguador
    const kP=e.h*.020*(t.rally?1.25:1),oP=lim(-this.ax*kP,-.075,.075),oR=lim(-this.ay*e.h*.0165*(t.gomas=='deporte'?.8:1.1),-.11,.11);this.wPit+=((oP-this.sPit)*95-this.wPit*11)*dt;this.wRol+=((oR-this.sRol)*85-this.wRol*10)*dt;this.sPit+=this.wPit*dt;this.sRol+=this.wRol*dt;
    // derrape: al sostenerlo se carga un tirón
    this.beta=beta;if(Math.abs(beta)>.17&&av>9&&!this.aire&&this.giro<=0){this.der+=dt;this.carga=Math.min(2,this.carga+dt*(.55+Math.abs(beta)))}else{if(this.der>0&&Math.abs(beta)<.09){if(this.carga>.75){this.turbo=.5+this.carga*.5;this.salta=this.carga}this.der=0;this.carga=0}else if(av<7){this.der=0;this.carga=0}}
    if(this.turbo>0)this.turbo-=dt;
    this.vRue=v/R+(this.pat?14:0);this.vTras=mano?0:v/R}
  /** Choques con casas, troncos y otros coches. Devuelve la fuerza del golpe. */
  choca(otros){let f=0;this.con=null;const c=Math.cos(this.yaw),s=Math.sin(this.yaw),L=this.e.caja[1]/2-.5,rr=this.e.caja[0]/2;const mu=(nx,nz,pr,ox,oz,el=.25)=>{this.x+=nx*pr;this.z+=nz*pr;const vX=s*this.vx+c*this.vy,vZ=c*this.vx-s*this.vy,vn=vX*nx+vZ*nz;if(vn<0){if(-vn>f){f=-vn;this.ch=[ox-nx*rr,oz-nz*rr,nx,nz]}const j=-(1+el)*vn,X=vX+nx*j,Z=vZ+nz*j,ro=.985;this.vx=(s*X+c*Z)*ro;this.vy=(c*X-s*Z)*ro;const br=(oz*nx-ox*nz);this.r+=lim(br*j*.16,-1.6,1.6)}};
    for(const u of[L,0,-L]){const ox=s*u,oz=c*u,px=this.x+ox,pz=this.z+oz;
      for(const o of casasCerca(px,pz)){const dx=px-o.x,dz=pz-o.z,a=dx*o.c+dz*o.n,b=-dx*o.n+dz*o.c,hw=o.w/2,hd=o.d/2,qx=lim(a,-hw,hw),qz=lim(b,-hd,hd);let nx=a-qx,nz=b-qz,d=Math.hypot(nx,nz);if(d>=rr)continue;let pr;if(d<1e-4){const ix=hw-Math.abs(a),iz=hd-Math.abs(b);if(ix<iz){nx=Math.sign(a)||1;nz=0;pr=ix+rr}else{nx=0;nz=Math.sign(b)||1;pr=iz+rr}}else{nx/=d;nz/=d;pr=rr-d}mu(nx*o.c-nz*o.n,nx*o.n+nz*o.c,pr,ox,oz)}
      const t=troncos(px,pz);if(t)for(let i=0;i<t.length;i+=3){const dx=px-t[i],dz=pz-t[i+1],R=rr+t[i+2]-.1,d=dx*dx+dz*dz;if(d<R*R){const q=Math.sqrt(d)||.01;mu(dx/q,dz/q,R-q,ox,oz,.15)}}}
    for(const o of otros){const dx=this.x-o.x,dz=this.z-o.z;if(dx*dx+dz*dz>40||Math.abs(this.y-o.y)>2.2)continue;const oc=Math.cos(o.yaw),os=Math.sin(o.yaw),oL=o.e.caja[1]/2-.6;for(const u of[L,0,-L])for(const w of[oL,0,-oL]){const ex=this.x+s*u-o.x-os*w,ez=this.z+c*u-o.z-oc*w,R=rr+o.e.caja[0]/2-.12,d=Math.hypot(ex,ez);if(d<R&&d>.01){const nx=ex/d,nz=ez/d,pr=(R-d)*.5;this.x+=nx*pr;this.z+=nz*pr;const vX=s*this.vx+c*this.vy-(os*o.vx||0),vZ=c*this.vx-s*this.vy-(oc*o.vx||0),vn=vX*nx+vZ*nz;if(vn<0){if(-vn*.7>f){f=-vn*.7;this.ch=[s*u-nx*rr,c*u-nz*rr,nx,nz]}if(o.tr)this.con=o;const j=-vn*1.2*(o.e.m/(o.e.m+this.e.m)),X=s*this.vx+c*this.vy+nx*j,Z=c*this.vx-s*this.vy+nz*j;this.vx=s*X+c*Z;this.vy=c*X-s*Z;this.r+=lim((c*u*nx-s*u*nz)*j*.08,-.8,.8)}}}}
    if(f>1)this.golpe=Math.max(this.golpe,Math.min(1,f/14));return f}}
Fisica.prototype.sed=22;
// ---------- Modelo ----------
const cargador=new T.GLTFLoader().setMeshoptDecoder(T.MeshoptDecoder),hechos={};
export const modelo=id=>hechos[id]??=cargador.loadAsync('modelos/'+id+'.glb?v=3').then(g=>g.scene).catch(e=>{delete hechos[id];throw e});
let halo,haz,entorno;export const ponEntorno=t=>entorno=t;
const lz=(n,f)=>{const c=document.createElement('canvas');c.width=c.height=n;f(c.getContext('2d'),n);return new T.CanvasTexture(c)};
function luces(){halo??=lz(64,(g,n)=>{const r=g.createRadialGradient(32,32,0,32,32,32);r.addColorStop(0,'rgba(255,255,255,1)');r.addColorStop(.18,'rgba(255,255,255,.6)');r.addColorStop(.5,'rgba(255,255,255,.13)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,n,n)});
  haz??=lz(128,(g,n)=>{const I=g.createImageData(n,n);for(let y=0;y<n;y++)for(let x=0;x<n;x++){const v=1-y/n,u=(x/n-.5)*2,an=.14+.86*v,l=Math.max(0,1-(u/an)**2),a=Math.pow(l,1.5)*Math.min(1,v*7)*Math.pow(1-v,1.4);I.data.set([255,255,255,Math.min(255,a*300)],(y*n+x)*4)}g.putImageData(I,0,0)})}
/** Coche completo: carrocería con balanceo, cuatro ruedas, luces y añadidos del tuneo. */
export async function crea(id,tun,yo=false){luces();const e=COCHES[id],src=await modelo(id),g=new T.Group(),caja=new T.Group();g.add(caja);const mats={},ub={barro:{value:0},suelo:{value:0}};
  const cu=new T.Color(tun.col??e.col);const mk={pintura:()=>new T.MeshPhysicalMaterial({color:cu,metalness:.35,roughness:.38,clearcoat:1,clearcoatRoughness:.08,vertexColors:true}),vidrio:()=>new T.MeshStandardMaterial({color:0x1d282e,metalness:.2,roughness:.06,transparent:true,opacity:.72,vertexColors:true}),faro:()=>new T.MeshStandardMaterial({color:0xeef3f5,metalness:.4,roughness:.12,emissive:e.luz,emissiveIntensity:0,vertexColors:true}),piloto:()=>new T.MeshStandardMaterial({color:0xa01218,roughness:.2,emissive:0xff1a10,emissiveIntensity:.15,vertexColors:true}),matricula:()=>new T.MeshStandardMaterial({color:id=='expert'?0xf3bd00:0xf4f5f3,roughness:.5}),llanta:()=>new T.MeshStandardMaterial({color:new T.Color(tun.llanta||'#c4cacd'),metalness:.75,roughness:.32,vertexColors:true}),cromo:()=>new T.MeshStandardMaterial({color:0xe4e9ec,metalness:1,roughness:.18,vertexColors:true}),mate:()=>new T.MeshStandardMaterial({color:0xffffff,roughness:.7,vertexColors:true})};
  const viste=o=>o.traverse(q=>{if(!q.isMesh)return;const n=q.material.name;q.material=mats[n]??=(()=>{const m=(mk[n]||mk.mate)();m.name=n;m.envMap=entorno||null;if(n!='faro'&&n!='matricula')embarra(m,ub);return m})();q.castShadow=n!='vidrio';q.receiveShadow=n=='pintura'||n=='mate'});
  const car=src.getObjectByName('carroceria').clone(),ru=src.getObjectByName('rueda').clone();viste(car);viste(ru);caja.add(car);
  const [rx,ry,zd,zt]=e.ru,rued=[];for(const[z,s]of[[zd,1],[zd,-1],[zt,1],[zt,-1]]){const pv=new T.Group(),eje=new T.Group(),q=ru.clone();if(s<0)q.rotation.y=PI;const esc=tun.rally?1.04:1;q.scale.multiplyScalar(esc);pv.position.set(s*(rx+(tun.gomas=='deporte'?.015:0)),ry*esc,z);eje.add(q);pv.add(eje);g.add(pv);rued.push({pv,eje,s,del:z>0})}
  if(tun.rally)caja.position.y=.045;if(tun.gomas=='deporte'&&!tun.rally)caja.position.y=-.025;
  // Añadidos
  const P=new Pieza(),neg='#15181a';const[ty,tz0,tz1]=e.te,[ay,az,aw]=e.al;
  if(tun.baca){const w=e.caja[0]*.33;for(const s of[1,-1])P.cil(.022,.022,tz0-tz1+.5,'#c9cdd0',{p:[s*w,ty+.13,(tz0+tz1)/2],r:[PI/2,0,0],n:6});for(let i=0;i<5;i++){const z=tz1-.15+(tz0-tz1+.3)*i/4;P.cil(.017,.017,w*2,'#c9cdd0',{p:[0,ty+.12,z],r:[0,0,PI/2],n:6});if(i%4==0)for(const s of[1,-1])P.caja(.05,.14,.08,neg,{p:[s*w,ty+.05,z]})}if(tun.baca>1){const zm=(tz0+tz1)/2;P.caja(w*1.1,.26,.75,'#8a5a34',{p:[-.1,ty+.28,zm-.15]}).caja(w*1.12,.03,.1,'#d8b36a',{p:[-.1,ty+.42,zm-.15]}).caja(.5,.2,.45,'#2d5b8f',{p:[.25,ty+.25,zm+.5]}).pon(new T.TorusGeometry(.27,.095,8,16),'#1b1d1f',{p:[.05,ty+.27,zm-.85],r:[PI/2,0,0]})}}
  if(tun.aleron){const w=aw/2+(tun.aleron>1?.12:0),h=tun.aleron>1?.34:.2;for(const s of[1,-1])P.caja(.035,h,.2,neg,{p:[s*w*.72,ay+h/2,az]});P.caja(w*2,.035,.3,tun.aleron>1?neg:'#'+cu.getHexString(),{p:[0,ay+h,az-.02],r:[.16,0,0]});if(tun.aleron>1)for(const s of[1,-1])P.caja(.03,.2,.36,'#d7261e',{p:[s*w,ay+h,az-.02]})}
  const ex=[];if(tun.faros){const[fy,fz]=e.pa;const fil=[-.48,-.17,.17,.48].slice(0,4),y=tun.faros>1?ty+.17:fy+.13,z=tun.faros>1?tz0+.05:fz+.06;P.cil(.018,.018,1.2,neg,{p:[0,y-.1,z-.05],r:[0,0,PI/2],n:6});for(const x of fil){P.cil(.115,.09,.12,neg,{p:[x,y,z],r:[PI/2,0,0],n:14}).cil(.1,.1,.02,'#f8f3da',{p:[x,y,z+.065],r:[PI/2,0,0],n:14});ex.push([x,y,z+.09])}}
  if(tun.rally){for(const s of[1,-1])for(const z of[zd-.40,zt-.40])P.caja(.24,.3,.02,'#d7261e',{p:[s*rx,.26,z]});P.cil(.007,.004,.9,neg,{p:[.3,ty+.42,tz1+.2],r:[-.35,0,0],n:4});const c=lz(256,(g,n)=>{g.fillStyle='#fff';g.fillRect(0,0,n,n);g.fillStyle='#d7261e';g.fillRect(0,0,n,34);g.fillRect(0,n-34,n,34);g.fillStyle='#fff';g.font='900 25px Overpass,sans-serif';g.textAlign='center';g.fillText('RALLY DE NERVA',n/2,27);g.fillText('SEVILLA',n/2,n-8);g.fillStyle='#111';g.font='900 150px Overpass,sans-serif';g.textBaseline='middle';g.fillText(String(tun.dorsal||21),n/2,n/2+12)});c.colorSpace=T.SRGBColorSpace;
     const m=new T.MeshStandardMaterial({map:c,roughness:.5,polygonOffset:true,polygonOffsetFactor:-4,side:T.DoubleSide});const ray=new T.Raycaster(),dz=[-.45,.05],Gx=8,Gy=8;caja.updateMatrixWorld(true);
     for(const s of[1,-1]){const Pp=[],Uu=[],I=[];let ok=true;for(let j=0;j<=Gy&&ok;j++)for(let i=0;i<=Gx;i++){const z=.45-.62*i/Gx+(id=='406'||id=='p208'?-.05:0),y=.44+.52*j/Gy+(e.caja[2]>1.7?.1:0);ray.set(new T.Vector3(s*2.5,y,z),new T.Vector3(-s,0,0));const h=ray.intersectObject(car,true).find(q=>/pintura|mate/.test(q.object.material.name));if(!h){ok=false;break}Pp.push(s*(Math.abs(h.point.x)+.012),y,z);Uu.push(s>0?i/Gx:1-i/Gx,j/Gy)}if(!ok)continue;for(let j=0;j<Gy;j++)for(let i=0;i<Gx;i++){const a=j*(Gx+1)+i;I.push(a,a+1,a+Gx+1,a+1,a+Gx+2,a+Gx+1)}const q=new T.BufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute(Pp,3));q.setAttribute('uv',new T.Float32BufferAttribute(Uu,2));q.setIndex(I);q.computeVertexNormals();caja.add(new T.Mesh(q,m))}}
  if(P.l.length){const m=new T.Mesh(P.geo(),new T.MeshStandardMaterial({vertexColors:true,roughness:.5,metalness:.15,envMap:entorno||null}));m.castShadow=true;caja.add(m)}
  // Destellos y charco de luz
  const add={transparent:true,depthWrite:false,blending:T.AdditiveBlending,fog:false},de=[],pi=[];const sp=(c,p,s)=>{const q=new T.Sprite(new T.SpriteMaterial({...add,map:halo,color:c}));q.position.set(...p);q.scale.setScalar(s);q.visible=false;caja.add(q);return q};for(const s of[1,-1]){de.push(sp(e.luz,[s*e.fa[0],e.fa[1],e.fa[2]+.08],1.1));pi.push(sp(0xff2412,[s*e.pi[0],e.pi[1],e.pi[2]-.06],.7))}for(const p of ex)de.push(sp(0xfff2cf,p,.9));
  const ch=new T.Mesh(new T.PlaneGeometry(tun.faros?17:12,tun.faros?34:23).rotateX(-PI/2).rotateY(PI),new T.MeshBasicMaterial({...add,map:haz,color:e.luz,opacity:.55,polygonOffset:true,polygonOffsetFactor:-6,polygonOffsetUnits:-6}));ch.position.set(0,.16,e.fa[2]+(tun.faros?17:11.5));ch.visible=false;g.add(ch);ch.renderOrder=4;
  const so=new T.Mesh(new T.PlaneGeometry(e.caja[0]*1.35,e.caja[1]*1.2).rotateX(-PI/2),new T.MeshBasicMaterial({map:halo,color:0x000000,transparent:true,opacity:.85,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-5,polygonOffsetUnits:-5}));so.position.y=.07;so.renderOrder=3;g.add(so);
  const yo2={g,caja,rued,mats,ub,de,pi,ch,y0:caja.position.y,e,gir:[0,0],
   pinta(f,dt,on,fre){ub.barro.value=f.barro||0;ub.suelo.value=f.y;g.position.set(f.x,f.y,f.z);g.rotation.set(f.pit,f.yaw,f.rol,'YXZ');caja.rotation.set(f.sPit,0,f.sRol);caja.position.y=this.y0-(f.golpe||0)*.05;this.gir[0]+=f.vRue*dt;this.gir[1]+=f.vTras*dt;for(const r of rued){r.pv.rotation.y=r.del?f.dir:0;r.eje.rotation.x=this.gir[r.del?0:1]}
     for(const q of de){q.visible=on>.02&&!q.roto;q.material.opacity=on}ch.visible=!yo&&on>.02;ch.material.opacity=on*.5;for(const q of pi){q.visible=(on>.02||fre)&&!q.roto;q.material.opacity=fre?1:on*.55;q.scale.setScalar(fre?1.05:.7)}mats.faro&&(mats.faro.emissiveIntensity=on*1.6);mats.piloto&&(mats.piloto.emissiveIntensity=fre?2:.15+on*.6)},
   luz(k){for(const n in mats)mats[n].envMapIntensity=k},
   fuera(){g.removeFromParent();g.traverse(q=>{if(q.isMesh&&q.geometry&&!car.getObjectById(q.id)&&!rued.some(r=>r.eje.getObjectById(q.id)))q.geometry.dispose()});for(const n in mats)mats[n].dispose()}};yo2.danos=new Danos(yo2);return yo2}
const PI=Math.PI;
