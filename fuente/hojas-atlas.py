"""Pone los manojos de `hojas-blender.py` en texturas/hojas.webp, cada uno en su celda, y deja lo demás como estaba.
Uso: python3 fuente/hojas-atlas.py CARPETA   Después, subir `hojas.webp?v=` en js/texturas.js y en sw.js."""
import sys,os,numpy as np
from PIL import Image
from scipy import ndimage as nd
RA=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/texturas/hojas.webp';CEL={'encina':(0,0),'olivo':(1,0),'platanero':(0,2),'naranjo':(1,2),'ficus':(2,2),'jacaranda':(3,2)}
# de qué color queda cada uno, de media, en sRGB: el Blender sale algo lavado por el brillo del cielo
TONO={'encina':(84,98,52),'olivo':(122,134,98),'platanero':(104,134,58),'naranjo':(70,106,38),'ficus':(66,98,40),'jacaranda':(104,136,62)}
im=np.asarray(Image.open(RA).convert('RGBA')).copy();L=512
lin=lambda v:np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4);srgb=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.clip(v,0,None)**(1/2.4)-.055)
for k,(i,j) in CEL.items():
    f=f'{sys.argv[1]}/{k}.png'
    if not os.path.exists(f):continue
    q=np.asarray(Image.open(f).convert('RGBA')).astype(float)/255;c,a=lin(q[...,:3]),q[...,3];m=a>.5
    # el fruto no se toca: se reconoce por ser mucho más rojo que verde
    fr=(c[...,0]>c[...,1]*1.55)&(c[...,0]>.12);h=m&~fr;t=lin(np.array(TONO[k])/255);d=c[h].mean(0);l=c@np.array([.3,.59,.11]);g=t/np.maximum(d,1e-3);c2=c*g
    # algo más de contraste: las de dentro, a la sombra
    lm=l[h].mean();c2*=np.clip((l/lm),.15,2.2)[...,None]**.22;c2=np.where(fr[...,None],c*np.array([1.25,.80,.35]),c2)
    # el color sigue por debajo de lo transparente: sin esto, las copias reducidas sacan un borde oscuro
    ix=nd.distance_transform_edt(~(a>.6),return_distances=False,return_indices=True);c2=c2[ix[0],ix[1]]
    o=np.dstack([np.clip(srgb(c2),0,1),a]);im[j*L:j*L+L,i*L:i*L+L]=(o*255+.5).astype(np.uint8);print(k,round(m.mean(),2))
Image.fromarray(im).save(RA,quality=86,method=6,exact=True,alpha_quality=92);print(os.path.getsize(RA))
