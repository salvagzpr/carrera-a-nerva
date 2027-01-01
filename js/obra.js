// La Puebla: obra de la calle que no es una casa (pretil del río, muretes rojos, jardineras, terrazas de los bares). Las posiciones salen de las calles y de las fachadas.
import {BARES} from './casas.js';
/* Un tramo: [ax,az,bx,bz, ya,yb, alto, grueso, material, color, albardilla (color o 0)] */
export function obra(M,h){const O=M.obra=[],{via,borde,base,dentro,tapa}=h,tr=(a,b,alto,d,ca,co,alb,so)=>{O.push([a[0],a[1],b[0],b[1],a[2]??base(...a),b[2]??base(...b),alto,d,ca,co,alb]);if(so){const L=Math.hypot(b[0]-a[0],b[1]-a[1]);tapa({x:(a[0]+b[0])/2,z:(a[1]+b[1])/2,a:Math.atan2(b[1]-a[1],b[0]-a[0]),w:L,d:d+.1,f:1,s:9})}},
  sigue=(re,paso,f,ini=1)=>{for(const c of M.cam){if(!re.test(c.nom||'')||c.anillo)continue;const p=c.p;let i=0;for(let s=ini;s<c.L-.5;s+=paso){while(i<c.s.length-2&&c.s[i+1]<s)i++;const t=(s-c.s[i])/(c.s[i+1]-c.s[i]||1),ax=p[i*2+2]-p[i*2],az=p[i*2+3]-p[i*2+1],l=Math.hypot(ax,az)||1,x=p[i*2]+ax*t,z=p[i*2+1]+az*t;f({c,s,x,z,a:Math.atan2(ax,az),u:[ax/l,az/l],at:(o,g,d=0)=>[x-az/l*g*o+ax/l*d,z+ax/l*g*o+az/l*d]})}}},
  ex=(t,x,z,a,e=1,c=1,r=0)=>M.extra.push([t,x,z,a,e,c,r]);
  const LAD=3,PIE=5,MAR=7,PIN=2,LB='#dcae7e',ROJO='#b9584a';
  // La Pasarela: torres de ladrillo y el arranque macizo de la rampa (el resto, en js/lugares.js)
  {const C=-144.5,D=-132.8,co=Math.cos(.088),si=Math.sin(.088),W=(x,z)=>[C+x*co+z*si,D-x*si+z*co];for(const x of[-4.5,15.2]){tr([...W(x-1.3,0),11],[...W(x+1.3,0),11],8,3.5,LAD,'#d9a184',0,1);tapa({x:W(x,0)[0],z:W(x,0)[1],a:-.088,w:2.7,d:3.6,f:3,s:9})}
    for(let x=-47.5;x<-28;x+=4){const y=14.05+(x+47.7)*.048,a=W(x,0),b=W(x+4,0),g=Math.min(base(...a),base(...b));tr([...a,g],[...b,g],Math.max(.3,y-g-.25),2.5,LAD,'#d9a184',0,1)}}
  // Calle Betis: de cada veinticuatro metros, seis de murete de ladrillo entre pilares y el resto, baranda de hierro
  sigue(/^Calle Betis$/,2,q=>{const g=q.at(3,1)[0]>q.x?1:-1,o=q.c.w+3.2,a=q.at(o,g,-1),b=q.at(o,g,1),m=q.at(o,g),k=Math.round(q.s/2)%12;if(dentro(...m)||borde(...m,5)<2||dentro(...q.at(o+1.5,g)))return;const an=Math.atan2(-(b[1]-a[1]),b[0]-a[0]);
    if(k<3){tr(a,b,.62,.34,LAD,LB,'#d9cdb8',1);ex('barandab',m[0],m[1],an,1,1,0);if(k==0||k==2){const c=k?b:a,d=[c[0]+q.u[0]*.01,c[1]+q.u[1]*.01],A=[c[0]-q.u[0]*.36,c[1]-q.u[1]*.36],B=[c[0]+q.u[0]*.36,c[1]+q.u[1]*.36],y=base(...d);tr([...A,y],[...B,y],1.3,.72,LAD,LB,'#d9cdb8',0);ex('remate',c[0],c[1],an,1,1,0)}}
    else{ex('barandah',m[0],m[1],an,1,1,0);tapa({x:m[0],z:m[1],a:-an,w:2,d:.16,f:1,s:9})}
    if(k%2&&borde(...q.at(q.c.w+.45,g),4)>.1)ex('bolardo',...q.at(q.c.w+.5,g),0,1,1,.1)});
  // Practicante Antonio Montero: muretes pintados de rojo, con su baranda, en los taludes de los dos lados
  sigue(/^Calle Practicante Antonio Montero$/,4,q=>{for(const g of[1,-1]){const este=q.at(3,g)[0]>q.x;if(este?q.z<-345||q.z>-55:q.z<-215||q.z>-62)continue;if(q.z>-150&&q.z<-118)continue;const o=q.c.w+(este?3.4:4.2),a=q.at(o,g,-2),b=q.at(o,g,2),m=q.at(o,g);if(dentro(...m)||borde(...m,6)<1.6||dentro(...a)||dentro(...b)||borde(...a,6)<1.2||borde(...b,6)<1.2)continue;
      tr(a,b,este?.75:.5,.3,PIN,ROJO,'#c9695a',1);const an=Math.atan2(-(b[1]-a[1]),b[0]-a[0]);if(este)for(const d of[-1,1])ex('barandan',...q.at(o,g,d),an,1,1,0);
      if(este&&q.z<-296&&Math.round(q.s/4)%2){const p=q.at(o+1.1,g);if(!dentro(...p)){const A=[p[0]-q.u[0]*.6,p[1]-q.u[1]*.6],B=[p[0]+q.u[0]*.6,p[1]+q.u[1]*.6];tr(A,B,.85,1.2,LAD,'#b5654c','#8f8a80',0);ex('cica',p[0],p[1],q.s,1,1,0)}}
      if(!este&&Math.round(q.s/4)%3==0){const p=q.at(o+1.6,g);if(!dentro(...p))ex('adelfa',p[0],p[1],q.s,.9+(q.s%7)*.04,.9+(q.s%5)*.05,0)}}});
  // El pabellón de Isla Mayor: en el Catastro la marquesina cuenta como edificio; la pared de verdad va ocho metros más adentro
  for(const o of M.edif)if(o.s==6&&Math.hypot(o.x+498,o.z-371)<12){const P=o.p,n=P.length/2;let mj=null,md=1e9;for(let i=0;i<n;i++){const k=(i+1)%n,L=Math.hypot(P[k*2]-P[i*2],P[k*2+1]-P[i*2+1]);if(L<30)continue;const x=(P[i*2]+P[k*2])/2,z=(P[i*2+1]+P[k*2+1])/2,v=via(x,z,30,c=>/Isla Mayor/.test(c.nom||''));if(v&&v.d<md){md=v.d;mj=i}}if(mj==null)continue;const k=(mj+1)%n;let nx=P[k*2+1]-P[mj*2+1],nz=-(P[k*2]-P[mj*2]);const l=Math.hypot(nx,nz);nx/=l;nz/=l;const mx=(P[mj*2]+P[k*2])/2,mz=(P[mj*2+1]+P[k*2+1])/2;if((mx+nx-o.x)**2+(mz+nz-o.z)**2<(mx-o.x)**2+(mz-o.z)**2){nx=-nx;nz=-nz}for(const q of[mj,k]){P[q*2]-=nx*8;P[q*2+1]-=nz*8}o.sinV=1;o.fr[mj]=o.fr[o.fiP];M.pabellon=[mx-nx*8,mz-nz*8,Math.atan2(nx,nz)]}
  // Terrazas de los bares: mesas de aluminio y sombrillas delante de la fachada
  for(const o of M.edif){const f=o.fi;if(!f?.ro||!BARES.test(f.ro.t)||o.fiP==null)continue;const P=o.p,n=P.length/2,i=o.fiP,k=(i+1)%n,ax=P[i*2],az=P[i*2+1],bx=P[k*2],bz=P[k*2+1],L=Math.hypot(bx-ax,bz-az),ux=(bx-ax)/L,uz=(bz-az)/L;let nx=uz,nz=-ux;if(dentro(ax+ux*L/2+nx*.6,az+uz*L/2+nz*.6)==o){nx=-nx;nz=-nz}
    for(const fila of[1.5,3.9])for(let s=.9,j=0;s<L-.5;s+=2.3,j++){const x=ax+ux*s+nx*fila,z=az+uz*s+nz*fila;if(dentro(x,z)||borde(x,z,4)<(fila>2?1.4:.55))continue;ex(j%2?'velador':'veladors',x,z,j*.7,1,1,borde(x,z,4)>1.3?.45:0)}}
}
