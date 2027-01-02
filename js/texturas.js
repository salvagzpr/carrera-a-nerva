// Texturas fotográficas: doce suelos y paredes en una sola textura por capas, con su relieve, y el atlas de hojas y cortezas.
import * as T from '../vendor/three.min.js';
export const PASTO=0,HIERBA=1,TIERRA=2,PIZARRA=3,MINA=4,GRAVA=5,CESPED=6,LOSA=7,ADOQUIN=8,ASFALTO=9,CAL=10,LADRILLO=11,CAPAS=12;
export const TX={tSue:{value:null},tRel:{value:null},hojas:null};
/** Las capas se guardan con el color medio neutro (0,214 lineal): el tono lo pone cada material. */
const movil=matchMedia('(pointer:coarse)').matches;
export const GLSL=`uniform highp sampler2DArray tSue,tRel;
vec3 foto(vec2 p,float i){return texture(tSue,vec3(p,i)).rgb*4.673;}
vec3 foto2(vec2 p,float i,float m){${movil?'if(m<.42)return foto(p,i);':''}return mix(foto(p,i),foto(mat2(.8,.6,-.6,.8)*p*.41+.37,i),m);}
vec2 relieve(vec2 p,float i){return texture(tRel,vec3(p,i)).rg*2.-1.;}
`;
export const imagen=async u=>{const b=await(await fetch(u)).blob();try{return await createImageBitmap(b,{premultiplyAlpha:'none',colorSpaceConversion:'none'})}catch{const i=new Image();i.src=URL.createObjectURL(b);await i.decode();return i}};
export function porCapas(im,n,CAPAS,srgb,an=movil?2:4){const c=document.createElement('canvas');c.width=n;c.height=n*CAPAS;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(im,0,0,n,n*CAPAS);const d=g.getImageData(0,0,n,n*CAPAS).data;c.width=c.height=1;im.close?.();
  const t=new T.DataArrayTexture(new Uint8Array(d.buffer),n,n,CAPAS);t.format=T.RGBAFormat;if(srgb)t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.generateMipmaps=true;/* medido: con 8, el suelo solo se llevaba un tercio de la imagen */t.anisotropy=an;t.needsUpdate=true;t.onUpdate=()=>{t.image.data=null;t.onUpdate=null};return t}
/** n: lado de cada capa; con la imagen en «baja» se cargan a la mitad. */
export async function cargaTexturas(n=512,an){const[a,b,h]=await Promise.all(['suelos.webp?v=1','relieve.webp?v=1','hojas.webp?v=4'].map(f=>imagen('texturas/'+f)));TX.tSue.value=porCapas(a,n,CAPAS,true,an);TX.tRel.value=porCapas(b,n,CAPAS,false,an);const t=TX.hojas=new T.Texture(h);t.flipY=false;t.premultiplyAlpha=false;t.colorSpace=T.SRGBColorSpace;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.anisotropy=4;t.needsUpdate=true}
