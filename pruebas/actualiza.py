"""Publica una versión nueva simulada y comprueba que el juego se actualiza antes del menú y que abre sin red."""
import os,sys,shutil,subprocess,re,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import base
shutil.rmtree('/tmp/web',ignore_errors=True);shutil.copytree(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'/tmp/web',ignore=shutil.ignore_patterns('.git','__pycache__','fuente'))
p=subprocess.Popen(['python3','-m','http.server','8131','--directory','/tmp/web'],stderr=subprocess.DEVNULL);time.sleep(1)
base.URL='http://localhost:8131/'
j=base.J(init='window.__SW=1;',q='?sala=ABCD')
j.g.wait_for_function("navigator.serviceWorker.controller",timeout=60000)
print('primera',j.js("[location.href,JUEGO.modo]"),j.err)
s=open('/tmp/web/sw.js').read();v=re.search(r"juego\.js\?v=\d+",s)[0];open('/tmp/web/sw.js','w').write(re.sub(r"'nerva-\d+'","'nerva-99'",s,count=1).replace(v,'juego.js?v=99'))
h=open('/tmp/web/index.html').read();open('/tmp/web/index.html','w').write(h.replace(v,'juego.js?v=99'))
t=time.time();j.g.goto(base.URL+'?sala=ABCD')
j.g.wait_for_function("window.JUEGO&&[...document.scripts].some(s=>s.src.includes('v=99'))",timeout=120000)
print('segunda',round(time.time()-t,1),'s',j.js("[location.href,JUEGO.modo]"),j.js("caches.keys()"),j.err)
j.c.set_offline(True);p.kill();t=time.time();j.g.goto(base.URL);j.g.wait_for_function("window.JUEGO",timeout=60000);print('sin red',round(time.time()-t,1),'s',j.js("JUEGO.modo"),j.err)
