#!/usr/bin/env python3
"""Añade una salida a los datos del mapa: une las vías de la zona a la red ya elegida.
Uso: python3 fuente/une_salida.py osm.json vias.txt CLAVE X Y osm_nuevo.json [CALLE]   (X, Y: metros reales desde 37,24 N 6,66 O)"""
import sys,json,math,heapq
from collections import defaultdict
src,vias,key,X,Y,out=sys.argv[1:7];CALLE=sys.argv[7] if len(sys.argv)>7 else "Salle";X=float(X);Y=float(Y);M=json.load(open(src))
abrir=lambda f:[(f[0],f[1])]
def pts(f):
    p=[(f[0],f[1])]
    for i in range(2,len(f),2):p.append((p[-1][0]+f[i],p[-1][1]+f[i+1]))
    return p
old=[[t,r,a,b,pts(f)] for t,r,a,b,f in M['roads']];pos={}
for t,r,a,b,p in old:pos[a]=p[0];pos[b]=p[-1]
W=[];np_={};use=defaultdict(int)
for l in open(vias):
    f=l.rstrip('\n').split('|')
    if len(f)<11:continue
    ids=[int(v) for v in f[9].split(',')];p=pts([int(v) for v in f[10].split(',')])
    if len(ids)!=len(p):continue
    W.append((f[1:9],ids))
    for i,q in zip(ids,p):np_[i]=q
    for k,i in enumerate(ids):use[i]+=2 if k in(0,len(ids)-1) else 1
# nodos y puntos de la red existente, por posición
rej=defaultdict(list)
for i,q in pos.items():rej[q[0]//4,q[1]//4].append((q,i))
def viejo(q):
    m=None
    for a in(-1,0,1):
        for b in(-1,0,1):
            for r,i in rej[q[0]//4+a,q[1]//4+b]:
                d=math.dist(q,r)
                if d<=1.8 and(m is None or d<m[0]):m=(d,i)
    return m and m[1]
sig=[max(pos)+1]
def nuevo(q):i=sig[0];sig[0]+=1;pos[i]=q;rej[q[0]//4,q[1]//4].append((q,i));return i
# puntos interiores de la red existente donde se engancha algo nuevo
crit={np_[i] for i in np_ if use[i]>1};cr=defaultdict(list)
for q in crit:cr[q[0]//4,q[1]//4].append(q)
o2=[]
for t,r,a,b,p in old:
    ini=0;na=a
    for k in range(1,len(p)-1):
        q=p[k]
        if any(math.dist(q,c)<=1.5 for i in(-1,0,1) for j in(-1,0,1) for c in cr[q[0]//4+i,q[1]//4+j]):
            n=viejo(q)
            if n is None:n=nuevo(q)
            if n in(na,):continue
            o2.append([t,r,na,n,p[ini:k+1]]);ini=k;na=n
    o2.append([t,r,na,b,p[ini:]])
old=o2;ya={frozenset((e[2],e[3])) for e in old}
tags=[t for t in M['tags']];ti={t:i for i,t in enumerate(tags)};nid={}
def nodo(i):
    if i not in nid:n=viejo(np_[i]);nid[i]=n if n is not None else nuevo(np_[i])
    return nid[i]
new=[]
for t,ids in W:
    s='|'.join([t[0],t[1],t[2],t[3],t[4],t[5],t[6],t[7]])
    if s not in ti:ti[s]=len(tags);tags.append(s)
    ini=0
    for k in range(1,len(ids)):
        if k==len(ids)-1 or use[ids[k]]>1 or viejo(np_[ids[k]]) is not None:
            a,b=nodo(ids[ini]),nodo(ids[k]);p=[np_[i] for i in ids[ini:k+1]];ini=k
            if a==b and len(p)<4 or frozenset((a,b)) in ya:continue
            p[0]=pos[a];p[-1]=pos[b];new.append([ti[s],0,a,b,p])
VEL=dict(motorway=1.7,trunk=1.5,primary=1.2,secondary=1.1,tertiary=1,unclassified=.8,residential=.7,living_street=.6,service=.4)
ln=lambda p:sum(math.dist(u,v) for u,v in zip(p,p[1:]))
G=defaultdict(list);todo=old+new
for k,(t,r,a,b,p) in enumerate(todo):
    c=ln(p)/VEL[tags[t].split('|')[0].replace('_link','')];ow=tags[t].split('|')[5]
    G[a].append((b,c,k));G[b].append((a,c,k))
# camino desde la salida hasta la red principal, siguiendo hasta Nerva
def nombre(e):return tags[e[0]].split('|')[2]
cand=[(math.dist(q,(X,Y)),n) for e in new+old if CALLE in nombre(e) for q,n in((e[4][0],e[2]),(e[4][-1],e[3]))]
cerca=min((min(math.dist(q,(X,Y)) for q in e[4]),k) for k,e in enumerate(todo) if CALLE in nombre(e))[1];e=todo[cerca]
j=min(range(len(e[4])),key=lambda i:math.dist(e[4][i],(X,Y)));q=e[4][j]
if 0<j<len(e[4])-1:
    n=nuevo(q);resto=[e[0],e[1],n,e[3],e[4][j:]];e[3]=n;e[4]=e[4][:j+1];new.append(resto)
else:n=e[2] if j==0 else e[3]
todo=old+new;G=defaultdict(list)
for k,(t,r,a,b,p) in enumerate(todo):
    c=ln(p)/VEL[tags[t].split('|')[0].replace('_link','')];ow=tags[t].split('|')[5];ow='0' if tags[t].split('|')[0] in('residential','service') else ow
    G[a].append((b,c*(4 if ow=='-1' else 1),k));G[b].append((a,c*(4 if ow=='1' else 1),k))  # a contramano, solo si no hay otra
meta=min(pos,key=lambda i:math.dist(pos[i],M['plaza']));D={n:0};H=[(0,n)];de={}
while H:
    d,u=heapq.heappop(H)
    if d>D[u]:continue
    for v,c,k in G[u]:
        if d+c<D.get(v,1e18):D[v]=d+c;de[v]=(u,k);heapq.heappush(H,(d+c,v))
print('salida',pos[n],'coste a Nerva',D.get(meta));cam=set();u=meta;real=0
while u!=n:
    u,k=de[u];cam.add(k);real+=ln(todo[k][4])
no=len(old);print('recorrido real km',round(real/1000,1),'tramos nuevos en la ruta',sum(k>=no for k in cam),'viejos',sum(k<no for k in cam))
import collections;print('por',[*dict.fromkeys((tags[todo[k][0]].split('|')[2] or tags[todo[k][0]].split('|')[1]) for k in sorted(cam) if k>=no)][:20])
fin=[]
for k,e in enumerate(todo):
    r=1 if k in cam else e[1]
    if k<no or k in cam or min(math.dist(q,(X,Y)) for q in e[4])<430 and tags[e[0]].split('|')[7]!='1':
        p=e[4];f=[p[0][0],p[0][1]]
        for a,b in zip(p,p[1:]):f+=[b[0]-a[0],b[1]-a[1]]
        fin.append([e[0],r,e[2],e[3],f])
M['roads']=fin;M['tags']=tags;M['st'][key]=[int(pos[n][0]),int(pos[n][1])];json.dump(M,open(out,'w'),separators=(',',':'));print('vías',len(old),'->',len(fin))
