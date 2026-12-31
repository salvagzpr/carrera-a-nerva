"""Relieve: rejilla fina de 2 m del casco (MDT de 50 cm) y gruesa de 8 m de todo lo demás (MDT de 50 cm, suelo LiDAR y MDT de 5 m, por este orden).
Uso: DATOS=carpeta python3 fuente/terreno.py. Lee MDT50CM*.tif, recta.npz y mdt25.json de la carpeta y escribe terreno.npz."""
import numpy as np,rasterio,json,glob,os
from ras import B,juego,utm,KX,KY,LA0,LO0
from scipy.ndimage import map_coordinates,gaussian_filter,uniform_filter
TS=sorted(glob.glob(B+'MDT50CM*.tif'))
def mdt50(x,z,sig):
    """Altura media alrededor de cada punto; sig en metros."""
    E,N=utm(x,z);o=np.full(E.shape,np.nan)
    for f in TS:
        with rasterio.open(f) as r:
            t=r.transform;b=r.bounds;m=(E>b.left+8)&(E<b.right-8)&(N>b.bottom+8)&(N<b.top-8)&~np.isfinite(o)
            if not m.any():continue
            c=(E[m]-t.c)/t.a-.5;q=(N[m]-t.f)/t.e-.5;pad=int(sig*8)+4;c0,c1=max(0,int(c.min())-pad),min(r.width,int(c.max())+pad);r0,r1=max(0,int(q.min())-pad),min(r.height,int(q.max())+pad)
            A=r.read(1,window=((r0,r1),(c0,c1))).astype(np.float32);ok=A>-1000;W=gaussian_filter(ok.astype(np.float32),sig/.5);B=gaussian_filter(np.where(ok,A,0),sig/.5)/np.maximum(W,1e-3);B[W<.3]=np.nan
            o[m]=map_coordinates(B,[q-r0,c-c0],order=1,mode='nearest')
    return o
m=json.load(open(B+'mdt25.json'));HM=np.cumsum(m['d']).reshape(m['m'],m['n'])/20;x0,z0=(m['x']-LO0)*KX,-(m['y']-LA0)*KY;dx,dz=m['c']*KX,m['c']*KY
if __name__=='__main__':
    CF=2;xf,zf=-1290,-1040;gx=1166;gz=1076;X,Z=np.meshgrid(xf+np.arange(gx)*CF,zf+np.arange(gz)*CF);F=mdt50(X.astype(float),Z.astype(float),.9);print('fina',F.shape,np.isnan(F).mean(),np.nanmin(F),np.nanmax(F))
    CE=8;xg,zg=-7880,-1600;Gx=1181;Gz=771;X,Z=np.meshgrid(xg+np.arange(Gx)*CE*1.,zg+np.arange(Gz)*CE*1.);G=mdt50(X,Z,3.2);a=np.isnan(G)
    r=np.load(B+'recta.npz');su=r['su'];ok=np.isfinite(su);w=gaussian_filter(ok.astype(np.float32),3.2);s=gaussian_filter(np.where(ok,su,0),3.2)/np.maximum(w,1e-3);s[w<.12]=np.nan
    i=(X-float(r['x0']))/1-.5;j=(Z-float(r['z0']))/1-.5;L=map_coordinates(s,[j,i],order=0,cval=np.nan,mode='constant');G=np.where(np.isnan(G),L,G);b=np.isnan(G)
    B=map_coordinates(HM,[(Z-z0)/dz-.5,(X-x0)/dx-.5],order=1,mode='nearest');df=(G-B)[~b];print('gruesa: MDT50',(~a).mean().round(3),'LiDAR',(a&~b).mean().round(3),'MDT05',b.mean().round(3),'diferencia con el de 5 m',np.percentile(df,[1,50,99]).round(2))
    G=np.where(b,B,G);np.savez(B+'terreno.npz',F=np.nan_to_num(F,nan=-9).astype(np.float32),G=G.astype(np.float32),f=[xf,zf,CF],g=[xg,zg,CE])
