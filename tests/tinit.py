import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__)) + '/'  # pasta dos testes
_W = _os.environ.get('LEGENDARIO_MEDIA', _T + 'media').rstrip('/') + '/'  # dados de ensaio
from playwright.sync_api import sync_playwright
import time
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e)+" | "+(e.stack or "")[:400]))
    pg.goto("http://localhost:8765/test.html");time.sleep(1)
    print(errs[:3]);b.close()
