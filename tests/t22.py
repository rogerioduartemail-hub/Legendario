"""v16: som descodificado em tempo real (AC3/E-AC3) — sem conversão; arranque, salto, pausa, ritmo, deriva, faixas."""
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__)) + '/'  # pasta dos testes
_W = _os.environ.get('LEGENDARIO_MEDIA', _T + 'media').rstrip('/') + '/'  # dados de ensaio
from playwright.sync_api import sync_playwright
import time, sys
S=_W+'';R=S+'real/'
TAP="""()=>{if(window.__an||!__d.RA.ctx)return !!window.__an;const an=__d.RA.ctx.createAnalyser();an.fftSize=4096;__d.RA.gain.connect(an);window.__an=an;return true;}"""
RMS="""()=>{if(!window.__an)return -1;const a=new Float32Array(4096);__an.getFloatTimeDomainData(a);let s=0;for(const x of a)s+=x*x;return Math.sqrt(s/a.length);}"""
ST="""()=>{const R=__d.RA,v=__d.video;const m=R.ctx?R.V+(R.ctx.currentTime-R.C)*R.rate:null;
 return {estado:__d.VS.audioState,on:R.on,pronto:R.ready,blocos:R.chunks.map(c=>[+c.s.toFixed(1),+c.d.toFixed(1),!!c.src]),a_tocar:R.playing,
  t:+v.currentTime.toFixed(2),desvio_ms:m==null?null:Math.round((m-v.currentTime)*1000),ctx:R.ctx&&R.ctx.state,mudo:v.muted,decod:R.stat.n,ms_medio:R.stat.n?Math.round(R.stat.ms/R.stat.n):0}}"""
def run(label,video,sub=False):
    with sync_playwright() as p:
        b=p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"]);pg=b.new_page();errs=[]
        pg.on("pageerror",lambda e:errs.append(str(e)));pg.on("console",lambda m:errs.append("console:"+m.text) if m.type=="error" and "TUNNEL" not in m.text else None)
        pg.add_init_script("localStorage.setItem('legendario_auto2','0')")
        pg.goto("http://localhost:8765/test.html");time.sleep(0.8)
        print("==",label)
        t0=time.time();pg.set_input_files("#fVideo",R+video)
        ready=None;seen=set()
        for i in range(200):
            time.sleep(0.1);st=pg.evaluate(ST)
            m=pg.inner_text("#vSound") if pg.is_visible("#vSound") else ""
            if m and m not in seen:seen.add(m);print("  ",round(time.time()-t0,1),"s |",m[:150])
            if st["pronto"] and ready is None:ready=round(time.time()-t0,1);break
        print("  som pronto ao fim de",ready,"s |",pg.evaluate(ST))
        pg.click("#bPlay");time.sleep(0.3);pg.evaluate(TAP)
        for k in range(4):
            time.sleep(1);st=pg.evaluate(ST);print("   a tocar:",{x:st[x] for x in("t","desvio_ms","a_tocar","ctx","mudo")},"| nível",round(pg.evaluate(RMS),4),"| blocos",st["blocos"][:4])
        # salto
        ts=time.time();pg.evaluate("__d.seekTo(300)")
        got=None
        for i in range(60):
            time.sleep(0.05);st=pg.evaluate(ST)
            if any(c[0]<=300.05 and c[0]+c[1]>300.1 and c[2] for c in st["blocos"]):got=round(time.time()-ts,2);break
        time.sleep(1.2);st=pg.evaluate(ST)
        print("  salto para 5:00 → som ao fim de",got,"s | t",st["t"],"desvio",st["desvio_ms"],"ms | nível",round(pg.evaluate(RMS),4))
        # pausa e retoma
        pg.click("#bPlay");time.sleep(0.6);st=pg.evaluate(ST);print("  pausa: a tocar",st["a_tocar"],"| fontes ativas",sum(1 for c in st["blocos"] if c[2]),"| nível",round(pg.evaluate(RMS),4))
        pg.click("#bPlay");time.sleep(1.2);st=pg.evaluate(ST);print("  retoma: a tocar",st["a_tocar"],"| desvio",st["desvio_ms"],"ms | nível",round(pg.evaluate(RMS),4))
        # ritmo 1,5×
        pg.select_option("#speed","1.5");time.sleep(2);st=pg.evaluate(ST);print("  ritmo 1,5×: desvio",st["desvio_ms"],"ms | t",st["t"])
        pg.select_option("#speed","1");
        # tocar 20 s seguidos: deriva
        dv=[]
        for k in range(10):
            time.sleep(2);st=pg.evaluate(ST);dv.append(st["desvio_ms"])
        print("  20 s seguidos: desvios",dv,"| descodificações",st["decod"],"| média",st["ms_medio"],"ms por bloco")
        if sub:
            print("  legenda inserida:",pg.evaluate("__d.cues.length"),"linhas |",pg.inner_text("#ffMsg")[:120])
        print("  erros:",errs[:4]);b.close()
w=sys.argv[1] if len(sys.argv)>1 else "12"
if "1" in w: run("AC3 5.1 (H.264)","ep1/ep1_51.mkv")
if "2" in w: run("E-AC3 5.1","ep4/ep4_51.mkv")
if "3" in w: run("AC3 5.1 + legenda inserida (extração em paralelo)","ep1/ep1_sub.mkv",sub=True)
