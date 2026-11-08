import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__)) + '/'  # pasta dos testes
_W = _os.environ.get('LEGENDARIO_MEDIA', _T + 'media').rstrip('/') + '/'  # dados de ensaio
from playwright.sync_api import sync_playwright
import time
S=_W+''
MOCK=open(_T+'t16.py',encoding='utf-8').read().split('MOCK = """')[1].split('"""')[0]
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h,name in [(1280,900,'desk'),(390,844,'phone')]:
        pg=b.new_page(viewport={'width':w,'height':h}); pg.add_init_script(MOCK)
        pg.add_init_script("localStorage.setItem('__cfg',JSON.stringify({lat:1500,perm:'prompt'}));localStorage.setItem('legendario_dual','1')")
        pg.goto("http://localhost:8765/test.html"); time.sleep(1)
        pg.set_input_files("#fSub",S+'test/en400.srt'); time.sleep(2.6)
        pg.evaluate("__d.seekTo(__d.cues[1].s+0.3)"); time.sleep(0.3)
        el=pg.query_selector("section.panel") or pg
        pg.screenshot(path=S+f'shot_{name}.png',full_page=False)
        pg.close()
    b.close()
