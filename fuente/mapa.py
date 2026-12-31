#!/usr/bin/env python3
"""Convierte los datos de OpenStreetMap y el relieve en el mundo del juego (datos/mapa.json y datos/suelo.bin).
Uso: python3 fuente/mapa.py CARPETA_DATOS SALIDA
Ejes del juego: x = este, z = sur, y = arriba. Metros de juego.
"""
import json,sys,math,random,os
import numpy as np
from collections import defaultdict
from shapely.geometry import Polygon,box,Point,LineString
from shapely.affinity import rotate,translate
from shapely.strtree import STRtree
from scipy.ndimage import map_coordinates,gaussian_filter
D,OUT=sys.argv[1:3];M=json.load(open(D+'/osm.json'));Z=json.load(open(D+'/zonas.json'));random.seed(7)
S=.096;VS=.235
KX,KY,X0,Y0=88200,111000,-6.66*88200,37.24*111000
geo=lambda la,lo:(lo*KX-X0,la*KY-Y0)
NER=M['plaza'];VEN=geo(37.6362,-6.1477)
KS=[k for k in('pez','gan','jul','can','cad') if k in M['st']]
META=(10026,50692)  # punto de la calle Pizarro donde está la meta
# Los dos últimos grupos llevan a tamaño real la calle de la meta y el arranque de cada salida
CEN=[(NER,.655,1000)]+[(M['st'][k],.63,470) for k in KS]+[(VEN,.50,260),(META,.40,150)]+[(M['st'][k],.274,150) for k in KS]
ORI=np.array([33000.,26000.])
def warp(p):
    p=np.asarray(p,float);q=(p-ORI)*S
    for c,a,R in CEN:
        d=p-np.array(c,float);r2=(d**2).sum(-1,keepdims=True);q=q+a*d/(1+r2/R**2)
    return q*np.array([1,-1])
def unwarp(q,n=300):
    q=np.asarray(q,float);p=q*np.array([1,-1])/S+ORI
    for _ in range(n):p=p+(q-warp(p))*np.array([1,-1])/ .78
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
gp=tuple(warp(NER));mp=tuple(warp(META));pz=[e for e in R if 'Pizarro' in nom[e['n']]];print('tramos de Pizarro',len(pz))
e=min(pz,key=lambda e:LineString(e['p']).distance(Point(mp)));l=LineString(e['p']);sm=min(max(l.project(Point(mp)),.5),l.length-.5);c=l.interpolate(sm);goal=nxt[0];nxt[0]+=1;NX[goal]=(c.x,c.y)
ac=0;A=[e['p'][0]];k=1
while k<len(e['p']) and ac+math.dist(e['p'][k-1],e['p'][k])<sm-.2:ac+=math.dist(e['p'][k-1],e['p'][k]);A.append(e['p'][k]);k+=1
R.append(dict(e,a=goal,p=[(c.x,c.y)]+e['p'][k:]));e['b']=goal;e['p']=A+[(c.x,c.y)];mp=(c.x,c.y)
used=set()
for e in R:used|={e['a'],e['b']}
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
for s in KS:
    q=tuple(warp(M['st'][s]));i=min(used,key=lambda i:math.dist(NX[i],q));sal[s]=i;print(s,'a la meta',round(dist[i]/1000,2),'km de juego')
# las calles por las que pasa el camino más corto de cada salida son principales
for s in KS:
    u=sal[s]
    while u!=goal:
        e=min((e for e in R if u in(e['a'],e['b'])),key=lambda e:e['L']+dist[e['b'] if e['a']==u else e['a']]);e['m']=1;u=e['b'] if e['a']==u else e['a']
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
# Cuestas de verdad alrededor de las salidas y de la meta: modelo del terreno del IGN de 5 m, muestreado cada 15 en 900 m de lado.
# La altura respecto al punto central va a escala 1 cerca y baja poco a poco hasta la general.
MDT={}
if os.path.exists(D+'/mdt.txt'):
    for l in open(D+'/mdt.txt'):
        k,m,e,q=l.split();MDT[k]=np.array([AB.index(q[i])*64+AB.index(q[i+1]) for i in range(0,len(q),2)],float).reshape(61,61)/int(e)/2+float(m)
for k,T_ in MDT.items():
    c0=np.array(META if k=='ner' else M['st'][k],float);d_=np.hypot(*np.moveaxis(U-c0,-1,0));c=(U-c0)/15+30
    loc=gaussian_filter(map_coordinates(gaussian_filter(T_,.7),[c[...,1],c[...,0]],order=1,mode='nearest'),.5);hc=float(gaussian_filter(T_,.7)[30,30]);ec=float(elev(c0[None])[0])
    sv=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1));w=1-sv(300,435,d_);G=VS+(.92-VS)*(1-sv(170,430,d_))
    dh=w*(loc-hc)+(1-w)*(HH/VS-ec);dn_=d_<436;HH[dn_]=(VS*ec+G*dh)[dn_]
    print('relieve real',k,'de',round(float(HH[d_<250].min()-VS*ec),1),'a',round(float(HH[d_<250].max()-VS*ec),1),'m respecto al centro')
BZ=np.zeros((gz,gx),np.int8)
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
# ---------- Barrancos: de El Castillo de las Guardas a Nerva, la carretera va a media ladera ----------
from scipy.spatial import cKDTree
cas=next(p for p in M['place'] if 'Castillo de las Guardas' in p[0]);cq=warp((cas[2],cas[3]));rt=[];u=sal['jul'];S0=0
while u!=goal:
    e=min((e for e in R if u in(e['a'],e['b'])),key=lambda e:e['L']+dist[e['b'] if e['a']==u else e['a']]);l=LineString(e['p']);fw=e['a']==u
    for k in np.arange(0,l.length,2.5):c=l.interpolate(k if fw else l.length-k);rt.append((c.x,c.y,S0+k,e['c'],1 if e['fl']&1 else 0))
    S0+=l.length;u=e['b'] if fw else e['a']
rt=np.array(rt);kc=int(np.hypot(rt[:,0]-cq[0],rt[:,1]-cq[1]).argmin());sc=rt[kc,2];print('El Castillo a',round(S0-sc),'m de la meta')
ini,fin=sc+60,S0-760;LT=300;lado=[1,-1,-1,1,-1,1,1,-1,1,-1]
kd=cKDTree(rt[:,:2]);dd,ii=kd.query(np.stack([XX.ravel(),ZZ.ravel()],1))
for n_,(d_,i_) in enumerate(zip(dd,ii)):
    if d_>190 or not ini<rt[i_,2]<fin:continue
    j_,k_=divmod(n_,gx)
    if ZN[j_,k_] in(5,6,7):continue
    a_=rt[max(0,i_-2)];b_=rt[min(len(rt)-1,i_+2)];tx,tz=b_[0]-a_[0],b_[1]-a_[1];s_=(XX[j_,k_]-rt[i_,0])*tz-(ZZ[j_,k_]-rt[i_,1])*tx
    f_=(rt[i_,2]-ini)/LT;am=min(1,1.9*math.sin(math.pi*(f_%1)),(fin-rt[i_,2])/60);BZ[j_,k_]=round(100*am*(1 if s_*lado[int(f_)%len(lado)]>0 else -1))
for j_,k_ in zip(*np.nonzero((ZN==5)|(ZN==6)|(ZN==7))):BZ[max(0,j_-2):j_+3,max(0,k_-2):k_+3]=0
print('tramo de sierra',round(fin-ini),'m; celdas de barranco',int((BZ<0).sum()))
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
for c in ven[:1]+ner[:1]:
    ok=gas(c[1],c[2],c[3]);q=Point(warp(c[4]))
    for i in sorted(range(len(R)),key=lambda i:LineString(R[i]['p']).distance(q))[:40]:
        if ok:break
        if R[i]['c']<8:ok=gas(c[1],i,LineString(R[i]['p']).project(q))
    print('gasolinera',c[1],ok)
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
# ---------- Entorno real: edificios con su planta, árboles, comercios, zonas verdes y vallas ----------
from shapely.ops import unary_union
from shapely.geometry import MultiPolygon,GeometryCollection
from shapely.prepared import prep
def medios(t):
    v=[int(a) for a in t.split(',')];p=[(v[0]/2,v[1]/2)]
    for i in range(2,len(v),2):p.append((p[-1][0]+v[i]/2,p[-1][1]+v[i+1]/2))
    return p
C0={k:tuple(M['st'][k]) for k in KS};C0['ner']=NER
lugar=lambda p:min(C0,key=lambda k:math.dist(C0[k],p))
# Edificios del Catastro (servicio INSPIRE, partes de edificio): planta y número de alturas reales alrededor de cada salida y de la meta
def utm29(E,N):
    a,f,k0=6378137.,1/298.257222101,.9996;n=f/(2-f);A=a/(1+n)*(1+n*n/4+n**4/64);x=N/(k0*A);y=(E-5e5)/(k0*A)
    b=[n/2-2*n*n/3+37*n**3/96,n*n/48+n**3/15,17*n**3/480];d=[2*n-2*n*n/3-2*n**3,7*n*n/3-8*n**3/5,56*n**3/15]
    u=x-sum(b[j]*math.sin(2*(j+1)*x)*math.cosh(2*(j+1)*y) for j in range(3));v=y-sum(b[j]*math.cos(2*(j+1)*x)*math.sinh(2*(j+1)*y) for j in range(3))
    c=math.asin(math.sin(u)/math.cosh(v));return math.degrees(c+sum(d[j]*math.sin(2*(j+1)*c) for j in range(3))),-9+math.degrees(math.atan2(math.sinh(v),math.cos(u)))
ZC=dict(pez=(766884,4146825),gan=(760478,4128349),jul=(765577,4142310),can=(768864,4140634),cad=(767882,4144248),ner=(716240,4174960));RC=dict(pez=188,gan=188,jul=170,can=188,cad=210,ner=330)
ZL={k:geo(*utm29(*c)) for k,c in ZC.items()}
def catastro():
    par=defaultdict(list);k=None
    for l in open(D+'/catastro.txt').read().split('\n'):
        if l[:1]=='#':k=l[1:];continue
        i,n,c=l.split('|');n=int(n)
        if not n:continue
        q=[tuple(map(int,a.split(','))) for a in c.split()];x,y=q[0];p=[(x,y)]
        for a,b in q[1:]:x+=a;y+=b;p.append((x,y))
        x0,y0=ZC[k];g=Polygon([geo(*utm29(x0+a/10,y0+b/10)) for a,b in p]).buffer(0)
        if g.area>2:par[k,i,n].append(g)
    for(k,i,n),g in par.items():
        for q in trozos(unary_union([a.buffer(.06,join_style=2) for a in g]).buffer(-.06,join_style=2)):
            if q.area>(11 if k in('ner','gan') else 20):yield k,n,q
encat=lambda p:any(math.dist(ZL[k],p)<RC[k]-4 for k in ZL)
ENT=[]
for l in open(D+'/entorno.txt').read().split('\n'):
    q=l.split('|')
    if len(q)>2 and q[0] in 'BTRAVCM':p=medios(q[-1]);ENT.append((lugar(p[0]),q,p))
CAL=[LineString(e['p']).buffer(e['w']+1.75,quad_segs=3) for e in R];TC=STRtree(CAL);CA0=[LineString(e['p']).buffer(e['w']+.35,quad_segs=3) for e in R]
def fuera(g,cal=CAL):
    k=TC.query(g,predicate='intersects')
    return g.difference(unary_union([cal[i] for i in k])) if len(k) else g
def trozos(g,t=Polygon):
    if g.is_empty:return []
    return [q for q in(g.geoms if hasattr(g,'geoms') else [g]) if isinstance(q,t)]
HITOS=[q for b,q in zip(B,BP) if b is None];TH=STRtree(HITOS)
ED=[];EP=[]
def edificio(p,lu,pl,tipo,nombre,uso):
    if len(p)<3 or tipo in('roof','ruins','construction','tent','transformer_tower','carport'):return
    g=Polygon(warp(np.array(p,float))).buffer(0)
    if g.is_empty or g.area<7:return
    g=fuera(g);k=TH.query(g,predicate='intersects')
    if len(k):g=g.difference(unary_union([HITOS[i].buffer(.4) for i in k]))
    for q in trozos(g):
        q=q.simplify(.22);
        if q.area<9 or q.area>9000 or q.length>q.area*3:continue
        if pl:n=pl
        elif lu=='jul':n=random.choice([3,3,4,4,5]) if q.area>30 else 2
        elif lu in('ner','gan'):n=random.choice([1,2,2]) if q.area<160 else 2
        elif lu=='pez':n=2 if q.area<70 else random.choice([4,5])
        else:n=4 if q.area>45 else 1
        if tipo in('industrial','warehouse','storage_rental','service') or lu!='jul' and q.area>900 and not pl:st=4;n=min(n,2)
        elif tipo in('church','chapel') or uso=='place_of_worship':st=5;n=3
        elif tipo in('school','public','civic','hospital','university','train_station'):st=6;n=min(max(n,2),4)
        elif lu in('ner','gan'):st=0
        elif lu=='jul':st=2 if n<=4 else 3
        elif lu=='pez' and n<=2:st=1
        else:st=3
        ED.append([st,int(min(max(n,1),11)),q]);EP.append(q)
for lu,q,p in ENT:
    if q[0]=='B' and not encat(p[0]):edificio(p,lu,int(float(q[1])) if q[1].replace('.','').isdigit() else 0,q[2],q[3],q[5])
for k,n,q in catastro():edificio(list(q.exterior.coords)[:-1],k,n,'','','')
n0=len(ED);TE=STRtree(EP)
for f in M['build']:
    if f[1] in('Ayuntamiento de Nerva','Parroquia de San Bartolomé'):continue
    q=poli(f[3])
    if len(q)<3 or encat(q[0]) or len(TE.query(Point(warp(np.array(Polygon(q).centroid.coords[0]))),predicate='intersects')):continue
    edificio([(float(a),float(b)) for a,b in q],'ner',f[0] or 0,'',f[1],'')
print('edificios con planta real',n0,'+',len(ED)-n0)
TE=STRtree(EP);PEN=[prep(q) for q in EP]
def dentro(x,z,no=-1):
    pt=Point(x,z);return [i for i in TE.query(pt,predicate='intersects') if i!=no]
# cada fachada: 0 medianera, 1 a la calle, 2 a un patio o lateral, 3 medianera que no se ve
CAR=[]
for i,(st,n,q) in enumerate(ED):
    q=Polygon(q.exterior);ED[i][2]=q
    c=list(q.exterior.coords)[:-1]
    if not q.exterior.is_ccw:c=c[::-1]   # con z hacia el sur, ccw en (x,z): el exterior queda a la derecha
    fl=''
    for a,b in zip(c,c[1:]+c[:1]):
        L=math.dist(a,b) or 1;nx,nz=(b[1]-a[1])/L,-(b[0]-a[0])/L;m=((a[0]+b[0])/2+nx*.7,(a[1]+b[1])/2+nz*.7)
        ve=dentro(*m,i)
        if ve:fl+='3' if any(ED[v][1]>=n and ED[v][0]==st for v in ve) else '0'   # 3: tapada del todo por la casa de al lado
        else:fl+='1' if len(TR.query(Point(m).buffer(4.6),predicate='intersects')) else '2'
    CAR.append((c,fl));BG_=q.bounds
    for x in range(int(BG_[0]//40),int(BG_[2]//40)+1):
        for y in range(int(BG_[1]//40),int(BG_[3]//40)+1):BG[x,y].append(len(B))
    B.append(None);BP.append(q.buffer(-.05))
# zonas verdes y deportivas
VT={'park':0,'garden':0,'flowerbed':0,'grass':0,'village_green':0,'greenfield':1,'recreation_ground':1,'dog_park':1,'brownfield':2,'playground':3,'pitch':4,'swimming_pool':5,'plaza':6}
VE=[];VP=[]
for lu,q,p in ENT:
    if q[0]!='A' or q[1] not in VT or len(p)<3:continue
    g=fuera(Polygon(warp(np.array(p,float))).buffer(0)).simplify(.3)
    for h in trozos(g):
        if h.area<6 or h.area>30000:continue
        VE.append((VT[q[1]],h,lu));VP.append(h)
TV=STRtree(VP)
# árboles, uno a uno; los que caen en la calzada (las calles son más anchas a esta escala) se apartan al borde
AT=['naranjo','platanero','palmera','jacaranda','ficus','encina','cipres'];ARB=[];ya=set()
def arbol(t,x,z):
    i=TR.nearest(Point(x,z));l=LineString(R[i]['p']);s=l.interpolate(l.project(Point(x,z)));d=math.dist((x,z),(s.x,s.y));m=R[i]['w']+.75
    if d<m:
        if d<.05:return
        x,z=s.x+(x-s.x)*m/d,s.y+(z-s.y)*m/d
        if len(TR.query(Point(x,z).buffer(.3),predicate='intersects')):return
    k=(round(x/1.7),round(z/1.7))
    if k in ya or dentro(x,z):return
    ya.add(k);ARB.append((AT.index(t),x,z))
def especie(e,lu,x,z):
    e=e.lower();h=(int(x*7)^int(z*13))%10
    for a,b in(('citrus','naranjo'),('platanus','platanero'),('palm','palmera'),('jacar','jacaranda'),('ficus','ficus'),('grevil','cipres'),('needle','cipres')):
        if a in e:return b
    if lu=='gan':return ['naranjo','naranjo','platanero','palmera','jacaranda','naranjo','platanero','ficus','naranjo','palmera'][h]
    return ['platanero','platanero','naranjo','platanero','jacaranda','platanero','ficus','platanero','naranjo','platanero'][h]
for lu,q,p in ENT:
    if q[0]=='T':
        x,z=warp(np.array(p[0]));arbol(especie(q[1],lu,x,z),float(x),float(z))
    elif q[0]=='R':
        l=LineString(warp(np.array(p)))
        for s in np.arange(.5,l.length,4.2):c=l.interpolate(s);arbol(especie(q[1],lu,0,0),c.x,c.y)
nA=len(ARB);hay=STRtree([Point(a[1],a[2]) for a in ARB])
for t,h,lu in VE:
    if t!=0 or h.area<60 or len(hay.query(h,predicate='intersects')):continue
    a,b,c,d=h.bounds;ph=prep(h.buffer(-.8))
    for _ in range(int(h.area/38)):
        x,z=random.uniform(a,c),random.uniform(b,d)
        if ph.contains(Point(x,z)):arbol(especie('',lu,x,z),x,z)
print('árboles',nA,'+',len(ARB)-nA,'verdes',len(VE))
# vallas, muros y setos
BT={'b_wall':0,'b_retaining_wall':0,'b_fence':1,'b_hedge':2};VAL=[]
for lu,q,p in ENT:
    if q[0]!='A' or q[1] not in BT or len(p)<2:continue
    g=fuera(LineString(warp(np.array(p,float))).simplify(.25),CA0)
    for l in trozos(g,LineString):
        if l.length>1.5:VAL.append((BT[q[1]],list(l.coords)))
# rótulos: cada comercio, en la fachada a la calle más próxima
RT={'bar':0,'pub':0,'cafe':1,'restaurant':2,'fast_food':2,'pharmacy':3,'bank':4,'s_bakery':5,'s_pastry':5,'s_clothes':6,'s_shoes':6,'s_boutique':6,'s_supermarket':7,'s_convenience':7,'s_greengrocer':7,'s_hairdresser':8,'s_beauty':8,'s_kiosk':9,'s_lottery':9,'s_tobacco':10,'ice_cream':11,'s_butcher':12,'s_seafood':12,'s_hardware':13,'dentist':14,'doctors':14,'clinic':14,'s_optician':14,'s_jewelry':15,'s_books':9,'s_stationery':9,'marketplace':12}
ROT=[];ocu=defaultdict(list)
for lu,q,p in ENT:
    if q[0]!='C' or not(q[1] in RT or q[1][:2]=='s_'):continue
    x,z=map(float,warp(np.array(p[0])));mj=None
    for i in TE.query(Point(x,z).buffer(9),predicate='intersects'):
        c,fl=CAR[i]
        for k,(a,b) in enumerate(zip(c,c[1:]+c[:1])):
            if fl[k]!='1' or math.dist(a,b)<2.2:continue
            l=LineString([a,b]);d=l.distance(Point(x,z))
            if mj is None or d<mj[0]:mj=(d,i,k,l.project(Point(x,z)),l.length,a,b)
    if not mj:continue
    d,i,k,s,L,a,b=mj;w=min(3.6,L-.5);s=min(max(s,w/2+.2),L-w/2-.2)
    if any(abs(o-s)<(w+v)/2+.15 for o,v in ocu[i,k]):continue
    ocu[i,k].append((s,w));nx,nz=(b[1]-a[1])/L,-(b[0]-a[0])/L;t=s/L
    ROT.append((RT.get(q[1],16),a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,math.atan2(nx,nz),w))
# mobiliario
MT={'bench':0,'waste_basket':1,'recycling':2,'waste_disposal':2,'fountain':3,'shelter':4,'post_box':5};MOB=[]
for lu,q,p in ENT:
    if q[0] not in 'MC' or q[1] not in MT:continue
    x,z=map(float,warp(np.array(p[0])))
    if len(TR.query(Point(x,z).buffer(.7),predicate='intersects')) or dentro(x,z):continue
    MOB.append((MT[q[1]],x,z))
print('vallas',len(VAL),'rótulos',len(ROT),'mobiliario',len(MOB))
rn=0
urbT=STRtree([q for q,_ in urb]);indT=STRtree([q for q,_ in ind])
CS={k:warp(M['st'][k]) for k in M['st']}
REA=[(warp(M['st'][k]),min(math.dist(warp(M['st'][k]),warp((M['st'][k][0]+410*math.cos(q),M['st'][k][1]+410*math.sin(q)))) for q in range(6))) for k in('jul','pez','cad') if k in M['st']]+[(warp(ZL[k]),min(math.dist(warp(ZL[k]),warp((ZL[k][0]+(RC[k]-12)*math.cos(q),ZL[k][1]+(RC[k]-12)*math.sin(q)))) for q in range(6))) for k in('gan','can','ner')]
real=lambda x,z:any(math.dist((x,z),c)<r for c,r in REA)  # donde los edificios están todos en el mapa no se inventa ninguno
def zona(x,z):
    if math.dist((x,z),gp)<760:return 'nerva'
    for k,r in((k,420) for k in KS):
        if math.dist((x,z),CS[k])<r:return k
    i_=min(max(int(round((x-lo[0])/CE)),0),gx-1);j_=min(max(int(round((z-lo[1])/CE)),0),gz-1);u=U[j_,i_];la,lo_=(u[1]+Y0)/KY,(u[0]+X0)/KX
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
            if real(c.x,c.y):s+=8;continue
            if not z or(z=='nerva' and e['c']<=3 and math.dist((c.x,c.y),gp)>400):s+=14;continue
            if z in('nerva','gan'):w=random.uniform(6,9.5);d=random.uniform(8,11);f=random.choice([1,2,2,2,3] if z=='nerva' else [1,2,2,2]);st=0;gap=0;ac=1.5
            elif z=='jul':w=random.uniform(9,15);d=11;f=random.choice([3,4,4,5]);st=2;gap=0;ac=1.6
            elif z in('pez','can','cad','sev'):w=random.uniform(15,26);d=12;f=random.choice([4,5,6,8] if z!='can' else [3,4,5,7]);st=3;gap=random.choice([0,0,7]);ac=2.6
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
            if len(TV.query(q,predicate='intersects')):s+=5;continue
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
dm=lambda c:[v for i,(x,z) in enumerate(c) for v in((round(x*10),round(z*10)) if i==0 else(round(x*10)-round(c[i-1][0]*10),round(z*10)-round(c[i-1][1]*10)))]
out['edif']=[[st,n,fl,dm(c)] for(st,n,_),(c,fl) in zip(ED,CAR)]
out['verde']=[[t]+[dm(list(a.coords)[:-1]) for a in[h.exterior,*h.interiors]] for t,h,_ in VE]
out['arb']=[v for t,x,z in ARB for v in(t,round(x*10),round(z*10))];out['val']=[[t,dm(c)] for t,c in VAL]
out['rot']=[v for t,x,z,a,w in ROT for v in(t,round(x*10),round(z*10),round(a*1000),round(w*10))];out['mob']=[v for t,x,z in MOB for v in(t,round(x*10),round(z*10))]
out['casas']=[v for b in B if b for v in(round(b[0]*10),round(b[1]*10),round((b[2]%(2*math.pi))*1000),round(b[3]*10),round(b[4]*10),b[5],b[6])]
json.dump(out,open(OUT+'/mapa.json','w'),ensure_ascii=False,separators=(',',':'))
h=np.clip(np.round(HH*50),-32768,32767).astype('<i2');open(OUT+'/suelo.bin','wb').write(h.tobytes()+ZN.tobytes()+BZ.tobytes())
print('caminos',len(R),'puntos',np_,'zonas',np.bincount(ZN.ravel()),'altura',HH.min().round(1),HH.max().round(1),'meta',round(float(alt(*gp)),1))
