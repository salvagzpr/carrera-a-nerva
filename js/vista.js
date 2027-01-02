// Dibuja solo lo que se ve. Medido en una gráfica integrada, dos tercios del tiempo se iban en vértices:
// los repetidos dentro de cada pieza (`une`) y las piezas que quedaban a la espalda o lejos de la sombra (`antes`).
import * as T from '../vendor/three.min.js';
/** Junta los vértices idénticos y pone índice: la misma pieza, con dos o tres veces menos vértices. Compara los números tal cual, sin redondear. */
let tabla=new Int32Array(0);
export function une(g){if(!g||g.index||!g.attributes?.position)return g;const A=g.attributes,ks=Object.keys(A),n=A.position.count;if(n<6||Object.keys(g.morphAttributes||{}).length||g.groups?.length)return g;const U=[];
  for(const k of ks){const a=A[k],r=a.array;if(a.isInterleavedBufferAttribute||a.isInstancedBufferAttribute||a.count!=n)return g;const b=r.BYTES_PER_ELEMENT*a.itemSize;if(b%4||r.byteOffset%4)return g;U.push(new Uint32Array(r.buffer,r.byteOffset,n*b/4),b/4)}
  let t=64;while(t<n*1.5)t*=2;if(tabla.length<t)tabla=new Int32Array(t);const H=tabla,ma=t-1;H.fill(0,0,t);const sel=new Uint32Array(n),ix=new Uint32Array(n),nu=U.length;let m=0;
  for(let i=0;i<n;i++){let h=17;for(let k=0;k<nu;k+=2){const u=U[k],z=U[k+1];for(let j=i*z,e=j+z;j<e;j++){h=Math.imul(h^u[j],0x9E3779B1);h^=h>>>15}}
    let s=h&ma,q=0;for(;;s=s+1&ma){q=H[s];if(!q)break;const o=sel[q-1];let ig=true;for(let k=0;k<nu&&ig;k+=2){const u=U[k],z=U[k+1];for(let j=0;j<z;j++)if(u[i*z+j]!=u[o*z+j]){ig=false;break}}if(ig)break}
    if(!q){sel[m++]=i;H[s]=q=m}ix[i]=q-1}
  if(m>n*.9)return g;
  for(const k of ks){const a=A[k],z=a.itemSize,r=a.array,b=new r.constructor(m*z);for(let i=0;i<m;i++){const o=sel[i]*z;for(let j=0;j<z;j++)b[i*z+j]=r[o+j]}const q=new T.BufferAttribute(b,z,a.normalized);q.usage=a.usage;g.setAttribute(k,q)}
  g.setIndex(new T.BufferAttribute(m<65536?new Uint16Array(ix):ix,1));return g}

const L=[],V=new T.Vector3,MX=new T.Matrix4,PC=new Float32Array(24),PS=new Float32Array(24),COPIA=new T.Matrix4;
export const estado={apagado:false,sombras:true,/* hasta cuántos metros va la geometría buena */cerca:60,finas:0,total:0,ve:0,sombra:0};
/** Los seis planos de una cámara, hacia dentro. */
const planos=(c,P)=>{const e=MX.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse).elements;for(let i=0;i<6;i++){const k=i>>1,s=i%2?-1:1,a=e[3]+s*e[k],b=e[7]+s*e[4+k],d=e[11]+s*e[8+k],w=e[15]+s*e[12+k],l=Math.hypot(a,b,d)||1;P[i*4]=a/l;P[i*4+1]=b/l;P[i*4+2]=d/l;P[i*4+3]=w/l}};
const toca=(P,x,y,z,r)=>{for(let i=0;i<24;i+=4)if(P[i]*x+P[i+1]*y+P[i+2]*z+P[i+3]<-r)return false;return true};
/** Geometría buena de cerca: geometría normal -> geometría fina. La pone quien la carga (js/coche.js). */
export const FINA=new Map();
const DENTRO=48;
const sale=(m,cap)=>({m,I:new Uint16Array(cap),T:new Uint16Array(cap),M:new T.InstancedBufferAttribute(new Float32Array(cap*16),16).setUsage(T.DynamicDrawUsage),C:null,cap,ns:0,nr:0,nt:0,nk:-1,igual:true,on:false,/* solo para el mapa de sombras */solo:false});
/** Apunta todas las piezas repetidas que no se recortaban y hace que cada dibujo de la escena lleve solo las visibles. El juego sigue escribiendo en `instanceMatrix` y `count` como siempre: lo recortado va en una copia que se pone justo antes de dibujar y se quita después. */
export function monta(ren,esc,luz){const l=[];esc.traverse(m=>{if(m.isInstancedMesh&&!m.frustumCulled&&!m.userData.entero)l.push(m)});
  for(const m of l){m.geometry.boundingSphere||m.geometry.computeBoundingSphere();const d={m,n:0,v:-1,vc:-1,cap:0,E:null,o:null,f:null},q=d.o=sale(m,m.instanceMatrix.count),g=FINA.get(m.geometry);d.cap=q.cap;d.E=new Float32Array(d.cap*4);sombra(m,q);
    if(g){const F=new T.InstancedMesh(g,m.material,1);F.userData.entero=true;F.frustumCulled=false;F.receiveShadow=m.receiveShadow;F.count=0;d.f=sale(F,DENTRO);F.instanceMatrix=d.f.M;m.parent.add(F);if(m.castShadow){/* su sombra, con la geometría ligera: no se nota y cuesta seis veces menos */const S=new T.InstancedMesh(m.geometry,m.material,1);S.userData.entero=true;S.frustumCulled=false;S.castShadow=true;S.count=0;d.s=sale(S,DENTRO);d.s.solo=true;S.instanceMatrix=d.s.M;sombra(S,d.s);m.parent.add(S)}}L.push(d)}
  const r=ren.render.bind(ren);ren.render=(s,c)=>{if(s!==esc||estado.apagado)return r(s,c);antes(c,luz,ren);try{r(s,c)}finally{despues()}}}
const sombra=(m,q)=>{m.onBeforeShadow=()=>{if(q.on)m.count=q.ns};m.onAfterShadow=()=>{if(q.on)m.count=q.solo?0:q.nt}};
const color=q=>{if(!q.C)q.C=new T.InstancedBufferAttribute(new Float32Array(q.cap*3),3).setUsage(T.DynamicDrawUsage);return q.C};
/** Pasa a la copia las elegidas. Si son las mismas que en la imagen anterior, no se sube nada. */
function copia(q,A,K,nuevo){const{I,T:R,ns,nr}=q;for(let i=0;i<nr;i++)if(I[ns+i]!=R[i]){I[ns+i]=R[i];q.igual=false}const nt=q.nt=ns+nr;if(q.igual&&!nuevo&&nt==q.nk)return;q.nk=nt;if(!nt)return;const B=q.M.array,D=K&&color(q).array;
  for(let i=0;i<nt;i++){const o=I[i]*16,p=i*16;for(let k=0;k<16;k++)B[p+k]=A[o+k];if(D){const a=I[i]*3,w=i*3;D[w]=K[a];D[w+1]=K[a+1];D[w+2]=K[a+2]}}
  q.M.clearUpdateRanges();q.M.addUpdateRange(0,nt*16);q.M.needsUpdate=true;if(D){q.C.clearUpdateRanges();q.C.addUpdateRange(0,nt*3);q.C.needsUpdate=true}}
function antes(cam,luz,ren){if(!cam.parent)cam.updateMatrixWorld();planos(cam,PC);const som=ren.shadowMap.enabled&&luz?.castShadow&&luz.visible&&estado.sombras;if(som){luz.updateMatrixWorld();luz.target.updateMatrixWorld();luz.shadow.updateMatrices(luz);planos(luz.shadow.camera,PS)}estado.total=estado.ve=estado.sombra=estado.finas=0;const e=cam.matrixWorld.elements,cx=e[12],cy=e[13],cz=e[14],RF=estado.cerca*estado.cerca;
  for(const d of L){const m=d.m,n=Math.min(m.count,d.cap),q=d.o,f=d.f,g=d.s;q.on=false;if(f){f.m.count=0;f.m.visible=m.visible;f.on=false}if(g){g.m.visible=m.visible;g.on=false}if(!n||!m.visible)continue;const S=m.instanceMatrix,A=S.array,K=m.instanceColor,E=d.E;
    const nuevo=d.v!=S.version||d.n!=n||K&&d.vc!=K.version;if(nuevo){d.v=S.version;d.n=n;if(K)d.vc=K.version;const b=m.geometry.boundingSphere,c=b.center;for(let i=0;i<n;i++){COPIA.fromArray(A,i*16);V.copy(c).applyMatrix4(COPIA);E[i*4]=V.x;E[i*4+1]=V.y;E[i*4+2]=V.z;E[i*4+3]=b.radius*COPIA.getMaxScaleOnAxis()+.25}}
    /* primero las que dan sombra, estén o no a la vista; detrás, las que solo se ven */const so=som&&m.castShadow;q.ns=q.nr=0;q.igual=true;if(f){f.ns=f.nr=0;f.igual=true}if(g){g.ns=g.nr=0;g.igual=true}
    for(let i=0;i<n;i++){const j=i*4,x=E[j],y=E[j+1],z=E[j+2],r=E[j+3];const w=q;if(f&&f.nr<f.cap&&(!g||g.ns<g.cap)){const a=x-cx,b=y-cy,c=z-cz;if(a*a+b*b+c*c<RF){if(g&&so&&toca(PS,x,y,z,r)){if(g.I[g.ns]!=i){g.I[g.ns]=i;g.igual=false}g.ns++}if(toca(PC,x,y,z,r))f.T[f.nr++]=i;continue}}if(so&&toca(PS,x,y,z,r)){if(w.I[w.ns]!=i){w.I[w.ns]=i;w.igual=false}w.ns++}else if(toca(PC,x,y,z,r))w.T[w.nr++]=i}
    copia(q,A,K?.array,nuevo);q.on=true;q.sM=S;q.sC=K;m.instanceMatrix=q.M;if(K)m.instanceColor=color(q);m.count=q.nt;
    if(f){copia(f,A,K?.array,nuevo);f.on=true;if(K)f.m.instanceColor=color(f);f.m.count=f.nt;estado.finas+=f.nt}if(g){copia(g,A,K?.array,nuevo);g.on=true;if(K)g.m.instanceColor=color(g);g.m.count=0;estado.sombra+=g.ns}estado.total+=n;estado.ve+=q.nt;estado.sombra+=q.ns}}
function despues(){for(const d of L){const q=d.o;if(q.on){q.on=false;const m=d.m;m.instanceMatrix=q.sM;if(q.sC)m.instanceColor=q.sC;m.count=d.n}if(d.f)d.f.on=false;if(d.s)d.s.on=false}}
/** Para medir: qué piezas repetidas pesan más en la última imagen. [nombre, a la vista, triángulos de cada una] */
export const pesa=()=>L.flatMap(d=>[d.o,d.f].filter(q=>q?.nt).map(q=>{const g=q.m.geometry;return[(d.m.name||d.m.material.type)+(q==d.f?' (fina)':''),q.nt,((g.index||g.attributes.position).count/3)|0]})).sort((a,b)=>b[1]*b[2]-a[1]*a[2]);
