"""Puertas, ventanas, cocheras, rejas y aparatos de fachada, tallados como relieve y pasados a un atlas de color y otro de relieve.
Uso: python3 fuente/piezas_fachada.py CARPETA_TEXTURAS texturas   -> texturas/piezas.webp, texturas/piezas-relieve.webp y js/piezas-fachada.js
Cada pieza se dibuja con su altura en metros: de ahí salen los bordes redondeados, las sombras de contacto y el relieve. Diseños propios; la veta de la madera, de Poly Haven (CC0)."""
import numpy as np,sys,math,json
from PIL import Image
from scipy.ndimage import gaussian_filter,distance_transform_edt,zoom
TX,OUT=sys.argv[1],sys.argv[2];SS=2
lin=lambda v:np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4);srgb=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.clip(v,0,None)**(1/2.4)-.055)
hexa=lambda h:hexa('#'+''.join(c*2 for c in h[1:])) if len(h)==4 else lin(np.array([int(h[i:i+2],16) for i in(1,3,5)])/255.)
NEU=.214;R=np.random.RandomState(7)
def foto(n,giro=0):
    a=lin(np.asarray(Image.open(f'{TX}/{n}_diff.jpg').convert('RGB')).astype(np.float32)/255)*(np.asarray(Image.open(f'{TX}/{n}_arm.jpg').convert('RGB')).astype(np.float32)[...,:1]/255)**.6
    return np.rot90(a,giro)
VETA=foto('dark_wood',1);VETA=VETA.mean(2,keepdims=True);VETA=(VETA/VETA.mean())**.42;VETA/=VETA.mean();ROBLE=foto('oak_veneer_01').mean(2,keepdims=True);ROBLE/=ROBLE.mean()
TABLA=foto('brown_planks_03').mean(2,keepdims=True);TABLA=(TABLA/TABLA.mean())**.55;TABLA/=TABLA.mean()
class Pieza:
    def __init__(s,w,h,px,fondo=None,z=0,alfa=0):
        s.w,s.h,s.px=w,h,px;s.k=px*SS;W,H=int(round(w*px))*SS,int(round(h*px))*SS;s.W,s.H=W,H;s.Z=np.full((H,W),float(z),np.float32);s.A=np.zeros((H,W,3),np.float32);s.T=np.zeros((H,W),np.float32);s.G=np.zeros((H,W),np.float32);s.M=np.full((H,W),float(alfa),np.float32);s.x=(np.arange(W)+.5)/s.k;s.y=h-(np.arange(H)+.5)/s.k;s.bri=np.zeros((H,W),np.float32)
        if fondo:s.A[:]=hexa(fondo)
    def caja(s,x0,x1,y0,y1,dx=0):return slice(max(0,int(round((s.h-y1)*s.k))),min(s.H,int(round((s.h-y0)*s.k)))),slice(max(0,int(round(x0*s.k))),min(s.W,int(round(x1*s.k))))
    def rect(s,x0,x1,y0,y1,z,col=None,t=0,b=.006,tex=None,g=0,rel=False,br=None):
        """Bloque a la altura z con canto redondeado de b metros. t: se tiñe con el color de la casa. tex: veta."""
        J,I=s.caja(x0,x1,y0,y1)
        if J.stop<=J.start or I.stop<=I.start:return
        X=np.minimum(s.x[I]-x0,x1-s.x[I]);Y=np.minimum(s.y[J]-y0,y1-s.y[J]);d=np.minimum(X[None,:],Y[:,None]);q=np.clip(d/max(b,1e-5),0,1);pf=np.sqrt(np.clip(1-(1-q)**2,0,1))
        base=s.Z[J,I];z9=(base+z) if rel else np.full(base.shape,z);s.Z[J,I]=z9-(1-pf)*b*.9
        if col is not None or tex is not None or t:
            c=hexa(col) if isinstance(col,str) else np.array([NEU]*3) if col is None else np.array(col);a=np.broadcast_to(c,base.shape+(3,)).copy()
            if tex is not None:a*=veta(tex,x0,y0,s.x[I],s.y[J])
            s.A[J,I]=a;s.T[J,I]=t;s.G[J,I]=g
        s.M[J,I]=1
        if br is not None:s.bri[J,I]=br
    def hueco(s,x0,x1,y0,y1,z,**k):s.rect(x0,x1,y0,y1,z,b=.0001,**k)
    def disco(s,cx,cy,r,z,col,b=None,t=0,br=None,ri=0):
        b=b or r;J,I=s.caja(cx-r,cx+r,cy-r,cy+r);X,Y=np.meshgrid(s.x[I]-cx,s.y[J]-cy);d=np.hypot(X,Y);m=(d<r)&(d>=ri);q=np.clip(np.minimum(r-d,d-ri if ri else 9)/b,0,1);pf=np.sqrt(np.clip(1-(1-q)**2,0,1));s.Z[J,I]=np.where(m,z+pf*b,s.Z[J,I]);s.A[J,I]=np.where(m[...,None],hexa(col),s.A[J,I]);s.T[J,I]=np.where(m,t,s.T[J,I]);s.G[J,I]=np.where(m,0,s.G[J,I]);s.M[J,I]=np.where(m,1,s.M[J,I])
        if br is not None:s.bri[J,I]=np.where(m,br,s.bri[J,I])
    def trazo(s,pts,an,z,col,t=0,br=None):
        """Barra redonda de grosor an que pasa por los puntos."""
        c=hexa(col)
        for(ax,ay),(bx,by) in zip(pts,pts[1:]):
            J,I=s.caja(min(ax,bx)-an,max(ax,bx)+an,min(ay,by)-an,max(ay,by)+an)
            if J.stop<=J.start or I.stop<=I.start:continue
            X,Y=np.meshgrid(s.x[I],s.y[J]);dx,dy=bx-ax,by-ay;l=dx*dx+dy*dy or 1e-9;u=np.clip(((X-ax)*dx+(Y-ay)*dy)/l,0,1);d=np.hypot(X-ax-dx*u,Y-ay-dy*u);m=d<an/2;h=z+np.sqrt(np.clip((an/2)**2-d*d,0,None));m2=m&(h>s.Z[J,I]-1e-6);s.Z[J,I]=np.where(m2,h,s.Z[J,I]);s.A[J,I]=np.where(m2[...,None],c,s.A[J,I]);s.T[J,I]=np.where(m2,t,s.T[J,I]);s.G[J,I]=np.where(m2,0,s.G[J,I]);s.M[J,I]=np.where(m2,1,s.M[J,I])
            if br is not None:s.bri[J,I]=np.where(m2,br,s.bri[J,I])
    def mancha(s,f):s.A*=f[...,None] if f.ndim==2 else f
    def acaba(s,ao=1.,alfa=False):
        Z=s.Z;oc=np.ones_like(Z)
        for m,k in((.006,.55),(.015,.6),(.04,.7),(.1,.6)):
            q=np.clip((gaussian_filter(Z,m*s.k,mode='nearest')-Z)/m,-.5,1.6);oc*=1-np.clip(q*k*ao,0,.75)
        gy,gx=np.gradient(gaussian_filter(Z,.6)*s.k);n=np.stack([-gx,gy,np.ones_like(gx)*1.],2);n/=np.linalg.norm(n,axis=2,keepdims=True)
        A=s.A*oc[...,None]**.9;f=lambda a:a.reshape(s.H//SS,SS,s.W//SS,SS,*a.shape[2:]).mean((1,3))
        M=f(s.M);A=f(A*(s.M[...,None] if alfa else 1))/(np.maximum(M,1e-3)[...,None] if alfa else 1)
        return A,f(n),f(s.T),f(s.G),M,f(s.bri)
def veta(t,x0,y0,x,y,esc=1.1):
    h,w=t.shape[:2];ox,oy=R.randint(0,w),R.randint(0,h);I=((x-x0)/esc*w+ox).astype(int)%w;J=((y-y0)/esc*h+oy).astype(int)%h;return t[np.ix_(J,I)]
AL,ALM,PVC='#e9e9e6','#4a2f20','#f4f3ef'
def interior(p,x0,x1,y0,y1,modo,z=-.03):
    """Lo que se ve tras el cristal: penumbra y, según la casa, visillo, cortina, estor o una maceta."""
    p.rect(x0,x1,y0,y1,z,'#1b2126',b=.0005,g=1,br=1);J,I=p.caja(x0,x1,y0,y1);X,Y=np.meshgrid((p.x[I]-x0)/(x1-x0),(p.y[J]-y0)/(y1-y0));a=p.A[J,I];a[:]=hexa('#171c20')*(1.5-1.0*Y[...,None])+hexa('#3a3128')*(np.exp(-((X-.6)**2+(Y-.25)**2)/.08)[...,None]*.5)
    def tela(m,c,fr,am):
        pl=.5+.5*np.sin(X*(x1-x0)*fr+np.sin(Y*3+X*9)*.9);col=hexa(c)*(1-am+am*pl)[...,None]*(.72+.28*Y[...,None]);a[m]=(a*.12+col*.88)[m]
    if modo==1:tela(X<.99,'#dcd8cc',62,.3)
    elif modo==2:tela((X<.3+.05*np.sin(Y*5))|(X>.72-.04*np.sin(Y*4)),'#cfc8b6',75,.42)
    elif modo==3:tela(Y>.45,'#d9cfb4',0,0);a[(Y>.44)&(Y<.46)]=hexa('#8c8471')
    elif modo==4:tela(X>.55+.05*np.sin(Y*5),'#a89a80',70,.45)
    elif modo==5:
        for _ in range(60):
            cx,cy,r=.3+R.rand()*.4,.02+abs(R.randn())*.22,.03+R.rand()*.05;m=((X-cx)*(x1-x0)/(y1-y0)*1.)**2+(Y-cy)**2<r*r*.5;a[m]=hexa(['#2f4a22','#41602c','#25391c'][R.randint(3)])
    p.A[J,I]=a
def cerco(p,x0,x1,y0,y1,z,g,col,t=0,tex=None,b=.006):
    for q in((x0,x1,y0,y0+g),(x0,x1,y1-g,y1),(x0,x0+g,y0,y1),(x1-g,x1,y0,y1)):p.rect(*q,z,col,t,b,tex)
def hoja(p,x0,x1,y0,y1,z,g,col,modo,t=0,tex=None,pal=()):
    interior(p,x0+g*.7,x1-g*.7,y0+g*.7,y1-g*.7,modo,z-.022);cerco(p,x0,x1,y0,y1,z,g,col,t,tex);cerco(p,x0+g-.008,x1-g+.008,y0+g-.008,y1-g+.008,z-.008,.012,'#2a2c2d',b=.003)
    for(ax,u) in pal:
        if ax=='h':yy=y0+(y1-y0)*u;p.rect(x0+g*.6,x1-g*.6,yy-.014,yy+.014,z-.003,col,t,.005,tex)
        else:xx=x0+(x1-x0)*u;p.rect(xx-.014,xx+.014,y0+g*.6,y1-g*.6,z-.003,col,t,.005,tex)
def corredera(w,h,px,col,m1,m2,n=2,t=0):
    p=Pieza(w,h,px,'#222');q=.045;cerco(p,0,w,0,h,0,q,col,t);p.hueco(q,w-q,q,h-q,-.05);a=(w-2*q)/n
    for i in range(n):hoja(p,q+a*i-(.02 if i else 0),q+a*(i+1)+(.02 if i<n-1 else 0),q,h-q,-.012-(i%2)*.024,.05,col,[m1,m2][i%2],t);p.rect(q+a*i+(a-.03 if i%2==0 else .012),q+a*i+(a-.012 if i%2==0 else .03),h*.5-.06,h*.5+.06,.0,'#2b2d2e',b=.003)
    return p
def abatible(w,h,px,t,m,tex=VETA,pal=(('h',.33),('h',.67)),bajo=0):
    """Carpintería de madera de dos hojas, con palillería y, si es balcón, tablero abajo."""
    p=Pieza(w,h,px,'#222');q=.05;cerco(p,0,w,0,h,0,q,None,1,tex);p.hueco(q,w-q,0 if bajo else q,h-q,-.05);a=(w-2*q)/2
    for i in range(2):
        x0=q+a*i;hoja(p,x0+.002,x0+a-.002,q if not bajo else .04,h-q,-.014,.065,None,m[i],1,tex,pal)
        if bajo:
            p.rect(x0+.05,x0+a-.05,.06,bajo,-.016,None,1,.004,tex);p.rect(x0+.085,x0+a-.085,.12,bajo-.06,-.03,None,1,.012,tex);p.rect(x0+.115,x0+a-.115,.15,bajo-.09,-.012,None,1,.02,tex)
    p.rect(w/2-.022,w/2+.022,.04,h-q,.002,None,1,.01,tex);p.trazo([(w/2,h*.46),(w/2,h*.56)],.014,.016,'#9c8146',br=.5);p.disco(w/2,h*.5,.016,.01,'#b59655',br=.6);return p
def cuarteron(p,x0,x1,y0,y1,z,tex,t=1):
    p.rect(x0,x1,y0,y1,z-.016,None,t,.0025,tex);p.rect(x0+.012,x1-.012,y0+.012,y1-.012,z-.010,None,t,.01,tex);p.rect(x0+.035,x1-.035,y0+.035,y1-.035,z+.001,None,t,.022,tex)
def puerta(w,h,px,hojas,filas,tex=VETA,tira='#b08a3c',mir=False,arr=0):
    p=Pieza(w,h,px,'#1a1512');q=.07;cerco(p,0,w,-.1,h,.012,q,None,1,tex,.014);H=h-q-(arr+.05 if arr else 0);a=(w-2*q)/hojas
    if arr:interior(p,q+.03,w-q-.03,H+.06,h-q-.02,0,-.02);cerco(p,q,w-q,H+.03,h-q+.01,0,.035,None,1,tex)
    for i in range(hojas):
        x0,x1=q+a*i+.002,q+a*(i+1)-.002;p.rect(x0,x1,.008,H,-.006,None,1,.005,tex);s=.075
        y=.13
        for j,(f,c) in enumerate(filas):
            y1=y+f*(H-.13-.09-.05*(len(filas)-1));A=(x1-x0-2*s-.05*(c-1))/c
            for k in range(c):cuarteron(p,x0+s+(A+.05)*k,x0+s+(A+.05)*k+A,y,y1,-.006,tex)
            y=y1+.05
    if hojas>1:p.rect(w/2-.02,w/2+.02,.01,H,.006,None,1,.009,tex)
    xm=w/2+.05 if hojas>1 else w-q-.07
    p.disco(xm,h*.43,.03,.0,tira,br=.8);p.disco(xm,h*.43,.017,.026,tira,br=.9);p.rect(xm-.012,xm+.012,h*.43-.11,h*.43-.055,.0,tira,br=.7,b=.003)
    if hojas>1:p.disco(w/2-.14,h*.62,.045,.0,tira,b=.012,ri=.026,br=.8);p.disco(w/2-.14,h*.66,.018,.004,tira,br=.8)
    if mir:p.disco(w/2,h*.64,.012,.0,'#c9ced0',br=1)
    p.rect(q,w-q,0,.09,.004,None,1,.006,tex);return p
def moderna(w,h,px,tex=ROBLE,n=5,vid=True):
    p=Pieza(w,h,px,'#1a1512');q=.06;cerco(p,0,w,-.1,h,.01,q,None,1,tex,.006);p.rect(q+.003,w-q-.003,.01,h-q-.003,-.004,None,1,.004,tex)
    for i in range(n):y=.3+(h-.6)*i/(n-1);p.rect(q+.06,w-q-.06,y-.006,y+.006,-.014,'#b9bdbf' if n<6 else '#1b1510',b=.002,br=.5)
    if vid:interior(p,w*.62,w*.78,.45,h-.45,0,-.016);cerco(p,w*.62-.015,w*.78+.015,.435,h-.435,.002,.018,'#b9bdbf',b=.005)
    p.trazo([(w-q-.1,h*.34),(w-q-.1,h*.62)],.028,.03,'#c3c7c9',br=.9);return p
def cancela(w,h,px,ar=True):
    """Cancela de hierro negra con cristal detrás, de las de zaguán."""
    p=Pieza(w,h,px,'#0e1113',-.06);interior(p,0,w,0,h,0,-.06);J,I=p.caja(0,w,0,h);X,Y=np.meshgrid(p.x[I]/w,p.y[J]/h);p.A[J,I]*=.8;p.A[J,I]+=hexa('#8a7c64')*(np.exp(-((X-.5)**2/.1+(Y-.3)**2/.12))*.28)[...,None]
    N='#15171a';q=.05;cerco(p,0,w,-.1,h,.0,q,N,b=.008);ya=h*.8 if ar else h-q
    if ar:p.rect(0,w,ya-.02,ya+.025,.0,N,b=.008);n=int(w/.11);[p.trazo([(w*i/n,ya),(w*i/n,h)],.016,-.01,N) for i in range(1,n)]
    for x in(w/2-.03,w/2+.03):p.rect(x-.018,x+.018,0,ya,.002,N,b=.006)
    for lado in(0,1):
        x0,x1=(q,w/2-.05) if lado==0 else(w/2+.05,w-q);n=max(3,int(round((x1-x0)/.095)))
        for i in range(1,n):x=x0+(x1-x0)*i/n;p.trazo([(x,.62),(x,ya)],.015,-.008,N)
        for y in(.62,ya-.14,1.25):p.rect(x0,x1,y-.011,y+.011,-.002,N,b=.005)
        for i in range(n):  # cenefa de eses entre las dos barras altas y a media altura
            x=x0+(x1-x0)*(i+.5)/n
            for y0 in(ya-.07,):p.disco(x,y0,.036,-.01,N,b=.008,ri=.022)
        p.rect(x0,x1,.06,.6,-.012,N,b=.01);p.rect(x0+.04,x1-.04,.11,.55,-.02,'#1d2023',b=.006);p.disco((x0+x1)/2,.33,.1,-.018,N,b=.02,ri=.05)
    p.rect(w/2+.02,w/2+.05,1.0,1.16,.012,'#9a7f42',b=.004,br=.7);return p
def aluminio(w,h,px,col=AL):
    p=Pieza(w,h,px,'#222');q=.05;cerco(p,0,w,-.1,h,.004,q,col);p.rect(q,w-q,.01,h-q,-.006,col,b=.004);
    for y0,y1 in((.95,h-q-.07),):interior(p,q+.08,w-q-.08,y0,y1,1,-.02);cerco(p,q+.07,w-q-.07,y0-.01,y1+.01,-.001,.02,col,b=.004)
    J,I=p.caja(q+.08,w-q-.08,.95,h-q-.07);p.A[J,I]=p.A[J,I]*.3+hexa('#aebcc0')*.6
    for y in np.arange(.14,.84,.085):p.rect(q+.07,w-q-.07,y,y+.078,-.003,col,b=.008)
    p.trazo([(w-q-.045,h*.46),(w-q-.045,h*.5)],.02,.02,'#8d9295',br=.7);p.trazo([(w-q-.045,h*.5),(w-q-.14,h*.5)],.018,.024,'#8d9295',br=.7);return p
def chapon(w,h,px):
    p=Pieza(w,h,px,'#222');cerco(p,0,w,-.1,h,.004,.05,None,1);p.rect(.052,w-.052,.01,h-.052,-.004,None,1,.003)
    for y in(h*.2,h*.78):
        for i in range(9):p.rect(.16,w-.16,y+i*.028,y+i*.028+.012,-.012 if i%2 else -.002,None,1,.003)
    p.disco(w-.14,h*.46,.022,.004,'#8b9093',br=.7);return p
def seccional(w,h,px,filas=5,ventanas=False,liso=False):
    p=Pieza(w,h,px,'#202224');H=h/filas
    for i in range(filas):
        y0=i*H;p.rect(.0,w,y0+.003,y0+H-.003,.0,None,1,.006)
        if liso:p.rect(.0,w,y0+H*.5-.004,y0+H*.5+.004,-.006,None,1,.003);continue
        n=max(3,int(round(w/.62)))
        for k in range(n):a=w/n;x0=a*k+.07;x1=a*(k+1)-.07;p.rect(x0,x1,y0+.085,y0+H-.085,-.006,None,1,.003);p.rect(x0+.02,x1-.02,y0+.105,y0+H-.105,.001,None,1,.012)
    p.rect(w/2-.07,w/2+.07,.93,.965,.014,'#3a3d3f',b=.005,br=.5);return p
def lamas(w,h,px,puertecilla=True,paso=.1):
    p=Pieza(w,h,px,'#202224')
    for i in range(int(w/paso)+1):p.rect(i*paso+.002,(i+1)*paso-.002,0,h,.0,None,1,.009)
    for y in(.0,h-.05):p.rect(0,w,y,y+.05,.006,None,1,.005)
    if puertecilla:x0=w*.5+.12;x1=min(w-.1,x0+.82);cerco(p,x0,x1,.06,2.04,.008,.035,None,1,b=.005);p.disco(x1-.09,1.02,.02,.012,'#8b9093',br=.8)
    else:p.rect(w/2-.015,w/2+.015,0,h,.008,None,1,.006)
    p.rect(w*.5-.16,w*.5-.03,1.0,1.03,.016,'#3a3d3f',b=.005,br=.5);return p
def persiana(w,h,px,paso=.05,col=None,micro=False,t=1):
    p=Pieza(w,h,px,'#15171a');y=0
    while y<h:
        J,I=p.caja(0,w,y,min(h,y+paso));u=(p.y[J]-y)/paso;pf=np.sin(np.clip(u/.86,0,1)*np.pi)**.55*.011;pf[u>.86]=-.006;p.Z[J,I]=pf[:,None];p.A[J,I]=NEU if col is None else hexa(col);p.T[J,I]=t;p.M[J,I]=1
        if micro:
            for x in np.arange(.03,w,.05):JJ,II=p.caja(x,x+.028,y+paso*.34,y+paso*.52);p.A[JJ,II]=.01;p.Z[JJ,II]-=.004
        y+=paso
    p.bri[:]=.12;return p
def enrollable(w,h,px):
    p=persiana(w,h,px,.085);p.rect(0,w,0,.09,.018,None,1,.01);p.rect(w/2-.05,w/2+.05,.03,.07,.03,'#2a2c2d',b=.004);return p
def porton(w,h,px):
    p=Pieza(w,h,px,'#1a1512');n=int(round(w/.16))
    for i in range(n):p.rect(w/n*i+.0015,w/n*(i+1)-.0015,0,h,.0,None,1,.006,TABLA)
    p.rect(w/2-.006,w/2+.006,0,h,-.02,'#0c0a08',b=.001)
    for y in(.35,h-.4):
        for(a,b) in((.03,w/2-.06),(w/2+.06,w-.03)):p.rect(a,b,y-.03,y+.03,.006,'#1c1d1f',b=.004);[p.disco(x,y,.013,.01,'#2a2c2e',br=.4) for x in np.arange(a+.06,b,.16)]
    p.rect(w/2+.05,w/2+.09,1.0,1.18,.006,'#1c1d1f',b=.004);return p
def reja(w,h,px,ado=1,paso=.115):
    """Reja de forja, con su cenefa de volutas. Fuera de las barras es transparente."""
    p=Pieza(w,h,px,'#15171a',-.05);N='#1a1c1f';n=int(round((w-.04)/paso))
    for i in range(n+1):x=.02+(w-.04)*i/n;p.trazo([(x,.0),(x,h)],.016 if i not in(0,n) else .02,0,N)
    for y in(.05,h-.05,*((.05+(h-.1)*.5,) if ado<2 else ()),*((.2,h-.2) if ado else ())):p.rect(0,w,y-.011,y+.011,.006,N,b=.005)
    if ado:
        for y in(.125,h-.125):
            for i in range(n):p.disco(.02+(w-.04)*(i+.5)/n,y,.05,-.002,N,b=.007,ri=.036)
    if ado==2:
        for i in range(n):
            x=.02+(w-.04)*(i+.5)/n
            if i%2==0:p.disco(x,h*.5,.05,-.002,N,b=.007,ri=.036)
        for y in(h*.5-.075,h*.5+.075):p.rect(0,w,y-.008,y+.008,.005,N,b=.004)
    return p
def baranda(w,h,px,ado=True,paso=.1):
    p=Pieza(w,h,px,'#15171a',-.05);N='#1a1c1f';n=int(round(w/paso))
    for i in range(n):
        x=w*(i+.5)/n;p.trazo([(x,.05),(x,h-.03)],.015,0,N)
        if ado:p.disco(x,h*.5,.024,-.004,N,b=.01);p.disco(w*i/n+w/n,h-.12,.042,-.002,N,b=.007,ri=.029);p.disco(w*i/n,h-.12,.042,-.002,N,b=.007,ri=.029)
    for y,g in((.06,.022),(h-.02,.036),*(((h-.18),.016),) ):p.rect(0,w,y-g/2,y+g/2,.007,N,b=g*.4)
    return p
def balaustrada(w,h,px):
    p=Pieza(w,h,px,'#f1ebdc',-.09);n=int(round(w/.2))
    for i in range(n):
        x=w*(i+.5)/n;J,I=p.caja(x-.075,x+.075,.1,h-.11);u=(p.y[J]-.1)/(h-.21);r=.03+.034*np.exp(-((u-.3)/.17)**2)+.02*np.exp(-((u-.95)/.06)**2)+.024*np.exp(-((u-.02)/.06)**2)+.008*np.exp(-((u-.68)/.05)**2);X=p.x[I]-x;d=np.abs(X)[None,:]/r[:,None];m=d<1;p.Z[J,I]=np.where(m,np.sqrt(np.clip(1-d*d,0,None))*r[:,None]-.02,p.Z[J,I]);p.M[J,I]=np.where(m,1,p.M[J,I]);p.A[J,I]=np.where(m[...,None],NEU,p.A[J,I]);p.T[J,I]=np.where(m,1,p.T[J,I])
    p.rect(0,w,0,.1,.0,None,1,.012);p.rect(0,w,h-.11,h,.02,None,1,.02);return p
def aire(px):
    w,h=.84,.58;p=Pieza(w,h,px,'#dfe0db');p.rect(0,w,0,h,.0,'#e2e3de',b=.018);p.rect(.025,.56,.03,h-.03,-.012,'#c9ccc7',b=.008);cx,cy=.292,h/2;p.disco(cx,cy,.235,-.03,'#23272a',b=.004)
    for k in range(5):a=k*1.2566+.3;p.trazo([(cx+.05*math.cos(a),cy+.05*math.sin(a)),(cx+.2*math.cos(a+.5),cy+.2*math.sin(a+.5))],.06,-.034,'#3c4246')
    for r in np.arange(.045,.24,.021):p.disco(cx,cy,r+.003,-.012,'#d3d5d0',b=.003,ri=r-.002)
    for k in range(4):a=k*math.pi/4;p.trazo([(cx-.235*math.cos(a),cy-.235*math.sin(a)),(cx+.235*math.cos(a),cy+.235*math.sin(a))],.008,-.008,'#d3d5d0')
    p.disco(cx,cy,.034,-.006,'#d9dbd6',b=.01)
    for y in np.arange(.1,h-.08,.03):p.rect(.6,w-.04,y,y+.01,-.01,'#a9aca7',b=.002)
    p.mancha((1-.16*np.clip(1-p.y/.2,0,1)**2)[:,None]*np.ones((1,p.W)));return p
def armario(px,w=.52,h=.66,rej=False):
    p=Pieza(w,h,px,'#b9b6ab');p.rect(0,w,0,h,.0,'#c4c2b8',b=.008);p.rect(.025,w-.025,.025,h-.025,.006,'#cfccc2',b=.006);p.disco(w-.07,h*.5,.016,.01,'#55585a',b=.006)
    if rej:[p.rect(.1,w-.1,y,y+.008,-.006,'#7e7c74',b=.002) for y in(.1,.125,.15,h-.15,h-.125,h-.1)]
    else:p.rect(w*.3,w*.7,h*.62,h*.82,.007,'#e8c63a',b=.001);p.trazo([(w*.5,h*.79),(w*.44,h*.72),(w*.55,h*.72),(w*.49,h*.65)],.008,.008,'#1a1a1a')
    return p
def rejilla(px):
    p=Pieza(.3,.3,px,'#8a8d8c');p.rect(0,.3,0,.3,.0,'#c9ccca',b=.006);[p.rect(.03,.27,y,y+.014,-.014 if i%2 else .0,'#9a9d9b',b=.004) for i,y in enumerate(np.arange(.03,.26,.016))];return p
def escaparate(w,h,px,sem):
    """Luna de tienda con su género detrás, que no se distingue."""
    q=np.random.RandomState(sem);p=Pieza(w,h,px,'#222');interior(p,0,w,0,h,0,-.05);J,I=p.caja(0,w,0,h);X,Y=np.meshgrid(p.x[I],p.y[J]);a=p.A[J,I];a[:]=hexa('#2c2a27')*(1.2-.5*Y/h)[...,None]+hexa('#c9b48c')*(np.exp(-((Y-h)/.5)**2)*.35)[...,None]
    for y in(.35,.8,1.25,1.65):
        if y>h-.4:break
        m=(Y>y-.03)&(Y<y);a[m]=hexa('#a89c88');x=.1
        while x<w-.15:
            b,c=.06+q.rand()*.16,.1+q.rand()*.26
            if q.rand()<.8:m=(X>x)&(X<x+b)&(Y>y)&(Y<y+c);k=q.rand();a[m]=lin(np.array([.62,.56,.46])+(q.rand(3)-.5)*.26)*(.25+.5*k)
            x+=b+.02+q.rand()*.05
    p.A[J,I]=gaussian_filter(a,(p.k*.012,p.k*.012,0));cerco(p,0,w,0,h,.0,.05,'#c6cacb',b=.006);[p.rect(w*u-.022,w*u+.022,0,h,.0,'#c6cacb',b=.006) for u in((.5,) if w<2.4 else(.33,.67))];return p
def puertabar(w,h,px,t=0):
    p=Pieza(w,h,px,'#222');cerco(p,0,w,-.1,h,.006,.06,None,1,ROBLE);a=(w-.12)/2
    for i in range(2):x0=.06+a*i;hoja(p,x0+.002,x0+a-.002,.02,h-.06,-.01,.09,None,0,1,ROBLE,(('h',.3),));p.rect(x0+.07,x0+a-.07,.1,h*.3-.02,-.014,None,1,.01,ROBLE);p.trazo([(x0+(a-.045 if i==0 else .045),h*.38),(x0+(a-.045 if i==0 else .045),h*.55)],.024,.03,'#c3b27a',br=.8)
    return p
P=[]
def pon(n,p,alfa=False,ao=1.):P.append((n,p,alfa,ao))
g,m,c,f=190,170,120,150
for i,(a,b) in enumerate(((1,1),(2,2),(0,4),(3,3))):pon('val%d'%i,corredera(1.3,1.35,g,AL,a,b))
for i,(a,b) in enumerate(((2,2),(1,1),(0,5))):pon('vma%d'%i,abatible(1.15,1.5,g,1,(a,b)))
for i,a in enumerate((1,0)):
    q=Pieza(.7,1.15,g,'#222');cerco(q,0,.7,0,1.15,0,.045,AL);hoja(q,.045,.655,.045,1.105,-.012,.05,AL,a);pon('ves%d'%i,q)
q=Pieza(.6,.6,g,'#222');cerco(q,0,.6,0,.6,0,.04,AL);hoja(q,.04,.56,.04,.56,-.012,.045,AL,0);J,I=q.caja(.09,.51,.09,.51);q.A[J,I]=hexa('#9fb0b4')*.8;pon('vba0',q)
for i,(a,b) in enumerate(((1,1),(2,2),(4,0))):pon('pal%d'%i,corredera(1.25,2.15,m,AL,a,b))
for i,(a,b) in enumerate(((2,2),(1,1))):pon('pma%d'%i,abatible(1.15,2.2,m,1,(a,b),pal=(('h',.5),('h',.75)),bajo=.62))
pon('pte0',corredera(2.4,2.1,130,AL,2,1,4))
pon('pers',persiana(1,1,160))
pon('dca0',puerta(1.25,2.4,g,2,((.33,1),(.19,1),(.48,1))));pon('dca1',puerta(1.25,2.5,g,2,((.26,1),(.26,1),(.24,1),(.24,1)),arr=.0));pon('dca2',puerta(1.0,2.25,g,1,((.34,2),(.14,1),(.52,2)),mir=True));pon('dca3',puerta(1.25,2.75,m,2,((.3,1),(.5,1),(.2,1)),arr=.42))
pon('dmo0',moderna(.95,2.15,m));pon('dmo1',moderna(.95,2.15,m,ROBLE,9,False))
pon('can0',cancela(1.3,2.5,g));pon('can1',cancela(1.1,2.3,g,False))
pon('dal0',aluminio(.95,2.15,m));pon('dch0',chapon(.95,2.1,130))
pon('gse0',seccional(2.8,2.4,c));pon('gse1',seccional(2.8,2.4,c,5,False,True));pon('gla0',lamas(2.8,2.4,c));pon('gla1',lamas(2.8,2.5,c,False,.14));pon('gen0',enrollable(2.8,2.5,c));pon('gma0',porton(2.8,2.6,c))
pon('esc0',escaparate(2.2,2.2,c,3));pon('esc1',escaparate(2.8,2.2,c,9));pon('bar0',puertabar(1.5,2.4,m))
pon('rej0',reja(1.3,1.6,f,1),True,.5);pon('rej1',reja(1.1,1.4,f,0),True,.5);pon('rej2',reja(1.4,2.0,f,2),True,.5);pon('brn0',baranda(1.2,1.0,f),True,.5);pon('brn1',baranda(1.2,1.0,f,False,.11),True,.5);pon('blt0',balaustrada(1.2,.62,f),True,.6)
pon('air0',aire(f));pon('arm0',armario(f));pon('arm1',armario(f,.42,.52,True));pon('rjl0',rejilla(f))
# ---------- atlas ----------
W=2048;sep=6;ord_=sorted(range(len(P)),key=lambda i:-P[i][1].H);x=sep;y=sep;al=0;pos={}
for i in ord_:
    q=P[i][1];w,h=q.W//SS,q.H//SS
    if x+w+sep>W:x=sep;y+=al+2*sep;al=0
    pos[i]=(x,y);x+=w+2*sep;al=max(al,h)
H=y+al+sep;H=int(math.ceil(H/4)*4);print('atlas',W,H,'piezas',len(P))
C=np.zeros((H,W,4),np.float32);N=np.zeros((H,W,4),np.float32);N[...,:2]=.5;N[...,3]=1;tab=[]
for i,(n,q,alfa,ao) in enumerate(P):
    A,no,T,G,M,B=q.acaba(ao,alfa);x,y=pos[i];h,w=A.shape[:2];e=sep-1;pad=lambda a,mo='edge':np.pad(a,((e,e),(e,e))+((0,0),)*(a.ndim-2),mo)
    col=srgb(np.clip(A,0,1));C[y-e:y+h+e,x-e:x+w+e,:3]=pad(col)
    if alfa:
        C[y-e:y+h+e,x-e:x+w+e,3]=pad(M,'constant')
        # el color de lo transparente, el de la barra más cercana: si no, los bordes salen con cerco
        t=C[y-e:y+h+e,x-e:x+w+e];ix=distance_transform_edt(t[...,3]<.5,return_distances=False,return_indices=True);t[...,:3]=t[...,:3][tuple(ix)]
    else:C[y-e:y+h+e,x-e:x+w+e,3]=pad(1-G*.9)  # en las macizas, el canal alfa dice dónde hay cristal
    nn=np.stack([no[...,0]*.5+.5,no[...,1]*.5+.5,T],2);N[y-e:y+h+e,x-e:x+w+e,:3]=pad(nn);N[y-e:y+h+e,x-e:x+w+e,3]=1
    tab.append((n,round(x/W,5),round(1-(y+h)/H,5),round(w/W,5),round(h/H,5),q.w,q.h))
Image.fromarray((np.clip(C,0,1)*255+.5).astype(np.uint8),'RGBA').save(OUT+'/piezas.webp',quality=88,method=6,exact=True,alpha_quality=92)
Image.fromarray((np.clip(N[...,:3],0,1)*255+.5).astype(np.uint8)).save(OUT+'/piezas-relieve.webp',quality=86,method=6)
open(OUT+'/../js/piezas-fachada.js','w').write('// Generado por fuente/piezas_fachada.py. Sitio de cada pieza en el atlas: [nombre, u, v, ancho, alto, metros de ancho, metros de alto].\nexport const PZ='+json.dumps(tab,separators=(',',':'))+';\n')
Image.fromarray((np.clip(C[...,:3],0,1)*255).astype(np.uint8)).save('/tmp/w/pz.png');import os;print([os.path.getsize(OUT+'/'+f)//1024 for f in('piezas.webp','piezas-relieve.webp')],'KB')
