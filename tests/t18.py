"""v14: filme sem legendas → transcrição do som com linhas a aparecer (e a ser traduzidas) à medida que avança."""
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__)) + '/'  # pasta dos testes
_W = _os.environ.get('LEGENDARIO_MEDIA', _T + 'media').rstrip('/') + '/'  # dados de ensaio
from playwright.sync_api import sync_playwright
import time, sys
S = _W+''
MOCK = open(_T+'t16.py', encoding='utf-8').read().split('MOCK = """')[1].split('"""')[0]
video = sys.argv[1] if len(sys.argv) > 1 else S + 'test/speech_seq3.mkv'
model = sys.argv[2] if len(sys.argv) > 2 else 'tiny'
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.add_init_script(MOCK)
    pg.goto("http://localhost:8765/test.html"); time.sleep(1)
    pg.select_option("#asrModel", model)
    pg.set_input_files("#fVideo", video)
    for i in range(120):
        time.sleep(0.5)
        if pg.is_visible("#bPTAsr"): break
    print("OFERTA:", pg.inner_text("#ptMsg")[:330])
    t0 = time.time(); pg.click("#bPTAsr"); ev = {}; seen = set(); snaps = []
    for i in range(3600):
        time.sleep(0.5)
        st = pg.evaluate("({n:__d.cues.length,tr:__d.cues.filter(c=>c.orig!=null).length,asr:!!__d.VS.asr,busy:!document.querySelector('#bPTStop').hidden})")
        if st['n'] and '1ª linha' not in ev: ev['1ª linha'] = round(time.time() - t0, 1)
        if st['tr'] and '1ª tradução' not in ev: ev['1ª tradução'] = round(time.time() - t0, 1)
        if st['n'] and (not snaps or snaps[-1][1] != st['n']): snaps.append((round(time.time() - t0, 1), st['n'], st['tr']))
        m = pg.inner_text("#ptMsg") if pg.is_visible("#ptMsg") else ""
        k = m[:40]
        if k and k not in seen: seen.add(k); print(round(time.time() - t0), "s |", m[:200])
        if m.startswith("Concluído") or (m and not st['busy'] and i > 6): break
    print("momentos:", ev)
    print("evolução (s, linhas, traduzidas):", snaps[:14])
    print("FINAL:", m[:300])
    print("linhas:", pg.evaluate("__d.cues.slice(0,4).map(c=>[c.s.toFixed(2),c.t,c.orig])"))
    print("ERRS", errs[:5]); b.close()
