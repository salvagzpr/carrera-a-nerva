"""Los vecinos del público y de la calle, con Blender como módulo (pip install bpy). Uso: python3 fuente/gente-blender.py CARPETA [ligero] ; node fuente/gente.mjs CARPETA [ligero]
Cada uno sale de un esqueleto de puntos con grosor al que Blender pone la piel; encima van cabeza, pelo, manos, zapatos, ropa y lo que lleve. Inventados: no se parecen a nadie.
Ejes: x a su izquierda, y hacia atrás, z arriba; mira hacia −y. Colores por pieza; en el cuarto canal, cuánto se mueve (0 quieto, 1 salta)."""
import bpy,bmesh,sys,math,time
import numpy as np
from mathutils import Vector,Matrix
D=sys.argv[1];LI=len(sys.argv)>2 and sys.argv[2]=='ligero'# la del móvil, con menos de la mitad de triángulos
def lin(h):h=h.lstrip('#');return[((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in(int(h[i:i+2],16)/255 for i in(0,2,4))]
PI=math.pi
# postura: codo y muñeca de cada brazo, rodilla y tobillo de cada pierna (izquierda y derecha)
BR=dict(arriba=[(.30,-.02,1.60),(.33,-.08,1.88)],saluda=[(.27,-.03,1.60),(.20,-.10,1.86)],jarra=[(.35,.06,1.20),(.17,-.07,1.02)],palmas=[(.25,-.10,1.18),(.045,-.33,1.27)],movil=[(.21,-.22,1.27),(.06,-.34,1.50)],cruza=[(.25,-.06,1.17),(-.06,-.19,1.22)],cae=[(.235,.03,1.14),(.24,-.05,.89)],delante=[(.22,-.16,1.19),(.20,-.40,1.10)],detras=[(.24,.12,1.16),(.20,.06,.92)],regazo=[(.24,-.04,.80),(.09,-.28,.64)],abanico=[(.24,-.13,.82),(.10,-.24,1.02)],copa=[(.24,-.08,1.16),(.14,-.28,1.28)])
PI_=dict(pie=[(.095,-.01,.50),(.10,.02,.085)],abre=[(.14,-.01,.50),(.19,.02,.085)],paso1=[(.09,-.14,.52),(.09,-.28,.09)],paso2=[(.09,.02,.50),(.09,.27,.13)],sienta=[(.10,-.42,.47),(.10,-.44,.085)])
PELO=dict(negro='#1d1613',castano='#3b2516',rubio='#a87d43',cano='#b9b6b0',gris='#77736e')
PIEL=['#d9a07a','#c98d66','#e2b08c','#b67a55']
# nombre: brazos izq/der, piernas izq/der, sexo, piel, pelo, camisa, pantalón, zapato, y lo demás
V=[
 dict(b=('arriba','arriba'),p=('abre','abre'),s='h',pi=0,pe='negro',ca='#f4f2ec',pa='#2f3e5c',za='#e8e6e0',mu=1),
 dict(b=('arriba','jarra'),p=('pie','abre'),s='m',pi=2,pe='castano',ca='#c8402f',pa='#e9e4d8',za='#8a5a3a',mu=1,largo=1),
 dict(b=('palmas','palmas'),p=('pie','pie'),s='h',pi=1,pe='gris',ca='#7fa3c4',pa='#8d8169',za='#3a2a20',mu=.35,calva=1,panza=1),
 dict(b=('movil','movil'),p=('pie','abre'),s='m',pi=0,pe='negro',ca='#e9b93c',pa='#33445f',za='#f0eee8',mu=.1,largo=1,movil=1),
 dict(b=('cruza','cruza'),p=('abre','pie'),s='h',pi=3,pe='negro',ca='#3c5a46',pa='#4a4f57',za='#22252a',mu=.05,barba=1),
 dict(b=('saluda','cae'),p=('pie','abre'),s='m',pi=1,pe='cano',ca='#5b3f6e',pa='#5b3f6e',za='#2a2220',mu=.35,falda=1,mono=1),
 dict(b=('cae','cae'),p=('paso1','paso2'),s='h',pi=0,pe='castano',ca='#d8d3c4',pa='#3b4a66',za='#5a3b28',mu=0,gorra='#2f4f7a'),
 dict(b=('cae','delante'),p=('paso2','paso1'),s='m',pi=2,pe='rubio',ca='#3f8f8a',pa='#e5ddd0',za='#b08a62',mu=0,largo=1,falda=1,bolsa='#b8452f'),
 dict(b=('regazo','abanico'),p=('sienta','sienta'),s='m',pi=1,pe='cano',ca='#39415c',pa='#39415c',za='#1f1c1c',mu=.04,falda=1,mono=1,silla=1,abanico='#b5322c'),
 dict(b=('regazo','regazo'),p=('sienta','sienta'),s='h',pi=3,pe='cano',ca='#dfe4e6',pa='#5a5346',za='#2c221b',mu=.02,silla=1,campero='#c9b891',calva=1,panza=1),
 dict(b=('arriba','saluda'),p=('abre','pie'),s='h',pi=0,pe='castano',ca='#2f7d4f',pa='#23272e',za='#dcd9d2',mu=1,corto=1),
 dict(b=('detras','copa'),p=('pie','abre'),s='h',pi=2,pe='gris',ca='#a9c0a0',pa='#6b5d4a',za='#33261d',mu=.05,campero='#8d8a80',panza=1),
]
ESC=1.
def nuevo(nom,v,f):
    m=bpy.data.meshes.new(nom);m.from_pydata(v,[],f);m.update();o=bpy.data.objects.new(nom,m);bpy.context.scene.collection.objects.link(o);return o
def prim(f,**k):
    b=bmesh.new();f(b,**k);m=bpy.data.meshes.new('p');b.to_mesh(m);b.free();o=bpy.data.objects.new('p',m);bpy.context.scene.collection.objects.link(o);return o
def bola(r,p,e=(1,1,1),u=12,v=8):
    if LI:u,v=max(4,round(u*.62)),max(3,round(v*.66))
    o=prim(bmesh.ops.create_uvsphere,u_segments=u,v_segments=v,radius=r);o.data.transform(Matrix.Translation(p)@Matrix.Diagonal((*e,1)));return o
def caja(a,b,c,p,rx=0):o=prim(bmesh.ops.create_cube,size=1);o.data.transform(Matrix.Translation(p)@Matrix.Rotation(rx,4,'X')@Matrix.Diagonal((a,b,c,1)));return o
def cono(r1,r2,h,p,n=12,e=(1,1)):
    if LI:n=max(6,round(n*.6))
    o=prim(bmesh.ops.create_cone,cap_ends=True,segments=n,radius1=r1,radius2=r2,depth=h);o.data.transform(Matrix.Translation(p)@Matrix.Diagonal((*e,1,1)));return o
def palo(a,b,r,n=6):
    if LI:n=3
    a,b=Vector(a),Vector(b);d=b-a;o=prim(bmesh.ops.create_cone,cap_ends=True,segments=n,radius1=r,radius2=r,depth=d.length);o.data.transform(Matrix.Translation((a+b)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4());return o
def dist(P,a,b):a,b=np.array(a),np.array(b);d=b-a;t=np.clip(((P-a)@d)/max(d@d,1e-9),0,1);return np.linalg.norm(P-a-t[:,None]*d,axis=1),t
def hornea(o):
    m=o.data;a=m.color_attributes.new('ao','FLOAT_COLOR','POINT');m.color_attributes.active_color=a;[q.select_set(False) for q in bpy.context.selected_objects];o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type='AO');v=np.empty(len(m.vertices)*4,'f4');m.color_attributes['ao'].data.foreach_get('color',v);return v.reshape(-1,4)[:,0]
for n,k in enumerate(V):
    t=time.time();bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=64;S.render.bake.target='VERTEX_COLORS';S.world=bpy.data.worlds.new('w');S.world.light_settings.distance=.35
    muj=k['s']=='m';baja=.43 if k.get('silla') else 0;q=lambda p:(p[0],p[1],p[2]) ;h=.93-baja;ancho=.155 if muj else .18;pz=.045 if k.get('panza') else 0
    J={'ca':(0,0,h),'ci':(0,-pz*.6,h+.17),'pe':(0,-.005,h+.38),'cu':(0,.01,h+.52),'nu':(0,0,h+.60)};R={'ca':(.15,.11) if muj else (.135,.105),'ci':(.115+pz,.09+pz) if muj else (.13+pz,.10+pz),'pe':(.145,.105) if muj else (.165,.115),'cu':(.055,.055),'nu':(.05,.05)};E=[('ca','ci'),('ci','pe'),('pe','cu'),('cu','nu')]
    for s,l,b,p in((1,'i',k['b'][0],k['p'][0]),(-1,'d',k['b'][1],k['p'][1])):
        cb=BR[b];bj=0 if b in('regazo','abanico') else baja;el=[(x*s,y,z-bj) for x,y,z in cb]
        if b=='cruza':el[1]=(el[1][0],el[1][1]-(.03 if s>0 else 0),el[1][2]+(.03 if s>0 else 0))
        J['h'+l]=(ancho*s,0,h+.455);J['o'+l],J['m'+l]=el;R['h'+l]=(.058,.06);R['o'+l]=(.042,.042) if muj else (.047,.047);R['m'+l]=(.029,.03)
        r,w=PI_[p];J['k'+l]=(.088*s,0,h-.05);J['r'+l]=(r[0]*s,r[1],r[2]);J['t'+l]=(w[0]*s,w[1],w[2]);R['k'+l]=(.088,.095);R['r'+l]=(.056,.058);R['t'+l]=(.038,.042);E+=[('pe','h'+l),('h'+l,'o'+l),('o'+l,'m'+l),('ca','k'+l),('k'+l,'r'+l),('r'+l,'t'+l)]
    no=list(J);o=bpy.data.objects.new('c',bpy.data.meshes.new('c'));o.data.from_pydata([J[a] for a in no],[(no.index(a),no.index(b)) for a,b in E],[]);S.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
    o.modifiers.new('s','SKIN');sv=o.data.skin_vertices[0].data
    for i,a in enumerate(no):sv[i].radius=R[a];sv[i].use_root=i==0
    su=o.modifiers.new('u','SUBSURF');su.levels=2;bpy.ops.object.modifier_apply(modifier='s');bpy.ops.object.modifier_apply(modifier='u')
    d=o.modifiers.new('d','DECIMATE');d.ratio=min(1,(230 if LI else 560)/max(1,len(o.data.polygons)*2));bpy.ops.object.modifier_apply(modifier='d')
    piel,cam,pan,zap,pel=lin(PIEL[k['pi']]),lin(k['ca']),lin(k['pa']),lin(k['za']),lin(PELO[k['pe']])
    def ropa(P):
        """Color de cada punto del cuerpo, según el hueso que tenga más cerca: camisa, pantalón o piel."""
        di=np.array([dist(P,J[a],J[b])[0]-min(R[a][0],R[b][0])*.5 for a,b in E]);tt=np.array([dist(P,J[a],J[b])[1] for a,b in E]);e=di.argmin(0);C=np.empty((len(P),3))
        for i in range(len(P)):
            a,b=E[e[i]];u=tt[e[i],i];C[i]=cam
            if b=='nu' or b=='cu' and u>.72:C[i]=piel
            elif a[0]=='h' and len(b)==2 and b[0]=='o' and u>.62 and not k.get('silla') and not k.get('barba'):C[i]=piel
            elif a[0]=='o' and len(a)==2:C[i]=cam if (k.get('barba') or k.get('silla')) and u<.85 else piel
            elif b[0] in'krt' and len(b)==2:C[i]=(piel if (k.get('corto') and (a[0]=='r' or a[0]=='k' and u>.85)) or (k.get('falda') and a[0]=='r') else pan)
            elif a=='ca' and P[i,2]<h+.06:C[i]=pan
        return C
    # un corte limpio donde acaba cada prenda: cintura, cuello, mangas y perneras
    b=bmesh.new();b.from_mesh(o.data)
    def corta(p,nn,vale):
        g=[f for f in b.faces if vale(f.calc_center_median())];bmesh.ops.bisect_plane(b,geom=list({x for f in g for x in(*f.verts,*f.edges,f)}),plane_co=p,plane_no=nn,dist=1e-4)
    hueso=lambda c,x,y:np.array([dist(np.array([c[:]]),J[a],J[b_])[0][0]-min(R[a][0],R[b_][0])*.5 for a,b_ in E]).argmin()==E.index((x,y))
    corta((0,0,h+.06),(0,0,1),lambda c:abs(c.x)<.19 and abs(c.z-h-.06)<.3 and not any(hueso(c,'o'+l,'m'+l) for l in'id'))
    corta((0,0,J['pe'][2]+.72*(J['cu'][2]-J['pe'][2])),(0,0,1),lambda c:abs(c.x)<.1 and c.z>h+.3)
    for l in'id':
        if not k.get('silla') and not k.get('barba'):A,B=Vector(J['h'+l]),Vector(J['o'+l]);corta(A.lerp(B,.62),B-A,lambda c:hueso(c,'h'+l,'o'+l) or hueso(c,'o'+l,'m'+l))
        if k.get('corto'):A,B=Vector(J['k'+l]),Vector(J['r'+l]);corta(A.lerp(B,.85),B-A,lambda c:hueso(c,'k'+l,'r'+l) or hueso(c,'r'+l,'t'+l))
    b.to_mesh(o.data);b.free()
    nb=len(o.data.vertices);C=np.zeros((nb,3))
    G=[(o,C)];pon=lambda o,c:G.append((o,np.tile(np.array(c if not isinstance(c,str) else lin(c)),(len(o.data.vertices),1))))
    cz=h+.715;cy=-.012
    ca=bola(.1,(0,cy,cz),(.82,.98,1.2),14,10)
    for v in ca.data.vertices:# barbilla y nuca
        if v.co.z<cz-.02:v.co.x*=.86;v.co.y+=-.008 if v.co.y<cy else -.018
    pon(ca,piel);pon(bola(.016,(0,cy-.1,cz-.012),(.8,1,1.3),6,5),piel);[pon(bola(.02,(s*.083,cy+.01,cz-.01),(.5,.9,1.3),6,5),piel) for s in(1,-1)]
    for s in(1,-1):pon(bola(.0105,(s*.034,cy-.088,cz+.016),(1.2,.6,.8),6,4),'#17120f')
    # pelo
    pl=bola(.106,(0,cy+.008,cz+.012),(.85,1.0,1.2),14,10);b=bmesh.new();b.from_mesh(pl.data);lim=(lambda c:c.z<cz+.05-(c.y-cy)*(.9 if not k.get('calva') else .2)+(.03 if k.get('calva') else 0) and c.y<cy+.055 or c.z<cz-.055 or k.get('calva') and c.z>cz+.075)
    bmesh.ops.delete(b,geom=[f for f in b.faces if lim(f.calc_center_median())],context='FACES');b.to_mesh(pl.data);b.free();pon(pl,pel)
    if k.get('largo'):pon(bola(.1,(0,cy+.062,cz-.085),(.86,.55,1.5),10,8),pel)
    if k.get('mono'):pon(bola(.045,(0,cy+.105,cz+.045),(1,.9,1),8,6),pel)
    if k.get('barba'):pon(bola(.07,(0,cy-.04,cz-.072),(.95,.9,.75),10,6),pel)
    if k.get('gorra'):pon(cono(.095,.075,.07,(0,cy,cz+.088),12,(.88,1.05)),k['gorra']);pon(caja(.13,.10,.012,(0,cy-.125,cz+.06),.12),k['gorra'])
    if k.get('campero'):pon(cono(.165,.165,.012,(0,cy,cz+.066),16,(.95,1.08)),k['campero']);pon(cono(.092,.08,.095,(0,cy,cz+.115),12,(.88,1.06)),k['campero']);pon(cono(.0945,.093,.022,(0,cy,cz+.082),12,(.88,1.06)),'#2a2420')
    for l in'id':
        w,c=np.array(J['m'+l]),np.array(J['o'+l]);u=(w-c)/np.linalg.norm(w-c);pon(bola(.042,tuple(w+u*.035),(.75,.9,1.15),8,6),piel)
        a=J['t'+l];pie=bola(.06,(a[0],a[1]-.045,.045),(.72,1.9,.75),10,6)
        for v in pie.data.vertices:v.co.z=max(v.co.z,.004)
        pon(pie,zap)
    if k.get('falda'):
        if k.get('silla'):pon(caja(.40,.50,.13,(0,-.20,.52),.05),pan);pon(cono(.20,.23,.28,(0,-.44,.34),12,(1,.55)),pan)
        else:pon(cono(.215,.135,.46,(0,0,h-.17),14,(1,.82)),pan)
    if k.get('movil'):pon(caja(.075,.012,.15,(0,-.385,1.56)),'#15181c')
    if k.get('bolsa'):w=J['md'];pon(caja(.10,.24,.26,(w[0]-.01,w[1]+.02,w[2]-.26)),k['bolsa']);pon(palo((w[0],w[1],w[2]-.02),(w[0]-.01,w[1]+.02,w[2]-.14),.012,5),'#2a2420')
    if k.get('abanico'):
        w=Vector(J['md'])+Vector((0,-.05,.05));pts=[tuple(w)]+[tuple(w+Vector((math.sin(a)*.19,-.02,math.cos(a)*.19))) for a in np.linspace(-1.15,1.15,8)];pon(nuevo('ab',pts+[(x,y+.006,z) for x,y,z in pts],[(0,i,i+1) for i in range(1,8)]+[(9,i+10,i+9) for i in range(1,8)]),k['abanico'])
    if k.get('silla'):# silla de enea, pintada de verde
        vd='#3f6b4a';[pon(palo((x,y,0),(x*1.02,y*1.02 if y<0 else y+.03,z),.017),vd) for x,y,z in((-.2,-.2,.45),(.2,-.2,.45),(-.19,.2,.98),(.19,.2,.98))];pon(caja(.42,.42,.03,(0,0,.44)),'#c9a767');[pon(caja(.37,.02,.055,(0,.222,z)),vd) for z in(.62,.76,.92)];[pon(palo((-.2,y,.2),(.2,y,.2),.011,5),vd) for y in(-.2,.2)];[pon(palo((x,-.2,.26),(x,.2,.26),.011,5),vd) for x in(-.2,.2)]
    # todo en una pieza, con las aristas vivas donde toca
    col=np.concatenate([c for _,c in G]);[q.select_set(True) for q,_ in G];bpy.context.view_layer.objects.active=o;bpy.ops.object.join();m=o.data;bpy.ops.object.shade_smooth_by_angle(angle=.9)
    bpy.ops.mesh.primitive_plane_add(size=6);v=np.clip(hornea(o)*1.2,.25,1);m.calc_loop_triangles();nt=len(m.loop_triangles);vi=np.empty(nt*3,'i4');m.loop_triangles.foreach_get('vertices',vi);lo=np.empty(nt*3,'i4');m.loop_triangles.foreach_get('loops',lo);cn=np.empty(len(m.loops)*3,'f4');m.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3);co=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',co);co=co.reshape(-1,3)
    assert len(col)==len(co);P,N=co[vi],cn[lo];c=col[vi];cu=vi.reshape(-1,3).max(1)<nb;c[np.repeat(cu,3)]=np.repeat(ropa(P.reshape(-1,3,3).mean(1)[cu]),3,0)# la ropa, cara a cara: con el color en los puntos, las mangas salían difuminadas
    c=c*v[vi][:,None];np.c_[P[:,0],P[:,2],-P[:,1],N[:,0],N[:,2],-N[:,1],c,np.full(len(vi),k['mu'],'f4')].astype('f4').tofile(f'{D}/gente{"l" if LI else ""}{n}.bin');print('gente',n,nt,'triángulos',round(time.time()-t,1),'s',flush=True)
