#!/usr/bin/env python3
"""Reduce las texturas fotográficas (CC0) y monta las hojas de los árboles.
Uso: python3 fuente/texturas.py CARPETA_TEXTURAS CARPETA_EZTREE texturas
CARPETA_TEXTURAS: {polyhaven,ambientcg}/NOMBRE/{color,normal_gl}.jpg · CARPETA_EZTREE: src/lib/assets de @dgreenheck/ez-tree"""
import sys,math,random,glob,os
import numpy as np
from PIL import Image,ImageFilter,ImageEnhance
TX,EZ,OUT=sys.argv[1:4];N=512;random.seed(5)
CAPAS=['leafy_grass','Ground003','brown_mud_dry','Rocks011','Ground111','rocky_trail','Grass004','Tiles141','PavingStones070','Asphalt031','Plaster003','Bricks085']
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,1e-9,None)**(1/2.4)-.055)
def abre(n,f):return Image.open(glob.glob(f'{TX}/*/{n}/{f}.jpg')[0]).convert('RGB').resize((N,N),Image.LANCZOS)
A=Image.new('RGB',(N,N*len(CAPAS)));B=Image.new('RGB',(N,N*len(CAPAS)))
for i,n in enumerate(CAPAS):
    c=lin(np.asarray(abre(n,'color'),float)/255);m=c.mean((0,1));c=c/m*.214                     # media neutra: el color lo pone el juego
    # se quitan las manchas grandes, que son lo que delata la repetición
    g=np.asarray(Image.fromarray((np.clip(c.mean(2),0,1)*255).astype('uint8')).resize((8,8),Image.BOX).resize((N,N),Image.BICUBIC),float)/255
    c=c*(1+.6*(.214/np.clip(g,.05,1)-1))[...,None]
    A.paste(Image.fromarray((np.clip(srgb(np.clip(c,0,1)),0,1)*255).astype('uint8')),(0,i*N));B.paste(abre(n,'normal_gl'),(0,i*N))
A.save(OUT+'/suelos.webp',quality=80,method=6);B.save(OUT+'/relieve.webp',quality=82,method=6)
# ---------- Hojas ----------
C=512;AT=Image.new('RGBA',(4*C,3*C),(0,0,0,0))
ra={n:Image.open(f'{EZ}/leaves/{n}_color.png').convert('RGBA') for n in('ash','oak','pine')}
def tinte(im,col,mez,sat=1,bri=1):
    a=np.asarray(im,float)/255;rgb=a[...,:3];l=(rgb@np.array([.3,.59,.11]))[...,None];ml=(l[...,0]*a[...,3]).sum()/max(1,a[...,3].sum())
    t=np.array(col)/255*(l/ml);rgb=np.clip((rgb*(1-mez)+t*mez)*bri,0,1);g=(rgb@np.array([.3,.59,.11]))[...,None];rgb=np.clip(g+(rgb-g)*sat,0,1)
    return Image.fromarray((np.concatenate([rgb,a[...,3:]],2)*255).astype('uint8'))
def ramo(rama,n,esc,col,mez,ancho=1,R=.40,sat=1,claro=.55):
    """Manojo: ramas de foto repartidas desde el centro, las de detrás más oscuras."""
    S=C*2;im=Image.new('RGBA',(S,S),(0,0,0,0))
    for k in range(n):
        t=k/(n-1);a=random.uniform(0,2*math.pi);q=math.sqrt(random.random())*R*S*(1-.25*t);L=int(S*esc*random.uniform(.8,1.2))
        r=rama.resize((int(L*ancho),L),Image.LANCZOS);r=tinte(r,[v*random.uniform(.88,1.12) for v in col],mez,sat,claro+(1.12-claro)*t+random.uniform(-.08,.08))
        r=r.rotate(-math.degrees(a)+90*0+random.uniform(-40,40),expand=True,resample=Image.BICUBIC)  # el tallo hacia el centro
        x=S/2+math.sin(a)*q*.62;y=S/2-math.cos(a)*q*.62;im.alpha_composite(r,(max(0,min(S-r.width,int(x-r.width/2))),max(0,min(S-r.height,int(y-r.height/2))))) if r.width<S and r.height<S else None
    return im.resize((C,C),Image.LANCZOS)
def celda(i,j,im):AT.paste(im,(i*C,j*C))
celda(0,0,ramo(ra['ash'],78,.27,(74,84,46),.62,1.05,.46,.85))         # encina: hoja menuda, verde grisáceo
celda(1,0,ramo(ra['ash'],74,.30,(126,140,104),.80,.72,.46,.7))        # olivo: plateado, hoja estrecha
celda(2,0,ramo(ra['pine'],46,.34,(74,100,48),.45,1,.42,.95))          # pino piñonero
celda(3,0,ramo(ra['ash'],60,.42,(104,122,88),.72,.55,.44,.75))        # eucalipto: hoja larga y colgante
celda(0,2,ramo(ra['oak'],46,.36,(92,116,48),.35,1,.44,.95))           # hoja ancha: plátano de sombra
celda(1,2,ramo(ra['ash'],70,.30,(44,82,30),.55,1.25,.46,1.05))        # naranjo: verde oscuro
# palma: foliolos
def dibuja(f):
    from PIL import ImageDraw
    S=C*2;im=Image.new('RGBA',(S,S),(0,0,0,0));f(ImageDraw.Draw(im),S);return im.resize((C,C),Image.LANCZOS)
def hoja(d,x,y,a,L,w,col):
    p=[];n=7
    for s in(1,-1):
        for k in range(n+1) if s>0 else range(n,-1,-1):
            t=k/n;v=math.sin(math.pi*min(1,t*.92+.04))*w*s;p.append((x+math.cos(a)*L*t-math.sin(a)*v,y+math.sin(a)*L*t+math.cos(a)*v))
    d.polygon(p,fill=col)
def palma(d,S):
    for k in range(96):
        t=k/95;x=S*(.03+.93*t);y=S*(.36+.24*t*t);L=S*(.31*math.sin(math.pi*min(1,.14+t*.93))+.03)
        for s in(1,-1):
            v=random.uniform(.75,1.2);hoja(d,x,y,s*(1.02-.4*t)+random.uniform(-.06,.06),L*random.uniform(.9,1.08),S*.0085,(int(96*v),int(116*v),int(56*v),255))
    for k in range(60):t=k/59;x=S*(.01+.95*t);y=S*(.36+.24*t*t);r=S*.007*(1-.7*t);d.ellipse((x-r,y-r,x+r,y+r),fill=(142,146,84,255))
celda(0,1,dibuja(palma))
def hierba(d,S):
    for k in range(250):
        t=k/249;x=S*random.uniform(.08,.92);L=S*random.uniform(.3,.98)*(.65+.35*math.sin(math.pi*x/S));cu=random.uniform(-.34,.34)+(x/S-.5)*.5;v=.55+.55*t+random.uniform(-.12,.12);c=(196,182,120) if random.random()<.6 else (150,158,88)
        q=[];n=9;w=S*random.uniform(.0035,.0065)
        for s in(1,-1):
            for i in range(n+1) if s>0 else range(n,-1,-1):u=i/n;q.append((x+cu*L*u*u*.8+s*w*(1-u**1.6),S-L*u*(1-.1*abs(cu)*u)))
        d.polygon(q,fill=tuple(int(min(255,a*v)) for a in c)+(255,))
        if random.random()<.32:
            X=x+cu*L*.8;Y=S-L*(1-.1*abs(cu))
            for i in range(7):hoja(d,X-cu*S*.012*i,Y+S*.011*i,-math.pi/2+cu+(.5 if i%2 else -.5),S*.03,S*.004,tuple(int(min(255,a*v*1.08)) for a in(214,196,138))+(255,))
celda(1,1,dibuja(hierba))
def girasol(d,S):
    for k in range(5):
        x=S*(.12+k*.19);y=S*random.uniform(.16,.34);d.line([(x,S),(x+random.uniform(-9,9),y)],fill=(98,122,54,255),width=int(S*.014))
        for q in range(5):hoja(d,x,y+S*(.16+q*.13),(.35 if q%2 else math.pi-.35)+random.uniform(-.2,.2),S*.13,S*.034,(random.randint(82,112),random.randint(118,140),52,255))
        for q in range(26):hoja(d,x,y,q*.2417*1.0+random.uniform(-.06,.06),S*random.uniform(.085,.105),S*.012,(random.randint(222,246),random.randint(166,192),random.randint(18,44),255))
        for r,c in((.044,(74,46,20)),(.034,(52,31,14)),(.018,(88,64,28))):d.ellipse((x-S*r,y-S*r,x+S*r,y+S*r),fill=c+(255,))
celda(2,1,dibuja(girasol))
# cortezas: encina/olivo, pino, eucalipto, lisa
h=C//2
for k,(n,sat,bri) in enumerate((('oak',.55,.95),('pine',.95,1.15),('birch',.4,1.05),('willow',.6,1.1))):
    b=Image.open(f'{EZ}/bark/{n}_color_1k.jpg').convert('RGB');b=b.crop((0,0,b.width//2,b.height//2)) if n!='birch' else b
    b=ImageEnhance.Brightness(ImageEnhance.Color(b.resize((h,h),Image.LANCZOS)).enhance(sat)).enhance(bri);AT.paste(b,(3*C+(k%2)*h,C+(k//2)*h))
# el color de lo transparente se rellena para que los bordes no salgan negros
a=np.asarray(AT,float).copy()
for j in range(3):
    for i in range(4):
        t=a[j*C:(j+1)*C,i*C:(i+1)*C];w=t[...,3:]/255
        if w.sum()<9:continue
        m=(t[...,:3]*w).sum((0,1))/w.sum();im=Image.fromarray(np.concatenate([t[...,:3]*w,t[...,3:]],2).astype('uint8'))
        bl=np.asarray(im.filter(ImageFilter.GaussianBlur(5)),float);wb=np.clip(bl[...,3:]/255,1e-3,1);re=np.where(bl[...,3:]>6,np.clip(bl[...,:3]/wb,0,255),m);t[...,:3]=t[...,:3]*(w>.6)+re*(w<=.6)
Image.fromarray(a.astype('uint8')).save(OUT+'/hojas.webp',quality=82,method=6,exact=True)
for f in('suelos','relieve','hojas'):print(f,os.path.getsize(f'{OUT}/{f}.webp')//1024,'KB')
