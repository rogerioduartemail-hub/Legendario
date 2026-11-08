"""Verificação automática ao abrir a legenda + botão «Acertar agora»; casos com vozes de fundo."""
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__)) + '/'  # pasta dos testes
_W = _os.environ.get('LEGENDARIO_MEDIA', _T + 'media').rstrip('/') + '/'  # dados de ensaio
from playwright.sync_api import sync_playwright
import time, sys, json, re
R = _W+'real/'


def errs_of(pg, ep):
    truth = json.load(open(R + ep + '/truth_cues.json'))
    got = pg.evaluate("__d.cues.map(c=>[c.t,c.s])")
    m = {}
    for t, s in got:
        m.setdefault(t.replace('\n', ' '), s)
    e = sorted(abs(m[c['t']] - c['s']) for c in truth if c['t'] in m)
    return f'mediana {e[len(e)//2]:.2f} s · ≤0,25 s {100*sum(x<=0.25 for x in e)/len(e):.0f}% · máx {e[-1]:.1f} s ({len(e)} linhas)'


def banner(label, ep, video, srt, click=True):
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(); errs = []; pg.add_init_script("localStorage.setItem('legendario_auto2','0')")
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("http://localhost:8765/test.html"); time.sleep(1)
        t0 = time.time(); pg.set_input_files("#fVideo", R + ep + '/' + video)
        # espera pela análise inicial (som convertido + deteção de fala)
        for i in range(300):
            time.sleep(1)
            if pg.evaluate("!!(__d.VS.masks)"): break
        print(f'== {label}\n  falas detetadas ao fim de {round(time.time()-t0)} s')
        pg.set_input_files("#fSub", R + ep + '/' + srt)
        msg = ''
        for i in range(60):
            time.sleep(0.5)
            msg = pg.inner_text("#asMsg2")
            if msg: break
        print('  aviso:', msg or '(nenhum)', '| botão:', pg.inner_text(".bSyncForce >> nth=0") if pg.is_visible(".bSyncForce >> nth=0") else '-')
        if click and pg.is_visible(".bSyncForce >> nth=0"):
            pg.click(".bSyncForce >> nth=0"); time.sleep(1)
            print('  depois:', pg.inner_text("#asMsg2")[:200])
            print('  erro:', errs_of(pg, ep))
        print('  erros da página:', errs[:3]); b.close()


def button(label, ep, video, srt):
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(); errs = []; pg.add_init_script("localStorage.setItem('legendario_auto2','0')")
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("http://localhost:8765/test.html"); time.sleep(1)
        pg.set_input_files("#fVideo", R + ep + '/' + video); time.sleep(3)
        pg.set_input_files("#fSub", R + ep + '/' + srt); time.sleep(1)
        t1 = time.time(); pg.click(".bSync >> nth=0"); msg = ''
        for i in range(400):
            time.sleep(0.5); msg = pg.inner_text("#asMsg2")
            if any(k in msg for k in ('Sincronizado', 'incerto', 'já está', 'Não foi')): break
        print(f'== {label}\n  {round(time.time()-t1)} s | {msg[:230]}\n  erro: {errs_of(pg, ep)}\n  erros da página: {errs[:3]}'); b.close()


w = sys.argv[1] if len(sys.argv) > 1 else 'all'
if w in ('1', 'all'): banner('5.1 E-AC3 com vozes de fundo · troços → aviso automático', 'ep4', 'ep4_51.mkv', 'piece.srt')
if w in ('2', 'all'): button('estéreo com vozes de fundo · troços (botão)', 'ep4', 'ep4_20.mkv', 'piece.srt')
if w in ('3', 'all'): button('estéreo com vozes de fundo · outro episódio (botão)', 'ep4', 'ep4_20.mkv', 'wrong.srt')
if w in ('4', 'all'): banner('5.1 AC3 · legenda já certa → sem aviso', 'ep1', 'ep1_51.mkv', 'ok.srt', click=False)
