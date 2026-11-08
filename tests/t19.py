"""v14: vídeo aberto (falas já detetadas) + legenda em ficheiro de outra versão → tradução em tempo real + acerto automático."""
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__)) + '/'  # pasta dos testes
_W = _os.environ.get('LEGENDARIO_MEDIA', _T + 'media').rstrip('/') + '/'  # dados de ensaio
from playwright.sync_api import sync_playwright
import time, json, re, sys
S=_W+''; R=S+'real/'
MOCK=open(_T+'t16.py',encoding='utf-8').read().split('MOCK = """')[1].split('"""')[0]
def run(label,ep,video,srt):
    truth=json.load(open(R+ep+'/truth_cues.json'))
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(); errs=[]
        pg.on("pageerror",lambda e:errs.append(str(e)))
        pg.add_init_script(MOCK); pg.goto("http://localhost:8765/test.html"); time.sleep(1)
        pg.set_input_files("#fVideo",R+ep+'/'+video)
        for i in range(300):
            time.sleep(1)
            if pg.evaluate("!!(__d.VS.masks)"): break
        print('==',label); m0=pg.inner_text("#ptMsg") if pg.is_visible("#ptMsg") else ""
        print('  antes da legenda:',m0[:140])
        t0=time.time(); pg.set_input_files("#fSub",R+ep+'/'+srt); m=""; first=None
        for i in range(600):
            time.sleep(0.25)
            if first is None and pg.evaluate("__d.cues.some(c=>c.orig!=null)"): first=round(time.time()-t0,1)
            m=pg.inner_text("#ptMsg") if pg.is_visible("#ptMsg") else ""
            if m.startswith("Concluído") or (m and i>8 and not pg.is_visible("#bPTStop")): break
        print(f'  1.ª tradução {first} s · fim {round(time.time()-t0,1)} s')
        print('  msg:',m[:300]); print('  sync:',pg.inner_text("#asMsg2")[:160])
        got=pg.evaluate("__d.cues.map(c=>[c.orig!=null?c.orig:c.t,c.s,c.orig!=null])")
        mp={}
        for t,s,tr in got: mp.setdefault(t.replace('\n',' '),s)
        e=sorted(abs(mp[c['t']]-c['s']) for c in truth if c['t'] in mp)
        if e: print(f'  erro: mediana {e[len(e)//2]:.2f} s · ≤0,25 s {100*sum(x<=0.25 for x in e)/len(e):.0f}% · máx {e[-1]:.1f} s ({len(e)} linhas) · traduzidas {sum(1 for x in got if x[2])}/{len(got)}')
        print('  erros:',errs[:3]); b.close()
w=sys.argv[1] if len(sys.argv)>1 else 'all'
if w in ('1','all'): run('5.1 com vozes de fundo · legenda de outra versão (troços)','ep4','ep4_51.mkv','piece.srt')
if w in ('2','all'): run('estéreo · legenda de outro episódio','ep4','ep4_20.mkv','wrong.srt')
