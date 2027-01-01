"""Dieciséis materiales de pared y cubierta en una sola tira por capas: color con la media neutra (el tono lo pone cada casa) y relieve.
Uso: python3 fuente/materiales.py CARPETA_TEXTURAS texturas   -> muros.webp y muros-relieve.webp (512 x 8192)
Fotografías de Poly Haven (CC0). Los dos azulejos son dibujo propio."""
import numpy as np,sys
from PIL import Image
from scipy.ndimage import gaussian_filter
TX,OUT=sys.argv[1],sys.argv[2];N=512
lin=lambda v:np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4);srgb=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.clip(v,0,None)**(1/2.4)-.055)
L=lambda f:np.asarray(Image.open(f'{TX}/{f}.jpg').convert('RGB')).astype(np.float32)/255
def red(a,n=N):k=a.shape[0]//n;return a.reshape(n,k,n,k,-1).mean((1,3))
def foto(n,con=1.,ao=.8,sat=1.,rot=0,plano=.6):
    """con: contraste. plano: cuánto se quita de las manchas grandes, para que no se note la repetición."""
    a=lin(L(n+'_diff'));m=L(n+'_arm');a=a*m[...,:1]**ao;a=red(a);g=np.stack([gaussian_filter(a[...,i],N/5,mode='wrap') for i in range(3)],2);a=a/(g**plano*(a.mean((0,1))**(1-plano)));l=a.mean(2,keepdims=True);a=l+(a-l)*sat;a=np.clip(a,.02,6)**con;a/=a.mean((0,1));nn=red(L(n+'_nor_gl'))[...,:2];b=red(m)[...,1]
    if rot:a=np.rot90(a,rot);nn=np.rot90(nn,rot);b=np.rot90(b,rot);x,y=nn[...,0].copy(),nn[...,1].copy();nn=np.stack([1-y,x],2) if rot==1 else nn
    return a*.214,nn,1-b
def azulejo(n,col,junta,rng,bisel=.02,pinta=None):
    Y,X=np.mgrid[0:N*2,0:N*2]/(N*2)*n;i,j=X.astype(int),Y.astype(int);u,v=X-i,Y-j;d=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v));r=np.random.RandomState(rng);to=(1+(r.rand(n,n)-.5)*.16)[j,i];h=np.clip((d-.012)/bisel,0,1)**.5;c=np.ones(X.shape+(3,))*np.array(col)*to[...,None]
    if pinta:c=pinta(u,v,i,j,c)
    c=np.where((d<.014)[...,None],np.array(junta),c);hh=h*.02+gaussian_filter(r.rand(N*2,N*2),30,mode='wrap')*.02;gy,gx=np.gradient(hh*60);no=np.stack([-gx,gy],2)*.5+.5;f=lambda a:a.reshape(N,2,N,2,-1).mean((1,3));return f(c),np.clip(f(no),0,1),f(np.where(d<.014,.1,.9))[...,0]
def sev(u,v,i,j,c):
    """Azulejo de lacería propio: estrella de ocho puntas azul sobre blanco, con ocre y verde en las esquinas."""
    H=lambda h:lin(np.array([int(h[k:k+2],16) for k in(1,3,5)])/255.);x,y=u-.5,v-.5;a=np.maximum(abs(x),abs(y));b=(abs(x)+abs(y))/2**.5;c=np.ones_like(c)*H('#eee9db');st=(a<.3)|(b<.3);c[st]=H('#234f93');c[(a<.215)|(b<.215)]=H('#eee9db');c[((a<.165)|(b<.165))]=H('#c98a2b');c[(a<.11)&(b<.11)]=H('#234f93');q=np.hypot(abs(x)-.5,abs(y)-.5);c[q<.25]=H('#2f7350');c[q<.17]=H('#eee9db');c[q<.11]=H('#c98a2b');g=np.minimum(abs(x),abs(y));c[(g<.022)&(a>.3)&(b>.3)&(q>.25)]=H('#234f93');return c
def ladrillo(nx=7,ny=28,rng=9):
    """Ladrillo visto a soga, 25 x 6 cm con su llaga: el de las fotografías salía demasiado basto para una fachada."""
    K=N*2;Y,X=np.mgrid[0:K,0:K]/K;r=np.random.RandomState(rng);j=(Y*ny).astype(int);x=X*nx+(j%2)*.5;i=x.astype(int)%nx;u,v=x%1,(Y*ny)%1;w=gaussian_filter(r.rand(K,K),3,mode='wrap')-.5;du=np.minimum(u,1-u)*250+w*9;dv=np.minimum(v,1-v)*62.5+w*9;d=np.minimum(du,dv);m=d<5.4
    f1=gaussian_filter(r.rand(K,K),1.1,mode='wrap')-.5;f2=gaussian_filter(r.rand(K,K),(2,9),mode='wrap')-.5;to=1+(r.rand(ny,nx)-.5)[j,i]*.34;hu=(r.rand(ny,nx)-.5)[j,i];c=to[...,None]*np.stack([1+hu*.10,1+hu*.02,1-hu*.14],2)*(1+f1[...,None]*.9+f2[...,None]*1.6);c*=np.clip(.72+(d-4)/14,.72,1)[...,None]
    c=np.where(m[...,None],np.array([1.62,1.78,1.95])*(.86+f1[...,None]*.9),c);h=np.clip((d-4.5)/5,0,1)*.06+f1*.03+f2*.03;gy,gx=np.gradient(h*45);no=np.stack([-gx,gy],2)*.5+.5;q=lambda a:a.reshape(N,2,N,2,-1).mean((1,3));c=q(c);return c/c.mean((0,1))*.214,np.clip(q(no),0,1),q(np.where(m,.05,.25))[...,0]
M=[foto('painted_plaster_wall',1.3,.5,.3,plano=.3),foto('patterned_clay_plaster',1.6,.8,.3),foto('granular_concrete',1.5,1,.3),ladrillo(),foto('large_red_bricks',.9,1,.9),foto('coral_stone_wall',1,1,.7),foto('granite_tile_03',1.1,1,.5),foto('marble_01',1.1,1,.9,plano=.3),
 azulejo(10,(.214,)*3,(.15,.145,.135),3),azulejo(8,(1,1,1),(.34,.32,.28),5,pinta=sev),foto('concrete_wall_008',1.5,1,.3),foto('damaged_plaster',1,1,1),foto('box_profile_metal_sheet',1.2,1,0),foto('clay_roof_tiles_02',.75,1,.7),foto('brown_floor_tiles',.9,1,.8),foto('brown_planks_03',.9,1,.4)]
C=np.concatenate([m[0] for m in M]);R=np.concatenate([np.concatenate([m[1],np.broadcast_to(np.asarray(m[2])[...,None],(N,N,1))],2) for m in M])
Image.fromarray((np.clip(srgb(C),0,1)*255+.5).astype(np.uint8)).save(OUT+'/muros.webp',quality=84,method=6);Image.fromarray((np.clip(R,0,1)*255+.5).astype(np.uint8)).save(OUT+'/muros-relieve.webp',quality=82,method=6)
W=Image.new('RGB',(4*300,4*300))
for i,m in enumerate(M):W.paste(Image.fromarray((np.clip(srgb(m[0]),0,1)*255).astype(np.uint8)).resize((298,298)),(i%4*300,i//4*300))
W.save('/tmp/w/mu.jpg',quality=85);import os;print([os.path.getsize(OUT+'/'+f)//1024 for f in('muros.webp','muros-relieve.webp')],'KB')
