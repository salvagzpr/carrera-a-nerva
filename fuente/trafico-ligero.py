"""Sombras de contacto para modelos/trafico.glb, la versión del móvil. Uso: node fuente/trafico-saca.mjs CARPETA ligero ; python3 fuente/trafico-ligero.py CARPETA ; node fuente/trafico.mjs CARPETA ligero
No toca ni un triángulo: con tan pocos, aligerar en Blender deja los coches rotos (probado el 2/1/2027). Solo oscurece los rincones y las llantas, que salían como platos blancos."""
import bpy,json,sys
import numpy as np
D=sys.argv[1];RU={'406':(.683,.318,1.33,-1.515),'p208':(.735,.31,1.292,-1.262),'expert':(.79,.324,1.4,-1.42),'berlingo':(.716,.3,1.242,-1.424),'caddy':(.768,.317,1.42,-1.262)}
for n,(rx,ry,zd,zt) in RU.items():
    q=json.load(open(f'{D}/{n}-l.json'));p=np.array(q['p'],'f4').reshape(-1,3);N=np.array(q['n'],'f4').reshape(-1,3);c=np.array(q['c'],'f4').reshape(-1,4);i=np.array(q['i']).reshape(-1,3)
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=64;S.render.bake.target='VERTEX_COLORS';S.world=bpy.data.worlds.new('w');S.world.light_settings.distance=.75
    m=bpy.data.meshes.new(n);m.from_pydata(np.c_[p[:,0],-p[:,2],p[:,1]].tolist(),[],i.tolist());m.normals_split_custom_set_from_vertices(np.c_[N[:,0],-N[:,2],N[:,1]].tolist());o=bpy.data.objects.new(n,m);S.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=12);bpy.context.object.select_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o
    a=m.color_attributes.new('ao','FLOAT_COLOR','POINT');m.color_attributes.active_color=a;bpy.ops.object.bake(type='AO');v=np.empty(len(p)*4,'f4');m.color_attributes['ao'].data.foreach_get('color',v);v=np.clip(v.reshape(-1,4)[:,0]*1.25,0,1)**.8
    for _ in range(2):
        s=v.copy();k=np.ones(len(v),'f4')
        for x,y in((0,1),(1,2),(2,0)):np.add.at(s,i[:,x],v[i[:,y]]);np.add.at(k,i[:,x],1);np.add.at(s,i[:,y],v[i[:,x]]);np.add.at(k,i[:,y],1)
        v=np.maximum(v,s/k*.95)
    v=np.maximum(v,np.where(c[:,3]>.75,.62,.3));r=np.minimum(np.hypot(p[:,1]-ry,p[:,2]-zd),np.hypot(p[:,1]-ry,p[:,2]-zt));v=np.where((c[:,3]>.25)&(c[:,3]<.75)&(r<ry*.75)&(abs(p[:,0])>rx-.14),v*.5,v)
    np.c_[p[i.ravel()],N[i.ravel()],c[i.ravel(),:3]*v[i.ravel(),None],c[i.ravel(),3]].astype('f4').tofile(f'{D}/{n}-l.bin');print(n,len(i),'triángulos, sombra media',round(float(v.mean()),2))
