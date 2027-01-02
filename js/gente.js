// La gente: doce vecinos hechos con Blender (fuente/gente-blender.py), inventados. Público de las talanqueras y de la meta, y quien anda por la acera o está sentado a la puerta.
// Todos los de una zona van en una sola malla, así que cuestan un dibujo. El que anima da saltos y mueve los brazos; lo hace la tarjeta gráfica, sin tocar nada en cada imagen.
import * as T from '../vendor/three.min.js';
import {UP} from './paisaje.js';
let MOD=null,mat=null;
/** Quién es cada uno. 0, 1 y 10 saltan; 2 aplaude; 3 graba con el móvil; 4, brazos cruzados; 5 saluda; 6 y 7 van andando; 8 y 9, en su silla; 11, con su copa. */
export const PUBLICO=[0,1,2,3,10,0,5,1,4,11],ACERA=[6,7,4,3,8,6,9,7,11,5],SENTADO=v=>v==8||v==9,ANDA=v=>v==6||v==7;
export const hay=()=>!!MOD;
/** fino: 1.800 triángulos por persona, para ordenador y tele; en el móvil, 800. */
export async function carga(fino){try{const g=(await new T.GLTFLoader().setMeshoptDecoder(T.MeshoptDecoder).loadAsync('modelos/gente'+(fino?'':'-ligera')+'.glb?v=1')).scene;g.updateMatrixWorld(true);const l=[];g.traverse(q=>{if(!q.isMesh)return;const a=q.geometry.attributes,n=a.position.count,p=new Float32Array(n*3),no=new Float32Array(n*3),c=new Uint8Array(n*4),v=new T.Vector3(),N=new T.Matrix3().getNormalMatrix(q.matrixWorld);for(let i=0;i<n;i++){v.fromBufferAttribute(a.position,i).applyMatrix4(q.matrixWorld).toArray(p,i*3);v.fromBufferAttribute(a.normal,i).applyMatrix3(N).normalize().toArray(no,i*3);c.set([a.color.getX(i)*255,a.color.getY(i)*255,a.color.getZ(i)*255,a.color.getW(i)*255].map(Math.round),i*4)}let o=q;while(o&&!/^gente\d+$/.test(o.name))o=o.parent;l[+o.name.slice(5)]={p,no,c,i:q.geometry.index.array,n}});
  mat=new T.MeshLambertMaterial({vertexColors:true});mat.onBeforeCompile=s=>{s.uniforms.uT=UP.t;s.vertexShader='attribute vec4 gm;uniform float uT;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
{/* gm: cuánto se mueve, su compás y a qué altura queda este punto */float f=gm.y*6.283,y=gm.z*2.2,t=uT*(5.2+gm.y*1.6)+f,b=smoothstep(1.35,1.95,y);transformed.y+=gm.x*gm.x*abs(sin(t))*.13;transformed.x+=sin(t)*b*.07*gm.x+sin(uT*1.1+f)*.012*y;transformed.z+=cos(t*.93)*b*.07*gm.x+cos(uT*.9+f)*.008*y;}`)};MOD=l}catch(e){console.warn('sin gente',e)}}
/** Junta a unos cuantos en una malla. l: [x, y, z, rumbo, escala, quién]. */
export function grupo(l){let n=0,m=0;for(const o of l){const q=MOD[o[5]%MOD.length];n+=q.n;m+=q.i.length}const P=new Float32Array(n*3),N=new Int8Array(n*4),C=new Uint8Array(n*4),G=new Uint8Array(n*4),I=new(n>65535?Uint32Array:Uint16Array)(m),[x0,y0,z0]=l[0];let a=0,b=0,k=0;
  for(const[x,y,z,r,e,v]of l){const q=MOD[v%MOD.length],s=Math.sin(r)*e,c=Math.cos(r)*e,S=Math.sin(r)*127,K=Math.cos(r)*127,f=(k++*97+Math.abs(x*13+z*7|0))%256,X=x-x0,Y=y-y0,Z=z-z0;for(let i=0;i<q.n;i++){const j=i*3,h=(a+i)*3,u=(a+i)*4,px=q.p[j],py=q.p[j+1],pz=q.p[j+2],nx=q.no[j],nz=q.no[j+2];P[h]=X+c*px+s*pz;P[h+1]=Y+py*e;P[h+2]=Z-s*px+c*pz;N[u]=K*nx+S*nz;N[u+1]=q.no[j+1]*127;N[u+2]=K*nz-S*nx;C[u]=q.c[i*4];C[u+1]=q.c[i*4+1];C[u+2]=q.c[i*4+2];C[u+3]=255;G[u]=q.c[i*4+3];G[u+1]=f;G[u+2]=Math.min(255,py/2.2*255)}for(let i=0;i<q.i.length;i++)I[b+i]=q.i[i]+a;a+=q.n;b+=q.i.length}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('normal',new T.BufferAttribute(N,4,true));g.setAttribute('color',new T.BufferAttribute(C,4,true));g.setAttribute('gm',new T.BufferAttribute(G,4,true));g.setIndex(new T.BufferAttribute(I,1));g.computeBoundingSphere();g.boundingSphere.radius+=.5;
  const o=new T.Mesh(g,mat);o.position.set(x0,y0,z0);o.updateMatrixWorld();o.matrixAutoUpdate=false;o.receiveShadow=true;o.suelta=()=>g.dispose();return o}
/** Por celdas de 160 m: así no se dibuja a los de todo el pueblo a la vez. */
export function celdas(l){const k=new Map();for(const o of l){const c=Math.floor(o[0]/160)*4096+Math.floor(o[2]/160);(k.get(c)||k.set(c,[]).get(c)).push(o)}return[...k.values()].map(grupo)}
/** Los que están cerca de alguna cámara. ojos: [x, z]. */
export function asoma(l,ojos,R=260){for(const m of l){const s=m.geometry.boundingSphere,x=m.position.x+s.center.x,z=m.position.z+s.center.z;m.visible=ojos.some(([a,b])=>Math.hypot(x-a,z-b)<R+s.radius)}}
/** Los vecinos de la calle: se levantan al acercarse, una celda cada vez para no dar tirones, y se sueltan al alejarse. */
/** Hasta dónde se ve a la gente de la acera: más lejos son cuatro puntos en la pantalla. */
const LE=typeof matchMedia!='undefined'&&matchMedia('(pointer:coarse)').matches?140:200;
export class Calle{constructor(l,G){this.G=G;this.n=l.length;this.c=new Map();for(const o of l){const k=Math.floor(o[0]/96)*4096+Math.floor(o[2]/96);let q=this.c.get(k);if(!q)this.c.set(k,q={x:(Math.floor(o[0]/96)+.5)*96,z:(Math.floor(o[2]/96)+.5)*96,l:[],m:null});q.l.push(o)}}
 asoma(ojos,todo){for(const q of this.c.values()){const d=Math.min(...ojos.map(([x,z])=>Math.hypot(q.x-x,q.z-z)));if(d<LE+20){if(!q.m){q.m=grupo(q.l);this.G.add(q.m);if(!todo)return}q.m.visible=d<LE}else if(q.m&&d>LE+170){this.G.remove(q.m);q.m.suelta();q.m=null}else if(q.m)q.m.visible=false}}}
