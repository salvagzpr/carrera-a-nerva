"""Manojos de ramas para las copas, hechos con Blender: hoja a hoja, con su ramita, su brillo y la sombra de unas sobre otras.
Uso: python3 fuente/hojas-blender.py CARPETA [nombre…]   Deja un PNG de 512 por manojo; `fuente/hojas-atlas.py` los pone en texturas/hojas.webp."""
import bpy,sys,math,random
from mathutils import Vector,Matrix,Euler
SAL=sys.argv[1];QUE=sys.argv[2:]
# n: hojas; l, a: largo y ancho en metros; lado: metros que abarca el manojo; c: verdes; r: brillo; forma
TIPO={
 'naranjo':dict(n=860,ramas=95,l=.095,a=.047,lado=1.15,c=[(.052,.125,.022),(.075,.165,.030),(.040,.098,.020),(.115,.190,.040)],r=.38,fruto=7,sem=3),
 'ficus':dict(n=1650,ramas=130,l=.105,a=.055,lado=1.7,c=[(.050,.110,.026),(.070,.140,.034),(.036,.082,.022),(.110,.170,.045)],r=.34,sem=5),
 'platanero':dict(n=330,ramas=70,l=.17,a=.19,lado=1.6,c=[(.115,.190,.040),(.150,.225,.055),(.085,.150,.034),(.200,.225,.070)],r=.6,forma='palma',sem=9),
 'encina':dict(n=2900,ramas=170,l=.052,a=.030,lado=1.25,c=[(.085,.110,.045),(.110,.135,.060),(.062,.084,.036),(.150,.155,.080)],r=.55,sem=11),
 'olivo':dict(n=1900,ramas=110,l=.075,a=.016,lado=1.05,c=[(.120,.145,.085),(.155,.180,.115),(.085,.110,.060),(.270,.290,.220)],r=.5,sem=13),
 'jacaranda':dict(n=135,ramas=70,l=.36,a=.17,lado=1.5,c=[(.105,.180,.045),(.135,.215,.060),(.080,.145,.036)],r=.6,forma='pluma',sem=17),
}
def material(nom,c,r,env=.35):
    m=bpy.data.materials.new(nom);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r
    for k,v in(('Transmission Weight',0),('Subsurface Weight',0),('Specular IOR Level',.5)):
        if k in b.inputs:b.inputs[k].default_value=v
    return m
def hoja(t):
    """Una hoja tumbada en el plano xy, con la punta hacia +y, el nervio hundido y la punta caída."""
    l,a=t['l'],t['a'];P=[];F=[];f=t.get('forma')
    if f=='palma':
        # cinco lóbulos con dientes
        n=40;P=[(0,0,0)]
        for i in range(n+1):
            an=-2.55+5.1*i/n;lob=max(0,math.cos((an)*2.45))**.7;r=(.30+.70*lob*(1-.32*abs(an)/2.55))*(1+.07*math.cos(i*math.pi));x=math.sin(an)*r*a*.62;y=math.cos(an)*r*l*.72+l*.18;P.append((x,y,-.18*(x*x+y*y)/l+.012*math.cos(an*4.9)))
        F=[(0,i+1,i+2) for i in range(n)];return P,F
    if f=='pluma':
        # hoja doblemente compuesta: eje, ramillas y foliolos
        m=12
        for i in range(m):
            y=l*(.12+.86*i/m);la=a*.5*math.sin(math.pi*(.18+.78*i/m))
            for s in(1,-1):
                k=9
                for j in range(k):
                    x=s*la*(j+1)/k;y2=y+abs(x)*.42;z=-abs(x)*.35-y*.12;q=.0105
                    for d in(1,-1):
                        b=len(P);P+=[(x,y2,z),(x+s*q*.5,y2+d*q*.8,z+.002),(x+s*q*.2,y2+d*q*1.9,z),(x-s*q*.35,y2+d*q*.9,z+.001)];F.append((b,b+1,b+2,b+3))
        return P,F
    n=6
    for i in range(n+1):
        u=i/n;w=a*.5*(math.sin(math.pi*min(1,u**.85))**.85 if 0<u<1 else 0)+(.0008 if u<1 else 0);z=-.28*l*u*u
        P+=[(-w,l*u,z+w*.32),(0,l*u,z),(w,l*u,z+w*.32)]
    for i in range(n):
        b=i*3;F+=[(b,b+1,b+4,b+3),(b+1,b+2,b+5,b+4)]
    return P,F
def haz(nom,t):
    bpy.ops.wm.read_factory_settings(use_empty=True);R=random.Random(t['sem']);sc=bpy.context.scene;lado=t['lado'];mats=[material('v%d'%i,c,t['r']) for i,c in enumerate(t['c'])]
    hp,hf=hoja(t);V=[];F=[];M=[];me=bpy.data.meshes.new(nom);ra=lado*.5
    ramas=[]
    # ramillas: salen del centro y se abren; las hojas van en ellas, así que el borde queda en puntas y no en bola
    # Nacen repartidas por todo el manojo, no del centro: si no, parece una estrella.
    nr=t.get('ramas',90)
    for i in range(nr):
        an=i*2.39996+R.uniform(-.4,.4);r0=ra*.60*math.sqrt((i+.5)/nr)*R.uniform(.8,1.1);la=ra*R.uniform(.24,.40);z=(.30*(1-(r0/ra)**2)+R.uniform(-.16,.05))*lado;p=Vector((math.cos(an)*r0,math.sin(an)*r0,z));g=an+R.uniform(-.8,.8)+(1-r0/(ra*.66))*R.uniform(-3.1,3.1);d=Vector((math.cos(g),math.sin(g)+R.uniform(-.25,.25),R.uniform(-.1,.5))).normalized();l=[p.copy()]
        for k in range(9):
            d=(d+Vector((R.uniform(-.14,.14),R.uniform(-.14,.14)-.05,R.uniform(-.14,.10)))).normalized();p=p+d*la/9;l.append(p.copy())
        ramas.append(l)
    for i in range(t['n']):
        l=ramas[i%nr];u=R.random();k=min(8,int(u*9));f=u*9-k;p=l[k].lerp(l[k+1],min(1,f));d=(l[k+1]-l[k]).normalized()
        # a los lados del tallo, hacia fuera y con la cara al cielo o a la cámara
        la=Vector((-d.y,d.x,0)).normalized()*(1 if i%2 else -1);y=(d*R.uniform(.35,1.1)+la*R.uniform(.35,1.1)+Vector((0,-.25,R.uniform(-.35,.45)))).normalized();n=(Vector((R.uniform(-.75,.75),R.uniform(-.25,.95),1))).normalized();x=y.cross(n).normalized();n=x.cross(y);e=R.uniform(.72,1.18)
        m=Matrix((x,y,n)).transposed();b=len(V)
        for q in hp:V.append(tuple(p+m@(Vector(q)*e)))
        c=R.choices(range(len(mats)),[5,3,3,1][:len(mats)])[0]
        for q in hf:F.append(tuple(b+j for j in q));M.append(c)
    me.from_pydata(V,[],F);[me.materials.append(m) for m in mats];me.polygons.foreach_set('material_index',M);me.polygons.foreach_set('use_smooth',[True]*len(F));me.update();o=bpy.data.objects.new(nom,me);sc.collection.objects.link(o)
    # tallos
    cu=bpy.data.curves.new('tallos','CURVE');cu.dimensions='3D';cu.bevel_depth=.0026*lado;cu.bevel_resolution=1
    for l in ramas:
        s=cu.splines.new('POLY');s.points.add(len(l)-1)
        for i,p in enumerate(l):s.points[i].co=(*p,1);s.points[i].radius=1.25-.1*i
    cu.materials.append(material('tallo',(.16,.13,.085),.8));sc.collection.objects.link(bpy.data.objects.new('tallos',cu))
    for i in range(t.get('fruto',0)):
        l=ramas[(i*17+5)%nr];p=l[6]+Vector((0,-.045,.055));bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,radius=.039,location=p);q=bpy.context.object;q.data.polygons.foreach_set('use_smooth',[True]*len(q.data.polygons));q.data.materials.append(material('naranja%d'%i,(.80,.23,.018),.45))
    ca=bpy.data.cameras.new('c');ca.type='ORTHO';ca.ortho_scale=lado*1.05;co=bpy.data.objects.new('c',ca);co.location=(0,0,5);sc.collection.objects.link(co);sc.camera=co
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.25
    su=bpy.data.lights.new('s','SUN');su.energy=2.2;su.angle=.5;so=bpy.data.objects.new('s',su);so.rotation_euler=Euler((-.75,.35,0));sc.collection.objects.link(so)
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=72;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.render.film_transparent=True;sc.render.resolution_x=sc.render.resolution_y=512;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.view_settings.view_transform='Standard';sc.cycles.pixel_filter_type='BLACKMAN_HARRIS';sc.cycles.filter_width=1.2
    sc.render.filepath=f'{SAL}/{nom}.png';bpy.ops.render.render(write_still=True)
for k,t in TIPO.items():
    if not QUE or k in QUE:haz(k,t);print(k,flush=True)
