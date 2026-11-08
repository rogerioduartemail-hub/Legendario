"""v14: filme real (legenda inserida 1,6 s atrasada) → tudo automático: tradução em tempo real + acerto dos tempos."""
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__)) + '/'  # pasta dos testes
_W = _os.environ.get('LEGENDARIO_MEDIA', _T + 'media').rstrip('/') + '/'  # dados de ensaio
from playwright.sync_api import sync_playwright
import time, json, re, sys
S = _W+''
R = S + 'real/'
MOCK = open(_T+'t16.py', encoding='utf-8').read().split('MOCK = """')[1].split('"""')[0]
ep = sys.argv[1] if len(sys.argv) > 1 else 'ep2'
video = sys.argv[2] if len(sys.argv) > 2 else 'ep2_late.mkv'
truth = json.load(open(R + ep + '/truth_cues.json'))
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.add_init_script(MOCK)
    pg.goto("http://localhost:8765/test.html"); time.sleep(1)
    t0 = time.time(); pg.set_input_files("#fVideo", R + ep + '/' + video)
    ev = {}; seen = set(); m = ""
    for i in range(1200):
        time.sleep(0.5)
        st = pg.evaluate("({n:__d.cues.length,tr:__d.cues.filter(c=>c.orig!=null).length,busy:!document.querySelector('#bPTStop').hidden})")
        if st['n'] > 3 and 'legenda' not in ev: ev['legenda'] = round(time.time() - t0, 1)
        if st['tr'] > 0 and '1ª tradução' not in ev: ev['1ª tradução'] = round(time.time() - t0, 1)
        sm = pg.inner_text("#asMsg2") if pg.is_visible("#asMsg2") else ""
        if sm.startswith("Sincronizado") and 'tempos acertados' not in ev: ev['tempos acertados'] = round(time.time() - t0, 1)
        m = pg.inner_text("#ptMsg") if pg.is_visible("#ptMsg") else ""
        if m[:28] not in seen and m: seen.add(m[:28]); print(round(time.time() - t0), 's |', m[:150])
        if m.startswith("Concluído") or (m and not st['busy'] and i > 20 and 'legenda' in ev): break
    print('momentos:', ev)
    print('FINAL:', m[:300])
    print('SYNC:', pg.inner_text("#asMsg2")[:200])
    got = pg.evaluate("__d.cues.map(c=>[c.orig!=null?c.orig:c.t,c.s,c.orig!=null])")
    e = []
    for (t, s, tr) in got:
        mm = re.search(r'number (\d+)', t)
        if mm: e.append(abs(s - truth[int(mm[1]) - 1]['s']))
    e.sort()
    if e: print(f'erro: mediana {e[len(e)//2]:.2f} s · ≤0,25 s {100*sum(x<=0.25 for x in e)/len(e):.0f}% · máx {e[-1]:.1f} s ({len(e)} linhas) · traduzidas {sum(1 for x in got if x[2])}/{len(got)}')
    print('ERRS', errs[:3]); b.close()
