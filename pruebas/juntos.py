"""Dos móviles, la misma carrera: cada uno ve al otro donde está de verdad, y un choque lo notan los dos. Uso: juntos.py [retardo en ms] [sinrtc]"""
from base import *
import json
lat=int(next((a for a in sys.argv[1:] if a.isdigit()),'0'));sin='sinrtc' in sys.argv;mal=0
def ok(c,t):
    global mal;print('bien ' if c else 'MAL  ',t,flush=True);mal+=not c
I="window.__BROKERS=['ws://localhost:9001/mqtt'];try{localStorage.setItem('nerva-ajustes','{\"cal\":\"baja\",\"mudo\":1}');localStorage.setItem('nerva-coche','\"%s\"')}catch{};"+("delete window.RTCPeerConnection;" if sin else "")
A=J(420,200,pinta=False,init=I%'406');B=J(420,200,pinta=False,init=I%'expert',b=A.b);P=[A,B]
# sin dibujar: aquí no hay tarjeta gráfica y a tres imágenes por segundo no se puede medir nada
for j in P:j.js("JUEGO.ren.render=()=>{};JUEGO.entraSala('JUNT')");time.sleep(1)
for j in P:j.js("l=>{const s=JUEGO.sala,f=s.llega.bind(s);s.llega=m=>l?setTimeout(()=>f(m),l*(.8+Math.random()*.4)):f(m)}",lat)
time.sleep(8);je=[j for j in P if j.js("JUEGO.sala.jefe()==JUEGO.sala.id")][0];print('retardo medido',[j.js("[...JUEGO.pil.values()].map(p=>Math.round(p.rel.v))") for j in P],'directo',[j.js("JUEGO.sala.estado().directos") for j in P]);je.foto('/tmp/j0.png')
je.js("document.querySelector('#bYa').click()")
for j in P:j.g.wait_for_function("JUEGO.modo=='carrera'&&JUEGO.reloj>2",timeout=300000)
T=[j.js("Date.now()/1000-JUEGO.reloj") for j in P];ok(abs(T[0]-T[1])<.03,f'misma salida: {abs(T[0]-T[1])*1000:.0f} ms de diferencia')
# los dos conduciendo solos por la autovía, uno al lado del otro; se apunta dónde está cada uno y dónde lo ve el otro
REC="""([d])=>{const c=JUEGO.M.cam.filter(c=>c.c<=1&&c.L>900).sort((a,b)=>b.L-a.L)[0],i=c.s.findIndex(v=>v>150+d);JUEGO.mio.coloca(c.p[i*2],c.p[i*2+1],Math.atan2(c.p[i*2+2]-c.p[i*2],c.p[i*2+3]-c.p[i*2+1]));JUEGO.mio.vx=22;JUEGO.mio.mar=3;JUEGO.carr.auto=1;window.L=[];const o=[...JUEGO.pil.values()][0];const f=()=>{L.push([performance.timeOrigin+performance.now(),JUEGO.mio.x,JUEGO.mio.z,o.f.x,o.f.z]);if(L.length<4000)requestAnimationFrame(f)};requestAnimationFrame(f)}"""
A.js(REC,[0]);B.js(REC,[60]);time.sleep(9);la,lb=A.js("L"),B.js("L")
def en(l,t,k):
    for a,b in zip(l,l[1:]):
        if a[0]<=t<=b[0]:q=(t-a[0])/((b[0]-a[0]) or 1);return a[k]+(b[k]-a[k])*q,a[k+1]+(b[k+1]-a[k+1])*q
def dif(mira,es):
    r=[]
    for m in mira[len(mira)//3:-3]:
        q=en(es,m[0],1)
        if q:r.append(((m[3]-q[0])**2+(m[4]-q[1])**2)**.5)
    r.sort();return r
for n,a,b in(('A ve a B',la,lb),('B ve a A',lb,la)):
    r=dif(a,b);print(n,'imágenes',len(a),'error medio %.2f m, nueve de cada diez < %.2f m'%(r[len(r)//2],r[int(len(r)*.9)]));ok(r[len(r)//2]<(1.2 if lat<60 else 2.2),n+' donde está')
# choque: A embiste por detrás a B, que va más despacio
for quien in(0,1):
    a,b=(A,B) if quien==0 else (B,A)
    for j in P:j.js("JUEGO.carr.auto=0;JUEGO.mio.gas=1;JUEGO.carr.yo.muerto=0;for(const p of JUEGO.pil.values())p.tch=-9")
    X=A.js("(()=>{const c=JUEGO.M.cam.filter(c=>c.c<=1&&c.L>900).sort((a,b)=>b.L-a.L)[0],i=c.s.findIndex(v=>v>300);return[c.p[i*2],c.p[i*2+1],Math.atan2(c.p[i*2+2]-c.p[i*2],c.p[i*2+3]-c.p[i*2+1])]})()")
    b.js("([x,z,a])=>{const f=JUEGO.mio;f.coloca(x+Math.sin(a)*14,z+Math.cos(a)*14,a);f.vx=6;f.fant=0;window.V=[0,0];window.W=setInterval(()=>{V[0]=Math.max(V[0],f.vx);V[1]=Math.max(V[1],f.golpe)},10)}",X)
    a.js("([x,z,a])=>{const f=JUEGO.mio;f.coloca(x,z,a);f.vx=20;f.fant=0;window.V=[99,0];window.W=setInterval(()=>{V[0]=Math.min(V[0],f.vx);V[1]=Math.max(V[1],f.golpe)},10)}",X)
    time.sleep(3.5);va,vb=a.js("clearInterval(W);V"),b.js("clearInterval(W);V");print('embiste','AB'[quien],'frena a',round(va[0],1),'golpe',round(va[1],2),'| el otro sale a',round(vb[0],1),'golpe',round(vb[1],2));ok(va[1]>.2,'quien embiste lo nota');ok(vb[0]>9 and vb[1]>.2,'el embestido también')
e=[x for j in P for x in j.err if '404' not in x and 'localStorage' not in x and 'TUNNEL' not in x];print('errores',e);ok(not e,'sin errores');print('FALLOS',mal);sys.exit(mal>0)
