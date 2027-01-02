// La luz del pueblo. Con la planta y la altura de cada edificio se sabe cuánto cielo ve cada punto y dónde da el sol, a cualquier distancia, con una sola lectura de textura por punto.
// Sin esto, las sombras de las casas acababan a 26 m del coche y una calle estrecha tenía la misma luz que una plaza.
import * as T from '../vendor/three.min.js';import {M,base,cubierta,lim,CAJAS} from './mapa.js';
const MOVIL=typeof matchMedia!='undefined'&&matchMedia('(pointer:coarse)').matches;
/** Casco urbano: [x0, z0, ancho, alto]. Fuera de ahí, todo al sol. */
const CA=CAJAS?CAJAS[0]:[0,0,1,1],ALT=25.5,LADO=MOVIL?300:420;
const u={uLz:{value:0},uLzC:{value:new T.Vector4(CA[0],CA[1],1/CA[2],1/CA[3])},uLzV:{value:new T.Vector4(0,0,1/LADO,0)},tLzC:{value:null},tLzS:{value:null},tLzH:{value:null},uLzG:{value:1},uLzP:{value:new T.Color(.6,.56,.5)},tLzF:{value:null},uLzF:{value:new T.Vector4(0,0,1/360,0)}};
/** Cuánta luz da una pared encalada a esa hora: lo que se ve reflejado en el suelo mojado. */
export const pared=u.uLzP.value;
// ---------- Lo que se añade a todos los materiales con luz ----------
const CAB=`uniform float uLz,uLzG;uniform vec3 uLzP;uniform vec4 uLzC,uLzV;uniform sampler2D tLzC,tLzS,tLzH,tLzF;uniform vec4 uLzF;
#define ALT_LZ ${ALT}
/* lo que se ve reflejado en el agua del suelo: se sigue el rayo por el plano de alturas hasta dar con una casa; si no da con ninguna, el cielo. d: hacia arriba */
vec3 lzReflejo(vec3 P,vec3 d,vec3 cielo,float noche){if(uLz<.5)return cielo;float l=max(length(d.xz),1e-3),ta=d.y/l,t=.7,pa=.8,a=0.;vec2 q=(P.xz-uLzC.xy)*uLzC.zw,dq=d.xz/l*uLzC.zw;bool da=false;
  for(int i=0;i<15;i++){float h=textureLod(tLzH,q+dq*t,0.).r*ALT_LZ;if(h>t*ta+.02){da=true;break;}a=t;t+=pa;pa*=1.24;}
  if(!da)return cielo;for(int i=0;i<4;i++){float m=(a+t)*.5;if(textureLod(tLzH,q+dq*m,0.).r*ALT_LZ>m*ta)t=m;else a=m;}
  float y=t*ta;vec2 w=P.xz+d.xz/l*t;float u=(w.x+w.y)*.31,c=fract(sin(floor(u*.45)*12.9+floor((w.x-w.y)*.06)*4.7)*437.);vec3 p=uLzP*mix(vec3(1.),c<.3?vec3(.95,.72,.42):c<.5?vec3(.78,.55,.45):vec3(.95,.93,.88),.8)*(y<.9?.62:1.);
  vec2 v=vec2(fract(u),fract(y/3.1));float ve=step(.28,v.x)*step(v.x,.66)*step(.27,v.y)*step(v.y,.74);p=mix(p,cielo*.22,ve);if(noche>.02&&fract(c*7.3+floor(u)*.37+floor(y/3.1)*.61)<.3)p+=ve*noche*vec3(2.4,1.5,.7);return p;}\n`;
const MIDE=`float lzSol=1.,lzCie=1.,lzPie=1.,lzFa=0.;
#ifdef LUZ_P
if(uLz>.5||uLzF.w>.01){ vec3 lzW=(-vViewPosition)*mat3(viewMatrix)+cameraPosition;
#ifdef FLAT_SHADED
vec3 lzN=normal*mat3(viewMatrix);
#else
vec3 lzN=normalize(vNormal)*mat3(viewMatrix);
#endif
/* farolas: un mapa visto desde arriba con cuánto alumbran entre todas; hacia dónde crece es de dónde viene la luz */
if(uLzF.w>.01){vec2 f=(lzW.xz-uLzF.xy)*uLzF.z+.5,bf=abs(f-.5);if(max(bf.x,bf.y)<.49){vec2 l=texture2D(tLzF,f).rg;if(l.x>.006){const float e=.0034;vec2 g=vec2(texture2D(tLzF,f+vec2(e,0.)).r-texture2D(tLzF,f-vec2(e,0.)).r,texture2D(tLzF,f+vec2(0.,e)).r-texture2D(tLzF,f-vec2(0.,e)).r);float y=lzW.y-l.y/l.x,k=length(g),fa=lzN.y>.5?1.:clamp(dot(lzN.xz,g)/max(k,1e-4)*.8+.34+lzN.y*.3,0.,1.);lzFa=l.x*fa*(1.-smoothstep(3.4,7.2,y))*uLzF.w;}}}
if(uLz>.5){
vec2 lzQ=lzW.xz+lzN.xz*1.1,lzU=(lzQ-uLzC.xy)*uLzC.zw;vec2 lzB=step(vec2(0.),lzU)*step(lzU,vec2(1.));
if(lzB.x*lzB.y>.5){ vec4 c=texture2D(tLzC,lzU);/* r: cielo que se ve desde el suelo; g: altura media de lo que tapa; b: cota del suelo */
float y=max(0.,lzW.y-c.b);lzCie=mix(c.r,1.,smoothstep(0.,1.,y/max(c.g*1.15,1.)));
/* donde la pared toca el suelo se junta la sombra: en lo vertical, el primer metro; en el suelo, lo pegado a una casa */
lzPie=abs(lzN.y)<.5?mix(.66,1.,smoothstep(-.1,1.25,y)):lzN.y>.5&&y<.6?1.-.42*clamp(texture2D(tLzH,(lzW.xz-uLzC.xy)*uLzC.zw).r*6.,0.,1.):1.;
vec2 v=(lzQ-uLzV.xy)*uLzV.z+.5;float bo=max(abs(v.x-.5),abs(v.y-.5));
if(bo<.5){float s=texture2D(tLzS,v).r;lzSol=mix(smoothstep(-.18,.32,lzW.y-s),1.,smoothstep(.44,.5,bo));} } } }
#endif
`;
const C=T.ShaderChunk,LB=C.lights_fragment_begin,AO=C.aomap_fragment;
C.lights_fragment_begin=MIDE+LB.replace('getDirectionalLightInfo( directionalLight, directLight );','getDirectionalLightInfo( directionalLight, directLight );\n\t\tdirectLight.color*=lzSol*mix(1.,lzPie,.35);');
/* la luz del cielo baja donde no se ve cielo, pero en una calle encalada rebota: de ahí el suelo de 0,3 y el tono algo cálido */
C.aomap_fragment=AO+`
#ifdef LUZ_P
{ float k=mix(.34,1.,lzCie)*uLzG;vec3 kc=vec3(k*lzPie)*mix(vec3(1.05,1.,.93),vec3(1.),lzCie);reflectedLight.indirectDiffuse*=kc;
#ifdef STANDARD
reflectedLight.indirectSpecular*=mix(.3,1.,lzCie);
#endif
/* y donde no llega ninguna, el resplandor del pueblo */
reflectedLight.directDiffuse+=diffuseColor.rgb*(lzFa*.85+uLz*uLzF.w*.045*lzPie)*vec3(1.,.70,.40);}
#endif
`;
/* revelado: la curva de cine de siempre, con algo más de color y de contraste. Va en el propio material: no cuesta una pasada más */
C.tonemapping_pars_fragment=C.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }','vec3 CustomToneMapping(vec3 color){color=ACESFilmicToneMapping(color);float l=dot(color,vec3(.2126,.7152,.0722));color=clamp(mix(vec3(l),color,1.07),0.,1.);return mix(color,color*color*(3.-2.*color),.22);}');
const conLuz=m=>m.isMeshLambertMaterial||m.isMeshStandardMaterial;
/* cada material pone su propio onBeforeCompile; aquí se envuelve para sumarle la luz sin tocar ninguno */
Object.defineProperty(T.Material.prototype,'onBeforeCompile',{configurable:true,set(f){this._propio=f},get(){const m=this;return(s,r)=>{m._propio?.(s,r);if(!conLuz(m))return;Object.assign(s.uniforms,u);s.fragmentShader=s.fragmentShader.replace('#include <common>',()=>'#define LUZ_P\n#include <common>\n'+CAB)}}});
T.Material.prototype.customProgramCacheKey=function(){return(this._propio||'').toString()};
// ---------- Pasadas ----------
const VS='varying vec2 q;void main(){q=uv;gl_Position=vec4(position.xy,0.,1.);}';
const COM=`precision highp float;varying vec2 q;uniform sampler2D tH,tB;uniform vec4 uC;
float suelo(vec2 p){return texture2D(tB,(p-uC.xy)*uC.zw).r;}float alto(vec2 p){return texture2D(tH,(p-uC.xy)*uC.zw).r*${ALT};}\n`;
let plano,cam1,esc1,mSol,rtS,rtT,listo=false,fila=0;const VT=new T.Vector4(0,0,1/LADO,0),FILAS=MOVIL?4:8;
const pasa=(ren,m,rt)=>{const a=ren.getRenderTarget(),ac=ren.autoClear,sh=ren.shadowMap.autoUpdate;ren.autoClear=false;ren.shadowMap.autoUpdate=false;plano.material=m;ren.setRenderTarget(rt);ren.render(esc1,cam1);ren.setRenderTarget(a);ren.autoClear=ac;ren.shadowMap.autoUpdate=sh};
/** Prepara el pueblo: alturas, cota del suelo y cielo visible. Una vez, al cargar. */
export function prepara(ren){if(!M.pueblo||!ren.extensions.has('EXT_color_buffer_float')&&!ren.extensions.has('EXT_color_buffer_half_float'))return;
  const W=MOVIL?2048:4096,H=Math.round(W*CA[3]/CA[2]),c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d'),e=W/CA[2];g.fillStyle='#000';g.fillRect(0,0,W,H);
  for(const o of M.edif){if(o.bb[2]<CA[0]||o.bb[0]>CA[0]+CA[2]||o.bb[3]<CA[1]||o.bb[1]>CA[1]+CA[3])continue;const s=base(o.x,o.z),h=lim((o.te?cubierta(o,o.x,o.z)-s+(o.te.pre||0):(o.f||1)*3.1),0,ALT),v=Math.round(h/ALT*255);g.fillStyle=`rgb(${v},${v},${v})`;g.beginPath();for(let i=0;i<o.p.length;i+=2)g[i?'lineTo':'moveTo']((o.p[i]-CA[0])*e,(o.p[i+1]-CA[1])*e);g.closePath();g.fill()}
  const tH=new T.CanvasTexture(c);tH.flipY=false;tH.colorSpace=T.NoColorSpace;tH.generateMipmaps=false;tH.minFilter=tH.magFilter=T.LinearFilter;u.tLzH.value=tH;
  const n=8,gx=Math.ceil(CA[2]/n)+1,gz=Math.ceil(CA[3]/n)+1,B=new Uint16Array(gx*gz);for(let j=0;j<gz;j++)for(let i=0;i<gx;i++)B[j*gx+i]=T.DataUtils.toHalfFloat(base(CA[0]+(i+.5)*CA[2]/gx,CA[1]+(j+.5)*CA[3]/gz));
  const tB=new T.DataTexture(B,gx,gz,T.RedFormat,T.HalfFloatType);tB.minFilter=tB.magFilter=T.LinearFilter;tB.needsUpdate=true;
  plano=new T.Mesh(new T.PlaneGeometry(2,2));plano.frustumCulled=false;esc1=new T.Scene();esc1.add(plano);cam1=new T.OrthographicCamera(-1,1,1,-1,0,1);const comun={tH:{value:tH},tB:{value:tB},uC:u.uLzC},op={depthTest:false,depthWrite:false};
  const mCie=new T.ShaderMaterial({...op,uniforms:comun,vertexShader:VS,fragmentShader:COM+`void main(){vec2 p=uC.xy+q/uC.zw;float y=suelo(p),s=0.,m=0.;for(int i=0;i<16;i++){float a=(float(i)+.5)*.3926991;vec2 d=vec2(cos(a),sin(a));float t=.9,k=0.,hm=0.;for(int j=0;j<8;j++){vec2 r=p+d*t;float h=suelo(r)+alto(r)-y;k=max(k,h/t);hm=max(hm,h);t*=1.62;}s+=1./(1.+k*k);m+=hm;}gl_FragColor=vec4(s/16.,m/16.,y,1.);}`});
  const ho={type:T.HalfFloatType,format:T.RGBAFormat,depthBuffer:false,minFilter:T.LinearFilter,magFilter:T.LinearFilter,generateMipmaps:false},w=MOVIL?1024:2048,rt=new T.WebGLRenderTarget(w,Math.round(w*CA[3]/CA[2]),ho);pasa(ren,mCie,rt);mCie.dispose();u.tLzC.value=rt.texture;
  /* sombra del sol: para cada punto, hasta qué cota llega la sombra de lo que tiene delante */
  mSol=new T.ShaderMaterial({...op,uniforms:{...comun,uV:{value:VT},uS:{value:new T.Vector3()}},vertexShader:VS,fragmentShader:COM+`uniform vec4 uV;uniform vec3 uS;void main(){vec2 p=uV.xy+(q-.5)/uV.z;float l=length(uS.xz),s=-99.;vec2 d=uS.xz/max(l,1e-3);float ta=uS.y/max(l,1e-3),t=.7,pa=.55;for(int i=0;i<26;i++){vec2 r=p+d*t;float a=alto(r);if(a>.3)s=max(s,suelo(r)+a-t*ta);t+=pa;pa*=1.13;}gl_FragColor=vec4(s,0.,0.,1.);}`});
  const k=MOVIL?512:1024;rtS=new T.WebGLRenderTarget(k,k,ho);rtT=new T.WebGLRenderTarget(k,k,ho);u.tLzS.value=rtS.texture;u.uLzV.value.x=1e9;listo=true}
/** En cada imagen: la ventana de sombras sigue al coche y al sol. dir: hacia el sol (o la luna). */
export function pon(ren,f,dir){if(!listo||fuera){u.uLz.value=0;u.uLzG.value=listo?.8:1;return}u.uLz.value=1;u.uLzG.value=1;const V=u.uLzV.value,n=MOVIL?512:1024,cel=LADO/n,salto=Math.hypot(f.x-V.x,f.z-V.y)>70;
  /* por franjas, una en cada imagen, en la copia que no se ve; al acabar se cambian. De golpe costaba 7 ms en una gráfica Intel, y daba un tironcito */
  if(salto||!fila){VT.x=Math.round(f.x/cel)*cel;VT.y=Math.round(f.z/cel)*cel;mSol.uniforms.uS.value.copy(dir).normalize();fila=0}
  rtT.scissorTest=!salto;if(!salto)rtT.scissor.set(0,fila*n/FILAS,n,n/FILAS);pasa(ren,mSol,rtT);if(!salto&&++fila<FILAS)return;
  fila=0;const a=rtS;rtS=rtT;rtT=a;u.tLzS.value=rtS.texture;V.x=VT.x;V.y=VT.y}
export const quita=()=>{u.uLz.value=0},vuelve=()=>{if(listo)u.uLz.value=1};
/** Solo se apaga con la imagen en «Baja», elegida a mano. */
let fuera=false;export const apaga=b=>{fuera=b};
// ---------- Farolas ----------
/** Lo que alumbran las farolas de alrededor, todas en una textura: por muchas que haya, cuesta lo mismo. l: [x, cota del suelo, z, altura] por farola, n: cuántas. */
const LADOF=360;let rtF=null,ptF,mF;export const noche=n=>{u.uLzF.value.w=rtF?n:0};
export function farolas(ren,l,n,x,z){if(rtF===false)return;if(!rtF){if(!ren.extensions.has('EXT_color_buffer_float')&&!ren.extensions.has('EXT_color_buffer_half_float')){rtF=false;return}const k=MOVIL?384:512;rtF=new T.WebGLRenderTarget(k,k,{type:T.HalfFloatType,format:T.RGBAFormat,depthBuffer:false,minFilter:T.LinearFilter,magFilter:T.LinearFilter,generateMipmaps:false});u.tLzF.value=rtF.texture;
    mF=new T.ShaderMaterial({transparent:true,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,blendEquation:T.AddEquation,depthTest:false,depthWrite:false,uniforms:{c:{value:new T.Vector3()},k:{value:k*46/LADOF}},vertexShader:'attribute vec4 fa;uniform vec3 c;uniform float k;varying vec2 v;void main(){v=fa.yw;gl_Position=vec4((fa.xz-c.xy)*2./c.z,0.,1.);gl_PointSize=k;}',fragmentShader:'varying vec2 v;void main(){float d=length(gl_PointCoord-.5)*46.,h=v.y;if(d>23.)discard;/* la óptica reparte a lo largo de la calle: cae menos que una bombilla suelta */float e=pow(h*h/(h*h+d*d),1.12);e=max(0.,e-pow(h*h/(h*h+529.),1.12));gl_FragColor=vec4(e,e*v.x,0.,1.);}'});
    const g=new T.BufferGeometry();g.setAttribute('fa',new T.BufferAttribute(new Float32Array(l.length),4));g.setAttribute('position',new T.BufferAttribute(new Float32Array(l.length/4*3),3));ptF=new T.Points(g,mF);ptF.frustumCulled=false;ptF.escena=new T.Scene();ptF.escena.add(ptF);ptF.cam=new T.Camera()}
  const a=ptF.geometry.attributes.fa;a.array.set(l);a.needsUpdate=true;ptF.geometry.setDrawRange(0,n);mF.uniforms.c.value.set(x,z,LADOF);u.uLzF.value.x=x;u.uLzF.value.y=z;
  const t=ren.getRenderTarget(),ac=ren.autoClear,sh=ren.shadowMap.autoUpdate,co=ren.getClearColor(new T.Color()),al=ren.getClearAlpha();ren.shadowMap.autoUpdate=false;ren.setClearColor(0,0);ren.autoClear=true;ren.setRenderTarget(rtF);ren.render(ptF.escena,ptF.cam);ren.setRenderTarget(t);ren.autoClear=ac;ren.shadowMap.autoUpdate=sh;ren.setClearColor(co,al)}
