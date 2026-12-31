"""Lo que se saca de la nube LiDAR (PNOA, 3.ª cobertura, 5 puntos/m2) para el mapa de La Puebla: cubierta de cada edificio, casas del campo, árboles uno a uno, coches aparcados y color del suelo.
Necesita en la carpeta de datos lz/*.npz (puntos por hojas de 1 km: x, y relativos a 756000/4125000, z, c, rgb, ul) y los mosaicos de ras.py."""
import numpy as np,glob,math,os
from scipy import ndimage as ND
from rasterio.features import rasterize,shapes
from affine import Affine
from shapely.geometry import shape,Polygon,box
def puntos(D,juego,caja,clases):
    """Puntos de esas clases dentro de la caja [xa,xb,za,zb], en los ejes del juego."""
    o=[]
    for f in sorted(glob.glob(D+'/lz/*.npz')):
        X,Y=[int(v) for v in os.path.basename(f)[:-4].split('-')];q=[juego((X+a-756)*1000.,(Y-b-4125)*1000.) for a in(0,1) for b in(0,1)]
        if max(p[0] for p in q)<caja[0] or min(p[0] for p in q)>caja[1] or max(p[1] for p in q)<caja[2] or min(p[1] for p in q)>caja[3]:continue
        d=np.load(f);c=d['c'];k=np.isin(c,clases);x,z=juego(d['x'][k].astype(float),d['y'][k].astype(float));m=(x>caja[0])&(x<caja[1])&(z>caja[2])&(z<caja[3])
        o.append(np.column_stack([x[m],z[m],d['z'][k][m],d['rgb'][k][m][:,:3],c[k][m]]).astype(np.float32))
    return np.concatenate(o) if o else np.zeros((0,7),np.float32)
# ---------- Cubiertas ----------
def ajusta(x,z,y,dirs):
    """Cubierta que mejor va con los puntos (centrados): ('p',h) llana, o ('t',h,angulo,r,p1,p2): cumbrera en u=r, siendo u = x cos + z sen, y pendientes a cada lado (metros por metro hacia abajo)."""
    n=len(y);h=float(np.median(y));rf=np.minimum(abs(y-h),.6).mean();mj=(rf,('p',h))
    if n<14 or np.percentile(y,92)-np.percentile(y,8)<.45:return mj
    best=None
    for a in dirs:
        u=x*math.cos(a)+z*math.sin(a);lo,hi=np.percentile(u,[2,98])
        if hi-lo<2:continue
        for r in [lo,hi]+list(np.linspace(lo+(hi-lo)*.2,hi-(hi-lo)*.2,9)):
            A=np.column_stack([np.ones(n),-np.maximum(r-u,0),-np.maximum(u-r,0)]);k=[0,1,2] if lo<r<hi else [0,1] if r>=hi else [0,2];w=np.ones(n,bool)
            for _ in range(3):
                B=A[w][:,k];s=np.linalg.lstsq(B.T@B+1e-6*np.eye(len(k)),B.T@y[w],rcond=None)[0];res=abs(A[:,k]@s-y);w=res<max(.35,np.median(res)*2.2)
                if w.sum()<8:break
            e=np.minimum(res,.6).mean()+(.01 if len(k)==3 else 0)
            if best is None or e<best[0]:
                p=[0,0,0]
                for i,v in zip(k,s):p[i]=float(v)
                best=(e,('t',p[0],a,float(r),p[1],p[2]))
    if best and best[0]<rf*.72:
        _,h,a,r,p1,p2=best[1];q=[p for p in(p1,p2) if p]
        if all(-.05<=p<1.1 for p in q) and max(q)>.1:return best
    return mj
def cubiertas(P,polis,suelo):
    """P: puntos de edificio. polis: polígonos. suelo: altura mínima que se admite por polígono. Devuelve por polígono None o (tipo..., [r,g,b], error, cuántos)."""
    x0,z0=P[:,0].min()-2,P[:,1].min()-2;c=.5;W=int((P[:,0].max()-x0)/c)+4;H=int((P[:,1].max()-z0)/c)+4;T=Affine(c,0,x0,0,c,z0)
    L=rasterize([(q.buffer(-.3) if q.area>25 else q.buffer(-.1),i+1) for i,q in enumerate(polis) if not q.buffer(-.3 if q.area>25 else -.1).is_empty],out_shape=(H,W),transform=T,dtype='int32')
    k=L[((P[:,1]-z0)/c).astype(int),((P[:,0]-x0)/c).astype(int)];o=np.argsort(k,kind='stable');k=k[o];Q=P[o];ini=np.searchsorted(k,np.arange(1,len(polis)+2));R=[];rng=np.random.default_rng(3)
    for i,q in enumerate(polis):
        a,b=ini[i],ini[i+1];p=Q[a:b];p=p[p[:,2]>suelo[i]+1.7]
        if len(p)<6:R.append(None);continue
        if len(p)>420:p=p[rng.choice(len(p),420,replace=False)]
        # lo que sobresale (antenas, casetones) y lo que cae (patios) no cuenta
        m=np.median(p[:,2]);s=np.percentile(abs(p[:,2]-m),70);f=abs(p[:,2]-m)<max(1.2,3*s);p=p[f];cs=list(q.exterior.coords);e=sorted(((math.dist(u,v),math.atan2(v[1]-u[1],v[0]-u[0])) for u,v in zip(cs,cs[1:])),reverse=True);D=[]
        for l,g in e[:6]:
            g%=math.pi/2
            if all(min(abs(g-d),math.pi/2-abs(g-d))>.12 for d in D):D.append(g)
            if len(D)>2:break
        cx,cz=np.mean([v[0] for v in cs[:-1]]),np.mean([v[1] for v in cs[:-1]]);er,t=ajusta(p[:,0]-cx,p[:,1]-cz,p[:,2],[d+k for d in D for k in(0,math.pi/2)]);R.append((t,np.median(p[:,3:6],0),er,len(p)))
    return R
# ---------- Árboles ----------
def arboles(P,terr,zona,paso=.5,hmin=2.2):
    """P: puntos de vegetación (clases 4 y 5). terr(x,z): suelo. zona: [xa,xb,za,zb]. Devuelve filas x, z, altura, diámetro de copa, r, g, b, parte de los puntos que está en los 2,5 m de arriba."""
    xa,xb,za,zb=zona;W=int((xb-xa)/paso)+1;H=int((zb-za)/paso)+1;i=((P[:,1]-za)/paso).astype(int);j=((P[:,0]-xa)/paso).astype(int);h=P[:,2]-terr(P[:,0],P[:,1]);k=(h>.8)&(h<38)&(i>=0)&(j>=0)&(i<H)&(j<W);P,h,i,j=P[k],h[k],i[k],j[k]
    C=np.zeros((H,W),np.float32);np.maximum.at(C,(i,j),h);C=np.maximum(C,ND.grey_closing(C,3)*(ND.uniform_filter((C>0).astype(np.float32),3)>.4));S=ND.gaussian_filter(C,.9/paso*.8)
    # la ventana crece con la altura: un naranjo tiene copa de 3 m y un pino de 8
    M=np.zeros_like(S,bool)
    for h0,h1,d in((hmin*.7,4.2,2.6),(4.2,7,3.6),(7,11,5),(11,40,6.6)):
        n=int(round(d/paso))|1;q=(S>=h0)&(S<h1)&(S>=ND.maximum_filter(S,footprint=np.hypot(*np.ogrid[-(n//2):n//2+1,-(n//2):n//2+1])<=n/2+.01)-1e-5);M|=q
    L,n=ND.label(M);ce=np.array(ND.center_of_mass(M,L,range(1,n+1))).round().astype(int);mk=np.zeros((H,W),np.int32);mk[ce[:,0],ce[:,1]]=np.arange(1,n+1)
    # copas: cada punto va al árbol más cercano, pesado por su altura
    from scipy.spatial import cKDTree
    al=S[ce[:,0],ce[:,1]];al=np.maximum(al,ND.maximum_filter(C,3)[ce[:,0],ce[:,1]]);t=cKDTree(ce*paso);ds,ix=t.query(np.column_stack([i,j])*paso,k=3);r0=np.clip(al*.32,1.1,5.5);ix=np.minimum(ix,n-1);q=np.argmin(ds/r0[ix],1);a=ix[np.arange(len(q)),q];d=ds[np.arange(len(q)),q];v=(d<r0[a]*1.45)&(h>al[a]*.35);a,d,h2,Q=a[v],d[v],h[v],P[v]
    N=np.bincount(a,minlength=n);o=np.argsort(a,kind='stable');a,d,h2,Q=a[o],d[o],h2[o],Q[o];s=np.searchsorted(a,np.arange(n+1));R=[]
    for k in range(n):
        u=slice(s[k],s[k+1])
        if s[k+1]-s[k]<5 or al[k]<hmin:continue
        R.append((xa+(ce[k,1]+.5)*paso,za+(ce[k,0]+.5)*paso,al[k],2*np.percentile(d[u],88),*np.median(Q[u,3:6],0),(h2[u]>al[k]-2.5).mean()))
    return np.array(R,np.float32)
# ---------- Coches aparcados ----------
def coches(P,terr,zona,paso=.25):
    """Clase 64 de la nube (vehículos). Devuelve x, z, rumbo (de -90 a 90), largo, ancho, alto, r, g, b."""
    xa,xb,za,zb=zona;W=int((xb-xa)/paso)+1;H=int((zb-za)/paso)+1;h=P[:,2]-terr(P[:,0],P[:,1]);k=(h>.35)&(h<3.4);P,h=P[k],h[k];i=((P[:,1]-za)/paso).astype(int);j=((P[:,0]-xa)/paso).astype(int);C=np.zeros((H,W),bool);C[i,j]=1
    C=ND.binary_closing(C,np.ones((3,3)),iterations=1);L,n=ND.label(C,np.ones((3,3)));a=L[i,j];o=np.argsort(a,kind='stable');a,P,h=a[o],P[o],h[o];s=np.searchsorted(a,np.arange(1,n+2));R=[]
    for k in range(n):
        u=slice(s[k],s[k+1]);q=P[u]
        if len(q)<7:continue
        mj=None
        for g in np.arange(0,math.pi/2,math.pi/36):
            c,t=math.cos(g),math.sin(g);A=q[:,0]*c+q[:,1]*t;B=-q[:,0]*t+q[:,1]*c;w=(np.ptp(A)+.3)*(np.ptp(B)+.3)
            if mj is None or w<mj[0]:mj=(w,g,A.min(),A.max(),B.min(),B.max())
        _,g,a0,a1,b0,b1=mj;l,w=a1-a0+.3,b1-b0+.3
        if l<w:l,w=w,l;g2=g+math.pi/2
        else:g2=g
        if w<1 or l<2.4:continue
        c,t=math.cos(g),math.sin(g);nx=max(1,round(w/2.35)) if w>2.9 and l>3.3 else 1;ny=max(1,round(l/4.9)) if l>6.6 else 1
        if nx>12 or ny>12:continue
        A,B=(a0+a1)/2,(b0+b1)/2;X,Z=A*c-B*t,A*t+B*c;ca,sa=math.cos(g2),math.sin(g2);col=np.median(q[h[u]>.7*h[u].max()][:,3:6],0)
        # varios coches en batería (muy ancho) o en fila (muy largo): se parten
        for e in range(ny):
            for f in range(nx):
                du=((e+.5)/ny-.5)*l;dv=((f+.5)/nx-.5)*w;R.append((X+ca*du-sa*dv,Z+sa*du+ca*dv,g2,l/ny,w/nx,float(np.percentile(h[u],95)),*col))
    return np.array(R,np.float32)
# ---------- Lo pintado en la calzada y el color de cada calle ----------
def calzada(R,rgb,x0,z0,P):
    """R: calles con p (puntos) y w (semiancho). rgb: imagen vista desde arriba. Devuelve los pasos de cebra [calle, metro, largo, brillo de más] y el color medio de la calzada de cada calle."""
    I=rgb[...,:3].astype(np.float32).mean(2);H,W=I.shape;CE=[];CO=[]
    for i,e in enumerate(R):
        p=np.array(e['p']);d=np.hypot(*np.diff(p,axis=0).T);s=np.r_[0,np.cumsum(d)];L=s[-1];S=np.arange(.25,L,.5)
        if len(S)<2:CO.append(None);continue
        x=np.interp(S,s,p[:,0]);z=np.interp(S,s,p[:,1]);k=np.clip(np.searchsorted(s,S)-1,0,len(d)-1);t=np.diff(p,axis=0)[k]/np.maximum(d[k],1e-6)[:,None];w=max(1.5,e['w']-.35);O=np.arange(-w,w+.01,.5)
        X=x[:,None]-t[:,1][:,None]*O;Z=z[:,None]+t[:,0][:,None]*O;a=np.clip(((Z-z0)/P).astype(int),0,H-1);b=np.clip(((X-x0)/P).astype(int),0,W-1);B=I[a,b];c=rgb[a,b,:3].reshape(-1,3);m=abs(B.ravel()-np.median(B))<30;CO.append(np.median(c[m],0) if m.sum()>4 else None)
        if len(S)<14:continue
        md=ND.median_filter(np.median(B,1),61,mode='nearest');T3=np.array_split(np.arange(len(O)),3);D=np.min([(B[:,q]-md[:,None]).mean(1) for q in T3],0);sd=B.std(1);v=ND.uniform_filter1d(D,7);u=ND.uniform_filter1d(sd,7);k=(v>16)&(u>22)
        l,n=ND.label(k)
        for q in range(1,n+1):
            r=np.nonzero(l==q)[0]
            if 2<=len(r)<=16:CE.append((i,float(S[r].mean()),len(r)*.5,float(v[r].max())))
    return CE,CO
def suelo_visto(z,terr=None):
    """Imagen solo del suelo (sin cubiertas, copas ni coches), con los huecos rellenos desde los bordes y suavizados."""
    ok=np.isin(z['cl'],(2,9))|(z['cl']==12)&(z['vT']<-90)&(z['eT']<-90);rgb=z['rgb'][...,:3].astype(np.float32);ok&=~ND.binary_dilation(z['cl']==6,iterations=2);A=np.zeros_like(rgb);w=None
    # pirámide: lo que falta se toma de la media de alrededor, cada vez más lejos
    V=[(rgb*ok[...,None],ok.astype(np.float32))]
    while min(V[-1][1].shape)>8:
        a,b=V[-1];h,l=(b.shape[0]//2)*2,(b.shape[1]//2)*2;f=lambda m:(m[:h:2,:l:2]+m[1:h:2,:l:2]+m[:h:2,1:l:2]+m[1:h:2,1:l:2])/4;V.append((f(a),f(b)))
    C=None
    for a,b in V[::-1]:
        q=a/np.maximum(b,1e-6)[...,None];t=np.clip(b*4,0,1)[...,None]
        if C is None:C=np.where(t>0,q,128);continue
        g=np.repeat(np.repeat(C,2,0),2,1);g=np.pad(g,((0,max(0,b.shape[0]-g.shape[0])),(0,max(0,b.shape[1]-g.shape[1])),(0,0)),mode='edge')[:b.shape[0],:b.shape[1]];g=ND.uniform_filter(g,(3,3,1));C=q*t+g*(1-t)
    # las sombras del día del vuelo se aclaran: en el juego el sol está en otro sitio. Lo verde oscuro se respeta
    P=float(z['P']);B=ND.gaussian_filter(C,(7/P,7/P,0));L=C.mean(-1);r=L/np.maximum(B.mean(-1),1);v=np.clip((C[...,1]/np.maximum(np.maximum(C[...,0],C[...,2]),1)-1.02)/.06,0,1);t=(np.clip((.80-r)/.22,0,1)*(1-v))[...,None];C=C*(1-t)+B*.78*t
    return C
# ---------- Casas del campo ----------
def casas(z,terr,vale):
    """Plantas de edificio a partir de los puntos de cubierta del mosaico (1 m): (plantas, polígono)."""
    eT=z['eT'];x0,z0,P=float(z['x0']),float(z['z0']),float(z['P']);M=ND.binary_closing(eT>-90,np.ones((3,3)));M=ND.binary_opening(M,np.ones((3,3)));o=[]
    for g,v in shapes(M.astype(np.uint8),mask=M,transform=Affine(P,0,x0,0,P,z0)):
        q=shape(g).buffer(0)
        if q.area<14 or not vale(q.centroid.coords[0]):continue
        r=q.minimum_rotated_rectangle;q2=r.buffer(-.35,join_style=2) if q.area/r.area>.74 else Polygon(q.exterior).simplify(1.1).buffer(-.2,join_style=2)
        for p in(q2.geoms if hasattr(q2,'geoms') else [q2]):
            if p.is_empty or p.area<10:continue
            a,b,c,d=[int(v) for v in((p.bounds[1]-z0)/P,(p.bounds[3]-z0)/P+1,(p.bounds[0]-x0)/P,(p.bounds[2]-x0)/P+1)];e=eT[a:b,c:d];e=e[e>-90]
            if not len(e):continue
            h=float(np.median(e)-terr(*p.centroid.coords[0])[0])
            if h<1.9:continue
            o.append((max(1,int(round(h/3.3))) if p.area<450 else 1,Polygon(p.exterior)))
    return o
