import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__)) + '/'  # pasta dos testes
_W = _os.environ.get('LEGENDARIO_MEDIA', _T + 'media').rstrip('/') + '/'  # dados de ensaio
from playwright.sync_api import sync_playwright
import time
S=_W+'';T=S+'test/'
MOCK=open(_T+'t16.py',encoding='utf-8').read().split('MOCK = """')[1].split('"""')[0]
# metade das linhas fica sem tradução (DeepL devolve vazio) e o Claude não está disponível
MOCK2=MOCK.replace('text:"PT: "+t','text:(t.length%2?"Vou já para casa, está ótimo.":"")').replace('noSample:false','noSample:true')
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.add_init_script(MOCK2);pg.goto("http://localhost:8765/test.html");time.sleep(0.8)
    pg.set_input_files("#fSub",T+"enSo.srt");m=""
    for i in range(120):
        time.sleep(0.25);m=pg.inner_text("#ptMsg") if pg.is_visible("#ptMsg") else ""
        if m and not pg.is_visible("#bPTStop") and i>4: break
    print("msg:",m[:300])
    r=pg.evaluate("__d.cues.map(c=>[c.orig!=null,c.t])")
    print("não traduzidas intactas:",all(t in open(T+'enSo.srt',encoding='utf-8').read() for tr,t in r if not tr),"| exemplos:",[t for tr,t in r if not tr][:3])
    print("traduzidas:",[t for tr,t in r if tr][:2],"| erros:",errs[:3]);b.close()
