// El revelado: para los equipos que pueden, la escena se dibuja primero en una imagen de alto rango y de ahí se sacan las sombras de contacto, el halo de lo que deslumbra, el enfoque y el grano.
// Cuesta una tarjeta gráfica decente, así que solo entra con la imagen en «Ultra», o sola cuando sobra tiempo (js/juego.js, tantea). Con dos o más ventanas no se usa.
import * as T from '../vendor/three.min.js';
const VS='varying vec2 q;void main(){q=uv;gl_Position=vec4(position.xy,0.,1.);}',op={depthTest:false,depthWrite:false,vertexShader:VS};
const plano=new T.Mesh(new T.PlaneGeometry(2,2)),esc1=new T.Scene(),cam1=new T.OrthographicCamera(-1,1,1,-1,0,1);plano.frustumCulled=false;esc1.add(plano);
let P=null,W=0,H=0,encendido=false;
const ho={type:T.HalfFloatType,format:T.RGBAFormat,depthBuffer:false,generateMipmaps:false,minFilter:T.LinearFilter,magFilter:T.LinearFilter},bo={type:T.UnsignedByteType,format:T.RGBAFormat,depthBuffer:false,generateMipmaps:false,minFilter:T.LinearFilter,magFilter:T.LinearFilter};
/** De la profundidad, a qué distancia está cada punto y dónde cae visto desde la cámara. */
const PRO=`precision highp float;varying vec2 q;uniform sampler2D tP;uniform vec4 uC;/* cerca, lejos, tan(fov/2)*aspecto, tan(fov/2) */uniform vec2 uO;/* la vista va descentrada, para que el coche quede abajo */
float dis(vec2 p){float z=texture2D(tP,p).x;return uC.x*uC.y/(uC.y-z*(uC.y-uC.x));}
/* siempre en el centro de un punto de la imagen: a medio camino entre dos, la profundidad salta de uno a otro y salen rayas */vec3 pos(vec2 p){vec2 t=vec2(textureSize(tP,0));p=(floor(p*t)+.5)/t;float d=dis(p);return vec3((p*2.-1.+uO)*uC.zw*d,-d);}\n`;
function monta(){const c={tP:{value:null},uC:{value:new T.Vector4},uO:{value:new T.Vector2}},m=(f,u)=>new T.ShaderMaterial({...op,uniforms:{...c,...u},fragmentShader:PRO+f});P={c,
  /* sombra de contacto: doce miradas en espiral alrededor del punto, con radio de metro y poco; lejos no se mira */
  ao:m(`uniform vec2 uT;void main(){/* a media resolución el centro cae justo entre dos puntos de la imagen grande y el redondeo lo manda a uno o a otro: se aparta un poco, que si no salen rayas */vec2 Q=q+uT*.25;vec3 o=pos(Q);if(-o.z>140.){gl_FragColor=vec4(1.,clamp(-o.z/160.,0.,1.),0.,1.);return;}
    vec3 a=pos(Q+vec2(uT.x,0.))-o,b=o-pos(Q-vec2(uT.x,0.)),c=pos(Q+vec2(0.,uT.y))-o,d=o-pos(Q-vec2(0.,uT.y));vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(d.z)?c:d));
    float ro=6.2831853*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),R=1.5,s=0.;vec2 r=vec2(R/(-o.z*uC.z*2.),R/(-o.z*uC.w*2.));r=min(r,vec2(.12,.16));
    for(int i=0;i<12;i++){float k=(float(i)+.5)/12.,an=ro+float(i)*2.3999632;vec3 v=pos(Q+vec2(cos(an),sin(an))*r*sqrt(k))-o;float l=dot(v,v),h=dot(v,n)-.02-.004*-o.z;s+=max(h,0.)/(l+.06)*max(0.,1.-l/(R*R*1.6));}
    float ao=clamp(1.-s*.19,0.,1.);gl_FragColor=vec4(mix(ao*ao,1.,smoothstep(90.,140.,-o.z)),clamp(-o.z/160.,0.,1.),0.,1.);}`,{uT:{value:new T.Vector2}}),
  /* se alisa sin cruzar los bordes de las cosas */
  al:m(`uniform sampler2D tA;uniform vec2 uD;void main(){vec2 c=texture2D(tA,q).xy;float s=c.x*2.,w=2.;for(int i=1;i<=3;i++)for(int k=-1;k<=1;k+=2){vec2 v=texture2D(tA,q+uD*float(i*k)).xy;float g=max(0.,1.-abs(v.y-c.y)*160./(.35+c.y*9.))*(1.-float(i)*.2);s+=v.x*g;w+=g;}gl_FragColor=vec4(s/w,c.y,0.,1.);}`,{tA:{value:null},uD:{value:new T.Vector2}}),
  /* halo: lo que pasa de blanco, reducido y desenfocado en tres tamaños */
  br:m(`uniform sampler2D tA;uniform vec2 uT;uniform float uU;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 d=vec2(i<2?-1.:1.,i==0||i==2?-1.:1.);vec3 v=min(texture2D(tA,q+d*uT).rgb,vec3(24.));float l=max(v.r,max(v.g,v.b));c+=v*max(0.,l-uU)/max(l,1e-3)/(1.+l*.06);}gl_FragColor=vec4(c*.25,1.);}`,{tA:{value:null},uT:{value:new T.Vector2},uU:{value:1.35}}),
  de:m(`uniform sampler2D tA;uniform vec2 uD;void main(){vec3 c=texture2D(tA,q).rgb*.2270270;c+=(texture2D(tA,q+uD*1.3846154).rgb+texture2D(tA,q-uD*1.3846154).rgb)*.3162162+(texture2D(tA,q+uD*3.2307692).rgb+texture2D(tA,q-uD*3.2307692).rgb)*.0702703;gl_FragColor=vec4(c,1.);}`,{tA:{value:null},uD:{value:new T.Vector2}}),
  /* rayos de sol: cada punto mira hacia el sol y cuenta cuánto cielo ve por el camino; lo que tapan casas y árboles queda en sombra */
  ra:m(`uniform vec2 uS;uniform float uA;void main(){vec2 d=(uS-q)/22.,p=q+d*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));float s=0.;for(int i=0;i<22;i++){p+=d;vec2 v=(p-uS)*vec2(uA,1.);s+=step(.9999999,texture2D(tP,clamp(p,0.,1.)).x)*exp(-dot(v,v)*5.);}gl_FragColor=vec4(s/22.,0.,0.,1.);}`,{uS:{value:new T.Vector2},uA:{value:1}}),
  fin:m(`uniform sampler2D tI,tA,tB1,tB2,tB3,tR;uniform vec2 uT;uniform float uH,uG,uN,uV,uR;uniform mat4 uM;uniform vec3 uL;
    void main(){vec3 c=texture2D(tI,q).rgb;/* enfoque suave, sin halos: se recorta a lo que hay alrededor */vec3 a=texture2D(tI,q+vec2(uT.x,0.)).rgb,b=texture2D(tI,q-vec2(uT.x,0.)).rgb,d=texture2D(tI,q+vec2(0.,uT.y)).rgb,e=texture2D(tI,q-vec2(0.,uT.y)).rgb;vec3 mi=min(c,min(min(a,b),min(d,e))),ma=max(c,max(max(a,b),max(d,e)));c=clamp(c+(c*4.-a-b-d-e)*.14,mi,ma);
    /* barrido: lo que pasa deprisa por delante de la cámara se corre en el sentido de la marcha. El coche propio, que va con ella, no. */
    if(uV>0.){vec3 p=pos(q);vec4 k=uM*vec4(p,1.);if(k.w>0.){vec2 w=(q-(k.xy/k.w*.5+.5))*uV*smoothstep(9.,16.,-p.z);float l=length(w);if(l>.0012){w*=min(1.,.045/l);float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5,n=1.;for(int i=0;i<8;i++){vec2 o=q+w*((float(i)+.5+j)/8.-.5);float g=step(8.,dis(o));c+=texture2D(tI,o).rgb*g;n+=g;}c/=n;}}}
    float l=dot(c,vec3(.2126,.7152,.0722)),ao=texture2D(tA,q).x;/* donde da el sol la sombra de contacto casi no se ve */c*=mix(vec3(mix(ao,1.,.06))*mix(vec3(1.06,1.,.95),vec3(1.),ao),vec3(1.),smoothstep(.7,2.6,l)*.62);
    c+=(texture2D(tB1,q).rgb*.45+texture2D(tB2,q).rgb*.35+texture2D(tB3,q).rgb*.3)*uH;if(uR>0.)c+=uL*texture2D(tR,q).x*uR*.42;
    vec2 v=q-.5;c*=1.-dot(v,v)*.42;gl_FragColor=vec4(c,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    float g=fract(sin(dot(gl_FragCoord.xy+uG,vec2(12.9898,78.233)))*43758.5453);gl_FragColor.rgb+=(g-.5)*uN;}`,{tI:{value:null},tA:{value:null},tB1:{value:null},tB2:{value:null},tB3:{value:null},uT:{value:new T.Vector2},uH:{value:.34},uG:{value:0},uN:{value:.014},tR:{value:null},uV:{value:0},uR:{value:0},uM:{value:new T.Matrix4},uL:{value:new T.Color}})}}
function talla(w,h){if(w==W&&h==H)return;suelta();W=w;H=h;const d=new T.DepthTexture(w,h,T.UnsignedIntType);P.im=new T.WebGLRenderTarget(w,h,{...ho,depthBuffer:true,depthTexture:d,samples:4});const r=(a,o=ho)=>new T.WebGLRenderTarget(Math.max(1,w/a|0),Math.max(1,h/a|0),o);P.a1=r(2,bo);P.a2=r(2,bo);P.h=[4,12,32].map(a=>[r(a),r(a)]);P.r=r(4,bo)}
function suelta(){if(!P?.im)return;P.im.depthTexture.dispose();for(const t of[P.im,P.a1,P.a2,...P.h.flat(),P.r])t.dispose();P.im=null;W=H=0}
/** Se puede: hace falta pintar en coma flotante. */
export const puede=ren=>ren.extensions.has('EXT_color_buffer_float')||ren.extensions.has('EXT_color_buffer_half_float');
export function enciende(ren,b){b=b&&puede(ren);if(b==encendido)return b;encendido=b;if(!b)suelta();else if(!P)monta();return b}
export const activo=()=>encendido;
const TA=new T.Vector2;
const V4=new T.Vector4,V3=new T.Vector3,PV=new T.Matrix4,M4=new T.Matrix4;let hay=false,t0=0,cx=0,cy=0,cz=0;
/** Dibuja la escena. Apagado, como siempre. luz: hacia dónde está el sol, su color y cuánto pesan los rayos (0 de noche o nublado). */
export function pinta(ren,esc,cam,luz){if(!encendido){ren.render(esc,cam);return}ren.getDrawingBufferSize(TA);talla(TA.x,TA.y);const pasa=(m,rt)=>{plano.material=m;ren.setRenderTarget(rt);ren.render(esc1,cam1)},u=m=>m.uniforms,sh=ren.shadowMap.autoUpdate;
  ren.setRenderTarget(P.im);ren.clear();ren.render(esc,cam);ren.shadowMap.autoUpdate=false;const pe=cam.projectionMatrix.elements;P.c.tP.value=P.im.depthTexture;P.c.uC.value.set(cam.near,cam.far,1/pe[0],1/pe[5]);P.c.uO.value.set(pe[8],pe[9]);const w=W/2|0,h=H/2|0;
  u(P.ao).uT.value.set(1/W,1/H);pasa(P.ao,P.a1);u(P.al).tA.value=P.a1.texture;u(P.al).uD.value.set(1/w,0);pasa(P.al,P.a2);u(P.al).tA.value=P.a2.texture;u(P.al).uD.value.set(0,1/h);pasa(P.al,P.a1);
  let de=P.im;P.h.forEach(([a,b],i)=>{u(P.br).tA.value=de.texture;u(P.br).uT.value.set(1/de.width,1/de.height);u(P.br).uU.value=i?0:1.35;pasa(P.br,a);u(P.de).tA.value=a.texture;u(P.de).uD.value.set(1/a.width,0);pasa(P.de,b);u(P.de).tA.value=b.texture;u(P.de).uD.value.set(0,1/a.height);pasa(P.de,a);de=a});
  const f=u(P.fin);
  /* barrido: de la vista de ahora a la de la imagen anterior. Las cuentas, en el procesador, que con coordenadas de kilómetros la gráfica se queda sin decimales */
  {const e=cam.matrixWorld.elements,t=performance.now(),dt=(t-t0)/1e3,salto=Math.hypot(e[12]-cx,e[13]-cy,e[14]-cz);t0=t;cx=e[12];cy=e[13];cz=e[14];f.uV.value=hay&&dt>.001&&dt<.12&&salto<6&&salto/dt>7?Math.min(1.6,.016/dt*.9):0;f.uM.value.multiplyMatrices(PV,cam.matrixWorld);PV.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);hay=true}
  /* rayos */
  f.uR.value=0;if(luz?.k>.02){V4.set(luz.d.x,luz.d.y,luz.d.z,0).applyMatrix4(cam.matrixWorldInverse);if(V4.z<-.15){V3.set((V4.x/-V4.z*pe[0]-pe[8])*.5+.5,(V4.y/-V4.z*pe[5]-pe[9])*.5+.5,0);const k=luz.k*Math.min(1,(-V4.z-.15)*2.5);u(P.ra).uS.value.set(V3.x,V3.y);u(P.ra).uA.value=cam.aspect;pasa(P.ra,P.r);f.tR.value=P.r.texture;f.uR.value=k;f.uL.value.copy(luz.c)}}
  f.tI.value=P.im.texture;f.tA.value=P.a1.texture;[f.tB1.value,f.tB2.value,f.tB3.value]=P.h.map(q=>q[0].texture);f.uT.value.set(1/W,1/H);f.uG.value=(f.uG.value+17.3)%997;pasa(P.fin,null);ren.shadowMap.autoUpdate=sh}
