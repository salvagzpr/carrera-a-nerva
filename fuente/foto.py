import sys,time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':1500,'height':1500});g.on('console',lambda m:print(m.text));g.on('pageerror',lambda e:print('ERR',e));g.goto(sys.argv[1]);g.wait_for_function("document.title=='ok'",timeout=60000);g.screenshot(path=sys.argv[2])
