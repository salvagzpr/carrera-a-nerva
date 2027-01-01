#!/usr/bin/env python3
"""Hace un mapa a tamaño real de un pueblo entero, con circuitos cerrados por sus calles.
Uso: python3 fuente/pueblo.py CARPETA_DATOS SALIDA
Lee osm.json y osm2.json (OpenStreetMap: pueblo y carretera de la Venta El Cruce), catastro.txt (partes de edificio), terreno.npz (relieve: MDT de 50 cm del IGN, ver terreno.py), lz/ y los mosaicos de ras.py (nube LiDAR) y pnoa.jpg (ortofoto).
Escribe puebla.json, puebla-suelo.txt y puebla-fino.txt (relieve), puebla-suelo.webp y puebla-casco.webp (color del suelo).
Ejes: x = este, z = sur, y = arriba, en metros reales.
"""
import json,os,sys,math,random,heapq
import numpy as np
from PIL import Image,ImageDraw
from collections import defaultdict
from shapely.geometry import Polygon,box,Point,LineString,MultiPolygon
from shapely.ops import unary_union,polygonize,split
from shapely.prepared import prep
from shapely.strtree import STRtree
from shapely import contains_xy
from scipy.ndimage import map_coordinates,gaussian_filter,label,binary_opening
import scipy.ndimage as ND_
D,OUT=sys.argv[1:3];random.seed(7)
LA0,LO0=37.2665,-6.0635;KX=111320*math.cos(math.radians(LA0));KY=110990
loc=lambda lo,la:((lo-LO0)*KX,-(la-LA0)*KY)
XA,XB,ZA,ZB=-1260,1010,-1010,1080  # el pueblo: se construye entero. Fuera, lo que hay a los lados de la carretera de la Venta El Cruce
import nube,ras
# ---------- OpenStreetMap ----------
N=[];W=[];T=[];deN={};vis=set()
for f in('osm.json','osm2.json','osm3.json'):
    j=json.load(open(D+'/'+f));c=j['c'];x=y=0;I=[]
    for i in range(0,len(c),2):
        x+=c[i];y+=c[i+1]
        if (x,y) not in deN:deN[x,y]=len(N);N.append(loc(x/1e7,y/1e7))
        I.append(deN[x,y])
    for i,t,n in j['W']:
        k=0;o=[]
        for q,v in enumerate(n):k=v if q==0 else k+v;o.append(I[k])
        if (i,len(o)) not in vis:vis.add((i,len(o)));W.append((t,o))
    T+=[(t,N[I[i]]) for t,i in j['T'] if (I[i],str(t)) not in vis and not vis.add((I[i],str(t)))]
# carretera de la Venta El Cruce, desde la glorieta de la avenida de Isla Mayor hasta pasada la venta
REC=sorted([[N[i] for i in n] for t,n in W if t.get('ref')=='A-8050' and t.get('highway')=='secondary' and not t.get('junction')],key=lambda p:-max(q[0] for q in p));REC=unary_union([LineString(p) for p in REC if len(p)>2]).intersection(box(-7560,250,-1000,4300));BAN=REC.buffer(230);PB=prep(BAN);PB1=prep(REC.buffer(140));CASCO=box(XA,ZA,XB,ZB)
CL=['motorway','trunk','primary','secondary','tertiary','unclassified','residential','living_street','service']
den=lambda p,m=0:XA+m<p[0]<XB-m and ZA+m<p[1]<ZB-m or p[0]<=XA+m and PB.contains(Point(p[:2]))
VIA=[]
for t,n in W:
    h=t.get('highway')
    if h=='pedestrian' and n[0]!=n[-1]:h='living_street'
    if h not in CL or t.get('access')in('private','no') and h=='service' or t.get('service')=='parking_aisle':continue
    # se corta en el borde de lo que se construye
    tr=[]
    for i in n:
        if den(N[i]):tr.append(i)
        else:
            if len(tr)>1:VIA.append((h,t,tr))
            tr=[]
    if len(tr)>1:VIA.append((h,t,tr))
uso=defaultdict(int)
for h,t,n in VIA:
    for q,i in enumerate(n):uso[i]+=2 if q in(0,len(n)-1) else 1
nom=[''];ni={'':0}
def nm(s):
    if s not in ni:ni[s]=len(nom);nom.append(s)
    return ni[s]
R=[]
for h,t,n in VIA:
    a=0
    for q in range(1,len(n)):
        if q==len(n)-1 or uso[n[q]]>1:
            p=[N[i] for i in n[a:q+1]];an=t.get('junction')in('roundabout','circular')
            R.append(dict(c=CL.index(h),t=t,n=nm(t.get('name','')),fl=(1 if an else 0)|(2 if t.get('oneway')=='yes' else 0),a=n[a],b=n[q],p=p,m=0,h=h));a=q
# solo lo que está unido al pueblo
G=defaultdict(list)
for i,e in enumerate(R):G[e['a']].append(i);G[e['b']].append(i)
def isla(s):
    v={s};q=[s]
    while q:
        u=q.pop()
        for i in G[u]:
            w=R[i]['b'] if R[i]['a']==u else R[i]['a']
            if w not in v:v.add(w);q.append(w)
    return v
gr=max((isla(s) for s in random.sample(sorted(G),12)),key=len);R=[e for e in R if e['a'] in gr]
ln=lambda p:sum(math.dist(u,v) for u,v in zip(p,p[1:]))
for e in R:e['L']=ln(e['p'])
R=[e for e in R if e['L']>.6]
# ---------- Circuitos ----------
def nodo(lo,la):
    p=loc(lo,la);return min({x for e in R for x in(e['a'],e['b'])},key=lambda i:math.dist(N[i],p))
def camino(a,b,gasto):
    G=defaultdict(list)
    for i,e in enumerate(R):
        k=e['L']*(1.6 if e['h']=='living_street' else 1.25 if e['h']=='service' else 1)*(30 if i in gasto else 1)
        if e['fl']&3:G[e['a']].append((e['b'],k,i));G[e['b']].append((e['a'],k*(30 if e['fl']&1 else 1.15),i))
        else:G[e['a']].append((e['b'],k,i));G[e['b']].append((e['a'],k,i))
    d={a:0};pr={};H=[(0,a)]
    while H:
        k,u=heapq.heappop(H)
        if u==b:break
        if k>d[u]:continue
        for v,l,i in G[u]:
            if k+l<d.get(v,1e18):d[v]=k+l;pr[v]=(u,i);heapq.heappush(H,(k+l,v))
    o=[]
    while b!=a:u,i=pr[b];o.append((i,1 if R[i]['a']==u else -1));b=u
    return o[::-1]
pix=lambda x,y:(-6.0765+x*1.0332/(88530*.85),37.2785-y*1.0332/(111000*.85))
CIR=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/circuitos-puebla.json'))
for C in CIR:
    q=[nodo(*(pix(*p) if abs(p[0])>10 else p)) if len(p)<3 else min({x for e in R for x in(e['a'],e['b'])},key=lambda i:math.dist(N[i],p[:2])) for p in C['via']];us=set();ruta=[]
    for a,b in zip(q,q[1:]+([] if C.get('ab') else q[:1])):
        for i,s in camino(a,b,us):
            if ruta and ruta[-1]==(i,-s):ruta.pop();continue   # ida y vuelta por la misma calle
            ruta.append((i,s));us.add(i)
    while not C.get('ab') and len(ruta)>1 and ruta[0]==(ruta[-1][0],-ruta[-1][1]):ruta=ruta[1:-1]
    C['ruta']=ruta;C['L']=sum(R[i]['L'] for i,_ in ruta);rep=len(ruta)-len({i for i,_ in ruta})
    cal=[]
    for i,_ in ruta:
        n=nom[R[i]['n']] or '('+R[i]['h']+')'
        if not cal or cal[-1]!=n:cal.append(n)
    print(C['n'],round(C['L']),'m; tramos',len(ruta),'repetidos',rep,'|',' > '.join(cal))
if '--plan' in sys.argv:
    from PIL import Image,ImageDraw
    S=.8;im=Image.new('RGB',(int((XB-XA)*S),int((ZB-ZA)*S)),'white');d=ImageDraw.Draw(im);P=lambda p:((p[0]-XA)*S,(p[1]-ZA)*S)
    for e in R:d.line([P(p) for p in e['p']],fill='#bbb',width=3)
    for C,k,o in zip(CIR,['#d7261e','#1f4e9e','#1f7a4a','#e0a11b'],(-3,0,3,6)):
        for i,s in C['ruta']:d.line([(a+o,b+o) for a,b in map(P,R[i]['p'])],fill=k,width=5)
        q=R[C['ruta'][0][0]];a,b=P(q['p'][0 if C['ruta'][0][1]>0 else -1]);d.ellipse([a-9,b-9,a+9,b+9],fill=k)
    im.save('/tmp/plan.png');sys.exit()
from scipy.interpolate import RegularGridInterpolator
# ---------- Relieve: dos rejillas, una de 2 m para el pueblo y otra de 8 para lo demás (terreno.py: MDT de 50 cm y suelo LiDAR del IGN) ----------
_t=np.load(D+'/terreno.npz');HF=_t['F'].astype(float);HH=_t['G'].astype(float);xf,zf,CF=[float(v) for v in _t['f']];xg,zg,CE=[float(v) for v in _t['g']];CE=int(CE);CF=int(CF);lo=np.array([xg,zg]);gz,gx=HH.shape;fz,fx=HF.shape
XX,ZZ=np.meshgrid(xg+np.arange(gx)*CE,zg+np.arange(gz)*CE);XF,ZF=np.meshgrid(xf+np.arange(fx)*CF,zf+np.arange(fz)*CF);H0,F0=HH.copy(),HF.copy()
def alt(x,z,A=None,B=None):
    A=F0 if A is None else A;B=H0 if B is None else B;x=np.asarray(x,float);z=np.asarray(z,float);a=map_coordinates(A,[np.atleast_1d((z-zf)/CF),np.atleast_1d((x-xf)/CF)],order=1,mode='constant',cval=np.nan);b=map_coordinates(B,[np.atleast_1d((z-zg)/CE),np.atleast_1d((x-xg)/CE)],order=1,mode='nearest');return np.where(np.isnan(a),b,a)
# ---------- Río: lo que el modelo del terreno da a ras de agua, unido al eje del río ----------
def manchas(M,x0,z0,k,cerca):
    L,_=label(M);ids={int(L[int((z-z0)/k),int((x-x0)/k)]) for x,z in cerca if 0<=(z-z0)/k<M.shape[0] and 0<=(x-x0)/k<M.shape[1]}-{0};M=np.isin(L,list(ids));o=[]
    for r in range(M.shape[0]):
        q=np.nonzero(np.diff(np.r_[0,M[r],0]))[0]
        for a,b in zip(q[::2],q[1::2]):o.append(box(x0+(a-.5)*k-.05,z0+(r-.5)*k-.05,x0+(b-.5)*k+.05,z0+(r+.5)*k+.05))
    return unary_union(o)
eje=[LineString([N[k] for k in n]) for t,n in W if t.get('waterway')=='river'];eje=[l.interpolate(v).coords[0] for l in eje for v in np.arange(0,l.length,15)];CF_=box(xf+4,zf+4,xf+(fx-3)*CF,zf+(fz-3)*CF)
RIO=unary_union([manchas(HH<.75,xg,zg,CE,eje).difference(CF_),manchas(HF<.62,xf,zf,CF,eje).intersection(CF_)]).buffer(5).buffer(-9).buffer(4).simplify(1.2);RIO=max(RIO.geoms,key=lambda g:g.area) if hasattr(RIO,'geoms') else RIO;RIO=Polygon(RIO.exterior,[r for r in RIO.interiors if Polygon(r).area>900]);YR=.5
AGUA=[(RIO,YR,'Río Guadalquivir')]
for t,n in W:
    if t.get('natural')=='water' and n[0]==n[-1] and len(n)>3:
        q=Polygon([N[i] for i in n]).buffer(0)
        if q.area>120 and not q.intersects(RIO) and den(q.centroid.coords[0]):cc=q.centroid;AGUA.append((q,float(np.percentile(alt(*np.array(q.exterior.coords).T),20))-.25,''))
def moja(H,X,Z,a,b):
    H[contains_xy(RIO.buffer(-a),X,Z)]=YR-3;f=contains_xy(RIO.buffer(b),X,Z);H[~f]=np.maximum(H[~f],YR+.5)
    for q,y,n in AGUA[1:]:H[contains_xy(q.buffer(-a*.4),X,Z)]=y-1.4
moja(HH,XX,ZZ,5,8);moja(HF,XF,ZF,1.5,2.5)
print('río',round(RIO.area),'m2; láminas',len(AGUA),'; altura',HF.min().round(1),HF.max().round(1))
# ---------- Edificios del Catastro ----------
def utm29(E,N_):
    a,f,k0=6378137.,1/298.257222101,.9996;n=f/(2-f);A=a/(1+n)*(1+n*n/4+n**4/64);x=N_/(k0*A);y=(E-5e5)/(k0*A)
    b=[n/2-2*n*n/3+37*n**3/96,n*n/48+n**3/15,17*n**3/480];d=[2*n-2*n*n/3-2*n**3,7*n*n/3-8*n**3/5,56*n**3/15]
    u=x-sum(b[j]*math.sin(2*(j+1)*x)*math.cosh(2*(j+1)*y) for j in range(3));v=y-sum(b[j]*math.cos(2*(j+1)*x)*math.sinh(2*(j+1)*y) for j in range(3))
    c=math.asin(math.sin(u)/math.cosh(v));return math.degrees(c+sum(d[j]*math.sin(2*(j+1)*c) for j in range(3))),-9+math.degrees(math.atan2(math.sinh(v),math.cos(u)))
# en un pueblo basta con pasar tres puntos y el resto por una transformación lineal
E0,N0=760400,4128300;pt=lambda a,b:loc(*utm29(E0+a,N0+b)[::-1]);o=np.array(pt(0,0));ux=(np.array(pt(1500,0))-np.array(pt(-1500,0)))/3000;uy=(np.array(pt(0,1500))-np.array(pt(0,-1500)))/3000
print('error de la transformación',round(max(math.dist(pt(a,b),o+ux*a+uy*b) for a in(-1400,700,1400) for b in(-1400,300,1400)),3),'m')
def trozos(g,t=Polygon):return [] if g.is_empty else [q for q in(g.geoms if hasattr(g,'geoms') else [g]) if isinstance(q,t)]
par=defaultdict(list)
for l in open(D+'/catastro.txt'):
    r,_,n,c_=l.rstrip('\n').split('|');n=int(n or 0)
    if n<1:continue
    q=[tuple(map(int,a.split(','))) for a in c_.split()];x=y=0;p=[]
    for a,b in q:x+=a;y+=b;p.append(tuple(o+ux*x/10+uy*y/10))
    if not(XA<p[0][0]<XB and ZA<p[0][1]<ZB) or len(p)<3:continue
    g=Polygon(p).buffer(0)
    if g.area>2:par[r,n].append(g)
BR=[]
# casas del campo y del polígono, junto a la carretera de la Venta: su planta sale de la nube
RE=np.load(D+'/recta.npz');CAS=nube.casas(RE,lambda x,z:alt(x,z),lambda p:not(XA<p[0]<XB and ZA<p[1]<ZB) and den(p));print('casas junto a la carretera',len(CAS));BR+=CAS
for(r,n),g in par.items():
    for q in trozos(unary_union([a.buffer(.06,join_style=2) for a in g]).buffer(-.06,join_style=2)):
        if q.area>9:BR.append((n,q))
TB=STRtree([q for _,q in BR]);print('volúmenes del Catastro',len(BR))
# ---------- Anchura de cada calle: el hueco que dejan de verdad las fachadas ----------
BASE=dict(secondary=(3.4,4.3),tertiary=(2.7,3.7),unclassified=(2.4,3.4),residential=(2.2,3.4),living_street=(2.1,3.0),service=(2.0,2.7),motorway=(4,4),trunk=(4,4),primary=(3.6,4.4))
circ={i for C in CIR for i,_ in C['ruta']}
for i,e in enumerate(R):
    l=LineString(e['p']);h=[]
    for s in np.arange(min(3,l.length/2),l.length,4):
        c=l.interpolate(s);k=TB.nearest(c);h.append(BR[k][1].distance(c))
    g=float(np.percentile(h,25));a,b=BASE[e['h']]
    if i in circ:a=max(a,2.9);b=max(b,3.4)
    if e['fl']&3 and e['h']=='secondary' and not e['fl']&1:a,b=2.9,3.3
    e['w']=round(min(max(g-1.25,a),b),2);e['g']=g
    if e['fl']&1:e['w']=3.6 if e['h']=='secondary' else 3.0
# un mismo nombre, una misma anchura a lo largo de tramos seguidos: se suaviza con los vecinos
G=defaultdict(list)
for i,e in enumerate(R):G[e['a']].append(i);G[e['b']].append(i)
for _ in range(3):
    W2=[]
    for i,e in enumerate(R):
        v=[R[k]['w'] for u in(e['a'],e['b']) for k in G[u] if k!=i and R[k]['n']==e['n'] and e['n'] and not R[k]['fl']&1];W2.append(e['w'] if not v or e['fl']&1 else round((e['w']+sum(v)/len(v))/2,2))
    for e,w in zip(R,W2):e['w']=w
# ---------- Calzada nivelada: a lo ancho la calle es llana y la cuesta va a lo largo, también al borde de la cornisa ----------
from scipy.spatial import cKDTree
SM=[]
for e in R:
    l=LineString(e['p']);n=max(2,int(l.length/2)+1);v=np.linspace(0,l.length,n);q=np.array([l.interpolate(k).coords[0] for k in v]);h=np.maximum(alt(q[:,0],q[:,1]),YR+.8)
    if n>6:
        g=gaussian_filter(h,3.2 if e['c']>4 else 5,mode='nearest');t=np.minimum(np.arange(n),np.arange(n)[::-1])/5;t=np.clip(t,0,1);h=h*(1-t)+g*t
    if n>3:# ninguna calle pasa del 15 %, salvo que sus dos puntas lo exijan: en las pasarelas y muros el modelo del terreno da el suelo de debajo
        k=max(.15,abs(h[-1]-h[0])/v[-1]*1.06);h=np.clip(h,np.maximum(h[0]-k*v,h[-1]-k*(v[-1]-v)),np.minimum(h[0]+k*v,h[-1]+k*(v[-1]-v)));dv=k*abs(v[:,None]-v[None]);h=((h[None]+dv).min(1)+(h[None]-dv).max(1))/2
    SM+=[(x,z,y,e['w']) for (x,z),y in zip(q,h)]
SM=np.array(SM);ST=cKDTree(SM[:,:2])
def nivela(H,X,Z,r,a,b):
    p=np.stack([X.ravel(),Z.ravel()],1);dd,ii=ST.query(p,k=r,distance_upper_bound=40);ok=np.isfinite(dd[:,0]);dd,ii=dd[ok],np.minimum(ii[ok],len(SM)-1);pe=np.where(np.isfinite(dd),1/(np.minimum(dd,1e3)+.5)**3,0);hc=(SM[ii,2]*pe).sum(1)/pe.sum(1);t=np.clip((dd[:,0]-SM[ii[:,0],3]-a)/b,0,1);t=t*t*(3-2*t);h=H.ravel();h[ok]=hc*(1-t)+h[ok]*t;return h.reshape(H.shape)
HF=nivela(HF,XF,ZF,4,2.4,3.6);HH=nivela(HH,XX,ZZ,4,3.2,8)
# donde está la fina, la gruesa es su media
q=map_coordinates(gaussian_filter(HF,1.6),[(ZZ-zf)/CF,(XX-xf)/CF],order=1,mode='constant',cval=np.nan);HH=np.where(np.isnan(q),HH,q)
CAL=[LineString(e['p']).buffer(e['w']+1.0,quad_segs=3) for e in R];TC=STRtree(CAL);TR=STRtree([LineString(e['p']).buffer(e['w']) for e in R]);CA0=[LineString(e['p']).buffer(e['w']+.35,quad_segs=3) for e in R]
def fuera(g,cal=CAL):
    k=TC.query(g,predicate='intersects');return g.difference(unary_union([cal[i] for i in k])) if len(k) else g
# usos: iglesias, colegios, polígonos
def area(t,n):return Polygon([N[i] for i in n]).buffer(0) if len(n)>3 and n[0]==n[-1] else None
IGL=[];PUB=[];IND=[]
for t,n in W:
    q=area(t,n)
    if q is None or q.is_empty:continue
    if t.get('amenity')=='place_of_worship':IGL.append((q,t.get('name','')))
    elif t.get('amenity')in('school','townhall','clinic','police','social_facility','marketplace') or t.get('building')in('public','school') or t.get('leisure')=='sports_hall':PUB.append(q)
    elif t.get('landuse')=='industrial':IND.append(q)
uI,uP,uN=[unary_union(l) if l else Polygon() for l in([q for q,_ in IGL],PUB,IND)]
ED=[];EP=[]
_z=np.load(D+'/pueblo.npz');eT,_x,_y,_P=_z['eT'],float(_z['x0']),float(_z['z0']),float(_z['P'])
def techado(g):
    """Qué parte de la planta tiene tejado según la nube. None, fuera del mosaico."""
    a,b,c_,d=g.bounds;i,j=int((a-_x)/_P),int((b-_y)/_P);w,h=int((c_-a)/_P)+2,int((d-b)/_P)+2
    if i<0 or j<0 or i+w>eT.shape[1] or j+h>eT.shape[0]:return None
    m=Image.new('1',(w,h));ImageDraw.Draw(m).polygon([((u-a)/_P,(v-b)/_P) for u,v in g.exterior.coords],fill=1);m=np.asarray(m);return float((eT[j:j+h,i:i+w][m]>-90).mean()) if m.any() else None
def sin_patio(g):
    """Una manzana con patio, partida por el patio: así queda abierto."""
    h=[Polygon(r) for r in g.interiors if Polygon(r).area>40]
    if not h:return [Polygon(g.exterior)]
    k=max(h,key=lambda q:q.area).centroid;a,b,c_,d=g.bounds;l=LineString([(k.x,b-5),(k.x,d+5)]) if c_-a>d-b else LineString([(a-5,k.y),(c_+5,k.y)]);o=[]
    for q in split(Polygon(g.exterior,[r.exterior for r in h]),l).geoms:o+=sin_patio(q)
    return o
fan=0
for n,q in BR:
    c=q.representative_point();q=fuera(q)
    for g0 in trozos(q):
      for g in sin_patio(g0):
        g=g.simplify(.2)
        if g.is_empty or g.geom_type!='Polygon' or g.area<8 or g.area>12000 or g.length>g.area*3:continue
        g=Polygon(g.exterior)
        if g.area>55 and(techado(g) or 0 if techado(g) is not None else 1)<.3:fan+=1;continue  # en el Catastro consta, pero el vuelo no ve tejado: es un parque, una plaza o un solar
        st=5 if uI.contains(c) else 6 if uP.contains(c) else 4 if uN.contains(c) or(g0.area>950 and n<=1) else 3 if n>=4 or g0.area>950 else 0
        ED.append([st,min(n,2 if st==4 else 4 if st==6 else 8),g]);EP.append(g)
# cubierta de cada edificio, de la nube. El que no tiene ni un punto de tejado ya no existe (o es un patio) y se quita
def fT(t,x,z):
    if t[0]=='p':return t[1]
    _,h,a,r,p1,p2=t;u=x*math.cos(a)+z*math.sin(a);return h-p1*max(r-u,0)-p2*max(u-r,0)
sue=[float(min(alt([c_[0] for c_ in q.exterior.coords],[c_[1] for c_ in q.exterior.coords],HF,HH))) for q in EP];CU=nube.cubiertas(np.concatenate([nube.puntos(D,ras.juego,[XA-60,XB+40,ZA-40,ZB+40],[6]),nube.puntos(D,ras.juego,[-7500,XA-60,150,4150],[6])]),EP,sue)
E2=[];ALT=[];COL=[]
for (st,n,q),r,su in zip(ED,CU,sue):
    if r is None and q.area>10:continue
    cs=list(q.exterior.coords)[:-1];cx,cz=np.mean([v[0] for v in cs]),np.mean([v[1] for v in cs])
    if r is None:t=('p',su+3*n);k=(190,180,170)
    else:t,k=r[0],r[1]
    al=[fT(t,x-cx,z-cz) for x,z in cs]
    if t[0]=='t' and(min(al)<su+1.6 or max(al)-min(al)>7):t=('p',float(np.median(al)));al=[t[1]]
    h=(min(al)+(t[1] if t[0]=='p' else max(al)))/2-su;f=int(round(h/3.25));f=max(1,min(max(f,n-1),n+1)) if st not in(4,5) else n
    if h<2.1:continue
    E2.append([st,f,q]);ALT.append((t,min(al)));COL.append([int(v) for v in k])
print('edificios fantasma:',fan,'; sin cubierta en la nube, quitados:',len(ED)-len(E2),'; a dos aguas o a una:',sum(t[0]=='t' for t,_ in ALT),'de',len(E2));ED=E2;EP=[q for _,_,q in ED]
TE=STRtree(EP)
def dentro(x,z,no=-1):return [i for i in TE.query(Point(x,z),predicate='intersects') if i!=no]
CAR=[]
for i,(st,n,q) in enumerate(ED):
    c=list(q.exterior.coords)[:-1]
    if not q.exterior.is_ccw:c=c[::-1]
    fl=''
    for a,b in zip(c,c[1:]+c[:1]):
        L=math.dist(a,b) or 1;nx,nz=(b[1]-a[1])/L,-(b[0]-a[0])/L;m_=((a[0]+b[0])/2+nx*.7,(a[1]+b[1])/2+nz*.7);ve=dentro(*m_,i)
        if ve:fl+='3' if any(ALT[v][1]>=ALT[i][1]-.25 for v in ve) else '0'
        elif len(TR.query(Point(m_).buffer(4.6),predicate='intersects')):fl+='1'
        else:# fachada retirada de la calzada: también da a la calle si no hay otra casa en medio
            ray=LineString([m_,(m_[0]+nx*13,m_[1]+nz*13)]);h=[TR.geometries[v].distance(Point(m_)) for v in TR.query(ray,predicate='intersects')];b=[EP[v].distance(Point(m_)) for v in TE.query(ray,predicate='intersects') if v!=i];fl+='1' if L>3 and h and min(h)<min(b or [99]) else '2'
    CAR.append((c,fl))
print('edificios',len(ED),'por tipo',np.bincount([e[0] for e in ED]),'plantas',np.bincount([e[1] for e in ED]))
# ---------- Verde, árboles, vallas, rótulos y mobiliario ----------
VT={'park':0,'garden':0,'grass':0,'recreation_ground':2,'playground':3,'pitch':4,'swimming_pool':5,'track':4,'bandstand':6};VE=[]
for t,n in W:
    q=area(t,n);k=t.get('leisure') or t.get('landuse') or ''
    if q is None:continue
    if t.get('highway')=='pedestrian' or t.get('place')=='square':k='plaza'
    v=6 if k=='plaza' else VT.get(k)
    if k=='park' and 'Plaza' in t.get('name',''):v=6
    if v is None or not q.is_valid or not den(q.centroid.coords[0]):continue
    for g in trozos(fuera(q).simplify(.3)):
        if 8<g.area<60000:VE.append((v,g))
VE.sort(key=lambda a:-a[1].area)
AT=['naranjo','platanero','palmera','jacaranda','ficus','encina','cipres','olivo','pino','eucalipto'];ARB=[];ya=set()
# los árboles salen uno a uno de la nube LiDAR, con su altura y su copa; la especie se deduce del tamaño, la forma y el color, así que es aproximada
urbe=np.zeros((gz,gx))
for _,_,q in ED:urbe[int((q.centroid.y-lo[1])/CE),int((q.centroid.x-lo[0])/CE)]+=min(q.area,400)
urbe=gaussian_filter(urbe,4)
def especie(x,z,h,d,r,g,b,t,y):
    if b>g*1.15 and r>g*1.05 and h>3.8 and 190<r+g+b<470 and d>2.6 and urbe[int((z-lo[1])/CE),int((x-lo[0])/CE)]>3:return 'jacaranda'
    ciu=urbe[int((z-lo[1])/CE),int((x-lo[0])/CE)]>7
    if h>6 and d<.62*h and t>.86 and d<5.6 and ciu:return 'palmera'
    if h>4.6 and d<.36*h:return 'cipres' if ciu else 'eucalipto'
    if ciu:return 'naranjo' if h<4.7 else 'ficus' if d>7.2 and h>7 and r+g+b<270 else 'platanero'
    if h<4.7:return 'naranjo' if y<9 and g>b*1.12 and r+g+b<260 else 'olivo'
    if y<4.6 and z>-1000 and x>-900:return 'platanero' if h>6 else 'naranjo'
    if b>=g*.93 and h>7:return 'eucalipto'
    return 'pino' if h>5.6 and g>=r*.98 else 'encina'
def arbol(k,x,z,h,d):
    i=TR.nearest(Point(x,z));l=LineString(R[i]['p']);v=l.interpolate(l.project(Point(x,z)));g=math.dist((x,z),(v.x,v.y));mi=R[i]['w']+.6;ca=nom[R[i]['n']]
    if g<R[i]['w']+6:  # especies que se ven en cada calle
        if ca=='Calle Larga':k='naranjo';h=min(h,4.4);d=min(d,3.4)
        elif ca=='Avenida de Al-Mutámid' and h>3.4 and k!='palmera':k='jacaranda'
    if g<mi:
        if g<.05:return
        x,z=v.x+(x-v.x)*mi/g,v.y+(z-v.y)*mi/g
        if len(TR.query(Point(x,z).buffer(.3),predicate='intersects')):return
    q=(round(x/1.5),round(z/1.5))
    if q in ya or dentro(x,z):return
    ya.add(q);ARB.append((AT.index(k),x,z,h,d))
for caja in([XA-30,XB+30,ZA-30,ZB+30],[-7490,XA-30,160,4140]):
    A=nube.arboles(nube.puntos(D,ras.juego,caja,[4,5]),lambda x,z:alt(x,z),caja);nv=0
    for x,z,h,d,r,g,b,t in A.tolist():
        if not den((x,z)) or h<2.3 or d<1 or r+g+b>465 or r>g*1.16 and not(b>g*1.1 and r+g+b<420) or RIO.contains(Point(x,z)):continue
        if x<XA and not PB1.contains(Point(x,z)) and (int(x*3)^int(z*7))%3:continue   # lejos de la carretera, uno de cada tres
        y=float(alt(x,z)[0]);arbol(especie(x,z,h,d,r,g,b,t,y),x,z,h,min(d,h*1.15));nv+=1
print('árboles',len(ARB),dict(zip(AT,np.bincount([a[0] for a in ARB],minlength=len(AT)).tolist())))
# coches aparcados el día del vuelo: al borde de la calzada del juego, o fuera si no caben
COC=[];GA=[(q[0],q[1]) for q in []];C=np.concatenate([nube.coches(nube.puntos(D,ras.juego,k,[64]),lambda x,z:alt(x,z),k) for k in([XA,XB,ZA,ZB],[-7490,XA,160,4140])]);oc=[]
for x,z,a,L,w,h,r,g,b in C.tolist():
    if not den((x,z)) or L<3.1 or L>6.2:continue
    L0,L=L,max(4.4,min(L,5))# el modelo mide 4,2 m aunque el coche fuera menor
    i=TR.nearest(Point(x,z));l=LineString(R[i]['p']);m=l.project(Point(x,z));v=l.interpolate(m);k=math.dist((x,z),(v.x,v.y));e=R[i];p0,p1=l.interpolate(max(0,m-1)),l.interpolate(min(l.length,m+1));ru=math.atan2(p1.y-p0.y,p1.x-p0.x);par=abs(math.sin(a-ru))<.38;mi=e['w']+(1.02 if par else L/2+.1)
    if k<mi:
        if k<e['w']*.45 or 'm_' in e:continue
        if par:a=ru if math.cos(a-ru)>0 else ru+math.pi
        x,z=v.x+(x-v.x)*mi/k,v.y+(z-v.y)*mi/k
    ca,sa=math.cos(a),math.sin(a);q=Polygon([(x+ca*f*L*.46-sa*n*.8,z+sa*f*L*.46+ca*n*.8) for f,n in((1,1),(1,-1),(-1,-1),(-1,1))])
    if len(TR.query(q.buffer(.16),predicate='intersects')) or len(TE.query(q,predicate='intersects')) or any(abs(x-X)<5 and abs(z-Z)<5 and q.intersects(Q) for X,Z,Q in oc[-900:]):continue
    oc.append((x,z,q));COC.append((x,z,a+(math.pi if (int(x*5)^int(z*3))%2 else 0),L0,h,int(r),int(g),int(b)))
print('coches aparcados',len(C),'en la nube;',len(COC),'puestos')
# pasos de cebra y color de cada calle
z_=np.load(D+'/pueblo.npz');rgb=z_['rgb'];CEB=[];ce,CO=nube.calzada(R,rgb,XA,ZA,.5);veg=(z_['vT']>-90)
for i,m,l_,v in ce:
    e=R[i];l=LineString(e['p']);p=l.interpolate(m);a,b=int((p.y-ZA)/.5),int((p.x-XA)/.5)
    if not nom[e['n']] or not(8<a<veg.shape[0]-8 and 8<b<veg.shape[1]-8) or veg[a-6:a+6,b-6:b+6].mean()>.3 or any(math.hypot(p.x-c_[0],p.y-c_[1])<7 for c_ in CEB):continue
    p0,p1=l.interpolate(max(0,m-1)),l.interpolate(min(l.length,m+1));CEB.append((p.x,p.y,math.atan2(p1.x-p0.x,p1.y-p0.y),e['w']))
print('pasos de cebra',len(CEB));zr=np.load(D+'/recta.npz')['rgb'];_,C2=nube.calzada([e if e['p'][0][0]<XA else dict(p=[(0,0),(.1,0)],w=1) for e in R],zr,-7500,150,1.)
for i,e in enumerate(R):e['co']=CO[i] if e['p'][0][0]>=XA else C2[i]
BT={'wall':0,'retaining_wall':0,'fence':1,'hedge':2};VAL=[]
for t,n in W:
    k=t.get('barrier')
    if t.get('amenity')=='school' or t.get('landuse')=='cemetery' or t.get('leisure')in('sports_centre',):k=k or('wall' if t.get('landuse') else 'fence')
    if k not in BT or not den(N[n[0]]):continue
    for l in trozos(fuera(LineString([N[i] for i in n]).simplify(.25),CA0),LineString):
        if l.length>1.5:VAL.append((BT[k],list(l.coords)))
RT={'bar':0,'pub':0,'cafe':1,'restaurant':2,'fast_food':2,'pharmacy':3,'bank':4,'pastry':5,'bakery':5,'clothes':6,'supermarket':7,'general':7,'hairdresser':8,'lottery':9,'tobacco':10,'butcher':12,'hardware':13,'electrical':13,'optician':14,'clinic':14,'sewing':6,'marketplace':12};ROT=[];ocu=defaultdict(list)
for t,p in T+[(t,(area(t,n).centroid.x,area(t,n).centroid.y)) for t,n in W if area(t,n) is not None and not area(t,n).is_empty and(t.get('shop') or t.get('amenity') in RT)]:
    k=t.get('shop') or t.get('amenity') or ''
    if not(k in RT or t.get('shop')) or not den(p):continue
    mj=None
    for i in TE.query(Point(p).buffer(11),predicate='intersects'):
        c,fl=CAR[i]
        for q,(a,b) in enumerate(zip(c,c[1:]+c[:1])):
            if fl[q]!='1' or math.dist(a,b)<2.2:continue
            l=LineString([a,b]);d=l.distance(Point(p))
            if mj is None or d<mj[0]:mj=(d,i,q,l.project(Point(p)),l.length,a,b)
    if not mj:continue
    d,i,q,s,L,a,b=mj;w=min(3.6,L-.5);s=min(max(s,w/2+.2),L-w/2-.2)
    if any(abs(o_-s)<(w+v)/2+.15 for o_,v in ocu[i,q]):continue
    ocu[i,q].append((s,w));nx,nz=(b[1]-a[1])/L,-(b[0]-a[0])/L;u=s/L;ROT.append((RT.get(k,16),a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,math.atan2(nx,nz),w))
MT={'bench':0,'waste_basket':1,'recycling':2,'waste_disposal':2,'fountain':3,'post_box':5};MOB=[]
for t,p in T:
    k=4 if t.get('highway')=='bus_stop' else MT.get(t.get('amenity'))
    if k is None or not den(p):continue
    i=TR.nearest(Point(p));l=LineString(R[i]['p']);s=l.interpolate(l.project(Point(p)));d=math.dist(p,(s.x,s.y));mi=R[i]['w']+(1.5 if k==4 else .9)
    if d<mi and d>.1:p=(s.x+(p[0]-s.x)*mi/d,s.y+(p[1]-s.y)*mi/d)
    if not len(TR.query(Point(p).buffer(.5),predicate='intersects')) and not dentro(*p):MOB.append((k,*p))
print('verde',len(VE),'vallas',len(VAL),'rótulos',len(ROT),'mobiliario',len(MOB))
# ---------- Zonas ----------
from PIL import Image
PN=np.asarray(Image.open(D+'/pnoa.jpg').convert('RGB')).astype(np.float32);PX0,PX1,PZ0,PZ1=-7880,1568,-1600,4560
def mues(I,x,z,x0,x1,z0,z1):return np.stack([map_coordinates(I[...,k],[(z-z0)/(z1-z0)*I.shape[0]-.5,(x-x0)/(x1-x0)*I.shape[1]-.5],order=1,mode='nearest') for k in range(3)],-1)
ZN=np.zeros((gz,gx),np.uint8);O=mues(gaussian_filter(PN,(2,2,0)),XX,ZZ,PX0,PX1,PZ0,PZ1);lu=O.mean(-1)
ZN[:]=np.where(HH<4.3,8,1);ZN[(HH>5)&(gaussian_filter((lu<82).astype(float),3)>.55)]=3;ZN[(HH>5)&(ZN==1)]=2
urb=urbe>4;ZN[urb]=5;ZN[contains_xy(uN,XX,ZZ)]=7;ZN[contains_xy(RIO,XX,ZZ)]=6
# ---------- Glorietas ----------
an=[i for i,e in enumerate(R) if e['fl']&1];ANI=[]
while an:
    s=[an.pop()];g=[]
    while s:
        i=s.pop();g.append(i)
        for u in(R[i]['a'],R[i]['b']):
            for k in G[u]:
                if k in an:an.remove(k);s.append(k)
    p=np.array([q for i in g for q in R[i]['p']]);c=(p.max(0)+p.min(0))/2;ANI.append([round(float(c[0]),1),round(float(c[1]),1),round(float(np.hypot(*(p-c).T).mean()),1)])
print('glorietas',ANI)
# ---------- Salida ----------
def simp(p,t):
    if len(p)<3:return p
    a,b=np.array(p[0]),np.array(p[-1]);q=np.array(p);d=b-a;L=np.hypot(*d);dd=np.hypot(*(q-a).T) if L<1e-6 else abs(d[0]*(a[1]-q[:,1])-(a[0]-q[:,0])*d[1])/L;i=int(dd.argmax())
    return simp(p[:i+1],t)[:-1]+simp(p[i:],t) if dd[i]>t else [p[0],p[-1]]
used=sorted({x for e in R for x in(e['a'],e['b'])});idx={n:i for i,n in enumerate(used)}
# línea de salida: donde haya recta delante y detrás, cerca del punto elegido
for C in CIR:
    p=[]
    for i,s in C['ruta']:q=R[i]['p'][::s];p+=q if not p else q[1:]
    l=LineString(p);L=l.length;at=lambda s:np.array(l.interpolate(s%L).coords[0]);mj=None;ob=np.array(loc(*C['sal']))if 'sal' in C else None
    if C.get('ab'):C['s0']=75.;C['fin']=round(L-55,1);print(C['n'],'abierto, de',C['s0'],'a',C['fin']);continue   # detrás de la salida, la parrilla; detrás de la meta, sitio para frenar
    for s in np.arange(0,L,3):
        d=[at(s+k)-at(s+k-6) for k in range(-54,43,6)];a=np.unwrap([math.atan2(*v) for v in d]);w=min(R[TR.nearest(Point(at(s+k)))]['w'] for k in(-30,0,20));v=abs(a-a[9]).max()*2.2-w*.25+(0 if ob is None else np.hypot(*(at(s)-ob))/160)
        if mj is None or v<mj[0]:mj=(v,s)
    C['s0']=round(float(mj[1]),1);print(C['n'],'salida en',C['s0'],[int(v) for v in at(mj[1])],nom[R[TR.nearest(Point(at(mj[1])))]['n']],'ancho',R[TR.nearest(Point(at(mj[1])))]['w'],'| anchos',np.percentile([R[i]['w'] for i,_ in C['ruta']],[0,50,100]).round(1))
dm=lambda c:[v for i,(x,z) in enumerate(c) for v in((round(x*10),round(z*10)) if i==0 else(round(x*10)-round(c[i-1][0]*10),round(z*10)-round(c[i-1][1]*10)))]
s0=idx[R[CIR[0]['ruta'][0][0]]['a']]
out=dict(v=1,pueblo='La Puebla del Río',lo=[round(float(v),2) for v in lo],ce=CE,gx=gx,gz=gz,nom=nom,nod=[v for n in used for v in(round(N[n][0],2),round(N[n][1],2),0)],meta=s0,sal={},cam=[],agua=[],hitos=[],gas=[],pue=[],venta=[9e5,9e5],anillos=ANI,cen=[[0,0,1,2000]],gan=[round(v,2) for v in loc(-6.0625283,37.2653694)])  # gan: de donde salen las medidas de las fachadas de Gañanes
h12=lambda k:0 if k is None else sum(min(15,int(round(float(v)/17)))<<b for v,b in zip(k,(8,4,0)))
for e in R:out['cam'].append([e['c'],e['w'],e['n'],0,(1 if e['fl']&1 else 0),idx[e['a']],idx[e['b']],1,dm(simp(e['p'],.1)),h12(e.get('co'))])
out['cir']=[dict(n=C['n'],d=C['d'],v=C['v'],s0=C['s0'],r=[(i+1)*s for i,s in C['ruta']],**({'ab':1,'fin':C['fin']} if C.get('ab') else {})) for C in CIR]
for q,y,n in AGUA:
    for g in trozos(q.buffer(4 if n else 1).simplify(1.5)):out['agua'].append(dict(y=round(y,2),p=[round(v,1) for c in g.exterior.coords[:-1] for v in c],n=n))
# cubierta: [cota en dm, color] si es llana; si es de teja o chapa, además [rumbo en milésimas, distancia de la cumbrera al centro en dm, pendientes en centésimas]
cub=lambda t,k:[round(t[1]*10),h12(k)]+([] if t[0]=='p' else [round(t[2]*1000),round(max(-60,min(60,t[3]))*10),round(t[4]*100),round(t[5]*100)])
out['edif']=[[st,n,fl,dm(c),cub(t,k)] for(st,n,_),(c,fl),(t,_y),k in zip(ED,CAR,ALT,COL)];out['verde']=[[v]+[dm(list(a.coords)[:-1]) for a in[g.exterior,*g.interiors]] for v,g in VE]
CH=np.array([[238,240,239],[194,198,201],[134,140,145],[35,38,43],[28,45,77],[112,26,28],[217,211,196],[60,74,68],[79,111,146],[167,160,143]],float)
def coche(L,h,r,g,b):# 0 familiar, 1 compacto, 2 y 4 furgonetas pequeñas, 3 furgón
    k=np.array([r,g,b],float);return (3 if h>1.95 or L>5.2 else 2 if h>1.72 else 1 if L<4.15 else 0),int(np.argmin(((CH-k*1.05)**2).sum(1)+((CH-CH.mean(1,keepdims=True))-(k-k.mean()))**2@np.ones(3)*2))
out['coc']=[v for x,z,a,L,h,r,g,b in COC for v in(*coche(L,h,r,g,b),round(x*10),round(z*10),round(a*100)%628)];out['ceb']=[v for x,z,a,w in CEB for v in(round(x*10),round(z*10),round(a*100),round(w*10))]
out['fin']=dict(lo=[xf,zf],ce=CF,gx=fx,gz=fz);out['arb']=[v for t,x,z,h,d in ARB for v in(t,round(x*10),round(z*10),round(h*10),round(d*10))];out['val']=[[t,dm(c)] for t,c in VAL];out['rot']=[v for t,x,z,a,w in ROT for v in(t,round(x*10),round(z*10),round(a*1000),round(w*10))];out['mob']=[v for t,x,z in MOB for v in(t,round(x*10),round(z*10))];out['casas']=[]
import os;os.makedirs(OUT,exist_ok=True)
json.dump(out,open(OUT+'/puebla.json','w'),ensure_ascii=False,separators=(',',':'))
# relieve como texto: cada letra es lo que cambia la altura (en 2 cm) respecto a lo que harían prever las vecinas. GitHub lo sirve comprimido y no hace falta descomprimir nada en el juego
def texto(H):
    q=np.round(H*50).astype(int);p=np.zeros_like(q);p[0,1:]=q[0,:-1];p[1:,0]=q[:-1,0];p[1:,1:]=(q[1:,:-1]*3+q[:-1,1:]*3-q[:-1,:-1]*2)//4;d=(q-p).ravel();o=[chr(79+v) if -44<=v<=44 else '!'+chr(35+(v+4000)//90)+chr(35+(v+4000)%90) for v in d.tolist()];return ''.join(o)
tg,tf=texto(HH),texto(HF);open(OUT+'/puebla-suelo.txt','w').write(tg+'\n'+''.join(chr(48+v) for v in ZN.ravel().tolist())+'\n'+tf)
import gzip;print('relieve',len(gzip.compress(open(OUT+'/puebla-suelo.txt','rb').read()))//1024,'KB comprimido; mapa',len(gzip.compress(open(OUT+'/puebla.json','rb').read()))//1024,'KB comprimido')
# ---------- Color del suelo ----------
S=nube.suelo_visto(z_);im=Image.fromarray(np.clip(S,0,255).astype(np.uint8));im=im.resize((int((XB-XA)/.75),int((ZB-ZA)/.75)),Image.LANCZOS);im.save(OUT+'/puebla-casco.webp',quality=72,method=6)
P3=3.;w,h=int((PX1-PX0)/P3),int((PZ1-PZ0)/P3);xx,zz=np.meshgrid(PX0+(np.arange(w)+.5)*P3,PZ0+(np.arange(h)+.5)*P3);A=mues(PN,xx,zz,PX0,PX1,PZ0,PZ1)
# la ortofoto se lleva al tono de la nube, comparando las dos en el pueblo
C1=mues(ND_.gaussian_filter(S,(2.5,2.5,0)),xx,zz,XA,XB,ZA,ZB);k=(xx>XA+20)&(xx<XB-20)&(zz>ZA+20)&(zz<ZB-20)&~contains_xy(RIO.buffer(20),xx,zz)&(urbe[np.clip(((zz-lo[1])/CE).astype(int),0,gz-1),np.clip(((xx-lo[0])/CE).astype(int),0,gx-1)]<1)
for v in range(3):p_,q_=[np.percentile(I[...,v][k],[12,50,88]) for I in(A,C1)];a_=min(max((q_[2]-q_[0])/(p_[2]-p_[0]),.8),1.5);b_=q_[1]-a_*p_[1];A[...,v]=A[...,v]*a_+b_;print('tono',v,round(a_,2),round(float(b_),1))
zr_=np.load(D+'/recta.npz');S2=nube.suelo_visto(zr_);ok=ND_.uniform_filter(np.isfinite(zr_['su']).astype(np.float32),25)>.35;C3=mues(ND_.gaussian_filter(S2,(1.2,1.2,0)),xx,zz,-7500,-1160,150,4150);t=map_coordinates(ND_.gaussian_filter(ok.astype(np.float32),9),[zz-150,xx+7500],order=1,mode='constant')[...,None];t=np.clip(t*2-1,0,1);A=A*(1-t)+C3*t
x_=np.clip(np.minimum(np.minimum(xx-XA,XB-xx),np.minimum(zz-ZA,ZB-zz))/12,0,1)[...,None];A=A*(1-x_)+C1*x_
Image.fromarray(np.clip(A,0,255).astype(np.uint8)).save(OUT+'/puebla-suelo.webp',quality=62,method=6);out2=[os.path.getsize(OUT+'/'+f)//1024 for f in('puebla-casco.webp','puebla-suelo.webp')];print('color del suelo, KB',out2)
print('caminos',len(R),'zonas',np.bincount(ZN.ravel()),'rejilla',gx,gz,'json',os.path.getsize(OUT+'/puebla.json')//1024,'KB')
