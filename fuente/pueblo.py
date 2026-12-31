#!/usr/bin/env python3
"""Hace un mapa a tamaño real de un pueblo entero, con circuitos cerrados por sus calles.
Uso: python3 fuente/pueblo.py CARPETA_DATOS SALIDA
Lee osm.json (OpenStreetMap), catastro.txt (partes de edificio) y mdt.json (relieve del IGN). Escribe mapa.json y suelo.bin con el mismo formato que fuente/mapa.py.
Ejes: x = este, z = sur, y = arriba, en metros reales.
"""
import json,sys,math,random,heapq
import numpy as np
from collections import defaultdict
from shapely.geometry import Polygon,box,Point,LineString,MultiPolygon
from shapely.ops import unary_union,polygonize
from shapely.prepared import prep
from shapely.strtree import STRtree
from shapely import contains_xy
from scipy.ndimage import map_coordinates,gaussian_filter,label,binary_opening
D,OUT=sys.argv[1:3];random.seed(7)
LA0,LO0=37.2665,-6.0635;KX=111320*math.cos(math.radians(LA0));KY=110990
loc=lambda lo,la:((lo-LO0)*KX,-(la-LA0)*KY)
XA,XB,ZA,ZB=-1260,1010,-1010,1080  # lo que se construye
# ---------- OpenStreetMap ----------
j=json.load(open(D+'/osm.json'));c=j['c'];x=y=0;N=[]
for i in range(0,len(c),2):x+=c[i];y+=c[i+1];N.append(loc(x/1e7,y/1e7))
W=[]
for i,t,n in j['W']:
    k=0;o=[]
    for q,v in enumerate(n):k=v if q==0 else k+v;o.append(k)
    W.append((t,o))
T=[(t,N[i]) for t,i in j['T']]
CL=['motorway','trunk','primary','secondary','tertiary','unclassified','residential','living_street','service']
den=lambda p,m=0:XA+m<p[0]<XB-m and ZA+m<p[1]<ZB-m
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
CIR=json.load(open(sys.path[0]+'/circuitos-puebla.json'))
for C in CIR:
    q=[nodo(*(pix(*p) if abs(p[0])>10 else p)) for p in C['via']];us=set();ruta=[]
    for a,b in zip(q,q[1:]+q[:1]):
        for i,s in camino(a,b,us):
            if ruta and ruta[-1]==(i,-s):ruta.pop();continue   # ida y vuelta por la misma calle
            ruta.append((i,s));us.add(i)
    while len(ruta)>1 and ruta[0]==(ruta[-1][0],-ruta[-1][1]):ruta=ruta[1:-1]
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
# ---------- Relieve: modelo del terreno del IGN de 5 m, promediado a 10, sin retocar ----------
m=json.load(open(D+'/mdt.json'));HM=np.cumsum(m['d']).reshape(m['m'],m['n'])/20;x0,z0=loc(m['x'],m['y']);dx,dz=m['c']*KX,m['c']*KY
CE=6;lo=np.array([XA-540,ZA-520]);gx=int((XB+500-lo[0])//CE)+1;gz=int((ZB+520-lo[1])//CE)+1
XX,ZZ=np.meshgrid(lo[0]+np.arange(gx)*CE,lo[1]+np.arange(gz)*CE)
celda=lambda A,x,z,o=1:map_coordinates(A,[(np.asarray(z)-z0)/dz-.5,(np.asarray(x)-x0)/dx-.5],order=o,mode='nearest')
# ---------- Río: lo que el modelo del terreno da a ras de agua, unido al eje del río ----------
LA_,_=label(HM<.75);eje=[N[k] for t,n in W if t.get('waterway')=='river' for k in n]
ids={int(LA_[min(max(int((z-z0)/dz),0),m['m']-1),min(max(int((x-x0)/dx),0),m['n']-1)]) for x,z in eje if x0<x<x0+dx*m['n'] and z0<z<z0+dz*m['m']}-{0}
MW=np.isin(LA_,list(ids));filas=[]
for r in range(m['m']):
    q=np.nonzero(np.diff(np.r_[0,MW[r],0]))[0]
    for a,b in zip(q[::2],q[1::2]):filas.append(box(x0+a*dx-.5,z0+r*dz-.5,x0+b*dx+.5,z0+(r+1)*dz+.5))
RIO=unary_union(filas).buffer(14).buffer(-22).buffer(14).intersection(box(lo[0],lo[1],lo[0]+gx*CE,lo[1]+gz*CE)).simplify(3)
RIO=max(RIO.geoms,key=lambda g:g.area) if hasattr(RIO,'geoms') else RIO;YR=.55
AGUA=[(RIO,YR,'Río Guadalquivir')]
for t,n in W:
    if t.get('natural')=='water' and n[0]==n[-1]:
        q=Polygon([N[i] for i in n]).buffer(0)
        if q.area>120 and not q.intersects(RIO):c=q.centroid;AGUA.append((q,float(celda(HM,[c.x],[c.y])[0])-.35,''))
HH=gaussian_filter(celda(HM,XX,ZZ),.75)
orilla=contains_xy(RIO.buffer(-5),XX,ZZ);HH[orilla]=YR-3;f=contains_xy(RIO.buffer(7),XX,ZZ);HH[~f]=np.maximum(HH[~f],YR+.75)
for q,y,n in AGUA[1:]:HH[contains_xy(q.buffer(-2),XX,ZZ)]=y-1.4
print('río',round(RIO.area),'m2; láminas',len(AGUA),'; altura',HH.min().round(1),HH.max().round(1))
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
    if not den(p[0]) or len(p)<3:continue
    g=Polygon(p).buffer(0)
    if g.area>2:par[r,n].append(g)
BR=[]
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
    l=LineString(e['p']);n=max(2,int(l.length/3)+1);s=np.linspace(0,l.length,n);q=np.array([l.interpolate(v).coords[0] for v in s]);h=map_coordinates(HH,[(q[:,1]-lo[1])/CE,(q[:,0]-lo[0])/CE],order=1,mode='nearest')
    if n>6:g=gaussian_filter(h,2.2,mode='nearest');t=np.minimum(np.arange(n),np.arange(n)[::-1])/4;t=np.clip(t,0,1);h=h*(1-t)+g*t
    SM+=[(x,z,y,e['w']) for (x,z),y in zip(q,h)]
SM=np.array(SM);dd,ii=cKDTree(SM[:,:2]).query(np.stack([XX.ravel(),ZZ.ravel()],1),k=4);pe=1/(dd+.6)**2;hc=(SM[ii,2]*pe).sum(1)/pe.sum(1);t=np.clip((dd[:,0]-SM[ii[:,0],3]-3.2)/7,0,1);t=t*t*(3-2*t);HH=(hc*(1-t)+HH.ravel()*t).reshape(HH.shape)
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
for n,q in BR:
    c=q.representative_point();q=fuera(q)
    for g in trozos(q):
        g=g.simplify(.2)
        if g.area<8 or g.area>12000 or g.length>g.area*3:continue
        g=Polygon(g.exterior)
        st=5 if uI.contains(c) else 6 if uP.contains(c) else 4 if uN.contains(c) or(g.area>950 and n<=2) else 3 if n>=4 else 0
        ED.append([st,min(n,2 if st==4 else 4 if st==6 else 8),g]);EP.append(g)
TE=STRtree(EP)
def dentro(x,z,no=-1):return [i for i in TE.query(Point(x,z),predicate='intersects') if i!=no]
CAR=[]
for i,(st,n,q) in enumerate(ED):
    c=list(q.exterior.coords)[:-1]
    if not q.exterior.is_ccw:c=c[::-1]
    fl=''
    for a,b in zip(c,c[1:]+c[:1]):
        L=math.dist(a,b) or 1;nx,nz=(b[1]-a[1])/L,-(b[0]-a[0])/L;m_=((a[0]+b[0])/2+nx*.7,(a[1]+b[1])/2+nz*.7);ve=dentro(*m_,i)
        if ve:fl+='3' if any(ED[v][1]>=n and ED[v][0]==st for v in ve) else '0'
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
AT=['naranjo','platanero','palmera','jacaranda','ficus','encina','cipres'];ARB=[];ya=set()
def especie(t,x,z):
    e=' '.join(str(t.get(k,'')) for k in('species','genus','leaf_type','taxon')).lower();h=(int(x*7)^int(z*13))%10
    for a,b in(('citrus','naranjo'),('platanus','platanero'),('palm','palmera'),('jacar','jacaranda'),('ficus','ficus'),('needle','cipres')):
        if a in e:return b
    return ['naranjo','naranjo','platanero','palmera','jacaranda','naranjo','platanero','ficus','naranjo','palmera'][h]
def arbol(k,x,z):
    if not den((x,z)):return
    i=TR.nearest(Point(x,z));l=LineString(R[i]['p']);s=l.interpolate(l.project(Point(x,z)));d=math.dist((x,z),(s.x,s.y));mi=R[i]['w']+.6
    if d<mi:
        if d<.05:return
        x,z=s.x+(x-s.x)*mi/d,s.y+(z-s.y)*mi/d
        if len(TR.query(Point(x,z).buffer(.3),predicate='intersects')):return
    q=(round(x/1.7),round(z/1.7))
    if q in ya or dentro(x,z):return
    ya.add(q);ARB.append((AT.index(k),x,z))
for t,p in T:
    if t.get('natural')=='tree':arbol(especie(t,*p),*p)
for t,n in W:
    if t.get('natural')=='tree_row':
        l=LineString([N[i] for i in n]);k=especie(t,*N[n[0]])
        for s in np.arange(.5,l.length,5):c=l.interpolate(s);arbol(k,c.x,c.y)
nA=len(ARB);hay=STRtree([Point(a[1],a[2]) for a in ARB])
for v,g in VE:
    if v!=0 or g.area<90 or len(hay.query(g,predicate='intersects')):continue
    a,b,c,d=g.bounds;ph=prep(g.buffer(-.9))
    for _ in range(int(min(g.area/55,60))):
        x,z=random.uniform(a,c),random.uniform(b,d)
        if ph.contains(Point(x,z)):arbol(especie({},x,z),x,z)
# la ribera: huertas y arboleda entre la cornisa y el agua, que en OpenStreetMap no está
rib=RIO.buffer(75,quad_segs=3).difference(RIO.buffer(5,quad_segs=3));hu=STRtree([Point(a[1],a[2]) for a in ARB]);nR=0
for _ in range(9000):
    a,b,c,d=rib.bounds;x,z=random.uniform(a,c),random.uniform(b,d);p=Point(x,z)
    if not den((x,z),-200) or not rib.contains(p) or len(TE.query(p.buffer(5),predicate='intersects')) or len(TR.query(p.buffer(3.5),predicate='intersects')) or len(hu.query(p.buffer(2),predicate='intersects')):continue
    q=(round(x/5),round(z/5))
    if q in ya:continue
    ya.add(q);ARB.append((AT.index(random.choice(['platanero','platanero','ficus','naranjo','naranjo','platanero','palmera'])),x,z));nR+=1
print('arboleda de ribera',nR)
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
print('verde',len(VE),'árboles',nA,'+',len(ARB)-nA,'vallas',len(VAL),'rótulos',len(ROT),'mobiliario',len(MOB))
# ---------- Zonas ----------
ZN=np.zeros((gz,gx),np.uint8);rng=np.random.default_rng(5);nz=gaussian_filter(rng.normal(size=(gz,gx)),16);nz/=nz.std()
dens=np.zeros((gz,gx))
for _,_,q in ED:dens[int((q.centroid.y-lo[1])/CE),int((q.centroid.x-lo[0])/CE)]+=min(q.area,400)
urb=gaussian_filter(dens,5)>5
ZN[:]=np.where(HH<3.4,8,np.where(nz>-.4,1,0));ZN[(HH>12)&(nz>.9)]=3
ZN[urb]=5;ZN[contains_xy(uN,XX,ZZ)]=7;ZN[contains_xy(RIO,XX,ZZ)]=6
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
    for s in np.arange(0,L,3):
        d=[at(s+k)-at(s+k-6) for k in range(-54,43,6)];a=np.unwrap([math.atan2(*v) for v in d]);w=min(R[TR.nearest(Point(at(s+k)))]['w'] for k in(-30,0,20));v=abs(a-a[9]).max()*2.2-w*.25+(0 if ob is None else np.hypot(*(at(s)-ob))/160)
        if mj is None or v<mj[0]:mj=(v,s)
    C['s0']=round(float(mj[1]),1);print(C['n'],'salida en',C['s0'],[int(v) for v in at(mj[1])],nom[R[TR.nearest(Point(at(mj[1])))]['n']],'ancho',R[TR.nearest(Point(at(mj[1])))]['w'],'| anchos',np.percentile([R[i]['w'] for i,_ in C['ruta']],[0,50,100]).round(1))
dm=lambda c:[v for i,(x,z) in enumerate(c) for v in((round(x*10),round(z*10)) if i==0 else(round(x*10)-round(c[i-1][0]*10),round(z*10)-round(c[i-1][1]*10)))]
s0=idx[R[CIR[0]['ruta'][0][0]]['a']]
out=dict(v=1,pueblo='La Puebla del Río',lo=[round(float(v),2) for v in lo],ce=CE,gx=gx,gz=gz,nom=nom,nod=[v for n in used for v in(round(N[n][0],2),round(N[n][1],2),0)],meta=s0,sal={},cam=[],agua=[],hitos=[],gas=[],pue=[],venta=[9e5,9e5],anillos=ANI,cen=[[0,0,1,2000]],gan=[round(v,2) for v in loc(-6.0625283,37.2653694)])  # gan: de donde salen las medidas de las fachadas de Gañanes
for e in R:out['cam'].append([e['c'],e['w'],e['n'],0,(1 if e['fl']&1 else 0),idx[e['a']],idx[e['b']],1,dm(simp(e['p'],.1))])
out['cir']=[dict(n=C['n'],d=C['d'],v=C['v'],s0=C['s0'],r=[(i+1)*s for i,s in C['ruta']]) for C in CIR]
for q,y,n in AGUA:
    for g in trozos(q.buffer(4 if n else 1).simplify(1.5)):out['agua'].append(dict(y=round(y,2),p=[round(v,1) for c in g.exterior.coords[:-1] for v in c],n=n))
out['edif']=[[st,n,fl,dm(c)] for(st,n,_),(c,fl) in zip(ED,CAR)];out['verde']=[[v]+[dm(list(a.coords)[:-1]) for a in[g.exterior,*g.interiors]] for v,g in VE]
out['arb']=[v for t,x,z in ARB for v in(t,round(x*10),round(z*10))];out['val']=[[t,dm(c)] for t,c in VAL];out['rot']=[v for t,x,z,a,w in ROT for v in(t,round(x*10),round(z*10),round(a*1000),round(w*10))];out['mob']=[v for t,x,z in MOB for v in(t,round(x*10),round(z*10))];out['casas']=[]
import os;os.makedirs(OUT,exist_ok=True)
json.dump(out,open(OUT+'/puebla.json','w'),ensure_ascii=False,separators=(',',':'))
open(OUT+'/puebla.bin','wb').write(np.clip(np.round(HH*50),-32768,32767).astype('<i2').tobytes()+ZN.tobytes())
print('caminos',len(R),'zonas',np.bincount(ZN.ravel()),'rejilla',gx,gz,'json',os.path.getsize(OUT+'/puebla.json')//1024,'KB')
