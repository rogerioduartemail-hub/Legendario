"""Teste da página: abrir episódio, abrir legenda perturbada, sincronizar automaticamente, medir o erro."""
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__)) + '/'  # pasta dos testes
_W = _os.environ.get('LEGENDARIO_MEDIA', _T + 'media').rstrip('/') + '/'  # dados de ensaio
from playwright.sync_api import sync_playwright
import time, sys, json, re

R = _W+'real/'


def parse_srt(txt):
    out = {}
    for b in re.split(r'\n\s*\n', txt.strip()):
        L = b.strip().split('\n')
        if len(L) < 3:
            continue
        m = re.match(r'(\d+):(\d+):(\d+),(\d+)', L[1])
        if not m:
            continue
        t = int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) + int(m[4]) / 1000
        out.setdefault(' '.join(L[2:]).strip(), t)
    return out


def run(label, video, srt, ep, wait_first=True):
    truth = json.load(open(R + ep + '/truth_cues.json'))
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append('console: ' + m.text) if m.type in ('error', 'warning') else None)
        pg.goto("http://localhost:8765/test.html"); time.sleep(1)
        t0 = time.time()
        pg.set_input_files("#fVideo", R + ep + '/' + video)
        if wait_first:
            for i in range(300):
                time.sleep(1)
                m = pg.inner_text("#ffMsg") if pg.query_selector("#ffMsg") else ''
                if 'Concluído' in m or 'erro' in m.lower():
                    break
            print(f'== {label}\n  análise inicial: {round(time.time() - t0)} s | {m[:120]}')
        else:
            time.sleep(4); print(f'== {label}')
        pg.set_input_files("#fSub", R + ep + '/' + srt); time.sleep(1)
        t1 = time.time(); pg.click(".bSync >> nth=0"); seen = set(); msg = ''
        for i in range(600):
            time.sleep(0.5)
            msg = pg.inner_text("#asMsg2")
            k = msg[:28]
            if k and k not in seen:
                seen.add(k)
                if 'Sincronizado' not in msg and 'incerto' not in msg and 'já está' not in msg:
                    print(f'  {round(time.time() - t1)} s | {msg[:110]}')
            if 'Sincronizado' in msg or 'incerto' in msg or 'já está' in msg or 'Não foi' in msg:
                break
        print(f'  sincronização: {round(time.time() - t1, 1)} s\n  MENSAGEM: {msg}')
        pg.click(".tab[data-tab=exp]"); time.sleep(0.5)
        got = parse_srt(pg.inner_text("#preview")) if True else {}
        # pré-visualização pode estar truncada a 20000 caracteres: usar o que houver
        e = sorted(abs(got[c['t']] - c['s']) for c in truth if c['t'] in got)
        if e:
            med = e[len(e) // 2]
            print(f'  erro: mediana {med:.2f} s · ≤0,25 s {100 * sum(x <= 0.25 for x in e) / len(e):.0f}% · ≤0,5 s {100 * sum(x <= 0.5 for x in e) / len(e):.0f}% · máx {e[-1]:.1f} s ({len(e)} linhas)')
        print('  erros da página:', [x for x in errs if 'TUNNEL' not in x][:4])
        b.close()


which = sys.argv[1] if len(sys.argv) > 1 else 'all'
if which in ('1', 'all'): run('5.1 AC3 · troços + desvio 12 s + lixo', 'ep1_51.mkv', 'piece.srt', 'ep1')
if which in ('2', 'all'): run('estéreo AAC (música alta) · velocidade 25→23,976 + 1,2 s', 'ep2_20.mkv', 'rate.srt', 'ep2', wait_first=False)
if which in ('3', 'all'): run('estéreo · troços', 'ep2_20.mkv', 'piece.srt', 'ep2', wait_first=False)
if which in ('4', 'all'): run('estéreo · legenda de outro episódio', 'ep2_20.mkv', 'wrong.srt', 'ep2', wait_first=False)
if which in ('5', 'all'): run('5.1 · já certa', 'ep1_51.mkv', 'ok.srt', 'ep1')
