"""Mosaicos a vista de pájaro a partir de la nube LiDAR, en los ejes del juego (x = este, z = sur): color, clase, cota más alta y suelo de cada casilla.
Uso: DATOS=carpeta python3 fuente/ras.py nombre x0 x1 z0 z1 paso hojas...   -> carpeta/nombre.npz y .png"""
import numpy as np,sys,math,os
B=os.environ.get('DATOS','.')+'/'
from scipy.ndimage import distance_transform_edt
LA0,LO0=37.2665,-6.0635;KX=111320*math.cos(math.radians(LA0));KY=110990
import pyproj
_t=pyproj.Transformer.from_crs(25829,4326,always_xy=True)
def pt(E,N):lo,la=_t.transform(E,N);return np.array([(lo-LO0)*KX,-(la-LA0)*KY])
O=pt(760400,4128300);UX=(pt(761900,4128300)-pt(758900,4128300))/3000;UY=(pt(760400,4129800)-pt(760400,4126800))/3000
J=np.array([UX,UY]).T;JI=np.linalg.inv(J)
def juego(x,y):a,b=x-4400.,y-3300.;return O[0]+UX[0]*a+UY[0]*b,O[1]+UX[1]*a+UY[1]*b
def utm(x,z):d=JI@np.stack([np.ravel(x)-O[0],np.ravel(z)-O[1]]);return d[0].reshape(np.shape(x))+760400,d[1].reshape(np.shape(x))+4128300
if __name__=='__main__':
    n,x0,x1,z0,z1,P=sys.argv[1],*map(float,sys.argv[2:7]);W=int((x1-x0)/P);H=int((z1-z0)/P)
    top=np.full(W*H,-99,np.float32);rgb=np.zeros((W*H,4),np.uint8);suS=np.zeros(W*H);suN=np.zeros(W*H,np.int32);cl=np.zeros(W*H,np.uint8);grgb=np.zeros((W*H,3));vT=np.full(W*H,-99,np.float32);eT=np.full(W*H,-99,np.float32);inte=np.zeros(W*H)
    for t in sys.argv[7:]:
        d=np.load(B+'lz/'+t+'.npz');x,z=juego(d['x'].astype(float),d['y'].astype(float));i=((x-x0)/P).astype(int);j=((z-z0)/P).astype(int);k=(i>=0)&(j>=0)&(i<W)&(j<H);q=(j*W+i)[k];y=d['z'][k];c=d['c'][k];col=d['rgb'][k];ul=d['ul'][k]
        s=np.argsort(y,kind='stable');m=~np.isin(c[s],(14,15,1));s2=s[m];u=y[s2]>=top[q[s2]];s2=s2[u];top[q[s2]]=y[s2];rgb[q[s2]]=col[s2];cl[q[s2]]=c[s2]
        g=np.isin(c,(2,9));np.add.at(suS,q[g],y[g]);np.add.at(suN,q[g],1);g2=np.isin(c,(2,12))&ul;np.add.at(grgb,q[g2],col[g2][:,:3])
        g=np.isin(c,(4,5));np.maximum.at(vT,q[g],y[g]);g=c==6;np.maximum.at(eT,q[g],y[g]);print(t,k.sum(),flush=True)
    f=lambda a:a.reshape(H,W,*a.shape[1:])
    top,rgb,cl,vT,eT=map(f,(top,rgb,cl,vT,eT));su=f(np.where(suN>0,suS/np.maximum(suN,1),np.nan)).astype(np.float32);h=top<-90;ix=distance_transform_edt(h,return_distances=False,return_indices=True);rgb=rgb[tuple(ix)];cl=cl[tuple(ix)];top=top[tuple(ix)]
    np.savez(B+n+'.npz',x0=x0,z0=z0,P=P,top=top,rgb=rgb,cl=cl,su=su,vT=vT,eT=eT)
    from PIL import Image
    Image.fromarray(np.clip(rgb[...,:3]*1.15,0,255).astype(np.uint8)).save(B+n+'.png');print(W,H,'huecos',h.mean(),'suelo',np.isfinite(su).mean())
