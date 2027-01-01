"""Policía y ladrones en una sala: tres ventanas, turnos, eliminación, mirar a otro, resultado y revancha. Necesita node pruebas/intermediario.mjs"""
from base import *
I="window.__BROKERS=['ws://localhost:9001/mqtt'];localStorage.setItem('nerva-ajustes','{\"cal\":\"baja\",\"mudo\":1}');"
mapa=sys.argv[1] if len(sys.argv)>1 else 'nerva';mal=0
def ok(b,t):
    global mal;mal+=not b;print('bien ' if b else 'MAL  ',t,flush=True)
A=J(420,200,pinta=False,init=I,q='?tactil&mapa='+mapa);V=[A]+[J(420,200,pinta=False,init=I,q='?tactil&mapa='+mapa,b=A.b) for _ in range(2)]
for v,c in zip(V,['406','caddy','p208']):v.js("c=>{JUEGO.yo.coche=c;JUEGO.entraSala('CAZA')}",c);time.sleep(2)
for v in V:v.g.wait_for_function("JUEGO.pil.size==2",timeout=120000)
n=0
while not A.js("JUEGO.sala.op.caza") and n<4:A.js("document.querySelector('#oModo').click()");n+=1
time.sleep(4);ok(all(v.js("!!JUEGO.sala.op.caza&&document.body.classList.contains('caza')") for v in V),'el modo llega a los tres: '+A.js("document.querySelector('#oModo').innerText+' / '+document.querySelector('#oReco').innerText").replace('\n',' '))
A.foto('/tmp/w/s0.png') if '-f' in sys.argv else None
yafue=[]
def ronda(k):
    A.js("document.querySelector('%s').click()"%('#bYa' if k==0 else '#otra'))
    for v in V:v.g.wait_for_function("JUEGO.modo=='carrera'&&JUEGO.carr.op.caza&&!JUEGO.carr.finC&&JUEGO.reloj>1.2",timeout=240000)
    d=[v.js("[JUEGO.carr.op.pol,JUEGO.carr.yo.id,JUEGO.carr.sem,JUEGO.mio.x,JUEGO.mio.z,JUEGO.mio.f?.k||JUEGO.mio.k]") for v in V]
    ok(len({x[0] for x in d})==1 and len({x[2] for x in d})==1 and sum(x[0]==x[1] for x in d)==1,'un policía, el mismo para todos: coche %d, ventaja %s'%([x[0]==x[1] for x in d].index(True),[round(x[5],2) for x in d]))
    ok(min(((d[i][3]-d[j][3])**2+(d[i][4]-d[j][4])**2)**.5 for i in range(3) for j in range(i))>40,'cada uno sale en su sitio')
    p=[x[0]==x[1] for x in d].index(True);yafue.append(d[p][1]);return p,[i for i in range(3) if i!=p],d
p,l,d=ronda(0);P=V[p]
P.g.wait_for_function("[...JUEGO.pil.values()].every(p=>p.jug&&p.buf.length>0)",timeout=120000)
def pilla(P,i):P.js("id=>{const f=JUEGO.pil.get(id).f,m=JUEGO.mio;m.coloca(f.x-Math.sin(f.yaw)*4.2,f.z-Math.cos(f.yaw)*4.2,f.yaw);JUEGO.pone()}",i)
pilla(P,d[l[0]][1]);V[l[0]].g.wait_for_function("JUEGO.carr.yo.preso>0",timeout=60000);time.sleep(3)
ok(all(v.js("id=>(id==JUEGO.carr.yo.id?JUEGO.carr.yo:JUEGO.pil.get(id)).preso>0",d[l[0]][1]) for v in V),'el primero, pillado para los tres; HUD del otro: '+V[l[1]].js("document.querySelector('#arriba').innerText").replace('\n',' '))
V[l[0]].g.wait_for_function("document.body.classList.contains('preso')",timeout=90000);a=V[l[0]].js("document.querySelector('#mira b').textContent");V[l[0]].js("document.querySelector('#mira').click()");time.sleep(4);b=V[l[0]].js("document.querySelector('#mira b').textContent");ok(a=='La policía' and b!=a and not P.js("JUEGO.carr.finC||0"),f'el eliminado mira a «{a}» y luego a «{b}»; la ronda sigue')
if '-f' in sys.argv:V[l[0]].foto('/tmp/w/s1.png')
pilla(P,d[l[1]][1])
for v in V:v.g.wait_for_function("JUEGO.carr.finC>0&&!document.querySelector('#fin').hidden",timeout=120000)
ok(all('pilla' in v.js("document.querySelector('#fin h2').textContent").lower() for v in V),'resultado: '+' | '.join(v.js("document.querySelector('#fin h2').textContent") for v in V)+' | '+P.js("document.querySelector('#lista').innerText").replace('\n',' '))
if '-f' in sys.argv:P.foto('/tmp/w/s2.png');V[l[0]].foto('/tmp/w/s3.png')
# segunda ronda: le toca a otro. El tiempo se agota
p,l,d=ronda(1);ok(yafue[0]!=yafue[1],'en la revancha le toca a otro');ok(all(v.js("!JUEGO.carr.yo.preso&&!document.body.classList.contains('preso')") for v in V),'todos vuelven a estar libres')
for v in V:v.js("JUEGO.reloj=176.5")
for v in V:v.g.wait_for_function("JUEGO.carr.finC>0&&!document.querySelector('#fin').hidden",timeout=120000)
ok(V[l[0]].js("document.querySelector('#fin h2').textContent")=='¡Te has escapado!' and 'Se escapan 2' in V[p].js("document.querySelector('#fin h2').textContent"),'al acabarse el tiempo, se escapan')
# tercera: uno se sale de la zona y el policía se va
p,l,d=ronda(2);ok(len(set(yafue))==3,'a la tercera, ya han sido policía los tres')
V[l[0]].js("()=>{const m=JUEGO.mio;JUEGO.carr.fz=7.9;m.x+=0;const o=JUEGO.M.pueblo?[-80,-60]:JUEGO.M.cen[0];const v=JUEGO.via(o[0]+560,o[1]+120,400)||JUEGO.via(o[0]-600,o[1]+300,500);m.coloca(v.x,v.z,0);JUEGO.pone()}");V[l[0]].g.wait_for_function("JUEGO.carr.yo.preso>0",timeout=60000);time.sleep(3);ok(V[p].js("id=>JUEGO.pil.get(id).preso>0",d[l[0]][1]),'quien se va de la zona queda eliminado para todos')
V[p].js("JUEGO.sala.cierra()");V[l[1]].g.wait_for_function("JUEGO.carr.finC>0",timeout=90000);time.sleep(4);ok(V[l[1]].js("document.querySelector('#fin h2').textContent")=='El policía se ha ido','si el policía se va, acaba')
E=[e for v in V for e in v.err if not any(k in e for k in('TUNNEL','404','Access is denied'))];print('errores',E[:4]);sys.exit(1 if mal or E else 0)
