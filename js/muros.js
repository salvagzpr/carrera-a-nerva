// Casas de La Puebla con materiales de verdad: las paredes llevan textura fotográfica a tamaño real y cada puerta, ventana, reja o balcón es una pieza aparte, metida en su hueco.
// La ficha de cada fachada (js/frentes.js) dice qué hay y dónde; aquí se levanta. Las texturas salen de fuente/materiales.py y fuente/piezas_fachada.py.
import * as T from '../vendor/three.min.js';
import {M,base,cubierta,azar,mezcla,lim,dentro} from './mapa.js';
import {UP} from './paisaje.js';
import {porCapas,imagen} from './texturas.js';
import {PZ} from './piezas-fachada.js';
import {ficha,ROTULOS,CALLES} from './casas.js';
export const LISO=0,LLANA=1,PICADO=2,LAD=3,TOSCO=4,PIEDRA=5,GRANITO=6,MARMOL=7,AZU=8,SEV=9,HORM=10,ROTO=11,CHAPA=12,TEJA=13,BALDOSA=14,TABLA=15;
/** Metros que mide cada textura. */
const ESC=[2.6,2.2,1.5,1.75,.98,2.1,1.25,1.9,1.6,1.3,3.4,2.6,1.6,4.6,1.5,1.5];
const MT={pin:LISO,lad:LAD,azu:AZU,pie:PIEDRA,gra:GRANITO,mar:MARMOL,sev:SEV,cuad:SEV,rombos:AZU,flor:SEV,tos:TOSCO,roto:ROTO,hor:HORM,cha:CHAPA,tab:TABLA,lla:LLANA,pic:PICADO};
const ID=new Map(PZ.map((p,i)=>[p[0],i])),CAL=[ID.get('rej0'),ID.get('blt0')],movil=matchMedia('(pointer:coarse)').matches,AA=!movil||globalThis.devicePixelRatio<2.5;
const X={mur:{value:null},rel:{value:null},pz:{value:null},pzr:{value:null},rot:{value:null}};
/** Rótulos de bares y comercios: el nombre en letra corriente, sin logotipos. */
const RT=new Map(),RW=512,RH=72;function rotulos(){const l=[...new Map(ROTULOS.map(r=>[r.t+r.c,r])).values()],N=Math.ceil(l.length/2)||1,ca=[...CALLES],c=document.createElement('canvas');c.width=RW*2;c.height=RH*N+Math.ceil(ca.length/8)*72;const g=c.getContext('2d');g.textAlign='center';g.textBaseline='middle';
  l.forEach((r,i)=>{const x=i%2*RW,y=(i>>1)*RH,h=r.t.length%3;g.fillStyle=r.c[0];g.fillRect(x,y,RW,RH);g.fillStyle=r.c[1];g.font=['900 44px Overpass,Arial Black,sans-serif','italic 700 46px Georgia,serif','700 46px Georgia,serif'][h];const w=g.measureText(r.t).width,k=Math.min(1,(RW-40)/w);g.save();g.translate(x+RW/2,y+RH/2+3);g.scale(k,k);g.fillText(r.t,0,0);g.restore();g.strokeStyle=r.c[1];g.globalAlpha=.55;g.lineWidth=3;g.strokeRect(x+7,y+7,RW-14,RH-14);g.globalAlpha=1;RT.set(r.t+r.c,[x/c.width,y/c.height,(x+RW)/c.width,(y+RH)/c.height,Math.min(1,w/(RW-40))])});
  /* placas de calle: azulejo blanco con filo y letra azules */ca.forEach((n,i)=>{const x=i%8*128,y=RH*N+(i>>3)*72,p=n.split(' '),a=/^(Calle|Plaza|Avenida)$/.test(p[0])?p.shift():'',b=p.join(' ').toUpperCase();g.fillStyle='#f5f3ea';g.fillRect(x,y,128,72);g.strokeStyle='#24509a';g.lineWidth=3;g.strokeRect(x+4,y+4,120,64);g.fillStyle='#1d3f80';g.font='700 13px Georgia,serif';g.fillText(a.toUpperCase(),x+64,y+18);const ws=b.split(' ');let L=[b];g.font='700 20px Georgia,serif';if(g.measureText(b).width>112&&ws.length>1){let k=1;while(k<ws.length-1&&ws.slice(0,k).join(' ').length<b.length/2-2)k++;L=[ws.slice(0,k).join(' '),ws.slice(k).join(' ')]}L.forEach((s,j)=>{g.save();g.translate(x+64,y+(L.length>1?35+j*19:45));const k=Math.min(1,110/g.measureText(s).width);g.scale(k,k);g.fillText(s,0,0);g.restore()});RT.set('calle:'+n,[x/c.width,y/c.height,(x+128)/c.width,(y+72)/c.height])});
  const t=new T.CanvasTexture(c);t.flipY=false;t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;X.rot.value=t}
/** n: lado de cada capa de material. */
export async function carga(n=512){const[a,b,c,d]=await Promise.all(['muros','muros-relieve','piezas','piezas-relieve'].map(f=>imagen('texturas/'+f+'.webp?v=1')));X.mur.value=porCapas(a,n,16,true);X.rel.value=porCapas(b,n,16,false);
  const t=(i,s)=>{const t=new T.Texture(i);t.premultiplyAlpha=false;t.colorSpace=s?T.SRGBColorSpace:T.NoColorSpace;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.anisotropy=movil?4:8;t.flipY=false;t.needsUpdate=true;return t};X.pz.value=t(c,1);X.pzr.value=t(d,0)}
// ---------- Material ----------
/** co: tono y fondo del hueco. mt: pieza o capa; clase (0 pared, 1 hueco, 2 pieza plana, 3 pieza calada que se repite) más cuatro veces la persiana; ancho y alto. */
/* Van dos: el de las paredes, que no descarta ningún punto (así la tarjeta se ahorra pintar lo que queda tapado), y el de rejas y barandas, que sí. */
export function material(U,calado){if(!calado)rotulos();const m=new T.MeshLambertMaterial({side:T.FrontSide});m.alphaToCoverage=!!calado&&AA;m.defines=calado?{CALADO:1}:{};
  const comun=`uniform vec4 uPz[${PZ.length}];uniform vec2 uTa[${PZ.length}];`;
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,{uMur:X.mur,uRel:X.rel,uPie:X.pz,uPir:X.pzr,uRot:X.rot,uPz:{value:PZ.map(p=>new T.Vector4(p[1],1-p[2]-p[4],p[3],p[4]))},uTa:{value:PZ.map(p=>new T.Vector2(p[5],p[6]))},mojado:U.mojado,uNoche:U.noche,uCielo:UP.cielo});
    s.vertexShader='attribute vec4 co;attribute vec4 mt;attribute vec2 me;varying vec3 vP;varying vec3 vNo;varying vec2 vM;varying vec4 vCo;varying vec4 vMt;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvP=position;vNo=normal;vM=me;vCo=vec4(pow(co.rgb,vec3(2.2)),floor(co.a*255.+.5));vMt=floor(mt*255.+.5);');
    s.fragmentShader=`precision highp sampler2DArray;uniform sampler2DArray uMur,uRel;uniform sampler2D uPie,uPir,uRot;${comun}uniform float uNoche,mojado;uniform vec3 uCielo;varying vec3 vP;varying vec3 vNo;varying vec2 vM;varying vec4 vCo;varying vec4 vMt;
const float ES[16]=float[16](${ESC.map(v=>v.toFixed(2)).join()});
vec3 nM=vec3(0.,0.,1.),tM,bM;vec2 rl=vec2(0.);float gl=0.,cri=0.,luzV=0.;
float mh(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*7.13);}
float mn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mh(i),mh(i+vec2(1,0)),f.x),mix(mh(i+vec2(0,1)),mh(i+vec2(1,1)),f.x),f.y);}
/* pieza k en el punto q (0 a 1, con el cero abajo) */
vec4 pieza(int k,vec2 q,vec2 dx,vec2 dy,out vec3 r){vec4 z=uPz[k];vec2 u=vec2(z.x+q.x*z.z,z.y+(1.-q.y)*z.w),a=vec2(z.z,-z.w);r=textureGrad(uPir,u,dx*a,dy*a).rgb;return textureGrad(uPie,u,dx*a,dy*a);}
\n`+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
{ vec4 vM4=floor(vMt+.5);/* sin «flat»: en Windows y en iPhone obliga a la tarjeta a rehacer los triángulos y costaba el doble */int ca=int(vM4.x+.5);float kd=mod(vM4.y,4.),pe=floor(vM4.y*.25)/63.,dist=length(vP-cameraPosition);vec3 Vd=(vP-cameraPosition)/dist,n0=normalize(vNo);
  tM=abs(n0.y)>.995?vec3(1.,0.,0.):normalize(vec3(n0.z,0.,-n0.x));bM=cross(n0,tM);vec2 P=vM,dX=dFdx(P),dY=dFdy(P);float cer=1.-smoothstep(16.,60.,dist);vec3 al;
#ifndef CALADO
  if(kd<.5){ vec2 q=P/ES[ca];al=texture(uMur,vec3(q,float(ca))).rgb*4.673;
    if(ca<3)al=mix(vec3(1.),mix(al,texture(uMur,vec3(mat2(.8,.6,-.6,.8)*q*.37+.31,float(ca))).rgb*4.673,.45),.62)*1.22;
    vec3 r=texture(uRel,vec3(q,float(ca))).rgb;if(ca==11){/* solo se ha caído a rodales */float k=smoothstep(.56,.66,mn(P*.41+3.)*.7+mn(P*2.3)*.3);vec2 q2=P/1.5;al=mix(mix(vec3(1.),texture(uMur,vec3(q2,2.)).rgb*4.673,.6)*1.12,al,k);r=mix(texture(uRel,vec3(q2,2.)).rgb,r,k);}rl=(r.rg*2.-1.)*cer*(ca<2?.45:ca==2?.7:1.);gl=r.b*(ca>5&&ca<10?1.:ca==0?.12:.05);
    al*=vCo.rgb*(ca==9?.214*4.673:1.);
    if(vMt.z>.5&&n0.y<.5){ /* lo que deja el tiempo: salpicaduras al pie, churretes de lluvia y manchas suaves */
      float h=P.y+mn(P*vec2(1.3,2.))*.35,ch=smoothstep(.56,.95,mn(vec2(P.x*4.3,P.y*.22)))*smoothstep(-.6,2.6,P.y),ma=mn(P*.45+7.);al*=mix(vec3(.72,.67,.59),vec3(1.),smoothstep(-.05,.55,h))*(1.-ch*vec3(.09,.105,.125))*(.96+.07*ma);}
    else if(n0.y>.5)al*=.84+.3*mn(vP.xz*.6); }
  else if(kd<1.5){ /* hueco: se mira a través de la boca y se ve el fondo o una jamba */
    vec2 S=vMt.zw/255.*vec2(6.,4.);float cA=floor(vCo.a+.5),D=floor(cA/8.)*.02,re=mod(cA,8.);vec3 v=vec3(dot(Vd,tM),dot(Vd,bM),dot(Vd,n0));v.z=min(v.z,-.09);vec2 k=v.xy/-v.z,q=P+k*D;vec3 r;float cua=1.;
    if(q.x>0.&&q.x<S.x&&q.y>0.&&q.y<S.y){ vec2 u=q/S;vec4 c=pieza(ca,u,dX/S,dY/S,r);al=mix(c.rgb,c.rgb*4.673*vCo.rgb,r.b);cri=clamp((1.-c.a)*1.12,0.,1.);rl=(r.rg*2.-1.)*cer;luzV=cri;
      float yp=S.y*(1.-pe);if(pe>.03){vec2 w=P+k*max(0.,D-.05);if(w.y>yp&&w.x>0.&&w.x<S.x){vec3 r2;vec4 c2=pieza(${ID.get('pers')},fract(w),dX,dY,r2);al=c2.rgb*4.673*(r.b>.5?vCo.rgb:vCo.rgb);rl=(r2.rg*2.-1.)*cer*.8;cri=luzV=0.;al*=mix(.55,1.,smoothstep(0.,.03,w.y-yp));}else if(q.y>yp-.16)al*=mix(.5,1.,smoothstep(0.,.16,yp-q.y));}
      vec2 o=min(q,S-q);cua=mix(.5,1.,smoothstep(0.,.16,o.x))*mix(.34,1.,smoothstep(0.,.38,S.y-q.y))*mix(.75,1.,smoothstep(0.,.1,q.y));if(D<.05)cua=1.; }
    else{ float tx=k.x>0.?(S.x-P.x)/k.x:P.x/max(-k.x,1e-4),ty=k.y>0.?(S.y-P.y)/k.y:P.y/max(-k.y,1e-4),t=min(tx,ty)/max(D,.01);vec3 j=tx<ty?-sign(k.x)*tM:-sign(k.y)*bM;al=vec3(.80,.765,.69)*(.9+.14*mn((P+k*min(tx,ty))*9.));cua=mix(1.,.5,clamp(t,0.,1.))*(tx<ty?1.:k.y>0.?.6:1.05);nM=j;tM=vec3(0.);bM=vec3(0.);rl=vec2(0.);}
    al*=cua;cri*=cua;
    if(re>.5){ /* reja pintada a ras de pared, en las calles por donde no se corre */vec3 r3;int rk=${ID.get('rej0')}+int(re)-1;vec4 c=pieza(rk,P/S,dX/S,dY/S,r3);float a=c.a;vec3 r4;float so=pieza(rk,clamp((P+vec2(.05,.07))/S,0.,1.),dX/S,dY/S,r4).a;al*=1.-.4*so;al=mix(al,c.rgb,a);cri*=1.-a;luzV*=1.-a;} }
  else if(ca>249){al=texture(uRot,P).rgb;gl=.12;luzV=.6;}
  else
#endif
  { vec2 S=vMt.zw/255.*vec2(6.,4.),u=P/S;if(kd>2.5)u.x=fract(u.x);vec3 r;vec4 c=pieza(ca,u,dX/S,dY/S,r);al=mix(c.rgb,c.rgb*4.673*vCo.rgb,r.b);rl=(r.rg*2.-1.)*cer;
    
#ifdef CALADO
{float w=max(fwidth(c.a),.02),a=clamp((c.a-.42)/w+.5,0.,1.);a*=1.-smoothstep(60.,95.,dist);if(a<${AA?'.06':'.5'})discard;diffuseColor.a=a;}
#endif
 }
  if(kd<1.5&&nM.z==1.&&nM.x==0.)nM=n0;else if(kd>1.5)nM=n0;
  diffuseColor.rgb=al*(1.-mojado*.16*(1.-cri)); }`)
    .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nnormal=normalize((viewMatrix*vec4(normalize(nM+(tM*rl.x+bM*rl.y)*.9),0.)).xyz);')
    .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
{ vec3 V=normalize(cameraPosition-vP),N2=normalize(nM+(tM*rl.x+bM*rl.y)*.25);float nv=max(dot(V,N2),0.),fr=pow(1.-nv,4.);vec3 R=reflect(-V,N2);vec3 ci=uCielo*mix(.42,1.,smoothstep(-.1,.45,R.y));
  totalEmissiveRadiance+=ci*(cri*(.07+.8*fr)+gl*(.03+.34*fr)*(1.+mojado))*(1.-uNoche*.72);
  if(luzV>.3&&uNoche>.02){vec2 id=floor(vP.xz*.55)+floor(vP.y*.34)*7.;float h=mh(id+3.1);if(h<.46)totalEmissiveRadiance+=luzV*uNoche*diffuseColor.rgb*mix(vec3(7.,4.4,2.0),vec3(4.6,5.,6.),step(.38,h))*(.5+h);}}`)
  };m.customProgramCacheKey=()=>calado?'rejas':'muros';return m}
// ---------- Malla ----------
const C=new T.Color(),cache=new Map(),hex=c=>{let v=cache.get(c);if(!v){C.set(c).convertLinearToSRGB();cache.set(c,v=[C.r*255|0,C.g*255|0,C.b*255|0])}return v},baja=(c,k)=>hex(c).map(v=>Math.min(255,v*k|0));
class Malla{constructor(){this.P=[];this.N=[];this.C=[];this.Me=[];this.Mt=[];this.I=[];/* lo que solo se ve de cerca: rejas, molduras, cantos */this.J=[];/* lo calado: rejas, barandas y balaustradas */this.K=[];this.det=0}
  /** Cuadrilátero en sentido antihorario visto de frente, desde abajo a la izquierda. me: metros de cada esquina. */
  q(a,b,c,d,n,me,co,mt){const i=this.P.length/3;this.P.push(...a,...b,...c,...d);for(let k=0;k<4;k++){this.N.push(n[0]*127,n[1]*127,n[2]*127,0);this.C.push(co[0],co[1],co[2],co[3]||0);this.Mt.push(mt[0],mt[1],mt[2],mt[3])}this.Me.push(...me);(mt[1]>1&&mt[0]>=CAL[0]&&mt[0]<=CAL[1]?this.K:this.det?this.J:this.I).push(i,i+1,i+2,i,i+2,i+3)}
  t(l,n,me,co,mt){const i=this.P.length/3;for(let k=0;k<3;k++){this.P.push(...l[k]);this.N.push(n[0]*127,n[1]*127,n[2]*127,0);this.C.push(co[0],co[1],co[2],0);this.Mt.push(mt[0],mt[1],mt[2],mt[3]);this.Me.push(...me[k])}(this.det?this.J:this.I).push(i,i+1,i+2)}
  /** Dos geometrías que comparten los vértices: la maciza y la calada. */
  geo(){const n=this.I.length;if(!n)return null;const at=(A,l,s,z)=>new T.BufferAttribute(new A(l),s,z),W=this.P.length/3>65535?Uint32Array:Uint16Array,A={position:at(Float32Array,this.P,3),normal:at(Int8Array,this.N,4,true),co:at(Uint8Array,this.C,4,true),mt:at(Uint8Array,this.Mt,4,true),me:at(Float32Array,this.Me,2)},hace=I=>{const g=new T.BufferGeometry();for(const k in A)g.setAttribute(k,A[k]);g.setIndex(new T.BufferAttribute(new W(I),1));return g};
    const g=hace(this.I.concat(this.J));g.computeBoundingSphere();g.userData.lod=[n,n+this.J.length];const k=this.K.length?hace(this.K):null;if(k)k.boundingSphere=g.boundingSphere.clone();return[g,k]}}
const capaDe=(m,h=0)=>Array.isArray(m)?[MT[m[0]]??LISO,m[0]=='flor'||m[0]=='cuad'||m[0]=='sev'?'#ffffff':m[1]||'#cdab80']:[[LISO,LISO,LISO,PICADO,LISO,PICADO][h%6],m||'#fbf9f3'];
const S6=w=>Math.max(1,Math.min(255,Math.round(w/6*255))),S4=a=>Math.max(1,Math.min(255,Math.round(a/4*255)));
/** Plano de una pared, para colocar cosas encima en metros: x hacia la derecha visto desde la calle, y hacia arriba desde la acera, z hacia fuera. */
class Plano{constructor(m,A,B,y){/* A izquierda, B derecha vistos desde fuera */this.m=m;this.A=A;this.y=y;const l=this.L=Math.hypot(B[0]-A[0],B[1]-A[1])||1e-6;this.rx=(B[0]-A[0])/l;this.rz=(B[1]-A[1])/l;this.n=[-this.rz,0,this.rx]}
  p(x,y,z=0){return[this.A[0]+this.rx*x+this.n[0]*z,this.y+y,this.A[1]+this.rz*x+this.n[2]*z]}
  cara(x0,x1,y0,y1,z,co,mt,me){this.m.q(this.p(x0,y0,z),this.p(x1,y0,z),this.p(x1,y1,z),this.p(x0,y1,z),this.n,me||[x0,y0,x1,y0,x1,y1,x0,y1],co,mt)}
  /** Trozo de pared con alturas distintas a cada lado. */
  muro(x0,x1,y0,ya,yb,ca,col,viejo=1,z=0){this.m.q(this.p(x0,y0,z),this.p(x1,y0,z),this.p(x1,yb,z),this.p(x0,ya,z),this.n,[x0,y0,x1,y0,x1,yb,x0,ya],hex(col),[ca,0,viejo,0])}
  /** Bloque pegado a la pared: frente, canto de arriba, de abajo y los lados. */
  bloque(x0,x1,y0,y1,z,ca,col,viejo=0,lados=3){const c=Array.isArray(col)?col:hex(col),mt=[ca,0,viejo,0],r=[this.rx,0,this.rz];this.cara(x0,x1,y0,y1,z,c,mt);const d=this.m.det;this.m.det=1;this.m.q(this.p(x0,y1,z),this.p(x1,y1,z),this.p(x1,y1,0),this.p(x0,y1,0),[0,1,0],[x0,0,x1,0,x1,z,x0,z],c,mt);if(lados&2)this.m.q(this.p(x0,y0,0),this.p(x1,y0,0),this.p(x1,y0,z),this.p(x0,y0,z),[0,-1,0],[x0,0,x1,0,x1,z,x0,z],c,mt);if(lados&1){this.m.q(this.p(x0,y0,0),this.p(x0,y0,z),this.p(x0,y1,z),this.p(x0,y1,0),r.map(v=>-v),[0,y0,z,y0,z,y1,0,y1],c,mt);this.m.q(this.p(x1,y0,z),this.p(x1,y0,0),this.p(x1,y1,0),this.p(x1,y1,z),r,[0,y0,z,y0,z,y1,0,y1],c,mt)}this.m.det=d}
  hueco(x,y,w,a,id,co,D,pe=0,re=0,z=.004){this.cara(x,x+w,y,y+a,z,[...co,Math.min(31,Math.round(D/.02))*8+re],[id,1+4*Math.round(lim(pe,0,1)*63),S6(w),S4(a)],[0,0,w,0,w,a,0,a])}
  pieza(x,y,w,a,z,id,co=[255,255,255],rep=0){this.cara(x,x+w,y,y+a,z,co,[id,rep?3:2,S6(rep||w),S4(a)],[0,0,w,0,w,a,0,a])}
  /** Pieza puesta de canto en x, de z0 a z1. iz: mira a la izquierda. */
  canto(x,y,a,z0,z1,id,iz,rep){const w=z1-z0,r=[this.rx,0,this.rz],mt=[id,3,S6(rep),S4(a)],co=[255,255,255];iz?this.m.q(this.p(x,y,z0),this.p(x,y,z1),this.p(x,y+a,z1),this.p(x,y+a,z0),r.map(v=>-v),[0,0,w,0,w,a,0,a],co,mt):this.m.q(this.p(x,y,z1),this.p(x,y,z0),this.p(x,y+a,z0),this.p(x,y+a,z1),r,[0,0,w,0,w,a,0,a],co,mt)}}
// ---------- Fachada ----------
const PERS=['#f1eee6','#e6e3da','#f1eee6','#d8d6ce','#8a6a4c','#c9c4b6','#f1eee6','#6f5540'],MAD=['#6b3f22','#55311c','#7a4a2a','#4a2a1a','#8a5a34'],claro=c=>{const[r,g,b]=hex(c);return r+g+b>430&&Math.max(r,g,b)-Math.min(r,g,b)<42},FORJA='#17191c';
const el=(r,...l)=>ID.get(l[r()*l.length|0]);
/** Levanta una ficha en el plano p, de x0 a x1, con H metros de alto. fino: con cantos y remates pequeños. */
export function fachada(p,f,x0,x1,H,r,fino,u0=0,u1=1){const W=x1-x0,es=f.h?lim(H/f.h,.8,1.25):1,h0=r()*97|0,[mc,mk]=capaDe(f.muro,h0),yf=f.franja?f.franja[0]*es:0,X=u=>x0+(u-u0)/(u1-u0)*W;
  p.muro(x0,x1,yf,H,H,mc,mk);if(yf){const[c,k]=capaDe(f.franja[1],h0+2);p.muro(x0,x1,0,yf,yf,c,k)}
  const z=f.zoc,hz=z?Math.min(z[0],H*.5):0;
  const hue=[];for(const q of f.hu||[]){const cx=X(q[1]);let w=q[2];if(q[0]=='b'){if(cx>x0&&cx<x1)hue.push([q[0],cx,Math.min(w,W-.5),q[3]]);continue}w=Math.min(w,W-.5);if(cx-w/2<x0+.1||cx+w/2>x1-.1){if(cx<x0-.3||cx>x1+.3)continue}const c=lim(cx,x0+w/2+.12,x1-w/2-.12);if(q[0]!='v'&&hue.some(h=>h[0]!='b'&&h[3]<1&&Math.abs(h[1]-c)<(h[2]+w)/2+.1)||hue.some(h=>h[0]!='b'&&Math.abs(h[1]-c)<(h[2]+w)/2+.12&&Math.abs(h[3]-q[3])<1.6))continue;hue.push([q[0],c,w,q[3]>2.6?q[3]*es:q[3],q[4],q[5]||{}])}
  // zócalo: se corta en puertas y cocheras
  if(z){const[c,k]=capaDe([z[1],z[2]]);for(const h of hue)if((h[0]=='v'||h[0]=='e')&&h[3]<hz&&h[3]>.1)p.bloque(h[1]-h[2]/2-(h[5].marco?.14:0),h[1]+h[2]/2+(h[5].marco?.14:0),-.25,h[3]-.05,.028,c,k,1,0);const co=hue.filter(h=>h[0]=='p'||h[0]=='g'||(h[0]=='v'||h[0]=='e')&&h[3]<hz).map(h=>[h[1]-h[2]/2-(h[5].marco?.14:0),h[1]+h[2]/2+(h[5].marco?.14:0)]).sort((a,b)=>a[0]-b[0]);let a=x0;const pon=(a,b)=>{if(b-a>.03){p.bloque(a,b,-.25,hz,.028,c,k,1,fino?1:0);if(f.lin)p.bloque(a,b,hz,hz+.06,.034,LISO,f.lin,0,0);else if(fino&&(c==AZU||c==SEV||c==GRANITO||c==MARMOL))p.bloque(a,b,hz,hz+.035,.04,MARMOL,'#d9d2c2',0,0)}};for(const[b,d]of co){pon(a,b);a=Math.max(a,d)}pon(a,x1)}
  const D=(v,fn)=>{const d=p.m.det;p.m.det=v;fn();p.m.det=d},marco=(...l)=>D(1,()=>marco_(...l)),marco_=(m,x,y,w,a,ab)=>{if(!m)return;const t=Array.isArray(m)?m:[m,.12],col=t[0][0]=='#',c=col?[LISO,t[0]]:capaDe([t[0],typeof t[1]=='string'?t[1]:'#cdab80']),g=typeof t[1]=='number'?t[1]:.16,z=.042,la=fino?1:0;p.bloque(x-g,x,y-(ab?0:g),y+a+g,z,c[0],c[1],0,la);p.bloque(x+w,x+w+g,y-(ab?0:g),y+a+g,z,c[0],c[1],0,la);p.bloque(x,x+w,y+a,y+a+g,z,c[0],c[1],0,la?2:0);if(!ab)p.bloque(x,x+w,y-g,y,z,c[0],c[1],0,0);if(col&&fino&&h0%3==0)p.bloque(x-g-.05,x+w+g+.05,y+a+g,y+a+g+.07,.09,LISO,t[0],0,3)};
  const balcon=(cx,w,y,d=.58,ba)=>{w=Math.min(w,2*Math.min(cx-x0,x1-cx)-.1);if(w<.8)return;const a=cx-w/2,b=cx+w/2,R=ba??(h0%5<3?'brn0':'brn1'),id=ID.get(R),t=PZ[id],losa=f.cor?.[1]?.[0]=='#'&&h0%2?f.cor[1]:'#e9e2d2';p.bloque(a,b,y-.14,y,d,LISO,losa,1);p.m.det=1;if(fino)p.bloque(a+.06,b-.06,y-.2,y-.14,d-.07,LISO,losa,0);p.m.det=0;p.pieza(a+.03,y,w-.06,1,d-.04,id,[255,255,255],(w-.06)/Math.max(1,Math.round(w/t[5])));p.m.det=1;p.canto(a+.03,y,1,.02,d-.04,id,1,t[5]);p.canto(b-.03,y,1,.02,d-.04,id,0,t[5]);p.cara(a,b,y+.975,y+1.015,d-.02,hex(FORJA),[LISO,0,0,0]);p.m.det=0};
  for(const[t,cx,w,y,a,o]of hue){const x=cx-w/2;
    if(t=='b'){balcon(cx,w,y*es);continue}
    if(y+a>H-.12)continue;
    if(t=='v'){const mad=o.mad||o.car&&!claro(o.car)||f.mad||!o.car&&h0%4==1,ba=a>1.9,ch=w<.86&&!ba,id=o.pz?ID.get(o.pz):w<.7&&a<.75?ID.get('vba0'):ch?el(r,'ves0','ves1'):ba?(w>2.05?ID.get('pte0'):mad?el(r,'pma0','pma1'):el(r,'pal0','pal1','pal2')):mad?el(r,'vma0','vma1','vma2'):el(r,'val0','val1','val2','val3'),pe=o.per??(r()<.66?.1+r()*.66:0),co=hex(o.pc||(mad?o.car||MAD[h0%5]:PERS[h0%8]));
      marco(o.marco,x,y,w,a,ba&&y>2.5);if(o.dintel)p.bloque(x-.28,x+w+.28,y+a+.16,y+a+.26,.13,LISO,'#c9a87c',0);p.hueco(x,y,w,a,id,co,.17,pe,0);p.m.det=1;
      if(!ba||y<2.5){const c=h0%3?[MARMOL,'#e6dfd0']:[AZU,'#a5573a'];p.bloque(x-.07,x+w+.07,y-.055,y,.1,c[0],c[1],0,fino?3:0)}
      if(o.reja){const id=ID.get(['rej0','rej1','rej2','rej0','rej0','rej1'][(h0+(o.reja|0))%6]),n=Math.max(1,Math.round(w/1.55)),e=.09,zr=fino&&!f.plano?.1:.03;p.pieza(x-e,y-.05,w+2*e,a+.12,zr,id,[255,255,255],(w+2*e)/n);if(zr>.05)for(const u of[x-e,x+w+e])for(const v of[y+.06,y+a-.05])p.m.q(p.p(u,v-.012,0),p.p(u,v-.012,zr),p.p(u,v+.012,zr),p.p(u,v+.012,0),[u<cx?-p.rx:p.rx,0,u<cx?-p.rz:p.rz],[0,0,zr,0,zr,.02,0,.02],hex(FORJA),[LISO,0,0,0])}
      p.m.det=0;if(o.bal)balcon(cx,o.bal,y,undefined,o.br);if(o.toldo)toldo(p,x-.1,x+w+.1,y+a+.1,.75,o.toldo)}
    else if(t=='p'){const h=o.c||'#4a2c1a',id=o.pz?ID.get(o.pz):o.hierro?(w>1.15?ID.get('can0'):ID.get('can1')):claro(h)?(w<1.1?ID.get('dal0'):ID.get('pal1')):w>1.1?el(r,'dca0','dca1','dca3','dca0'):el(r,'dca2','dca2','dmo0','dmo1');marco(o.marco,x,0,w,a,1);if(o.dintel)p.bloque(x-.28,x+w+.28,a+.16,a+.27,.13,LISO,'#c9a87c',0);p.hueco(x,0,w,a,id,hex(h),o.hierro?.3:.2);p.bloque(x-.1,x+w+.1,-.25,.13,.3,h0%2?GRANITO:MARMOL,h0%2?'#8d8a86':'#d8d0c0',0,fino?1:0)}
    else if(t=='g'){const h=o.c||'#8d9295',gris=claro(h)||hex(h).reduce((a,b)=>a+b)>330,id=o.pz?ID.get(o.pz):gris?el(r,'gse0','gla0','gla1','gse1','gen0'):el(r,'gse0','gla0','gma0','gla1');if(f.mg)marco([f.mg[0],f.mg[1]],x,0,w,a,1);else marco(o.marco||[f.lin||'#ddd6c8',.1],x,0,w,a,1);p.hueco(x,0,w,a,id,hex(h),.16)}
    else if(t=='m'){/* cierro: mirador acristalado */const d=.5,k=hex(o.c),T=(a,b)=>p.bloque(x,x+w,a,b,d+.06,LISO,o.c,0,3);T(y,y+.3);T(y+a-.18,y+a);p.hueco(x,y+.3,w,a-.48,ID.get('pte0'),k,.02,0,0,d);for(const[u,s]of[[x,-1],[x+w,1]]){const A=p.p(u,y+.3,s<0?0:d),B=p.p(u,y+.3,s<0?d:0),C=[B[0],B[1]+a-.48,B[2]],D=[A[0],A[1]+a-.48,A[2]];p.m.q(A,B,C,D,[p.rx*s,0,p.rz*s],[0,0,d,0,d,a-.48,0,a-.48],[...k,8],[ID.get('ves0'),1,S6(d),S4(a-.48)])}for(const u of[x+.05,x+w/2,x+w-.05])p.bloque(u-.04,u+.04,y+.3,y+a-.18,d+.05,LISO,o.c,0,1)}
    else if(t=='e'){/* escaparate o puerta de bar */p.hueco(x,y,w,a,ID.get(o.pz||(w>2.5?'esc1':'esc0')),hex(o.c||'#5a3b22'),.14);if(o.toldo){const tw=o.tw||w+.24,m=lim(o.tc!=null?X(o.tc):x+w/2,x0+tw/2+.05,x1-tw/2-.05);toldo(p,m-tw/2,m+tw/2,y+a+.34,1.05,o.toldo);f.to=m}}}
  if(f.calle&&fino){const r=RT.get('calle:'+f.calle);if(r&&H>3.2){const x=h0%2?x0+.3:x1-1.02,y=2.7,a=.405;p.m.det=1;p.bloque(x-.03,x+.75,y-.03,y+a+.03,.025,LISO,'#8d8f92',0,3);p.m.q(p.p(x,y,.03),p.p(x+.72,y,.03),p.p(x+.72,y+a,.03),p.p(x,y+a,.03),p.n,[r[0],r[3],r[2],r[3],r[2],r[1],r[0],r[1]],[255,255,255,0],[250,2,0,0]);p.m.det=0}}
  if(f.ro){const r=RT.get(f.ro.t+f.ro.c),e=hue.filter(h=>h[0]=='e'&&h[5]?.toldo)[0]||hue.filter(h=>h[0]=='e'||h[0]=='g')[0]||hue[0];if(r){const w=Math.min(W-.3,Math.max(1.6,r[4]*4.4)),y=Math.min((f.y1||3.4)-.28-w/RW*RH,2.85),x=lim(e?(f.to??e[1])-w/2:x0,x0+.15,x1-w-.15),a=w/RW*RH,z=e&&e[5]?.toldo?1.12:.1;if(z<1)p.bloque(x-.03,x+w+.03,y-.03,y+a+.03,z-.01,LISO,f.ro.c[0],0,3);const yy=z>1?y-.42:y;p.m.q(p.p(x,yy,z),p.p(x+w,yy,z),p.p(x+w,yy+a,z),p.p(x,yy+a,z),p.n,[r[0],r[3],r[2],r[3],r[2],r[1],r[0],r[1]],[255,255,255,0],[250,2,0,0])}}
  // remate
  const c1=f.cor;if(c1){const[t,q]=c1,c=q?.[0]=='#'?q:q?'#c29a60':'#e2cba6';if(t=='mold'){p.bloque(x0,x1,H-.42,H-.3,.09,LISO,c,0,fino?3:0);p.bloque(x0,x1,H-.2,H,.17,LISO,c,0,fino?3:2)}else if(t=='banda')p.bloque(x0,x1,H-.28,H-.06,.06,LISO,c,0,fino?3:0);else if(t=='lad')p.bloque(x0,x1,H-.72,H,.045,LAD,c,0,fino?3:0);else if(t=='lad2'||t=='lad3')p.bloque(x0,x1,H-(t=='lad2'?1.5:1.1),H,.05,LAD,c,0,fino?3:0);else if(t=='teja')tejadillo(p,x0,x1,H-.05);else if(t=='almena'){p.bloque(x0,x1,H-.95,H-.82,.13,LISO,c,0);const m=Math.max(2,Math.round(W/2.4));for(let i=0;i<=m;i++){const x=lim(x0+i*W/m-.15,x0,x1-.3);p.bloque(x,x+.3,H-.82,H+.04,.06,LISO,c,0)}}else if(t=='rombos')p.bloque(x0,x1,H-.54,H-.07,.05,SEV,'#ffffff',0,fino?3:0)}
  if(f.pil)for(const x of[x0,x1-.32]){const[c,k]=Array.isArray(f.pil)?capaDe(f.pil):f.cor?.[0]=='mold'&&f.pil[0]=='#'&&f.hu?.length&&f.y1?[LISO,f.pil]:[LAD,f.pil];p.bloque(x,x+.32,0,H,.06,c,k,1)}
  if(f.tapia)return;
  // cables, contador, aire y bajante
  p.m.det=1;  if(fino){const y=Math.min(H-.5,3.05+(h0%5)*.06);let a=p.p(x0,y,.05);const n=Math.max(1,Math.round(W/1.7));for(let i=0;i<n;i++){const u=x0+W*i/n,w=x0+W*(i+1)/n,m=(u+w)/2;for(const[s,e,ys,ye]of[[u,m,y,y-.05],[m,w,y-.05,y]])p.m.q(p.p(s,ys-.022,.05),p.p(e,ye-.022,.05),p.p(e,ye,.05),p.p(s,ys,.05),p.n,[0,0,1,0,1,.02,0,.02],[38,38,40],[LISO,0,0,0])}
    const libre=(x,y,w,a)=>!hue.some(h=>h[0]!='b'&&Math.abs(h[1]-x-w/2)<(h[2]+w)/2+.16&&h[3]<y+a+.1&&h[3]+h[4]>y-.1);
    for(const x of[x1-.72,x0+.2])if(libre(x,1.25,.5,.66)){p.pieza(x,1.3,.42,.54,.02,ID.get(h0%2?'arm0':'arm1'));break}
    if(h0%7<3&&!f.ro)for(const[x,y]of[[x0+.25,2.5],[x1-1.1,2.5],[x0+.3,5.3*es],[x1-1.15,5.3*es]])if(y+.7<H&&libre(x,y,.84,.6)){p.bloque(x,x+.84,y,y+.58,.3,LISO,'#dedfd9',0,3);p.pieza(x,y,.84,.58,.302,ID.get('air0'));break}
    if(h0%3==0&&H>4){const x=h0%2?x0+.1:x1-.2;if(libre(x,.3,.1,H-1)){p.bloque(x,x+.09,.1,H-.3,.1,LISO,h0%4<2?'#dcd6c8':'#8f8a80',1,1)}}}p.m.det=0}
function toldo(p,a,b,y,d,col){const m=Math.max(3,Math.round((b-a)/.34)),k=hex(col),bl=hex('#f0ead9'),L=Math.hypot(.5,d),n=[p.n[0]*.5/L*1.2,d/L,p.n[2]*.5/L*1.2];for(let i=0;i<m;i++){const u=a+(b-a)*i/m,w=a+(b-a)*(i+1)/m,c=i%2?bl:k;p.m.q(p.p(u,y-.5,d),p.p(w,y-.5,d),p.p(w,y,.03),p.p(u,y,.03),n,[u,0,w,0,w,L,u,L],c,[LISO,0,0,0]);p.m.q(p.p(w,y-.5,d),p.p(u,y-.5,d),p.p(u,y,.03),p.p(w,y,.03),[0,-1,0],[u,0,w,0,w,L,u,L],c.map(v=>v*.7|0),[LISO,0,0,0]);p.cara(u,w,y-.72,y-.5,d,c,[LISO,0,0,0])}}
/** Remate de teja volado sobre la fachada. */
function tejadillo(p,a,b,y){const d=.34,L=Math.hypot(d,.16);p.m.q(p.p(a,y-.02,d),p.p(b,y-.02,d),p.p(b,y+.14,-.05),p.p(a,y+.14,-.05),[p.n[0]*.42,.9,p.n[2]*.42],[a,0,b,0,b,L,a,L],hex('#b5603c'),[TEJA,0,0,0]);p.cara(a,b,y-.1,y-.02,d,hex('#9a5234'),[LISO,0,0,0]);p.m.q(p.p(a,y-.1,0),p.p(b,y-.1,0),p.p(b,y-.1,d),p.p(a,y-.1,d),[0,-1,0],[a,0,b,0,b,d,a,d],hex('#a98a6c'),[LISO,0,0,0])}
// ---------- Edificio entero ----------
const lin=v=>v<.04045?v/12.92:((v+.055)/1.055)**2.4,aSRGB=v=>Math.round(255*(v<=.0031308?v*12.92:1.055*Math.min(1,v)**(1/2.4)-.055));
const PRET=['brn1','brn0','blt0','brn1'];
/** Casa con su planta del Catastro y su cubierta de la nube LiDAR. cota(o,i): altura de la acera en esa pared. */
export function casa(m,o,cota,fino){if(o.oculto)return;const r=azar(mezcla(o.x*10,o.z*10)),P=o.p,n=P.length/2,q=o.te??={h:base(o.x,o.z)+o.f*3.15,mi:base(o.x,o.z)+o.f*3.15,pre:.85,c:0xccb,t:false},es=[],h9=mezcla(o.x*10,o.z*10,5)>>>0;let mn=1e9;for(let i=0;i<n;i++){es.push([P[i*2],P[i*2+1]]);mn=Math.min(mn,base(P[i*2],P[i*2+1]))}
  const RO=(x,z)=>cubierta(o,x,z),lado=v=>(v[0]-o.x)*q.ca+(v[1]-o.z)*q.sa-q.r,L4=v=>lin(v/15),kc=[L4(q.c>>8),L4(q.c>>4&15),L4(q.c&15)],teja=q.t&&kc[0]>kc[2]*1.5,
    PB=['#ffffff','#f7efe0','#fbf7ee','#f3e6cf','#ffffff','#efdcb8','#fdfaf3'],col=o.col||PB[h9%7],nave=o.s==4,pub=o.s==5||o.s==6,
    med=o.lad?[LAD,o.col||'#c98a62']:nave?[CHAPA,['#cfd3d4','#c3cbd0','#d9dbd8','#b9c4bd'][h9%4]]:o.col?[LISO,o.col]:o.x>-1260&&h9%100<17?[TOSCO,'#cfa487']:h9%100<24?[ROTO,'#efe6d6']:h9%100<62?[PICADO,col]:[LISO,col],br=q.pre>=.5&&o.fi?o.fi.R?0:1:q.pre>=.7&&!o.col&&o.s==0?r():1;
  for(let i=0;i<n;i++){const a=es[i],b=es[(i+1)%n],Lg=Math.hypot(b[0]-a[0],b[1]-a[1]);if(Lg<.05)continue;const t=+o.fl[i],ya=RO(...a),yb=RO(...b),y1=cota(o,i),y0=Math.min(base(...a),base(...b))-.6;/* visto desde fuera, b queda a la izquierda */const p=new Plano(m,b,a,y1),hu=v=>p.L*v,Y=v=>v-y1;
    const tr=[];if(q.t&&lado(a)*lado(b)<-.01){const k=lado(a)/(lado(a)-lado(b));tr.push([0,Lg*(1-k),yb,q.h],[Lg*(1-k),Lg,q.h,ya])}else tr.push([0,Lg,yb,ya]);
    if(t==3){if(q.pre)for(const[u,v,A,B]of tr)p.muro(u,v,Y(Math.min(A,B)-.3),Y(A+q.pre),Y(B+q.pre),med[0],med[1],0)}
    else{const fr=o.fr?.[i],tope=q.t?Math.min(ya,yb):q.mi+q.pre,HF=tope-y1;
      if(fr&&HF>2){for(const[t0,t1,c,u0,u1]of fr){const f=c.rec?ficha(c,Lg,HF):c.f;c.m0=f.muro;fachada(p,f,hu(t0),hu(t1),HF,r,fino,u0/c.W,u1/c.W)}p.muro(0,Lg,Y(y0),.02,.02,HORM,'#8d8779',0);for(const[u,v,A,B]of tr)if(Math.max(A,B)+q.pre>tope+.02){const[c,k]=capaDe(fr[0][2].m0,h9);p.muro(u,v,HF,Math.max(HF,Y(A+q.pre)),Math.max(HF,Y(B+q.pre)),c,k,0)}}
      else{for(const[u,v,A,B]of tr)p.muro(u,v,Y(y0),Y(A+q.pre),Y(B+q.pre),med[0],med[1]);
        /* ventanas de las paredes de atrás y de los costados */if(t==2&&Lg>3.4&&HF>2.6&&!nave&&!o.sinV){const k=Math.max(1,Math.round(Lg/4.2)),fl=Math.max(1,Math.min(o.f,Math.round(HF/3.1)));for(let f=0;f<fl;f++)for(let j=0;j<k;j++){if(r()<.34)continue;const w=r()<.35?.6:1.15,a=w<.7?.6:1.2,x=Lg*(j+.5)/k-w/2+(r()-.5)*.5,y=f*HF/fl+1.05;if(x<.2||x+w>Lg-.2||y+a>HF-.25)continue;p.hueco(x,y,w,a,w<.7?ID.get('vba0'):el(r,'val0','val1','val2','val3'),hex(PERS[h9%8]),.15,r()<.6?.15+r()*.7:0,w>.7&&f==0&&r()<.6?2:0);if(fino)p.bloque(x-.06,x+w+.06,y-.05,y,.08,MARMOL,'#e6dfd0',0,0)}}
        if(nave&&t==1&&Lg>6){p.bloque(0,Lg,-.3,1,.02,HORM,'#b9b6ad',1,0);const k=Math.max(1,Math.floor(Lg/11));for(let j=0;j<k;j++){const w=Math.min(4.2,Lg/k-2),a=Math.min(4,HF-1),x=Lg*(j+.5)/k-w/2;p.hueco(x,0,w,a,el(r,'gen0','gla1','gse1'),hex(['#8d9295','#3f5f8a','#a3a8aa','#7a2f26'][h9%4]),.12);if(x>1.6)p.hueco(x-1.3,0,.95,2.1,ID.get('dch0'),hex('#7f868a'),.1)}p.bloque(0,Lg,HF-.5,HF,.05,CHAPA,['#3f6f9a','#8a2f26','#4a5256','#3f6f9a'][h9%4],0,0)}}
      /* barandilla de forja o balaustrada sobre el pretil, como en media Puebla */
      if(t==1&&br<.55&&Lg>2.4){const Yp=Y(Math.max(ya,yb)+q.pre),bl=o.fi?o.fi.R=='B':h9%4==2,id=ID.get(bl?'blt0':PRET[h9%4*(h9%4!=2)]),al=bl?.52:.62,re=PZ[id][5]*(bl?.84:.62);p.pieza(.08,Yp,Lg-.16,al,-.08,id,hex('#f6efe0'),(Lg-.16)/Math.max(1,Math.round(Lg/re)));m.q(p.p(Lg-.08,Yp,-.09),p.p(.08,Yp,-.09),p.p(.08,Yp+al,-.09),p.p(Lg-.08,Yp+al,-.09),[-p.n[0],0,-p.n[2]],[0,0,Lg,0,Lg,al,0,al],hex('#f6efe0'),[id,3,S6(re),S4(al)]);if(!bl)p.cara(.06,Lg-.06,Yp+al-.03,Yp+al+.01,-.06,hex(FORJA),[LISO,0,0,0])}}
    if(q.pre){/* por dentro y por encima del pretil */const g=.16,pa=new Plano(m,a,b,y1);pa.muro(0,Lg,Y(Math.min(ya,yb)-.05),Y(ya+q.pre),Y(yb+q.pre),PICADO,'#e9e0d0',0,g);if(Math.abs(ya-yb)<.05)m.q(p.p(0,Y(yb+q.pre),0),p.p(Lg,Y(ya+q.pre),0),p.p(Lg,Y(ya+q.pre),-g),p.p(0,Y(yb+q.pre),-g),[0,1,0],[0,0,Lg,0,Lg,g,0,g],hex(h9%3?'#b9744e':'#ece4d4'),[h9%3?BALDOSA:LISO,0,0,0])}
    else if(q.t&&t&&t!=3){const e=.3,N=p.n,hz=hex(teja?'#b5603c':'#c5c9c9'),c=teja?TEJA:CHAPA;for(const[u,v]of tr){const A=p.p(u,0),B=p.p(v,0),A2=p.p(u,0,e),B2=p.p(v,0,e),ha=RO(A[0],A[2])+.03,hb=RO(B[0],B[2])+.03,ua=RO(A2[0],A2[2])+.03,ub=RO(B2[0],B2[2])+.03;m.q([A2[0],ua,A2[2]],[B2[0],ub,B2[2]],[B[0],hb,B[2]],[A[0],ha,A[2]],[N[0]*.3,.95,N[2]*.3],[u,0,v,0,v,e,u,e],hz,[c,0,0,0]);m.q([A2[0],ua-.11,A2[2]],[B2[0],ub-.11,B2[2]],[B2[0],ub,B2[2]],[A2[0],ua,A2[2]],N,[u,0,v,0,v,.1,u,.1],hex(teja?'#8f4a2e':'#aeb3b3'),[LISO,0,0,0]);m.q([A[0],ha-.14,A[2]],[B[0],hb-.14,B[2]],[B2[0],ub-.11,B2[2]],[A2[0],ua-.11,A2[2]],[0,-1,0],[u,0,v,0,v,e,u,e],hex('#b7a48c'),[LISO,0,0,0])}}}
  // cubierta
  const llana=(pol,Yf,N3,co,mt,me)=>{for(const t of T.ShapeUtils.triangulateShape(pol.map(v=>new T.Vector2(v[0],-v[1])),[])){const[a,b,d]=t.map(i=>pol[i]),s=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])>0;const l=s?[a,d,b]:[a,b,d];m.t(l.map(e=>[e[0],Yf(...e),e[1]]),N3,l.map(me),co,mt)}};
  if(!q.t){const k=Math.max(...kc),roja=kc[0]>kc[2]*1.35,g=1.25,co=[aSRGB(kc[0]*g+.02),aSRGB(kc[1]*g+.02),aSRGB(kc[2]*g+.02)];llana(es,()=>q.h,[0,1,0],co,[roja?BALDOSA:nave?CHAPA:k>.5?LISO:HORM,0,0,0],e=>[e[0]*.94+e[1]*.34,e[1]*.94-e[0]*.34])}
  else for(const sg of[-1,1]){const pol=[];for(let i=0;i<n;i++){const a=es[i],b=es[(i+1)%n],da=lado(a)*sg,db=lado(b)*sg;if(da>=0)pol.push(a);if(da*db<0){const k=da/(da-db);pol.push([a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k])}}if(pol.length<3)continue;const pe=sg<0?q.p1:q.p2,Lp=Math.hypot(1,pe),N3=[q.ca*pe*sg/Lp,1/Lp,q.sa*pe*sg/Lp],k=teja?lim((kc[0]+kc[1]+kc[2])/.62,.75,1.25):1.3,co=teja?[aSRGB(.50*k),aSRGB(.20*k),aSRGB(.10*k)]:kc.map(v=>aSRGB(v*k+.02));llana(pol,RO,N3,co,[teja?TEJA:CHAPA,0,0,0],e=>[((e[0]-o.x)*-q.sa+(e[1]-o.z)*q.ca)*sg,-Math.abs(lado(e))*Lp])}}
/** Tapias y muros de parcelas. */
export function tapia(m,v){const N=v.p.length/2;for(let i=0;i<N-1;i++){const a=[v.p[i*2],v.p[i*2+1]],b=[v.p[i*2+2],v.p[i*2+3]],L=Math.hypot(b[0]-a[0],b[1]-a[1]);if(L<.2)continue;const y=Math.min(base(...a),base(...b)),h=Math.abs(base(...a)-base(...b))+1.9,k=mezcla(a[0]*3,a[1]*3)%5,c=[[LISO,'#f7f2e6'],[PICADO,'#f3ead8'],[TOSCO,'#cfa487'],[LISO,'#ffffff'],[ROTO,'#eee2ce']][Math.abs(k)];for(const[A,B]of[[a,b],[b,a]]){const p=new Plano(m,A,B,y);p.cara(0,L,-.4,h,.1,hex(c[1]),[c[0],0,1,0]);p.m.q(p.p(0,h,.1),p.p(L,h,.1),p.p(L,h,0),p.p(0,h,0),[0,1,0],[0,0,L,0,L,.1,0,.1],hex('#c9b79c'),[LISO,0,0,0]);p.m.q(p.p(L,-.4,.1),p.p(L,-.4,0),p.p(L,h,0),p.p(L,h,.1),[p.rx,0,p.rz],[0,0,.1,0,.1,h,0,h],hex(c[1]),[c[0],0,1,0])}}}
/** Muretes, pretiles y pilares: un tramo de a hasta b, con su albardilla. */
export function tramo(m,t){const[ax,az,bx,bz,ya,yb,al,d,ca,co,alb]=t,c=hex(co),L=Math.hypot(bx-ax,bz-az);for(const[A,B,a,b]of[[[ax,az],[bx,bz],ya,yb],[[bx,bz],[ax,az],yb,ya]]){const p=new Plano(m,A,B,0),z=d/2,q=(y0,y1,y2,y3,z,c,mt)=>m.q(p.p(0,y0,z),p.p(L,y1,z),p.p(L,y2,z),p.p(0,y3,z),p.n,[0,y0-a,L,y1-b,L,y2-b,0,y3-a],c,mt);q(a-.5,b-.5,b+al,a+al,z,c,[ca,0,1,0]);m.q(p.p(L,b-.5,z),p.p(L,b-.5,-z),p.p(L,b+al,-z),p.p(L,b+al,z),[p.rx,0,p.rz],[0,-.5,d,-.5,d,al,0,al],c,[ca,0,1,0]);
    if(alb){const k=hex(alb),e=.05,g=.07;q(b*0+a+al,b+al,b+al+g,a+al+g,z+e,k,[LISO,0,0,0])}}
  const k=hex(alb||co),e=alb?d/2+.05:d/2,g=alb?.07:0,p=new Plano(m,[ax,az],[bx,bz],0);m.q(p.p(0,ya+al+g,e),p.p(L,yb+al+g,e),p.p(L,yb+al+g,-e),p.p(0,ya+al+g,-e),[0,1,0],[0,0,L,0,L,d,0,d],k,[alb?LISO:ca,0,0,0])}
/** Añade a la malla unas casas y las tapias de una parcela. */
export function parcela(m,l,va,cota,fino,ob){for(const t of ob||[])tramo(m,t);for(const o of l||[])casa(m,o,cota,fino);for(const v of va||[])if(!v.t)tapia(m,v)}
export {Malla,Plano,hex,ID,toldo,tejadillo};
