"""Reprodução com som convertido (AC3): relógio pelo som, vídeo acompanha, procura funciona."""
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__)) + '/'  # pasta dos testes
_W = _os.environ.get('LEGENDARIO_MEDIA', _T + 'media').rstrip('/') + '/'  # dados de ensaio
from playwright.sync_api import sync_playwright
import time
R=_W+'real/'
with sync_playwright() as p:
    b=p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"]); pg=b.new_page(); errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8765/test.html"); time.sleep(1)
    pg.set_input_files("#fVideo",R+'ep1/ep1_51.mkv')
    for i in range(120):
        time.sleep(1)
        if 'Concluído' in pg.inner_text("#ffMsg"): break
    print('análise:',pg.inner_text("#vSound"))
    pg.set_input_files("#fSub",R+'ep1/ok.srt'); time.sleep(1)
    pg.click("#bPlay"); 
    for k in range(6):
        time.sleep(1)
        print(pg.evaluate("({v:+__d.video.currentTime.toFixed(2),a:+__d.aud.currentTime.toFixed(2),ap:__d.aud.paused,ok:__d.audOk,t:document.getElementById('tNow').textContent,sub:document.getElementById('overlay').textContent})"))
    pg.evaluate("__d.seekTo(120)"); time.sleep(2)
    print('após procurar 120 s:',pg.evaluate("({v:+__d.video.currentTime.toFixed(2),a:+__d.aud.currentTime.toFixed(2),t:document.getElementById('tNow').textContent})"))
    print('ERRS',errs); b.close()
