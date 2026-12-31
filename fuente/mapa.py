#!/usr/bin/env python3
"""Convierte los datos de OpenStreetMap y el relieve en el mundo del juego (datos/mapa.json y datos/suelo.bin).
Uso: python3 fuente/mapa.py CARPETA_DATOS SALIDA
Ejes del juego: x = este, z = sur, y = arriba. Metros de juego.
"""
import json,sys,math,random
import numpy as np
from collections import defaultdict
from shapely.geometry import Polygon,box,Point,LineString
from shapely.affinity import rotate,translate
from shapely.strtree import STRtree
from scipy.ndimage import map_coordinates,gaussian_filter
D,OUT=sys.argv[1:3];M=json.load(open(D+'/osm.json'));Z=json.load(open(D+'/zonas.json'));random.seed(7)
S=.095;VS=.235
KX,KY,X0,Y0=88200,111000,-6.66*88200,37.24*111000
geo=lambda la,lo:(lo*KX-X0,la*KY-Y0)
NER=M['plaza'];VEN=geo(37.6362,-6.1477)
CEN=[(NER,.642,1000)]+[(M['st'][k],.42,300) for k in('pez','gan','jul','can')]+[(VEN,.50,260)]
ORI=np.array([33000.,26000.])
def warp(p):
    p=np.asarray(p,float);q=(p-ORI)*S
    for c,a,R in CEN:
        d=p-np.array(c,float);r2=(d**2).sum(-1,keepdims=True);q=q+a*d/(1+r2/R**2)
    return q*np.array([1,-1])
def unwarp(q):
    q=np.asarray(q,float);p=q*np.array([1,-1])/S+ORI
    for _ in range(60):p=p+(q-warp(p))*np.array([1,-1])/ .55
    return p
def dil(p):
    p=np.asarray(p,float);g=np.zeros(p.shape[:-1])
    for c,a,R in CEN:g=np.maximum(g,1/(1+((p-np.array(c,float))**2).sum(-1)/R**2))
    return g
# ---------- Grafo ----------
CL=['motorway','trunk','primary','secondary','tertiary','unclassified','residential','living_street','service']
ANCHO={'motorway':6.4,'trunk':5.8,'primary':5.2,'secondary':4.6,'tertiary':4.3,'unclassified':3.7,'residential':3.5,'living_street':3.3,'service':3.2}
tags=[t.split('|') for t in M['tags']]
pos={};edges=[]
for t,r,a,b,f in M['roads']:
    p=[(f[0],f[1])]
    for i in range(2,len(f),2):p.append((p[-1][0]+f[i],p[-1][1]+f[i+1]))
    pos[a]=p[0];pos[b]=p[-1];edges.append([t,r,a,b,p])
# Glorietas: se funden en un punto y después se rehacen como anillo donde importan
par={}
def find(x):
    while par.get(x,x)!=x:x=par[x]
    return x
grupos=defaultdict(list)
for t,r,a,b,p in edges:
    if tags[t][3]=='1':
        ra,rb=find(a),find(b)
        if ra!=rb:par[ra]=rb
for t,r,a,b,p in edges:
    if tags[t][3]=='1':grupos[find(a)]+=p
rot={}
for k,p in grupos.items():
    q=np.array(p,float);rot[k]=((q.min(0)+q.max(0))/2,(q.max(0)-q.min(0)).max()/2)
print('glorietas',len(rot),'cerca de la Venta:',[ (round(math.hypot(c[0]-VEN[0],c[1]-VEN[1])),round(R)) for c,R in rot.values() if math.hypot(c[0]-VEN[0],c[1]-VEN[1])<900])
nodes={}  # id -> xy juego
newe=[]
for t,r,a,b,p in edges:
    if tags[t][3]=='1':continue
    a2,b2=find(a),find(b)
    if a2 in rot:p=[tuple(rot[a2][0])]+p[1:]
    if b2 in rot:p=p[:-1]+[tuple(rot[b2][0])]
    if a2==b2 and len(p)<4:continue
    newe.append([t,r,a2,b2,p])
# muestreo
PX=[];ADJ=defaultdict(list);SOFT=[];nid={};E=[]
def addp(real,q=None):
    PX.append(q if q is not None else warp(real));SOFT.append(float(dil(real)));return len(PX)-1
def node(i,real):
    if i not in nid:nid[i]=addp(real)
    return nid[i]
for t,r,a,b,p in newe:
    A,B=node(a,p[0]),node(b,p[-1]);ids=[A]
    w=warp(np.array(p));acc=np.r_[0,np.cumsum(np.hypot(*np.diff(np.array(p,float),axis=0).T))]
    L=np.hypot(*np.diff(w,axis=0).T).sum();n=max(1,int(round(L/6)))
    for i in range(1,n):
        s=acc[-1]*i/n;ids.append(addp((np.interp(s,acc,[q[0] for q in p]),np.interp(s,acc,[q[1] for q in p]))))
    ids.append(B);E.append([t,r,ids])
    for u,v in zip(ids,ids[1:]):ADJ[u].append((v,r));ADJ[v].append((u,r))
P=np.array(PX);SOFT=np.array(SOFT);N=len(P)
def pareja(i):
    nb=[v for v,_ in ADJ[i]]
    if len(nb)<2:return None
    if len(nb)==2:return nb
    pr=[v for v,r in ADJ[i] if r] or nb
    if len(pr)<2:pr=nb
    best=None
    for x in range(len(pr)):
        for y in range(x):
            a=P[pr[x]]-P[i];b=P[pr[y]]-P[i];c=(a@b)/(np.hypot(*a)*np.hypot(*b)+1e-9)
            if best is None or c<best[0]:best=(c,[pr[x],pr[y]])
    return best[1] if best and best[0]<-.3 else None
pp=[pareja(i) for i in range(N)];mv=np.array([p is not None for p in pp]);I1=np.array([p[0] if p else i for i,p in enumerate(pp)]);I2=np.array([p[1] if p else i for i,p in enumerate(pp)])
k=np.where(mv,.5*(1-np.clip(SOFT*1.25-.05,0,.93)),0)[:,None]
for _ in range(14):P=P+k*((P[I1]+P[I2])/2-P)
# ---------- Anillos de glorieta ----------
ring=[]
for g,(c,R) in sorted(rot.items(),key=lambda k:-k[1][1] if math.hypot(k[1][0][0]-VEN[0],k[1][0][1]-VEN[1])<1000 else 0):
    if g not in nid:continue
    i=nid[g];d=math.hypot(c[0]-VEN[0],c[1]-VEN[1]);nd=math.hypot(c[0]-NER[0],c[1]-NER[1])
    main=any(r for _,r in ADJ[i])
    if not main and nd>1500:continue
    Rg=24 if d<1000 else (13 if nd<1500 else 15)
    if any(np.hypot(*(P[i]-q))<rr+Rg+26 for q,rr,_ in ring):continue
    ring.append((P[i].copy(),Rg,i))
print('anillos',len(ring),[(r[1],r[0].round()) for r in ring if r[1]==24])
# caminos como polilíneas
cad=[[t,r,[tuple(P[i]) for i in ids],ids[0],ids[-1]] for t,r,ids in E]
NX={i:tuple(P[i]) for i in range(N)};nxt=[N]
extra=[]
for c,R,i in ring:
    ent=[]
    for e in cad:
        for lado in(0,1):
            if len(e[2])<2:continue
            pts=e[2] if lado==0 else e[2][::-1]
            if e[3+lado]!=i and math.dist(pts[0],c)>=R+1:continue  # también lo que muere dentro del anillo
            j=0
            while j<len(pts) and math.hypot(pts[j][0]-c[0],pts[j][1]-c[1])<R+1:j+=1
            if j==len(pts):e[2]=[pts[-1]]
            else:
                a=math.atan2(pts[j][1]-c[1],pts[j][0]-c[0]);nn=nxt[0];nxt[0]+=1
                q=(c[0]+R*math.cos(a),c[1]+R*math.sin(a));NX[nn]=q;ent.append((a,nn));pts=[q]+pts[j:]
                e[3+lado]=nn;e[2]=pts if lado==0 else pts[::-1]
    ent.sort()
    if not ent:continue
    if len(ent)==1:
        nn=nxt[0];nxt[0]+=1;a=ent[0][0]+math.pi;NX[nn]=(c[0]+R*math.cos(a),c[1]+R*math.sin(a));ent=sorted(ent+[(a,nn)])
    for q in range(len(ent)):
        a,na=ent[q];b,nb=ent[(q+1)%len(ent)]
        if q==len(ent)-1:b+=2*math.pi
        n=max(2,int((b-a)*R/3));pt=[(c[0]+R*math.cos(a+(b-a)*k/n),c[1]+R*math.sin(a+(b-a)*k/n)) for k in range(n+1)]
        extra.append([-1,1,pt,na,nb])
cad=[e for e in cad if len(e[2])>1]+extra
def simp(p,t):
    if len(p)<3:return p
    a,b=np.array(p[0]),np.array(p[-1]);q=np.array(p);d=b-a;L=np.hypot(*d)
    dd=np.hypot(*(q-a).T) if L<1e-6 else abs(d[0]*(a[1]-q[:,1])-(a[0]-q[:,0])*d[1])/L
    i=int(dd.argmax())
    return simp(p[:i+1],t)[:-1]+simp(p[i:],t) if dd[i]>t else [p[0],p[-1]]
nom=[''];ni={'':0}
def nm(s):
    if s not in ni:ni[s]=len(nom);nom.append(s)
    return ni[s]
R=[]
for t,r,p,a,b in cad:
    if t==-1:R.append(dict(c=3,w=5.2,n=0,ref=0,fl=1,a=a,b=b,p=p,m=1));continue
    h,ref,name,_,lan,ow,br,tu=tags[t];link=h.endswith('_link');h=h.replace('_link','')
    w=ANCHO[h]*(.72 if link else 1)
    R.append(dict(c=CL.index(h),w=w,n=nm(name),ref=nm(ref),fl=(4 if br=='1' else 0)|(8 if link else 0)|(2 if h=='motorway' and not link else 0),a=a,b=b,p=p,m=r))
ln=lambda p:sum(math.dist(u,v) for u,v in zip(p,p[1:]))
# distancia hasta la meta
goal=min(NX,key=lambda i:math.dist(NX[i],P[nid[find(0)]] if 0 else tuple(warp(NER))) if any(True for _ in[0]) else 0)
used=set()
for e in R:used|={e['a'],e['b']}
gp=tuple(warp(NER));goal=min(used,key=lambda i:math.dist(NX[i],gp))
G=defaultdict(list)
for e in R:
    e['L']=ln(e['p']);G[e['a']].append((e['b'],e['L']));G[e['b']].append((e['a'],e['L']))
import heapq
dist={goal:0};H=[(0,goal)]
while H:
    d,u=heapq.heappop(H)
    if d>dist[u]:continue
    for v,l in G[u]:
        if d+l<dist.get(v,1e18):dist[v]=d+l;heapq.heappush(H,(d+l,v))
R=[e for e in R if e['a'] in dist and e['b'] in dist]
used={x for e in R for x in(e['a'],e['b'])};idx={n:i for i,n in enumerate(sorted(used))}
sal={}
for s in('pez','gan','jul','can'):
    q=tuple(warp(M['st'][s]));i=min(used,key=lambda i:math.dist(NX[i],q));sal[s]=i;print(s,'a la meta',round(dist[i]/1000,2),'km de juego')
# ---------- Relieve ----------
AB='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';dec=lambda s:np.array([AB.index(s[i])*64+AB.index(s[i+1])-40 for i in range(0,len(s),2)],float)
H0=dec(M['H']).reshape(193,230);NH=dec(M['NH']).reshape(61,61)
allp=np.array([q for e in R for q in e['p']]);lo=allp.min(0)-500;hi=allp.max(0)+500;CE=16
gx=int((hi[0]-lo[0])//CE)+1;gz=int((hi[1]-lo[1])//CE)+1;print('mundo',(hi-lo).round(),'rejilla',gx,gz)
XX,ZZ=np.meshgrid(lo[0]+np.arange(gx)*CE,lo[1]+np.arange(gz)*CE);Q=np.stack([XX,ZZ],-1);U=unwarp(Q)
print('error inversa',np.abs(warp(U)-Q).max())
def elev(U):
    a=map_coordinates(H0,[U[...,1]/300,U[...,0]/300],order=1,mode='nearest')
    c=(U-np.array(NER))/50+30;b=map_coordinates(NH,[c[...,1],c[...,0]],order=1,mode='nearest');m=np.clip((np.minimum(c,60-c).min(-1))/8,0,1);return a*(1-m)+b*m
HH=gaussian_filter(np.maximum(elev(U),-5),1.6)*VS
# agua y zonas
def poli(f):
    p=[(f[0],f[1])]
    for i in range(2,len(f),2):p.append((p[-1][0]+f[i],p[-1][1]+f[i+1]))
    return p
lines=[LineString(e['p']).buffer(e['w']) for e in R];TR=STRtree(lines)
ZN=np.zeros((gz,gx),np.uint8);wat=[];urb=[];ind=[];mina=[]
for z in Z:
    if z[0]=='rot':continue
    q=Polygon(warp(np.array(poli(z[1])))).buffer(0)
    if q.is_empty or q.area<250:continue
    (wat if z[0]=='water' else urb if z[0]=='residential' else mina if z[0]=='quarry' else ind).append((q,z[2]))
from shapely import contains_xy
def pinta(l,v,f=None):
    for q,_ in l:
        x0,z0,x1,z1=q.bounds;i0,i1=max(0,int((x0-lo[0])/CE)),min(gx,int((x1-lo[0])/CE)+2);j0,j1=max(0,int((z0-lo[1])/CE)),min(gz,int((z1-lo[1])/CE)+2)
        if i0>=i1 or j0>=j1:continue
        m=contains_xy(q,XX[j0:j1,i0:i1],ZZ[j0:j1,i0:i1]);ZN[j0:j1,i0:i1][m]=v
# campo según el lugar real: arrozal, vega, olivar, dehesa, pinar, mina
lat=(U[...,1]+Y0)/KY;lon=(U[...,0]+X0)/KX
rng=np.random.default_rng(5);nz=gaussian_filter(rng.normal(size=(gz,gx)),14);nz/=nz.std();lat=lat+nz*.012;lon=lon+np.roll(nz,40,1)*.012
ZN[:]=0
ZN[(lat>37.36)&(nz>-.1)]=1
ZN[lat>37.53]=2;ZN[(lat>37.56)&(nz>.55)]=3;ZN[(lon<-6.35)&(lat>37.45)&(nz>-.35)]=3;ZN[(lat<37.33)&(lon<-6.0)]=8;ZN[(lon<-6.2)&(lat<37.45)]=1
dn=np.hypot(U[...,0]-NER[0],U[...,1]-NER[1]);ZN[(dn<5200)&(nz>.15-1.1*np.clip(1-dn/5200,0,1))]=4
SEV=(U[...,1]+Y0)/KY;SEO=(U[...,0]+X0)/KX;ZN[(SEV>37.335)&(SEV<37.435)&(SEO>-6.004+np.clip(37.40-SEV,0,1)*.15)&(SEO<-5.925)]=5
pinta(mina,4);pinta(urb,5);pinta(ind,7)
ZN[dn<700]=5
def cerca(j,i,d):return len(TR.query(Point(XX[j,i],ZZ[j,i]).buffer(d),predicate='intersects'))>0
W=[]
for q,n in wat:
    if q.area<700:continue
    x0,z0,x1,z1=q.bounds
    i0,i1=max(0,int((x0-lo[0])/CE)),min(gx,int((x1-lo[0])/CE)+2);j0,j1=max(0,int((z0-lo[1])/CE)),min(gz,int((z1-lo[1])/CE)+2)
    if i0>=i1 or j0>=j1:continue
    m=contains_xy(q,XX[j0:j1,i0:i1],ZZ[j0:j1,i0:i1])
    if m.sum()<2:continue
    lev=float(np.percentile(HH[j0:j1,i0:i1][m],20))-.6
    for j,i in zip(*np.nonzero(m)):
        jj,ii=j+j0,i+i0;ZN[jj,ii]=6
        HH[jj,ii]=min(HH[jj,ii],lev-2.2) if not cerca(jj,ii,17) else max(HH[jj,ii],lev+1.4)
    for g in(q.buffer(9).simplify(3).geoms if q.buffer(9).simplify(3).geom_type=='MultiPolygon' else[q.buffer(9).simplify(3)]):W.append(dict(y=round(lev,2),p=[round(v,1) for c in g.exterior.coords[:-1] for v in c],n=n))
print('láminas de agua',len(W))
def alt(x,z):return map_coordinates(HH,[[(z-lo[1])/CE],[(x-lo[0])/CE]],order=1,mode='nearest')[0]
gr=[]
for e in R:
    if not e['m']:continue
    for u,v in zip(e['p'][::4],e['p'][4::4]):gr.append(abs(alt(*u)-alt(*v))/max(5,math.dist(u,v)))
print('pendiente p50/p95/max',np.percentile(gr,[50,95,100]).round(3))
# ---------- Casas ----------
B=[];BP=[];BG=defaultdict(list)
def libre(q,m=.6):
    if len(TR.query(q.buffer(m),predicate='intersects')):return False
    x0,z0,x1,z1=q.bounds
    for i in range(int(x0//40)-1,int(x1//40)+2):
        for j in range(int(z0//40)-1,int(z1//40)+2):
            for k in BG[i,j]:
                if BP[k].intersects(q):return False
    return True
def rect(x,z,a,w,d):return translate(rotate(box(-w/2,-d/2,w/2,d/2),a,origin=(0,0),use_radians=True),x,z)
def pon(x,z,a,w,d,f,st,q=None):
    q=q or rect(x,z,a,w,d);c=q.centroid;BG[int(c.x//40),int(c.y//40)].append(len(B));B.append((x,z,a,w,d,f,st));BP.append(q.buffer(-.05))
HIT=[]
# Lugares señalados, a un lado de la calle
def hito(tipo,real,w,d,name='',esc=None):
    c=warp(real);best=None
    for r in range(0,90,4):
        for k in range(16):
            x,z=c[0]+r*math.cos(k*.3927),c[1]+r*math.sin(k*.3927)
            # mira a la calle más próxima
            i=TR.nearest(Point(x,z));l=LineString(R[i]['p']);s=l.interpolate(l.project(Point(x,z)));a=math.atan2(s.y-z,s.x-x)-math.pi/2
            q=rect(x,z,a,w,d)
            if libre(q,1.2):best=(x,z,a,q);break
        if best:break
    if not best:print('sin sitio',tipo);return
    x,z,a,q=best;HIT.append(dict(t=tipo,x=round(x,1),z=round(z,1),a=round(a,3),n=name));BG[int(x//40),int(z//40)].append(len(B));B.append(None);BP.append(q)
def poi(nombre):
    for p in M['poi']:
        if nombre in p[0]:return (p[2],p[3])
def edi(nombre):
    for f in M['build']:
        if f[1]==nombre:
            q=np.array(poli(f[3]),float);return tuple(q.mean(0))
print({n:edi(n) or poi(n) for n in('Ayuntamiento de Nerva','Parroquia de San Bartolomé','Plaza de Toros de Nerva','Malacate','Malacate Pozo Rotilio','Museo Vázquez Díaz','Campo de Fútbol Municipal Marismilla','Estación de Servicio Moeve Nerva')})
hito('ayto',edi('Ayuntamiento de Nerva'),15,12,'Ayuntamiento de Nerva');hito('iglesia',edi('Parroquia de San Bartolomé'),16,26,'Parroquia de San Bartolomé')
hito('toros',poi('Plaza de Toros de Nerva'),34,34,'Plaza de Toros');hito('malacate',poi('Malacate Pozo Rotilio'),12,12,'Malacate Pozo Rotilio');hito('malacate',poi('Malacate'),12,12,'Malacate')
hito('museo',poi('Museo Vázquez Díaz'),20,14,'Museo Vázquez Díaz');hito('futbol',poi('Campo de Fútbol Municipal Marismilla'),62,40,'Campo de fútbol')
hito('venta',(VEN[0]+30,VEN[1]+40),24,11,'Venta del Alto')
hito('giralda',geo(37.3862,-5.9926),16,16,'La Giralda');hito('torre',geo(37.3950,-6.0115),20,20,'Torre Sevilla');hito('estadio',geo(37.4172,-6.0050),70,60,'Estadio de La Cartuja');hito('oro',geo(37.3824,-5.9963),9,9,'Torre del Oro')
# ---------- Gasolineras ----------
F=[];vk=0
cand=[]
for n,x,y in M['fuel']:
    q=warp((x,y));i=TR.nearest(Point(q));l=LineString(R[i]['p']);s=l.project(Point(q));c=l.interpolate(s);cand.append((math.dist((c.x,c.y),q),n,i,s,(x,y)))
ven=[c for c in cand if 'Venta del Alto' in c[1]];ner=[c for c in cand if 'Nerva' in c[1]]
def gas(n,i,s,margen=0):
    e=R[i];l=LineString(e['p'])
    for ds in range(0,240,8):
        for sg in(1,-1):
            t=s+sg*ds
            if not 0<=t<=l.length:continue
            a=l.interpolate(max(0,t-2));b=l.interpolate(min(l.length,t+2));c=l.interpolate(t);dx,dz=b.x-a.x,b.y-a.y;L=math.hypot(dx,dz) or 1;dx/=L;dz/=L
            for side in(1,-1):
                off=e['w']+10.5;x,z=c.x-dz*off*side,c.y+dx*off*side;an=math.atan2(dz,dx)+(math.pi if side>0 else 0)
                q=rect(x,z,an,26,17)
                if libre(q,.3):
                    F.append(dict(x=round(x,1),z=round(z,1),a=round(an,3),n=n));BG[int(x//40),int(z//40)].append(len(B));B.append(None);BP.append(q);return True
    return False
for c in ven[:1]+ner[:1]:print('gasolinera',c[1],gas(c[1],c[2],c[3]))
for c in sorted(cand,key=lambda c:c[0]):
    if c[0]>60 or not R[c[2]]['m'] or 'Venta del Alto' in c[1] or 'Nerva' in c[1]:continue
    l=LineString(R[c[2]]['p']).interpolate(c[3])
    if any(math.dist((f['x'],f['z']),(l.x,l.y))<700 for f in F):continue
    gas(c[1],c[2],c[3])
# huecos largos sin gasolinera: se añade una inventada
def hueco():
    n=0
    for i,e in enumerate(R):
        if not e['m'] or e['L']<32:continue
        l=LineString(e['p'])
        for s in np.arange(15,l.length,60):
            c=l.interpolate(s)
            if min(math.dist((f['x'],f['z']),(c.x,c.y)) for f in F)>1500 and gas('',i,s):n+=1
    return n
# y en cada ruta, una a pie de la propia carretera cada 2,8 km como mucho
def ruta_gas(ini):
    n=0;u=ini;L=0;ult=0
    while dist[u]>800:
        c=min((i for i,e in enumerate(R) if u in(e['a'],e['b'])),key=lambda i:R[i]['L']+dist[R[i]['b'] if R[i]['a']==u else R[i]['a']])
        e=R[c];l=LineString(e['p']);fw=e['a']==u
        for s in np.arange(0,l.length,20):
            q=l.interpolate(s if fw else l.length-s)
            if any(math.dist((f['x'],f['z']),(q.x,q.y))<e['w']+16 for f in F):ult=L+s
            elif L+s-ult>2800 and l.length>40 and gas('',c,s if fw else l.length-s):ult=L+s;n+=1
        L+=l.length;u=e['b'] if fw else e['a']
    return n
print('gasolineras',len(F),'+',hueco(),'+',[ruta_gas(sal[k]) for k in sal])
# edificios reales de Nerva
rn=0
for f in M['build']:
    if f[1] in('Ayuntamiento de Nerva','Parroquia de San Bartolomé'):continue
    q=np.array(poli(f[3]),float)
    if len(q)<3:continue
    g=Polygon(warp(q)).buffer(0)
    if g.is_empty or g.area<14:continue
    r=g.minimum_rotated_rectangle;c=list(r.exterior.coords);w=math.dist(c[0],c[1]);d=math.dist(c[1],c[2]);a=math.atan2(c[1][1]-c[0][1],c[1][0]-c[0][0]);m=r.centroid
    if max(w,d)>60:continue
    for esc in(1,.88,.76):
        q=rect(m.x,m.y,a,w*esc,d*esc)
        if libre(q,.35):
            near=math.dist((m.x,m.y),gp)<1100;pon(m.x,m.y,a,w*esc,d*esc,f[0] or random.choice([1,2,2]),0 if near else 1,q);rn+=1;break
print('edificios reales',rn)
print('venta',[h for h in HIT if h['t']=='venta'])
urbT=STRtree([q for q,_ in urb]);indT=STRtree([q for q,_ in ind])
CS={k:warp(M['st'][k]) for k in M['st']}
def zona(x,z):
    if math.dist((x,z),gp)<760:return 'nerva'
    for k,r in(('jul',420),('pez',420),('can',420),('gan',420)):
        if math.dist((x,z),CS[k])<r:return k
    u=unwarp(np.array([x,z]));la,lo_=(u[1]+Y0)/KY,(u[0]+X0)/KX
    if 37.335<la<37.435 and -6.012<lo_<-5.92:return 'sev'
    if len(urbT.query(Point(x,z),predicate='intersects')):return 'pueblo'
    if len(indT.query(Point(x,z),predicate='intersects')):return 'ind'
orden=sorted(range(len(R)),key=lambda i:-R[i]['m'])
for i in orden:
    e=R[i]
    if e['c']<=1 or e['fl']&1 or e['L']<9:continue
    l=LineString(e['p'])
    for side in(1,-1):
        s=2.
        while s<l.length-2:
            c=l.interpolate(s);z=zona(c.x,c.y)
            if not z or(z=='nerva' and e['c']<=3 and math.dist((c.x,c.y),gp)>400):s+=14;continue
            if z in('nerva','gan'):w=random.uniform(6,9.5);d=random.uniform(8,11);f=random.choice([1,2,2,2,3] if z=='nerva' else [1,2,2,2]);st=0;gap=0;ac=1.5
            elif z=='jul':w=random.uniform(9,15);d=11;f=random.choice([3,4,4,5]);st=2;gap=0;ac=1.6
            elif z in('pez','can','sev'):w=random.uniform(15,26);d=12;f=random.choice([4,5,6,8] if z!='can' else [3,4,5,7]);st=3;gap=random.choice([0,0,7]);ac=2.6
            elif z=='pueblo':
                if e['c']<3 and random.random()<.4:s+=18;continue
                w=random.uniform(7,11);d=9;f=random.choice([1,2,2]);st=1;gap=random.choice([0,0,0,6]);ac=2
            else:w=random.uniform(16,30);d=random.uniform(16,24);f=2;st=4;gap=random.uniform(4,18);ac=6
            t=s+w/2
            if t>l.length+w*.3:break
            a=l.interpolate(max(0,t-w/2));b=l.interpolate(min(l.length,t+w/2));dx,dz=b.x-a.x,b.y-a.y;L=math.hypot(dx,dz)
            if L<1:s+=4;continue
            dx/=L;dz/=L;m=l.interpolate(min(l.length,t));off=e['w']+ac+d/2;x,zz=m.x-dz*off*side,m.y+dx*off*side
            an=math.atan2(dz,dx)+(math.pi if side>0 else 0)  # el frente mira a la calle
            q=rect(x,zz,an,w-.02,d)
            if libre(q,.8 if st!=0 else .5):pon(x,zz,an,w,d,f,st,q);s+=w+gap
            else:s+=3.
print('edificios',len(B))
# ---------- Rótulos de pueblo ----------
PL=[]
for n,t,x,y in M['place']:
    if t not in('town','village','city'):continue
    q=warp((x,y));i=TR.nearest(Point(q));l=LineString(R[i]['p']);c=l.interpolate(l.project(Point(q)));d=math.dist((c.x,c.y),q)
    if d<420:PL.append([n,round(float(q[0])),round(float(q[1])),1 if d<200 else 0])
print([p[0] for p in PL])
out=dict(v=1,lo=[round(float(v),2) for v in lo],ce=CE,gx=gx,gz=gz,nom=nom,
 nod=[v for n in sorted(used) for v in(round(NX[n][0],2),round(NX[n][1],2),round(dist[n],1))],
 meta=idx[goal],sal={k:idx[v] for k,v in sal.items()},cam=[],agua=W,hitos=HIT,gas=F,pue=PL,venta=min(([round(float(c[0]),1),round(float(c[1]),1)] for c,r,_ in ring if r==24),key=lambda c:math.dist(c,warp(VEN))),anillos=[[round(float(c[0]),1),round(float(c[1]),1),r] for c,r,_ in ring],cen=[[round(float(v),1) for v in warp(c)]+[a,R_] for c,a,R_ in CEN])
np_=0
for e in R:
    p=simp(e['p'],.12);f=[round(p[0][0]*10),round(p[0][1]*10)]
    lx,lz=f
    for q in p[1:]:
        x,z=round(q[0]*10),round(q[1]*10);f+=[x-lx,z-lz];lx,lz=x,z
    np_+=len(p);out['cam'].append([e['c'],round(e['w'],2),e['n'],e['ref'],e['fl'],idx[e['a']],idx[e['b']],e['m'],f])
out['casas']=[v for b in B if b for v in(round(b[0]*10),round(b[1]*10),round((b[2]%(2*math.pi))*1000),round(b[3]*10),round(b[4]*10),b[5],b[6])]
json.dump(out,open(OUT+'/mapa.json','w'),ensure_ascii=False,separators=(',',':'))
h=np.clip(np.round(HH*50),-32768,32767).astype('<i2');open(OUT+'/suelo.bin','wb').write(h.tobytes()+ZN.tobytes())
print('caminos',len(R),'puntos',np_,'zonas',np.bincount(ZN.ravel()),'altura',HH.min().round(1),HH.max().round(1),'meta',round(float(alt(*gp)),1))
