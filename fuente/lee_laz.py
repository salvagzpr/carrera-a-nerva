"""Pasa las hojas LAZ del PNOA-LiDAR a npz. Uso: python3 fuente/lee_laz.py CARPETA_LAZ CARPETA_DATOS. Coordenadas relativas a 756000/4125000 (ETRS89, huso 29)."""
import laspy,numpy as np,glob,os,re,sys
D=sys.argv[1]+'/';O=sys.argv[2]+'/lz/';os.makedirs(O,exist_ok=True)
for f in sorted(glob.glob(D+'*.LAZ')):
    n=re.search(r'(\d{3}-\d{4})',f)[1]
    if os.path.exists(O+n+'.npz'):continue
    p=laspy.read(f);c=np.asarray(p.classification).astype(np.uint8);wh=np.asarray(p.withheld).astype(bool)
    x=np.asarray(p.x)-756000.;y=np.asarray(p.y)-4125000.;z=np.asarray(p.z)
    rgb=np.stack([np.asarray(p[k])>>8 for k in('red','green','blue','nir')],1).astype(np.uint8)
    rn=np.asarray(p.return_number);nr=np.asarray(p.number_of_returns);it=(np.asarray(p.intensity)>>4).clip(0,4095).astype(np.uint16)
    print(n,len(c),dict(zip(*[a.tolist() for a in np.unique(c,return_counts=True)])),[int(v) for v in p.header.mins],[int(v) for v in p.header.maxs],flush=True)
    k=~wh&(c!=7)&(c!=18)
    np.savez(O+n+'.npz',x=x[k].astype(np.float32),y=y[k].astype(np.float32),z=z[k].astype(np.float32),c=c[k],rgb=rgb[k],ul=(rn==nr)[k],i=it[k]);del p
