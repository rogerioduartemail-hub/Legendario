"""v16: vários formatos de som — DTS, TrueHD, MP2, WMA (tempo real) e AAC (direto)."""
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__)) + '/'  # pasta dos testes
_W = _os.environ.get('LEGENDARIO_MEDIA', _T + 'media').rstrip('/') + '/'  # dados de ensaio
from playwright.sync_api import sync_playwright
import time
S=_W+'';R=S+'real/codecs/'
TAP="""()=>{if(window.__an||!__d.RA.ctx)return !!window.__an;const an=__d.RA.ctx.createAnalyser();an.fftSize=4096;__d.RA.gain.connect(an);window.__an=an;return true;}"""
RMS="""()=>{if(!window.__an)return -1;const a=new Float32Array(4096);__an.getFloatTimeDomainData(a);let s=0;for(const x of a)s+=x*x;return Math.sqrt(s/a.length);}"""
with sync_playwright() as p:
    for f in ["dts.mkv","truehd.mkv","mp2.mkv","wma.mkv","aac.mkv"]:
        b=p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"]);pg=b.new_page();errs=[]
        pg.on("pageerror",lambda e:errs.append(str(e)))
        pg.add_init_script("localStorage.setItem('legendario_auto2','0')");pg.goto("http://localhost:8765/test.html");time.sleep(0.8)
        t0=time.time();pg.set_input_files("#fVideo",R+f);st=None
        for i in range(100):
            time.sleep(0.1);st=pg.evaluate("__d.VS.audioState")
            if st in("live","ok","error"):break
        ready=round(time.time()-t0,1)
        for i in range(60):
            time.sleep(0.1)
            if st!="live" or pg.evaluate("__d.RA.ready"):break
        pg.click("#bPlay");time.sleep(0.4);pg.evaluate(TAP);lv=[]
        for k in range(6):
            time.sleep(0.5);lv.append(round(pg.evaluate(RMS),3))
        dec=pg.evaluate("__d.RA.stat.n?Math.round(__d.RA.stat.ms/__d.RA.stat.n):0")
        print(f"{f:11} estado {st:5} ({ready} s) | {pg.inner_text('#vSound').replace(chr(10),' ')[:95]}")
        print(f"            nível do som a tocar: {lv} | mudo: {pg.evaluate('__d.video.muted')} | bloco médio {dec} ms | erros {errs[:2]}")
        b.close()
