"""Los cinco personajes de la presentación y del podio. Uso: python3 fuente/pilotos-blender.py CARPETA [quién…] ; node fuente/pilotos.mjs CARPETA
Cada prenda y cada parte del cuerpo es un volumen suave (una función de distancia) que se convierte en malla; Blender la aligera y hornea la sombra de los rincones.
Inventados: salen de pelo, barba y ropa, como los de antes. Ni nombres, ni fotos, ni parecidos.
Ejes del juego: y arriba, mira hacia +z, el suelo en 0. La pierna gira en (±.095, .8, 0) y el brazo en (±.2, 1.385, 0)."""
import sys,numpy as np,time
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates,gaussian_filter
D=sys.argv[1];QUE=sys.argv[2:]
R0=np.random.RandomState(5);RU=gaussian_filter(R0.rand(32,32,32),.0,mode='wrap')
def ruido(p,e):
    """Ruido suave, de −1 a 1. e: tamaño de la mancha en metros (uno o tres)."""
    q=[(p[i]/(e[i] if np.ndim(e) else e)) for i in range(3)];return map_coordinates(RU,[v%32 for v in q],order=1,mode='grid-wrap')*2-1
# ---- volúmenes ----
V=lambda *a:np.array(a,'f4')
def eli(p,c,r,giro=0):
    x,y,z=p[0]-c[0],p[1]-c[1],p[2]-c[2]
    if giro:s,k=np.sin(giro),np.cos(giro);x,y=x*k-y*s,x*s+y*k
    a=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2);b=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2);return a*(a-1)/np.maximum(b,1e-6)
def cap(p,a,b,ra,rb=None):
    rb=ra if rb is None else rb;d=[b[i]-a[i] for i in range(3)];l=sum(v*v for v in d);h=np.clip(sum((p[i]-a[i])*d[i] for i in range(3))/max(l,1e-9),0,1);return np.sqrt(sum((p[i]-a[i]-d[i]*h)**2 for i in range(3)))-(ra+(rb-ra)*h)
def caja(p,c,m,r=.01):
    q=[np.abs(p[i]-c[i])-(m[i]-r) for i in range(3)];return np.sqrt(sum(np.maximum(v,0)**2 for v in q))+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-r
def une(k,*l):
    a=l[0]
    for b in l[1:]:h=np.maximum(k-np.abs(a-b),0)/k;a=np.minimum(a,b)-h*h*k*.25
    return a
def quita(a,b,k=.008):h=np.maximum(k-np.abs(a+b),0)/k;return np.maximum(a,-b)+h*h*k*.25
corta=lambda *l:np.maximum.reduce(l)
par=lambda f:(f(1),f(-1))
# ---- cuerpo ----
def craneo(p):
    c=une(.035,eli(p,(0,1.668,-.014),(.0765,.098,.097)),eli(p,(0,1.607,.028),(.058,.080,.066)),eli(p,(0,1.548,.058),(.027,.020,.024)),*par(lambda s:eli(p,(s*.044,1.573,.016),(.021,.031,.032))),*par(lambda s:eli(p,(s*.040,1.612,.056),(.027,.027,.027))))
    return c
def cara(p):
    c=une(.014,craneo(p),cap(p,(-.033,1.663,.080),(.033,1.663,.080),.0115));c=quita(c,une(.004,*par(lambda s:eli(p,(s*.0315,1.645,.097),(.0195,.0115,.0165)))),.014)
    c=une(.010,c,cap(p,(0,1.657,.087),(0,1.620,.108),.0062,.0098),*par(lambda s:eli(p,(s*.0100,1.6135,.0995),(.0078,.0068,.0090))));c=quita(c,une(.002,*par(lambda s:eli(p,(s*.0062,1.6085,.104),(.0032,.003,.0048)))),.004)
    # párpados
    for s in(1,-1):
        for a,b in((.0185,.0315),(.0315,.0445)):c=une(.004,c,cap(p,(s*a,1.6500 if a<.02 else 1.6535,.0865 if a<.02 else .0905),(s*b,1.6535 if b<.04 else 1.6485,.0905 if b<.04 else .082),.0034));c=une(.004,c,cap(p,(s*a,1.6395 if a<.02 else 1.6362,.086 if a<.02 else .0895),(s*b,1.6362 if b<.04 else 1.6400,.0895 if b<.04 else .0815),.0028))
    # surco de la boca y barbilla
    c=quita(c,cap(p,(-.021,1.5785,.0905),(.021,1.5785,.0905),.0028),.006)
    for s in(1,-1):o=quita(eli(p,(s*.0795,1.632,-.008),(.0085,.031,.020),s*.14),eli(p,(s*.0885,1.634,-.002),(.0075,.020,.011)),.006);c=une(.006,c,o)
    return c
def cuello(p):return une(.045,cap(p,(0,1.40,-.016),(0,1.565,-.012),.054,.053),*par(lambda s:cap(p,(s*.02,1.50,-.030),(s*.13,1.412,-.022),.030,.032)),*par(lambda s:cap(p,(s*.046,1.575,-.014),(s*.010,1.425,.030),.0095)))
def tronco(p,g=0,panza=0):
    return une(.07,eli(p,(0,1.285,-.002),(.158+g,.165,.104+g)),eli(p,(0,1.03,.006+panza*.5),(.134+g,.175,.096+g+panza)),eli(p,(0,.855,-.004),(.146+g,.105,.104+g)),*par(lambda s:cap(p,(s*.03,1.418,-.012),(s*.160,1.388,-.006),.050+g,.050+g)),*par(lambda s:eli(p,(s*.066,1.315,.064),(.070,.052,.040+g))))
def brazo(p,g=0,hasta=1.):# en su propio eje: el hombro es el origen
    return une(.03,cap(p,(0,0,0),(.012,-.275,-.004),.050+g,.038+g),eli(p,(.010,-.13,.012),(.043+g,.085,.046+g)),cap(p,(.012,-.275,-.004),(.018,-.525,.030),.041+g,.0265+g),eli(p,(.016,-.345,.004),(.040+g,.075,.041+g)))
def mano(p):
    m=une(.016,caja(p,(.020,-.580,.038),(.0155,.042,.037),.014),cap(p,(.018,-.52,.030),(.019,-.56,.034),.025,.026))
    for i,z in enumerate((.065,.046,.027,.010)):
        l=(.072,.082,.078,.060)[i];a=(.021,-.612,z);b=(.017,-.612-l*.55,z+.004);c=(.004,-.612-l,z+.006);m=une(.006,m,cap(p,a,b,.0092,.0085),cap(p,b,c,.0085,.0068))
    return une(.010,m,cap(p,(.016,-.560,.066),(.008,-.598,.092),.0115,.0095),cap(p,(.008,-.598,.092),(.002,-.632,.094),.0095,.0075))
def pierna(p,g=0):# la cadera es el origen
    return une(.05,cap(p,(-.006,.0,0),(0,-.385,.006),.074+g,.050+g),eli(p,(-.002,-.15,.010),(.074+g,.16,.080+g)),cap(p,(0,-.385,.006),(0,-.715,-.012),.050+g,.034+g),eli(p,(0,-.50,-.022),(.049+g,.105,.051+g)))
def pie(p):
    m=une(.025,cap(p,(0,-.70,-.012),(0,-.755,-.016),.035,.036),eli(p,(0,-.768,-.022),(.031,.030,.040)),cap(p,(0,-.752,.010),(.002,-.778,.110),.031,.019),eli(p,(.002,-.782,.112),(.043,.017,.040)))
    for i in range(5):m=une(.006,m,cap(p,(-.030+i*.0155,-.786,.135),(-.032+i*.0165,-.789,.168-abs(i-.6)*.0075),.0105-.0008*i,.0098-.0010*i))
    return np.maximum(m,-.7995-p[1])
def zapato(p,bota=0):
    m=une(.03,cap(p,(0,-.745,-.030),(0,-.765,.10),.043,.037),eli(p,(.002,-.768,.120),(.045,.032,.058)),eli(p,(0,-.755,-.038),(.041,.045,.045)));m=une(.02,m,cap(p,(0,-.70+bota*.03,-.016),(0,-.745,-.018),.046,.045));return np.maximum(m,-.785-p[1])
suela=lambda p:np.maximum(np.maximum(une(.03,eli(p,(.002,-.785,.105),(.052,.09,.078)),eli(p,(0,-.785,-.035),(.046,.09,.056)),cap(p,(0,-.785,-.03),(0,-.785,.10),.045)),p[1]+.772),-.7995-p[1])
pliegue=lambda p,a=.004,e=(.05,.035,.05):a*ruido(p,e)+a*.6*ruido(p,tuple(v*.45 for v in e))
# ---- colores ----
def lin(h):h=h.lstrip('#');return np.array([((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in(int(h[i:i+2],16)/255 for i in(0,2,4))],'f4')
G={# caja de cada zona: desde, hasta, paso
 'cab':((-.115,1.44,-.15),(.115,1.83,.145),.0026),'tor':((-.30,.70,-.22),(.30,1.56,.24),.0052),'bra':((-.085,-.72,-.08),(.085,.08,.13),.0034),'pie':((-.13,-.81,-.13),(.13,.11,.20),.0042)}
def malla(f,z,paso=None):
    a,b,h=G[z];h=paso or h;e=[np.arange(a[i],b[i]+h,h,'f4') for i in range(3)];p=np.meshgrid(*e,indexing='ij');d=f(p).astype('f4')
    if d.min()>0 or d.max()<0:raise SystemExit('volumen vacío')
    v,c,_,_=marching_cubes(np.pad(d,1,constant_values=.05),0,spacing=(h,)*3,gradient_direction='descent');v=v-h+np.array(a);return v.astype('f4'),c.astype('i4')
# ---- cabeza ----
TH=lambda p:np.arctan2(np.abs(p[0]),p[2]+.014)
linea=lambda p:np.interp(TH(p),[0,.45,.80,1.12,1.32,1.52,1.72,2.05,np.pi],[1.728,1.730,1.716,1.668,1.640,1.650,1.682,1.598,1.560])
def pelo(p,tipo):
    c=craneo(p);m=(linea(p)-p[1])*.8
    if tipo=='corto':return np.maximum(c-.0105-.0028*ruido(p,(.006,.022,.008))-.0045*np.clip((p[1]-1.70)/.06,0,1),m)
    if tipo=='atras':
        t=np.maximum(c-.0095-.0030*ruido(p,(.0055,.007,.09)),m+.002*ruido(p,.01));return une(.012,t,eli(p,(0,1.700,-.122),(.030,.027,.026)),cap(p,(0,1.69,-.135),(.004,1.575,-.128),.017,.008)-.0025*ruido(p,(.006,.05,.006)))
    if tipo=='tupe':
        t=np.maximum(c-.0085-.0022*ruido(p,(.006,.02,.007)),m);u=une(.03,eli(p,(-.008,1.765,.030),(.064,.030,.070)),eli(p,(.014,1.772,.066),(.046,.024,.030)))-.0052*ruido(p,(.011,.02,.06))-.002*ruido(p,(.005,.01,.03));return une(.02,t,np.maximum(u,(1.722-p[1])))
    r=np.random.RandomState(8);t=np.maximum(c-.016,m);n=0
    for _ in range(4000):
        d=r.normal(size=3);d/=np.linalg.norm(d);q=np.array([0,1.668,-.014])+d*np.array([.0765,.098,.097])*1.0
        if q[1]<np.interp(np.arctan2(abs(q[0]),q[2]+.014),[0,.45,.80,1.12,1.32,1.52,1.72,2.05,np.pi],[1.728,1.730,1.716,1.668,1.640,1.650,1.682,1.598,1.560])+.006:continue
        q=q+d*(.014+r.rand()*.016);ra=.0105+r.rand()*.0065;s=tuple(slice(max(0,int((q[i]-ra*2.2-p[i].min())/HP)),int((q[i]+ra*2.2-p[i].min())/HP)+2) for i in range(3))
        if min(x.stop-x.start for x in s)<=0:continue
        g=[v[s] for v in p];k=np.sqrt(sum((g[i]-q[i])**2 for i in range(3)))-ra-.0018*np.sin(g[1]*520+r.rand()*6);t[s]=une(.005,t[s],k);n+=1
        if n>330:break
    return t
HP=.0030
def zona_barba(p):
    """Negativo donde crece la barba."""
    x=np.abs(p[0]);alto=np.interp(x,[0,.022,.040,.058,.070,.09],[1.571,1.578,1.590,1.610,1.645,1.660]);bi=corta(np.abs(p[1]-1.5955+x*.16)-.0072,x-.034,.06-p[2]);ba=corta(p[1]-alto,1.500-p[1]-(.03-p[2])*.35,-.004-p[2]);return np.minimum(ba,bi)
def boca(p):return np.sqrt((p[0]/.0235)**2+((p[1]-1.5785)/.0083)**2)-1+(p[2]<.07)*9
# ---- quién es quién ----
PIEL,MOR='#cf9a74','#b9835c'
Q={
 'p208':dict(piel=PIEL,pelo='atras',cp='#1d1511',barba=.55,gafas=1),
 '406':dict(piel=PIEL,pelo='corto',cp='#1a1310',barba=.35,bigote=1),
 'caddy':dict(piel='#dcae8e',pelo='tupe',cp='#4a3324',barba=0),
 'expert':dict(piel=MOR,pelo='rizo',cp='#140e0c',barba=.8),
 'berlingo':dict(piel=PIEL,pelo='rizo',cp='#1a1310',barba=1),
}
def piezas(n):
    q=Q[n];piel,cp=lin(q['piel']),lin(q['cp']);L=[]
    def pon(no,z,f,c,tri,paso=None):
        v,t=malla(f,z,paso);col=c(v) if callable(c) else np.tile(lin(c) if isinstance(c,str) else c,(len(v),1));L.append((no,v,t,col.astype('f4'),tri))
    def tez(v):
        """Color de la piel: mejillas y nariz con sangre, labios, sombra de barba y cuenca del ojo."""
        p=v.T;c=np.tile(piel,(len(v),1));ro=np.exp(-((np.abs(p[0])-.040)**2+(p[1]-1.606)**2)/.0005)*(p[2]>.03)*.5+np.exp(-(p[0]**2+(p[1]-1.617)**2+(p[2]-.108)**2)/.0003)*.55+np.exp(-((np.abs(p[0])-.082)**2+(p[1]-1.632)**2)/.0005)*.45;c=c*(1+ro[:,None]*np.array([.06,-.20,-.22]))
        oj=np.exp(-(((np.abs(p[0])-.0315)/.02)**2+((p[1]-1.645)/.012)**2))*(p[2]>.05);c*=(1-.28*oj)[:,None];b=boca(p);la=np.clip(-b*3+.4,0,1)[:,None];c=c*(1-la)+la*piel*np.array([.80,.46,.44]);c*=(1-.55*np.exp(-((p[1]-1.5785)/.0016)**2)*(np.abs(p[0])<.022)*(p[2]>.07))[:,None]
        if q['barba'] or q.get('bigote'):
            k=np.clip(-zona_barba(p)/.006+.3,0,1)*np.clip(b*3,0,1)*(min(1,.30+q['barba']*.5));c=c*(1-k[:,None])+k[:,None]*(cp*1.5+piel*.10)
        k=np.clip((p[1]-linea(p))/.008,0,1)*.8;return c*(1-k[:,None])+k[:,None]*cp
    pon('t','cab',lambda p:np.maximum(une(.012,cara(p),cuello(p)),1.452-p[1]),tez,4200)
    def ceja(s):return lambda p:une(.004,cap(p,(s*.0145,1.6685,.0930),(s*.032,1.6725,.0900),.0040,.0038),cap(p,(s*.032,1.6725,.0900),(s*.048,1.6665,.0775),.0038,.0020))-.0009*ruido(p,(.004,.008,.006))
    G['cej']=((-.056,1.652,.060),(.056,1.684,.106),.0017);pon('t','cej',lambda p:np.minimum(ceja(1)(p),ceja(-1)(p)),cp,160)
    for s in(1,-1):
        u,w=np.meshgrid(np.linspace(0,np.pi,15),np.linspace(0,2*np.pi,19)[:-1],indexing='ij');e=np.c_[(np.sin(u)*np.cos(w)).ravel(),(np.sin(u)*np.sin(w)).ravel(),np.cos(u).ravel()];f=[]
        for i in range(14):
            for j in range(18):a,b=i*18+j,i*18+(j+1)%18;f+=[(a,a+18,b),(b,a+18,b+18)]
        an=np.degrees(np.arccos(np.clip(e[:,2],-1,1)));c=np.where((an<9)[:,None],[.004,.003,.003],np.where((an<27)[:,None],lin('#3a2314'),lin('#e9e4da')));L.append(('t',(e*.0128+np.array([s*.0315,1.6450,.0775])).astype('f4'),np.array(f,'i4')[:,::-1],c.astype('f4'),999))
    global HP;HP=.0030;pon('t','cab',lambda p:pelo(p,q['pelo']),lambda v:cp*(1+.35*ruido(v.T,(.004,.03,.01)))[:,None],3400 if q['pelo']=='rizo' else 1500,.0030)
    if q['barba']>.5:pon('t','cab',lambda p:corta(cara(p)-.0035-.0065*q['barba']*np.clip(-zona_barba(p)/.012,0,1)-.0022*ruido(p,(.005,.009,.005)),zona_barba(p),-(boca(p)*.007-.001)),lambda v:cp*(1+.3*ruido(v.T,.006))[:,None],1300,.0024)
    if q.get('gafas'):
        G['gaf']=((-.088,1.622,-.02),(.088,1.676,.112),.0019);lente=lambda s:(lambda p:caja(p,(s*.0335,1.6475,.0985-abs(0)),(.0285,.0190,.0016),.0015) if 0 else np.maximum(np.abs(eli(p,(0,1.6475,-.030),(.100,.16,.133)))-.0013,np.sqrt(((p[0]-s*.0345)/.0285)**2+((p[1]-1.6475)/.0185)**2)**1-1+(p[2]<.03)*9))
        pon('t','gaf',lambda p:np.minimum(lente(1)(p)*1,lente(-1)(p)),'#08090b',420);pon('t','gaf',lambda p:np.minimum(cap(p,(-.012,1.6545,.1035),(.012,1.6545,.1035),.0021),np.minimum(*par(lambda s:cap(p,(s*.061,1.655,.078),(s*.0815,1.653,.002),.0023)))),'#16181b',160)
    # cuello y tronco
    pelado=n=='berlingo'
    if not pelado:pon('t','tor',lambda p:corta(cuello(p),p[1]-1.462,1.395-p[1]),piel,300,.005)
    abajo=lambda p,y:y-p[1]
    # la camisa va por dentro del pantalón: por debajo de la cintura se mete
    dentro=lambda p:.022*np.clip((.902-p[1])/.016,0,1)
    escote=lambda p,r=.072:eli(p,(0,1.490,.022),(r,.062,r*1.05))
    if n=='p208':
        pon('t','tor',lambda p:corta(une(.02,tronco(p,.008)+pliegue(p,.002),cap(p,(0,1.42,-.014),(0,1.492,-.012),.067,.064)-.0015*np.sin(p[1]*900)),p[1]-1.502,abajo(p,.86)),'#ded3b6',1100)
        pon('t','tor',lambda p:corta(une(.02,tronco(p,.024)+pliegue(p,.0034,(.06,.11,.06)),cap(p,(0,1.43,-.020),(0,1.470,-.022),.085,.080)),p[1]-1.485+np.maximum(0,p[2])*.5,abajo(p,.885),(.050+.10*(1.47-p[1])*(p[1]<1.47)*.45-np.abs(p[0]))*(p[2]>0)-(p[2]<=0)*.02),'#57525a',1700)
        pon('t','tor',lambda p:corta(np.abs(np.abs(p[0])-(.054+.10*(1.47-p[1])*.45))-.004,tronco(p,.030),p[1]-1.43,abajo(p,.885),-p[2]),'#b9bcc2',240)
        M=('#57525a',.014,-.515,'#4a464e');PA=('#15161a','largo','#e8e8e6')
    if n=='406':
        pon('t','tor',lambda p:np.maximum(corta(tronco(p,.013)+pliegue(p,.0036,(.055,.11,.06))+dentro(p),abajo(p,.855)),-escote(p)),'#eeece6',1500);M=('#eeece6',.015,-.215,None);PA=('#a9abb0','largo','#2c4a88')
    if n=='caddy':
        pon('t','tor',lambda p:np.maximum(corta(tronco(p,.013)+pliegue(p,.0034,(.055,.10,.06))+dentro(p),abajo(p,.855)),-escote(p,.060)),lambda v:lin('#6f8279')*(1+.16*ruido(v.T,(.016,.012,.016)))[:,None],1500);pon('t','tor',lambda p:corta(np.abs(cuello(p)-.012)-.005,p[1]-1.458-p[2]*.1,1.418-p[1]+np.maximum(p[2],0)*.25,(.012-np.abs(p[0]))*(p[2]>0)-(p[2]<=0)*.02),'#6f8279',420,.0045)
        pon('t','tor',lambda p:np.minimum(*par(lambda s:corta(np.abs(tronco(p,.020))-.006,np.abs(p[0]-s*(.088+.075*np.clip((1.20-p[1])/.17,0,1)**2*(p[2]>-.02)))-.019,1.00-p[1]))),'#84724b',700);G['moc']=((-.19,.94,-.38),(.19,1.48,-.05),.006);pon('t','moc',lambda p:une(.02,caja(p,(0,1.20,-.195),(.150,.215,.085),.06),caja(p,(0,1.12,-.275),(.110,.10,.035),.03))+pliegue(p,.004),'#8a784f',900);pon('t','moc',lambda p:np.minimum(caja(p,(0,1.225,-.283),(.112,.012,.03),.008),caja(p,(0,1.43,-.14),(.02,.03,.012),.008)),'#4a4029',160)
        M=('#6f8279',.013,-.505,'#62746c');PA=('#4d5d57','largo',None)
    if n=='expert':
        f=lambda p:np.maximum(tronco(p,.014)+pliegue(p,.0036,(.055,.11,.06)),-escote(p,.064))
        for a,b,c in((1.335,2,'#c41f27'),(1.16,1.335,'#efefe9'),(.99,1.16,'#8fcbb0'),(.80,.99,'#2e8a64')):pon('t','tor',lambda p:corta(f(p),p[1]-b,a-p[1]),c,700)
        M=('#c41f27',.017,-.235,'#efefe9');PA=('#c41f27','corto','#1f7f58')
        G['aro']=((-.11,1.56,-.03),(.11,1.61,.03),.0016);pon('t','aro',lambda p:np.minimum(*par(lambda s:np.sqrt((np.sqrt((p[1]-1.583)**2+(p[2]+.006)**2)-.0165)**2+(p[0]-s*.0845)**2)-.0017)),'#c9ced3',260)
    if pelado:
        def cu(v):
            p=v.T;c=np.tile(piel,(len(v),1));k=np.exp(-(((np.abs(p[0])-.078)/.010)**2+((p[1]-1.285)/.009)**2))*(p[2]>0);c=c*(1-k[:,None]*.45*np.array([.6,1,1]));k=np.exp(-((p[0]/.007)**2+((p[1]-1.02)/.009)**2))*(p[2]>0);c*=(1-.6*k)[:,None];k=np.exp(-((p[0]/.045)**2+((p[1]-1.31)/.055)**2))*(p[2]>0)*np.clip(.5+ruido(p,.012),0,1)*.5;return c*(1-k[:,None])+k[:,None]*cp
        pon('t','tor',lambda p:corta(une(.03,tronco(p,0),cuello(p)),p[1]-1.462,abajo(p,.84)),cu,2200);M=(None,0,0,None);PA=('#1f2f58','calzon','#dfe2e6')
    # brazo
    def cb(v):
        c=np.tile(piel,(len(v),1))
        if pelado:p=v.T;k=(ruido(p,(.030,.042,.030))>.10)&(p[1]>-.47)&(p[1]<-.03);c[k]=c[k]*.25+lin('#33484d')*.75
        return c
    c,g,h,pu=M;G['man']=((-.05,-.73,-.02),(.06,-.50,.12),.0030);pon('b','man',lambda p:np.maximum(mano(p),p[1]+.512),lambda v:piel*(1+np.clip((-.655-v[:,1:2])/.05,0,1)*np.array([.05,-.14,-.15])),1100);pon('b','bra',lambda p:corta(brazo(p),-.5135-p[1],*([p[1]-h-.03] if c else [])),cb,2200 if not c else 420)
    if c:
        pon('b','bra',lambda p:corta(brazo(p,g)+pliegue(p,.0036,(.06,.028,.06) if h<-.4 else (.05,.10,.05)),h+(.03 if pu and h<-.4 else 0)-p[1]),c,900)
        if pu:pon('b','bra',lambda p:corta(brazo(p,g-.001 if h<-.4 else g+.0042),h-p[1],p[1]-h-.032),pu,220)
    # cadera y pierna
    c,ti,ra=PA;tela=lambda v:lin(c);hasta={'largo':-.745,'corto':-.33,'calzon':-.13}[ti];gr={'largo':.012,'corto':.026,'calzon':.005}[ti]
    cad=lambda p:une(.05,tronco(p,gr*.75),eli(p,(0,.772,-.002),(.150+gr*.6,.085,.102+gr*.6)),*par(lambda s:cap(p,(s*.090,.815,0),(s*.097,.725,.004),.081+gr,.0795+gr)));pon('t','tor',lambda p:corta(cad(p)+pliegue(p,.003),p[1]-(.905 if ti!='calzon' else .875),(.700 if ti!='calzon' else .690)-p[1]),c,1100)
    if ti!='largo':pon('t','tor',lambda p:corta(cad(p)-.002,np.abs(p[1]-(.895 if ti=='corto' else .868))-.014),c if ti=='corto' else ra,260)
    pon('p','pie',lambda p:corta(pierna(p,gr)+pliegue(p,.0042,(.075,.030,.075) if ti=='largo' else (.05,.12,.05))*np.clip(.35-p[1]*1.2+.8*np.exp(-((p[1]+.40)/.06)**2),0,1.4),hasta-p[1]),c,1500 if ti=='largo' else 800)
    if ra and ti!='calzon':
        for k in((-.020,.0,.020) if n!='expert' else (0,)):pon('p','pie',lambda p:corta(pierna(p,gr+.0022)+pliegue(p,.0042,(.075,.030,.075) if ti=='largo' else (.05,.12,.05))*np.clip(.35-p[1]*1.2+.8*np.exp(-((p[1]+.40)/.06)**2),0,1.4),hasta+.004-p[1],np.abs(p[2]-k)-(.0045 if n!='expert' else .016),.02-p[0]),ra,200)
    if ti!='largo':
        pon('p','pie',lambda p:corta(une(.02,pierna(p),pie(p)),p[1]-hasta-.03),piel,2000)
    elif n=='406':
        pon('p','pie',lambda p:corta(une(.02,pierna(p,.003),une(.03,pie(p),eli(p,(0,-.785,.125),(.040,.020,.045))))-.0025,p[1]+.66),'#5d2a92',900);pon('p','pie',lambda p:np.maximum(suela(p),-.7995-p[1]),'#1f1815',300);pon('p','pie',lambda p:corta(pie(p)-.009,np.abs(p[2]-.088-(p[1]+.77)*.5)-.022,-.775-p[1]),'#3b2d27',260)
    else:
        b=n=='caddy';cz='#20242a' if b else '#131316'
        pon('p','pie',lambda p:corta(une(.02,zapato(p,1 if b else 0),*([cap(p,(0,-.66,-.014),(0,-.74,-.016),.052,.049)] if b else []))-.002*ruido(p,.03),p[1]+(.655 if b else .700)),cz,1000);pon('p','pie',suela,'#3a3128' if b else '#cfcdc8',320)
        if b:
            for i in range(4):pon('p','pie',lambda p:corta(zapato(p,1)-.0035,cap(p,(-.03,-.700-i*.013,.03+i*.022),(.03,-.706-i*.013,.03+i*.022),.0036)),'#d8bd2c',70,.0024)
    if n=='caddy':G['bas']=((-.05,-1.40,.01),(.05,-.50,.12),.0045);pon('c','bas',lambda p:np.minimum(cap(p,(.002,-.56,.052),(.002,-1.375,.060),.0095,.0080),cap(p,(.002,-.58,.052),(.002,-.68,.052),.0150)),'#4a3320',220)
    return L
if __name__=='__main__':
    import bpy
    def obj(v,f,c):
        m=bpy.data.meshes.new('m');m.from_pydata(v.tolist(),[],f.tolist());a=m.color_attributes.new('base','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f4').ravel());m.validate();m.polygons.foreach_set('use_smooth',[True]*len(m.polygons));m.update();o=bpy.data.objects.new('m',m);bpy.context.scene.collection.objects.link(o);return o
    def solo(o):
        for q in bpy.context.selected_objects:q.select_set(False)
        o.select_set(True);bpy.context.view_layer.objects.active=o
    for n in Q:
        if QUE and n not in QUE:continue
        t=time.time();bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=48;S.render.bake.target='VERTEX_COLORS';S.world=bpy.data.worlds.new('w');S.world.light_settings.distance=.16;P=[]
        # en Blender, z arriba: (x, y, z) del juego pasa a (x, −z, y)
        for no,v,f,c,tri in piezas(n):
            w=np.c_[v[:,0],-v[:,2],v[:,1]];o=obj(w,f,c);ori=o.copy();ori.data=o.data.copy();ori.hide_render=True;S.collection.objects.link(ori);solo(o)
            if len(f)>tri:
                # primero se rehacen los triángulos finos del cubo, que si no salen escalones
                d=o.modifiers.new('s','SMOOTH');d.factor=.5;d.iterations=2;bpy.ops.object.modifier_apply(modifier='s');d=o.modifiers.new('d','DECIMATE');d.ratio=tri/len(f);d.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
            P.append((no,o))
        tot=0
        for no in dict.fromkeys(a for a,_ in P):
            for a,o in P:o.hide_render=a!=no
            R=[]
            for a,o in P:
                if a!=no:continue
                m=o.data;x=m.color_attributes.new('ao','FLOAT_COLOR','POINT');m.color_attributes.active_color=x;m.color_attributes.render_color_index=m.color_attributes.find('ao');solo(o);bpy.ops.object.bake(type='AO');ao=np.empty(len(m.vertices)*4,'f4');m.color_attributes['ao'].data.foreach_get('color',ao);ao=np.clip(ao.reshape(-1,4)[:,0]*1.15,.28,1);print('   ',no,len(ao),round(float(ao.mean()),2))
                solo(o);bpy.ops.object.shade_smooth_by_angle(angle=1.1);m=o.data;m.calc_loop_triangles();k=len(m.loop_triangles);tot+=k;vi=np.empty(k*3,'i4');m.loop_triangles.foreach_get('vertices',vi);lo=np.empty(k*3,'i4');m.loop_triangles.foreach_get('loops',lo);cn=np.empty(len(m.loops)*3,'f4');m.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3);co=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',co);co=co.reshape(-1,3);ba=np.empty(len(m.vertices)*4,'f4');m.color_attributes['base'].data.foreach_get('color',ba);ba=ba.reshape(-1,4)[:,:3]
                p,N=co[vi],cn[lo];R.append(np.c_[p[:,0],p[:,2],-p[:,1],N[:,0],N[:,2],-N[:,1],ba[vi]*ao[vi][:,None],np.ones(len(vi),'f4')].astype('f4'))
            np.concatenate(R).tofile(f'{D}/{n}_{no}.bin')
        print(n,tot,'triángulos',round(time.time()-t),'s',flush=True)
