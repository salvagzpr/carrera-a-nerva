"""Segundo paso de modelos/trafico-fino.glb, con Blender como módulo (pip install bpy). Uso: python3 fuente/trafico-blender.py CARPETA [coche…]
De cada coche: quita lo que no se ve desde fuera, aligera cada pieza sin comerse los bordes, le pone las normales de la pieza original (así los reflejos salen lisos con pocos triángulos) y hornea la sombra de los rincones en el color de cada punto."""
import bpy,json,sys,struct,time
import numpy as np
D=sys.argv[1]
# triángulos por pieza, color fijo (o None: el suyo) y clase (1 pintura, .5 brilla sin teñirse, 0 mate)
PR=dict(pintura=(7000,None,1),vidrio=(1100,(.0056,.0091,.0123),.5),faro=(420,(.723,.768,.791),.5),piloto=(300,(.323,.0052,.008),.5),cromo=(260,(.552,.584,.604),.5),matricula=(4,(.888,.905,.871),0),mate=(1500,None,0),llanta=(300,(.42,.45,.47),.5),goma=(240,None,0),junta=(999,None,0))
RU={'406':(.683,.318,1.33,-1.515),'p208':(.735,.31,1.292,-1.262),'expert':(.79,.324,1.4,-1.42),'berlingo':(.716,.3,1.242,-1.424),'caddy':(.768,.317,1.42,-1.262)}
def objeto(nom,p,n,c,i):
    m=bpy.data.meshes.new(nom);m.from_pydata(p.tolist(),[],i.tolist())
    a=m.color_attributes.new('base','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f4').ravel())
    malo=m.validate();m.update()# caras repetidas o de dos puntos: con ellas Blender se cierra de golpe
    if n is not None:m.normals_split_custom_set_from_vertices(n.tolist())
    o=bpy.data.objects.new(nom,m);bpy.context.scene.collection.objects.link(o);return o
def fuera(C):
    """Hacia dónde queda la calle desde cada punto de la carrocería."""
    d=np.c_[C[:,0]/.62,C[:,1]/4.2,np.maximum(0,C[:,2]-.9)*.9];return d/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6)
def tapadas(o,por,hasta,desde=.002):
    """Caras de o que tienen delante, hacia la calle y a menos de tanto, una de las piezas de por."""
    from mathutils.bvhtree import BVHTree
    V,F=[],[]
    for q in por:k=len(V);V+=[v.co.copy() for v in q.data.vertices];F+=[[k+i for i in p.vertices] for p in q.data.polygons]
    if not F:return[]
    B=BVHTree.FromPolygons(V,F);C=np.array([p.center[:] for p in o.data.polygons],'f4');d=fuera(C);return[i for i in range(len(C)) if B.ray_cast(C[i]+d[i]*desde,d[i],hasta)[0] is not None]
def solo(o):
    for q in bpy.context.selected_objects:q.select_set(False)
    o.select_set(True);bpy.context.view_layer.objects.active=o
def hornea(o,dist,nom='ao'):
    m=o.data
    if nom in m.color_attributes:m.color_attributes.remove(m.color_attributes[nom])
    a=m.color_attributes.new(nom,'FLOAT_COLOR','POINT');m.color_attributes.active_color=a;m.color_attributes.render_color_index=m.color_attributes.find(nom)
    bpy.context.scene.world.light_settings.distance=dist;solo(o);bpy.ops.object.bake(type='AO')
    v=np.empty(len(m.vertices)*4,'f4');m.color_attributes[nom].data.foreach_get('color',v);return v.reshape(-1,4)[:,0]
def alisa(vi,N,veces,cos):
    """Promedia la normal de cada esquina con las de los puntos vecinos que miran casi a lo mismo: quita bollos del modelo original sin redondear las aristas."""
    from collections import defaultdict
    de=defaultdict(list);ve=defaultdict(set)
    for i,v in enumerate(vi):de[v].append(i)
    for a,b,c in vi.reshape(-1,3):ve[a]|={b,c};ve[b]|={a,c};ve[c]|={a,b}
    I,J=[],[]
    for v,l in de.items():
        t=[j for w in ve[v]|{v} for j in de[w]]
        for i in l:I+=[i]*len(t);J+=t
    I,J=np.array(I),np.array(J)
    for _ in range(veces):
        k=(N[I]*N[J]).sum(1)>cos;S=np.zeros_like(N);np.add.at(S,I[k],N[J[k]]);N=S/np.maximum(np.linalg.norm(S,axis=1,keepdims=True),1e-6)
    return N
def plancha(p,no,c,i):
    """La puerta del 208 original trae abolladuras: se quita y se pone una chapa lisa con la misma curva, y la junta de la puerta encima."""
    i=i.reshape(-1,3);fu=np.zeros(len(i),bool);P,N,I,J=[],[],[],[];b=len(p)
    for s_ in(1,-1):
        z=(p[:,0]*s_>.68)&(abs(p[:,1])<.84)&(p[:,2]>.27)&(p[:,2]<.9);y,h,x=p[z,1],p[z,2],p[z,0]*s_;A=lambda y,h:np.c_[np.ones(len(y)),y,h,y*y,h*h,y*h];w=np.ones(len(y))
        for _ in range(25):q=np.linalg.lstsq(A(y,h)*w[:,None],x*w,rcond=None)[0];e=x-A(y,h)@q;w=np.where(e>0,1.,.25)/(1+(e/.008)**2)
        d=(p[:,0]*s_>.68)&(abs(p[:,1])<.70)&(p[:,2]>.33)&(p[:,2]<.84);fu|=d[i].all(1);ny,nh=34,14;Y,H=np.meshgrid(np.linspace(-.85,1.05,ny),np.linspace(.285,.885,nh));Y,H=Y.ravel(),H.ravel();X=A(Y,H)@q+.0035
        dy,dh=q[1]+2*q[3]*Y+q[5]*H,q[2]+2*q[4]*H+q[5]*Y;n_=np.c_[np.full(len(Y),s_),-dy,-dh];n_/=np.linalg.norm(n_,axis=1,keepdims=True);P.append(np.c_[X*s_,Y,H]);N.append(n_)
        for a in range(nh-1):
            for k in range(ny-1):
                o=b+a*ny+k;yc,hc=Y[a*ny+k]+.027,H[a*ny+k]+.02
                if min(np.hypot(yc+1.292,hc-.318),np.hypot(yc-1.262,hc-.318))<.365:continue
                t=[[o,o+1,o+ny+1],[o,o+ny+1,o+ny]];I+=t if s_>0 else [v[::-1] for v in t]
        b+=len(Y)
        for y0 in(-.79,.37):
            hh=np.linspace(.30,.87,12);yy=y0+.05*((hh-.6)/.3)**2*(1 if y0<0 else -1);J.append([np.c_[(A(yy+d_,hh)@q+.0055)*s_,yy+d_,hh] for d_ in(-.003,.003)])
    V,F=[],[]
    for l,g in J:
        k=len(V);V+=[*l,*g]
        for a in range(11):F.append([k+a,k+a+1,k+a+13]);F.append([k+a,k+a+13,k+a+12])
    return(np.r_[p,np.concatenate(P)].astype('f4'),np.r_[no,np.concatenate(N)].astype('f4'),np.r_[c,np.ones((b-len(p),3))*c.mean(0)].astype('f4'),np.r_[i[~fu],np.array(I)]),(np.array(V,'f4'),np.array(F))
def xyz(l):a=np.array(l,'f4').reshape(-1,3);return np.c_[a[:,0],-a[:,2],a[:,1]]
for n,(rx,ry,zd,zt) in RU.items():
    if len(sys.argv)>2 and n not in sys.argv[2:]:continue
    t=time.time();bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.device='CPU';S.render.bake.target='VERTEX_COLORS';S.world=bpy.data.worlds.new('w')
    L=[]
    for q in json.load(open(f'{D}/{n}.json')):
        p,no,c,i=xyz(q['p']),xyz(q['n']) if q['n'] else None,np.array(q['c'],'f4').reshape(-1,3),np.array(q['i']).reshape(-1,3)
        if n=='p208' and q['mat']=='pintura':
            (p,no,c,i),(V_,F_)=plancha(p,no,c,i);F_=np.r_[F_,F_[:,::-1]];L.append(['junta',objeto('junta',V_,None,np.full((len(V_),3),.012,'f4'),F_)])
        if q['de']!='rueda':L.append([q['mat'],objeto(q['mat'],p,no,c,i)]);continue
        for z in(zd,zt):
            for s in(1,-1):
                P,N=p.copy(),no.copy()
                if s<0:P[:,:2]*=-1;N[:,:2]*=-1
                P+=np.array([s*rx,-z,ry],'f4');L.append(['goma' if q['mat']=='mate' else 'llanta',objeto(q['mat'],P,N,c,i)])
    for k,o in L:
        if k!='vidrio':continue
        # las lunas, un dedo hacia fuera: hay forros del interior casi pegados que asomaban a través
        m=o.data;C=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',C);C=C.reshape(-1,3);m.vertices.foreach_set('co',(C+fuera(C)*.014).ravel());m.update()
    bpy.ops.mesh.primitive_plane_add(size=12);su=bpy.context.object
    sale=[];tot=0
    for k,o in L:
        if k=='junta':o['ve']=1;o['quita']=[];continue
        # fuera lo que no ve nadie: con las lunas opacas, casi todo el interior
        v=hornea(o,4.);m=o.data;f=np.empty(len(m.polygons)*3,'i4');m.polygons.foreach_get('vertices',f);f=f.reshape(-1,3);o['ve']=1;quita=np.where(v[f].max(1)<.012)[0]
        quita=set(quita.tolist())
        if k=='mate':quita|=set(tapadas(o,[q for g,q in L if g=='vidrio'],.16,-.03))# forros pegados a las lunas
        if k=='vidrio':quita|=set(tapadas(o,[o],.04))# la cara de dentro de la luna
        o['quita']=sorted(quita)
    for k,o in L:
        m=o.data;q=set(o['quita'])
        import bmesh
        ori=o.copy();ori.data=m.copy();ori.hide_render=True;S.collection.objects.link(ori)
        b=bmesh.new();b.from_mesh(m);b.faces.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.faces[i] for i in q],context='FACES');bmesh.ops.remove_doubles(b,verts=b.verts,dist=.006 if k=='mate' else .0015);b.to_mesh(m);nf=len(b.faces);b.free();m.update()
        if not nf:continue
        pres=PR[k][0];solo(o)
        if nf>pres:
            d=o.modifiers.new('d','DECIMATE');d.ratio=pres/nf;d.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
        if k!='mate' and k!='goma':
            for g in m.polygons:g.use_smooth=True
            x=o.modifiers.new('n','DATA_TRANSFER');x.object=ori;x.use_loop_data=True;x.data_types_loops={'CUSTOM_NORMAL'};x.loop_mapping='POLYINTERP_NEAREST';bpy.ops.object.modifier_apply(modifier='n')
        else:
            bpy.ops.object.shade_smooth_by_angle(angle=.7)
        sale.append((k,o))
    for _,o in sale:pass
    for k,o in L:o.hide_render=o not in [q for _,q in sale]
    R=[]
    for k,o in sale:
        v=hornea(o,.75);m=o.data;v=np.clip(v*1.25,0,1)**.8;m.calc_loop_triangles();nt=len(m.loop_triangles);tot+=nt
        co=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',co);co=co.reshape(-1,3);vi=np.empty(nt*3,'i4');m.loop_triangles.foreach_get('vertices',vi);lo=np.empty(nt*3,'i4');m.loop_triangles.foreach_get('loops',lo)
        cn=np.empty(len(m.loops)*3,'f4');m.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3)
        if k=='vidrio':
            # las normales de las lunas, de la propia cara y mirando a la calle: las del original venían revueltas. Y cada cara, del derecho
            T3=vi.reshape(-1,3);g=np.cross(co[T3[:,1]]-co[T3[:,0]],co[T3[:,2]]-co[T3[:,0]]);g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9);d=(g*fuera(co[T3].mean(1))).sum(1)<0;g[d]*=-1
            T3[d]=T3[d][:,::-1];lo=lo.reshape(-1,3);lo[d]=lo[d][:,::-1];lo=lo.ravel();vi=T3.ravel();cn=np.zeros((len(lo),3),'f4');cn[lo]=alisa(vi,np.repeat(g,3,0),6,.4)
        if k=='pintura':
            # en la chapa la sombra se reparte con los vecinos y no baja de .6: un solo punto oscuro manchaba media puerta
            for _ in range(2):
                T3=vi.reshape(-1,3);su_=v.copy();nn=np.ones(len(v),'f4')
                for a_,b_ in((0,1),(1,2),(2,0)):np.add.at(su_,T3[:,a_],v[T3[:,b_]]);np.add.at(nn,T3[:,a_],1);np.add.at(su_,T3[:,b_],v[T3[:,a_]]);np.add.at(nn,T3[:,b_],1)
                v=np.maximum(v,su_/nn*.95)
            v=np.maximum(v,.6);cn[lo]=alisa(vi,cn[lo],3,.9)
        ba=np.empty(len(m.vertices)*4,'f4');m.color_attributes['base'].data.foreach_get('color',ba);ba=ba.reshape(-1,4)[:,:3]
        c=np.array(np.broadcast_to(np.array(PR[k][1],'f4'),ba.shape) if PR[k][1] else ba)
        if k=='faro':c[co[:,1]>.9]=(.30,.012,.014)
        if k=='vidrio' and n=='p208':c[(co[:,1]>1.2)&(abs(co[:,0])>.45)&(co[:,2]<1.0)]=(.30,.012,.014)# en algunos modelos los pilotos de atrás vienen como cristal de faro
        c=c*v[:,None];P=co[vi];N=cn[lo];R.append(np.c_[P[:,0],P[:,2],-P[:,1],N[:,0],N[:,2],-N[:,1],c[vi],np.full(len(vi),PR[k][2],'f4')].astype('f4'))
    np.concatenate(R).tofile(f'{D}/{n}.bin');print(n,tot,'triángulos',{k:sum(len(o.data.polygons) for q,o in sale if q==k) for k in dict(sale)},round(time.time()-t),'s',flush=True)
