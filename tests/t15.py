"""Fluxo «Legendar em PT-PT» com legenda do próprio filme atrasada 1,6 s: deve ser corrigida antes de traduzir."""
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__)) + '/'  # pasta dos testes
_W = _os.environ.get('LEGENDARIO_MEDIA', _T + 'media').rstrip('/') + '/'  # dados de ensaio
from playwright.sync_api import sync_playwright
import time, json, re
R=_W+'real/'
MOCK=open(_T+'t6.py',encoding='utf-8').read().split('MOCK = """')[1].split('"""')[0]
truth=json.load(open(R+'ep2/truth_cues.json'))
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(); errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.add_init_script(MOCK % "false")
    pg.goto("http://localhost:8765/test.html"); time.sleep(1)
    pg.set_input_files("#fVideo",R+'ep2/ep2_late.mkv')
    for i in range(120):
        time.sleep(1)
        if 'Concluído' in pg.inner_text("#ffMsg"): break
    t0=time.time(); pg.click("#bPT"); seen=set()
    for i in range(600):
        time.sleep(0.5)
        m=pg.inner_text("#ptMsg") if pg.is_visible("#ptMsg") else ""
        if m[:30] not in seen and m: seen.add(m[:30]); print(round(time.time()-t0),'s |',m[:150])
        if m.startswith("Concluído") or (m and not pg.is_visible("#bPTStop") and i>4): break
    print('SYNC:',pg.inner_text("#asMsg2")[:220])
    got=pg.evaluate("__d.cues.map(c=>[c.orig||c.t,c.s])")
    e=[]
    for (t,s) in got:
        m=re.search(r'number (\d+)',t)
        if m: e.append(abs(s-truth[int(m[1])-1]['s']))
    e.sort(); print(f'erro: mediana {e[len(e)//2]:.2f} s · ≤0,25 s {100*sum(x<=0.25 for x in e)/len(e):.0f}% · máx {e[-1]:.1f} s ({len(e)} linhas)')
    print('ERRS',errs); b.close()
