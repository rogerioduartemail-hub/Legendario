import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__)) + '/'  # pasta dos testes
_W = _os.environ.get('LEGENDARIO_MEDIA', _T + 'media').rstrip('/') + '/'  # dados de ensaio
from playwright.sync_api import sync_playwright
import time, json, sys

MOCK = """
window.__calls = {deepl:0, claude:0};
window.__failDeepl = %s;
window.claude = {use: async (name) => {
  if (name === "mcp") return {callTool: async (srv, tool, args) => {
    window.__calls.deepl++;
    if (window.__failDeepl) throw {code: "approval_required"};
    return {payload: {translations: [{translations: args.text.map(t => ({text: "[PT] " + t}))}]}};
  }};
  if (name === "sample") return {json: async (prompt) => {
    window.__calls.claude++;
    const arr = JSON.parse(prompt.slice(prompt.lastIndexOf("\\n[") + 1));
    return arr.map(o => ({i: o.i, t: "[CL] " + o.t}));
  }};
  return null;
}};
"""

def run(label, video, sub, fail_deepl=False, wait_for="Concluído", extra=None):
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.add_init_script(MOCK % ("true" if fail_deepl else "false"))
        pg.goto("http://localhost:8765/test.html"); time.sleep(1)
        if video: pg.set_input_files("#fVideo", video)
        if sub: pg.set_input_files("#fSub", sub); time.sleep(1)
        if extra: extra(pg)
        pg.click("#bPT")
        msg = ""
        for i in range(180):
            time.sleep(1)
            msg = pg.inner_text("#ptMsg") if pg.is_visible("#ptMsg") else ""
            if msg.startswith(wait_for) or (wait_for == "ANY" and msg and not pg.is_visible("#bPTStop")): break
            if msg and not pg.is_visible("#bPTStop") and i > 3: break
        lines = pg.evaluate("[...document.querySelectorAll('#list .tx, #list textarea')].slice(0,3).map(x=>x.value)")
        calls = pg.evaluate("window.__calls")
        print(f"== {label}\n  msg: {msg}\n  first lines: {lines}\n  calls: {calls}\n  save btn visible: {pg.is_visible('#bPTSave')} | tab exp: {pg.get_attribute('.tab[data-tab=exp]','aria-selected')}\n  ERRS: {errs}")
        b.close()

which = sys.argv[1] if len(sys.argv) > 1 else "all"
if which in ("a", "all"): run("A: filme com legenda EN inserida, DeepL", "../test/test.mkv", None)
if which in ("b", "all"): run("B: DeepL falha -> Claude", "../test/test.mkv", None, fail_deepl=True)
if which in ("c", "all"): run("C: filme sem legendas", "../test/nosub.mkv", None, wait_for="Este filme")
if which in ("d", "all"): run("D: legenda PT aberta", None, "../test/pt.srt", wait_for="A legenda já")
if which in ("e", "all"): run("E: legenda EN externa sem filme", None, "../test/in.srt")

def auto_on(pg): pg.evaluate("localStorage.setItem('legendario_auto','1')")
if which in ("f", "all2"): run("F: PT-PT longa", None, "../test/ptpt.srt", wait_for="A legenda já")
if which in ("g", "all2"): run("G: PT-BR -> PT-PT (Claude)", None, "../test/ptbr.srt")
if which in ("h", "all2"): run("H: EN 40 linhas sem filme", None, "../test/en40.srt")
