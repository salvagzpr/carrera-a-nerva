#!/usr/bin/env python3
"""Mueve una salida a otro punto de una calle que ya está en los datos: parte la vía en ese punto.
Uso: python3 fuente/mueve_salida.py osm.json osm_nuevo.json CLAVE CALLE X Y   (X, Y: metros reales desde 37,24 N 6,66 O)"""
import sys,json,math
src,out,key,calle,X,Y=sys.argv[1:7];P=(float(X),float(Y));M=json.load(open(src));mj=None
def pts(f):
    p=[(f[0],f[1])]
    for i in range(2,len(f),2):p.append((p[-1][0]+f[i],p[-1][1]+f[i+1]))
    return p
enc=lambda p:[*p[0]]+[v for a,b in zip(p,p[1:]) for v in(b[0]-a[0],b[1]-a[1])]
for k,(t,r,a,b,f) in enumerate(M['roads']):
    if calle not in M['tags'][t].split('|')[2]:continue
    p=pts(f)
    for i,(u,v) in enumerate(zip(p,p[1:])):
        d=(v[0]-u[0])**2+(v[1]-u[1])**2 or 1;s=max(0,min(1,((P[0]-u[0])*(v[0]-u[0])+(P[1]-u[1])*(v[1]-u[1]))/d));q=(u[0]+(v[0]-u[0])*s,u[1]+(v[1]-u[1])*s);e=math.dist(P,q)
        if mj is None or e<mj[0]:mj=(e,k,i,(round(q[0]),round(q[1])))
e,k,i,q=mj;t,r,a,b,f=M['roads'][k];p=pts(f);n=max(max(w[2],w[3]) for w in M['roads'])+1
M['roads'][k]=[t,r,a,n,enc(p[:i+1]+[q])];M['roads'].append([t,r,n,b,enc([q]+p[i+1:])]);M['st'][key]=[*q];json.dump(M,open(out,'w'),separators=(',',':'));print(key,'a',round(e,1),'m del punto pedido:',q)
