"""Tradução em tempo real (v14): DeepL simulado, prioridade à posição atual, salto, falhas, legenda dupla, memória, parar, anular."""
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__)) + '/'  # pasta dos testes
_W = _os.environ.get('LEGENDARIO_MEDIA', _T + 'media').rstrip('/') + '/'  # dados de ensaio
from playwright.sync_api import sync_playwright
import time, sys, json, re
S = _W+''
T = S + 'test/'
MOCK = """
window.__log=[];window.__calls={deepl:0,claude:0,perm:0,manage:0};
window.__cfg=Object.assign({lat:250,fail:null,perm:"granted",listed:true,noSample:false},JSON.parse(localStorage.getItem("__cfg")||"{}"));
window.claude={use:async(name)=>{
  if(name==="mcp")return {
    callTool:async(srv,tool,args)=>{window.__calls.deepl++;window.__log.push({srv,tool,n:args.text.length,first:args.text[0],ctx:args.context||null,src:args.sourceLang||null,at:performance.now()});
      await new Promise(r=>setTimeout(r,window.__cfg.lat));
      if(window.__cfg.fail)throw {code:window.__cfg.fail,message:"simulado"};
      return {payload:{translations:[{targetLang:args.targetLangs[0],translations:args.text.map(t=>({detectedSourceLanguage:"EN",text:"PT: "+t}))}]}};},
    listTools:async(s)=>({servers:window.__cfg.listed?[{server:"DeepL",authStatus:"connected",tools:[{name:"translate-text",description:""}]}]:[]})};
  if(name==="permissions")return {state:async(n)=>window.__cfg.perm,request:async(ns)=>{window.__calls.perm++;window.__cfg.perm="granted";return {"mcp:DeepL":"granted"};},manage:async()=>{window.__calls.manage++;}};
  if(name==="sample"){if(window.__cfg.noSample)return null;return {json:async(prompt)=>{window.__calls.claude++;await new Promise(r=>setTimeout(r,window.__cfg.lat));const arr=JSON.parse(prompt.slice(prompt.lastIndexOf("\\n[")+1));return arr.map(o=>({i:o.i,t:"CL: "+o.t}));}};}
  return null;}};
"""


def page(p, cfg=None, keep=None):
    b = keep or p.chromium.launch()
    ctx = b.new_context()
    pg = ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" and "ERR_TUNNEL" not in m.text else None)
    pg.add_init_script(MOCK)
    pg.goto("http://localhost:8765/test.html")
    pg.evaluate("c=>{localStorage.setItem('__cfg',JSON.stringify(c||{}))}", cfg or {})
    pg.reload(); time.sleep(0.8)
    return b, ctx, pg, errs


def wait_done(pg, secs=60, key="Concluído"):
    t0 = time.time(); m = ""
    while time.time() - t0 < secs:
        m = pg.inner_text("#ptMsg") if pg.is_visible("#ptMsg") else ""
        busy = pg.is_visible("#bPTStop")
        if (m.startswith(key) or (m and not busy and time.time() - t0 > 1.5)): break
        time.sleep(0.25)
    return m, round(time.time() - t0, 1)


def stats(pg):
    return pg.evaluate("""()=>{const c=__d.cues;return {n:c.length,tr:c.filter(x=>x.orig!=null).length,
      first:c.slice(0,2).map(x=>x.t),file:__d.fileName,undo:__d.undo.length}}""")


def A(p):
    print("== A: legenda EN aberta (sem vídeo) → tradução automática")
    b, ctx, pg, errs = page(p)
    t0 = time.time(); pg.set_input_files("#fSub", T + "en400.srt")
    # tempo até à 1.ª linha traduzida
    first = None
    for i in range(200):
        if pg.evaluate("__d.cues.length&&__d.cues[0].orig!=null"): first = round(time.time() - t0, 2); break
        time.sleep(0.05)
    m, dt = wait_done(pg)
    st = stats(pg); log = pg.evaluate("__log.map(x=>[x.n,x.first.slice(0,22),x.src,!!x.ctx])")
    print("  1.ª linha traduzida ao fim de", first, "s | concluído em", dt, "s")
    print("  pedidos:", len(log), "| tamanhos:", [x[0] for x in log][:8], "… | 1.º pedido começa em:", log[0][1], "| língua:", log[0][2])
    print("  msg:", m[:200])
    print("  ", st)
    print("  2 linhas (texto partido volta a ser 2 linhas):", pg.evaluate("__d.cues[3].t"), "|", pg.evaluate("__d.cues[5].t"))
    pg.evaluate("__d.seekTo(__d.cues[2].s+0.2)"); time.sleep(0.2)
    print("  legenda no vídeo:", pg.inner_text("#overlay"))
    print("  estado DeepL:", pg.inner_text("#dlState"), "| erros:", errs[:3])
    ctx.close(); b.close()


def B(p):
    print("== B: prioridade à posição atual e salto no vídeo")
    b, ctx, pg, errs = page(p, {"lat": 700})
    pg.set_input_files("#fSub", T + "en400.srt")
    time.sleep(1.2)
    pg.evaluate("__d.seekTo(700)")
    idx = pg.evaluate("__d.cues.findIndex(c=>c.e>700)")
    t_seek = pg.evaluate("performance.now()")
    m, dt = wait_done(pg, 90)
    log = pg.evaluate("__log.map(x=>[Math.round(x.at),x.n,x.first])")
    after = [x for x in log if x[0] > t_seek]
    num = lambda s: int(re.search(r"number (\d+)", s).group(1)) if re.search(r"number (\d+)", s) else -1
    print("  linha na posição 700 s: n.º", idx + 1)
    print("  pedidos depois do salto (início, tamanho):", [(num(x[2]), x[1]) for x in after[:6]])
    d = round((after[0][0] - t_seek) / 1000, 2) if after else None
    seen = None
    for x in after:
        if num(x[2]) and abs(num(x[2]) - (idx + 1)) <= 3: seen = round((x[0] - t_seek) / 1000, 2); break
    print("  1.º pedido para a nova posição ao fim de", seen, "s | msg:", m[:120], "| erros:", errs[:3])
    ctx.close(); b.close()


def C(p):
    print("== C: legenda dupla")
    b, ctx, pg, errs = page(p)
    pg.check("#dualSub")
    pg.set_input_files("#fSub", T + "en40.srt"); wait_done(pg)
    pg.evaluate("__d.seekTo(__d.cues[1].s+0.2)"); time.sleep(0.2)
    print("  overlay:", pg.inner_html("#overlay")[:220])
    pg.uncheck("#dualSub"); time.sleep(0.2)
    print("  sem dupla:", pg.inner_html("#overlay")[:160], "| erros:", errs[:3])
    ctx.close(); b.close()


def D(p):
    print("== D: DeepL sem autorização → Claude; botão «Autorizar o DeepL»")
    b, ctx, pg, errs = page(p, {"fail": "approval_required", "perm": "prompt"})
    pg.set_input_files("#fSub", T + "en40.srt"); m, dt = wait_done(pg)
    print("  msg:", m[:330])
    print("  linhas:", pg.evaluate("__d.cues[0].t"), "| chamadas:", pg.evaluate("__calls"))
    vis = pg.is_visible("#bDlFix"); print("  botão:", vis, pg.inner_text("#bDlFix") if vis else "", "| estado:", pg.inner_text("#dlState"))
    if vis:
        pg.click("#bDlFix"); time.sleep(0.5)
        print("  depois de autorizar:", pg.inner_text("#dlState"), "| pedidos de autorização:", pg.evaluate("__calls.perm"), "| botão:", pg.is_visible("#bDlFix"))
    print("  erros:", errs[:3]); ctx.close(); b.close()


def E(p):
    print("== E: DeepL não ligado e Claude indisponível")
    b, ctx, pg, errs = page(p, {"fail": "server_not_connected", "listed": False, "noSample": True})
    pg.set_input_files("#fSub", T + "en40.srt"); m, dt = wait_done(pg)
    print("  msg:", m[:330]); print("  estado:", pg.inner_text("#dlState"), "| erros:", errs[:3])
    ctx.close(); b.close()


def F(p):
    print("== F: memória de traduções (2.ª vez: sem pedidos ao DeepL)")
    b = p.chromium.launch(); ctx = b.new_context(); pg = ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.add_init_script(MOCK); pg.goto("http://localhost:8765/test.html"); time.sleep(0.8)
    pg.set_input_files("#fSub", T + "en400.srt"); m1, d1 = wait_done(pg)
    c1 = pg.evaluate("__calls.deepl")
    pg.reload(); time.sleep(0.8)
    pg.set_input_files("#fSub", T + "en400.srt"); m2, d2 = wait_done(pg)
    c2 = pg.evaluate("__calls.deepl")
    print(f"  1.ª vez: {c1} pedidos, {d1} s | 2.ª vez: {c2} pedidos, {d2} s")
    print("  msg:", m2[:160], "| erros:", errs[:3]); ctx.close(); b.close()


def G(p):
    print("== G: legenda já em PT-PT")
    b, ctx, pg, errs = page(p)
    pg.set_input_files("#fSub", T + "ptpt.srt"); m, dt = wait_done(pg)
    print("  msg:", m[:160], "| pedidos:", pg.evaluate("__calls.deepl"), "| erros:", errs[:3]); ctx.close(); b.close()


def H(p):
    print("== H: separador «Traduzir» (manual, com revisão)")
    b, ctx, pg, errs = page(p)
    pg.uncheck("#ptAuto")
    pg.set_input_files("#fSub", T + "en40.srt"); time.sleep(1)
    print("  automático desligado → pedidos:", pg.evaluate("__calls.deepl"))
    pg.click(".tab[data-tab=tr]"); pg.click("#bTrGo")
    for i in range(80):
        if "Concluído" in pg.inner_text("#trStatus"): break
        time.sleep(0.25)
    print("  estado:", pg.inner_text("#trStatus")[:140])
    print("  revisão:", pg.evaluate("__d.cues.filter(c=>c.tr).length"), "linhas | antes de aplicar:", pg.evaluate("__d.cues[0].t"))
    pg.click("#bTrApply"); time.sleep(0.3)
    print("  depois de aplicar:", pg.evaluate("__d.cues[0].t"), "| erros:", errs[:3])
    pg.evaluate("localStorage.setItem('legendario_auto2','1')"); ctx.close(); b.close()


def I(p):
    print("== I: «Parar» a meio")
    b, ctx, pg, errs = page(p, {"lat": 900})
    pg.set_input_files("#fSub", T + "en400.srt"); time.sleep(3)
    pg.click("#bPTStop"); time.sleep(1.5)
    st = stats(pg)
    print("  msg:", pg.inner_text("#ptMsg")[:160], "| traduzidas:", st["tr"], "de", st["n"], "| RT ligado:", pg.evaluate("__d.RT.on"))
    n1 = pg.evaluate("__calls.deepl"); time.sleep(2); n2 = pg.evaluate("__calls.deepl")
    print("  pedidos depois de parar:", n2 - n1, "| erros:", errs[:3]); ctx.close(); b.close()


def J(p):
    print("== J: «Anular» durante a tradução")
    b, ctx, pg, errs = page(p, {"lat": 900})
    pg.set_input_files("#fSub", T + "en400.srt"); time.sleep(3)
    pg.click("#bUndo"); time.sleep(1.5)
    st = stats(pg)
    print("  traduzidas:", st["tr"], "| 1.ª linha:", st["first"][0], "| RT:", pg.evaluate("__d.RT.on"), "| msg:", pg.inner_text("#ptMsg")[:100], "| erros:", errs[:3])
    ctx.close(); b.close()


def K(p):
    print("== K: filme com legenda EN inserida → tudo automático")
    b, ctx, pg, errs = page(p)
    t0 = time.time(); pg.set_input_files("#fVideo", T + "test.mkv")
    m, dt = wait_done(pg, 180)
    st = stats(pg)
    print("  ", round(time.time() - t0), "s | msg:", m[:260]); print("  ", st, "| erros:", errs[:3])
    ctx.close(); b.close()


def L(p):
    print("== L: abrir outra legenda a meio da tradução")
    b, ctx, pg, errs = page(p, {"lat": 900})
    pg.set_input_files("#fSub", T + "en400.srt"); time.sleep(2.2)
    pg.set_input_files("#fSub", T + "en40.srt")
    m, dt = wait_done(pg, 60)
    time.sleep(1.5); m = pg.inner_text("#ptMsg")
    st = stats(pg)
    print("  msg:", m[:140], "| linhas:", st["n"], "traduzidas:", st["tr"], "| ficheiro:", st["file"], "| RT:", pg.evaluate("__d.RT.on"), "| erros:", errs[:3])
    ctx.close(); b.close()


def M(p):
    print("== M: abrir um filme a meio da tradução de outra legenda")
    b, ctx, pg, errs = page(p, {"lat": 900})
    pg.set_input_files("#fSub", T + "en400.srt"); time.sleep(2.2)
    pg.set_input_files("#fVideo", T + "test.mkv")
    for i in range(120):
        time.sleep(0.5)
        m = pg.inner_text("#ptMsg") if pg.is_visible("#ptMsg") else ""
        if m.startswith("Concluído") and pg.evaluate("__d.cues.length")==3: break
    st = stats(pg)
    print("  msg:", m[:140], "| linhas:", st["n"], "traduzidas:", st["tr"], "| 1.ª:", st["first"][0], "| erros:", errs[:3])
    ctx.close(); b.close()


w = sys.argv[1] if len(sys.argv) > 1 else "all"
with sync_playwright() as p:
    for k, f in [("A", A), ("B", B), ("C", C), ("D", D), ("E", E), ("F", F), ("G", G), ("H", H), ("I", I), ("J", J), ("K", K), ("L", L), ("M", M)]:
        if w == "all" or k in w:
            try: f(p)
            except Exception as ex: print("  FALHOU:", type(ex).__name__, str(ex)[:300])
