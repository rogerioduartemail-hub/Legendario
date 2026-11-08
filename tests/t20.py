"""v15: corretor PT-PT (dicionário Hunspell AO90) — erros comuns, revisão palavra a palavra, corretor final no pipeline."""
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__)) + '/'  # pasta dos testes
_W = _os.environ.get('LEGENDARIO_MEDIA', _T + 'media').rstrip('/') + '/'  # dados de ensaio
from playwright.sync_api import sync_playwright
import time, sys, json
S=_W+''; T=S+'test/'
MOCK=open(_T+'t16.py',encoding='utf-8').read().split('MOCK = """')[1].split('"""')[0]
MOCK_PT=MOCK.replace('text:"PT: "+t','text:"Isto é óptimo: "+((t.match(/\\\\d+/)||["x"])[0])')
def page(p,mock=MOCK,auto=True):
    b=p.chromium.launch();ctx=b.new_context();pg=ctx.new_page();errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.on("console",lambda m:errs.append("console:"+m.text) if m.type=="error" and "TUNNEL" not in m.text else None)
    pg.add_init_script(mock)
    if not auto: pg.add_init_script("localStorage.setItem('legendario_auto2','0')")
    pg.goto("http://localhost:8765/test.html");time.sleep(0.8)
    return b,pg,errs
def texts(pg): return pg.evaluate("__d.cues.map(c=>c.t)")
def A(p):
    print("== A: «Corrigir erros comuns» (propostas)")
    b,pg,errs=page(p,auto=False)
    pg.set_input_files("#fSub",T+"ptErros.srt");time.sleep(0.8)
    pg.click(".tab[data-tab=check]");t0=time.time();pg.click("#bSpFix")
    for i in range(80):
        time.sleep(0.25)
        if "proposta" in pg.inner_text("#spInfo") or "Sem erros" in pg.inner_text("#spInfo") or "linha" in pg.inner_text("#spInfo"): break
    print("  ",round(time.time()-t0,1),"s |",pg.inner_text("#spInfo"))
    sug=pg.evaluate("Array.from(document.querySelectorAll('#sugg .r')).map(r=>[r.querySelector('.mono').textContent,r.querySelector('.new').innerText.replace(/\\n/g,' ⏎ ')])")
    for s in sug: print("   #"+s[0],s[1][:140])
    pg.click("#bSpellAll");time.sleep(0.4)
    t=texts(pg);print("  depois de aceitar todas:",t[0],"|",t[2].replace("\n"," ⏎ "),"|",t[3],"|",t[8])
    print("  erros:",errs[:3]);b.close()
def B(p):
    print("== B: revisão palavra a palavra (nomes incluídos)")
    b,pg,errs=page(p,auto=False)
    pg.set_input_files("#fSub",T+"ptErros.srt");time.sleep(0.8)
    pg.click(".tab[data-tab=check]");pg.uncheck("#spNames");pg.click("#bSpStart")
    for i in range(80):
        time.sleep(0.25)
        if pg.is_visible("#spBox") or "Sem palavras" in pg.inner_text("#spInfo"): break
    print("  ",pg.inner_text("#spInfo"))
    def cur():
        time.sleep(0.35)
        return pg.inner_text("#spWord") if pg.is_visible("#spBox") else None
    w=cur();log=[];undone=False
    for step in range(60):
        if not w: break
        to=pg.input_value("#spTo");line=pg.inner_text("#spPos")
        if w=="Severide": pg.click("#spAdd");act="adicionar"
        elif w=="Casey": pg.click("#spSkipAll");act="ignorar todas"
        elif w=="Hermann": pg.click("#spSkip");act="ignorar"
        elif w in("bombeirro","Bombeirro"): pg.fill("#spTo","bombeiro" if w=="bombeirro" else "Bombeiro");pg.click("#spChangeAll");act="alterar todas"
        elif w=="acção" and not undone:
            pg.click("#spChange");time.sleep(0.4);t1=pg.evaluate("__d.cues[3].t");pg.click("#spBack");time.sleep(0.4)
            print("   anular: depois de alterar →",t1,"| depois de anular →",pg.evaluate("__d.cues[3].t"),"| palavra:",pg.inner_text("#spWord"))
            undone=True;w=cur();continue
        elif w=="telhdo": pg.click("#spSugg button[data-s='telhado']");pg.click("#spChange");act="sugestão telhado"
        else: pg.click("#spChange");act="alterar"
        log.append(f"{w}→{to if act=='alterar' else act} ({line})")
        w=cur()
    print("  ","; ".join(log))
    print("  ",pg.inner_text("#spInfo"))
    t=texts(pg);print("  linhas:",t[7],"|",t[18],"|",t[3],"|",t[4],"|",t[23])
    print("  dicionário pessoal:",pg.evaluate("localStorage.getItem('legendario_userdict')"),"|",pg.inner_text("#spDict")[:60])
    # 2.ª verificação: Severide já não aparece (dicionário pessoal)
    pg.click("#bSpStart");time.sleep(1.5)
    print("  2.ª verificação:",pg.inner_text("#spInfo"),"| primeira palavra:",pg.inner_text("#spWord") if pg.is_visible("#spBox") else "-")
    print("  erros:",errs[:3]);b.close()
def C(p):
    print("== C: legenda PT com erros → corretor final automático")
    b,pg,errs=page(p)
    pg.set_input_files("#fSub",T+"ptErros.srt")
    m=""
    for i in range(120):
        time.sleep(0.25);m=pg.inner_text("#ptMsg") if pg.is_visible("#ptMsg") else ""
        if m and not pg.is_visible("#bPTStop") and i>4: break
    print("  msg:",m[:300]);print("  botão:",pg.is_visible("#bPTSpell"),pg.inner_text("#bPTSpell") if pg.is_visible("#bPTSpell") else "")
    t=texts(pg);print("  linhas:",t[0],"|",t[3],"|",t[5],"|",t[6],"|",t[10])
    if pg.is_visible("#bPTSpell"):
        pg.click("#bPTSpell");time.sleep(1.2)
        print("  revisão aberta:",pg.is_visible("#spBox"),"| palavra:",pg.inner_text("#spWord") if pg.is_visible("#spBox") else "-","|",pg.inner_text("#spInfo"))
    pg.click("#bUndo");time.sleep(0.3);print("  depois de «Anular»:",texts(pg)[0])
    print("  erros:",errs[:3]);b.close()
def D(p):
    print("== D: legenda EN → tradução (DeepL simulado com «óptimo») → corretor final")
    b,pg,errs=page(p,mock=MOCK_PT)
    pg.set_input_files("#fSub",T+"en40.srt");m=""
    for i in range(160):
        time.sleep(0.25);m=pg.inner_text("#ptMsg") if pg.is_visible("#ptMsg") else ""
        if m.startswith("Concluído"): break
    print("  msg:",m[:300]);t=texts(pg);print("  linhas:",t[:2],"| orig:",pg.evaluate("__d.cues[0].orig"))
    print("  erros:",errs[:3]);b.close()
def E(p):
    print("== E: dicionário indisponível → só espaços e pontuação")
    b,pg,errs=page(p)
    pg.route("**/dic/pt_PT.dic.txt",lambda r:r.abort())
    pg.set_input_files("#fSub",T+"ptErros.srt");m=""
    for i in range(120):
        time.sleep(0.25);m=pg.inner_text("#ptMsg") if pg.is_visible("#ptMsg") else ""
        if m and not pg.is_visible("#bPTStop") and i>4: break
    print("  msg:",m[:300]);print("  linhas:",texts(pg)[1],"|",texts(pg)[0])
    pg.evaluate("window.__sp=[];new MutationObserver(()=>window.__sp.push(document.querySelector('#spInfo').textContent)).observe(document.querySelector('#spInfo'),{childList:true,characterData:true,subtree:true})");pg.click(".tab[data-tab=check]");pg.click("#bSpStart");time.sleep(5);print("  sequência:",pg.evaluate("window.__sp"));print("  revisão:",pg.inner_text("#spInfo"),pg.evaluate("({ready:!!__d.SP.ready,w:!!__d.SP.w,pend:__d.SP.pend.size,seq:__d.SP.seq})"),"| botão desativado:",pg.is_disabled("#bSpStart"))
    print("  erros:",[e for e in errs if "dic" not in e][:3]);b.close()
def shots(p):
    for w,h,name in [(1280,900,'desk'),(390,844,'phone')]:
        b=p.chromium.launch();pg=b.new_page(viewport={'width':w,'height':h});pg.add_init_script(MOCK);pg.add_init_script("localStorage.setItem('legendario_auto2','0')")
        pg.goto("http://localhost:8765/test.html");time.sleep(0.8);pg.set_input_files("#fSub",T+"ptErros.srt");time.sleep(0.6)
        pg.click(".tab[data-tab=check]");pg.uncheck("#spNames");pg.click("#bSpStart");time.sleep(1.6)
        el=pg.query_selector("#p-check");el.screenshot(path=S+f'shot_sp_{name}.png');b.close()
w=sys.argv[1] if len(sys.argv)>1 else "ABCD"
with sync_playwright() as p:
    for k,f in [("A",A),("B",B),("C",C),("D",D),("E",E),("S",shots)]:
        if k in w:
            try: f(p)
            except Exception as ex: print("  FALHOU:",type(ex).__name__,str(ex)[:300])
