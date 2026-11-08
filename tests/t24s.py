import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__)) + '/'  # pasta dos testes
_W = _os.environ.get('LEGENDARIO_MEDIA', _T + 'media').rstrip('/') + '/'  # dados de ensaio
import sys,time
sys.argv=[sys.argv[0]]
exec(open(_T+'t24.py',encoding='utf-8').read().split('if __name__ == "__main__":')[0])
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    for w,name in [(1280,'wide'),(390,'phone')]:
        b=p.chromium.launch(); ctx=b.new_context(viewport={'width':w,'height':900}); pg=ctx.new_page(); errs=[]
        pg.on("pageerror",lambda e:errs.append(str(e)))
        pg.add_init_script(MOCK); pg.goto("http://localhost:8765/test.html")
        pg.evaluate("([c,d])=>{localStorage.setItem('__cfg',JSON.stringify(c));localStorage.setItem('__osData',JSON.stringify(d));localStorage.setItem('legendario_auto2','0')}",[{},data([101,301],[101,102,103,201,302,109])])
        pg.reload(); time.sleep(1.2)
        pg.set_input_files("#fVideo", V+"Chicago.Fire.S14E03.1080p.WEB.h264-ETHEL.mkv")
        for i in range(120):
            time.sleep(0.5)
            if pg.evaluate("__d.OSUB.st==='done'&&__d.cues.length>0"): break
        pg.click("#osBox button[data-osuse='101']"); time.sleep(1.5)
        el=pg.query_selector("#vinfo"); el.scroll_into_view_if_needed(); el.screenshot(path=f"t24_vinfo_{name}.png")
        print(name,"scrollWidth",pg.evaluate("document.documentElement.scrollWidth"),"errs",errs[:2]); b.close()
