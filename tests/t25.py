"""v18/v19: «Preparar envio p/ OpenSubtitles» (separador Guardar).
Reaproveita o window.claude simulado e os dados do t24 (OpenSubtitles na forma real do servidor).
Acrescenta: capacidade «downloads» que guarda o .zip em window.__saved, área de transferência autorizada
e um DeepL simulado que devolve frases em português de Portugal (para a deteção da língua funcionar).

Uso: python3 tests/t25.py [P1,P2,P3,P4,P6]"""
import base64, io, json, re, sys, time, zipfile
from playwright.sync_api import sync_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__)) + '/'  # pasta dos testes
exec(open(_T + 't24.py', encoding='utf-8').read().split('if __name__ == "__main__":')[0])

EXTRA = r"""
(()=>{const PT=%s;const use0=window.claude.use;window.__trn=0;
  window.claude.use=async(n)=>{
    if(n==="downloads")return {save:async(o)=>{window.__saved={filename:o.filename,data:Array.from(o.data)};return {};}};
    const r=await use0(n);
    if(n==="mcp"&&r){const ct=r.callTool;r.callTool=async(srv,tool,args)=>{
      if(srv==="DeepL"&&tool==="translate-text"){window.__calls.deepl++;await new Promise(z=>setTimeout(z,60));
        return {payload:{translations:[{targetLang:args.targetLangs[0],translations:args.text.map(t=>({detectedSourceLanguage:"EN",text:PT[(window.__trn++)%%PT.length]}))}]}};}
      return ct(srv,tool,args);};}
    return r;};})();
""" % json.dumps(PTPT, ensure_ascii=False)


def page2(p, cfg, osdata, auto=True):
    b = p.chromium.launch(); ctx = b.new_context(); errs = []
    ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin="http://localhost:8765")
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" and "ERR_TUNNEL" not in m.text and "Failed to load resource" not in m.text else None)
    pg.add_init_script(MOCK); pg.add_init_script(EXTRA)
    pg.goto("http://localhost:8765/test.html")
    pg.evaluate("([c,d,a])=>{localStorage.setItem('__cfg',JSON.stringify(c));localStorage.setItem('__osData',JSON.stringify(d));if(!a)localStorage.setItem('legendario_auto2','0');}", [cfg, osdata, auto])
    pg.reload(); time.sleep(1.2)
    return b, pg, errs


def prep(pg, wait_id=True):
    pg.click(".tab[data-tab='exp']"); pg.click("#bOsPrep")
    for _ in range(80):
        time.sleep(0.25)
        t = pg.inner_text("#osPrep") if pg.is_visible("#osPrep") else ""
        if t and (not wait_id or "A identificar" not in t): break
    return {
        "linhas": pg.evaluate("[...document.querySelectorAll('#osPrep .upl dt')].map(d=>d.textContent+': '+d.nextElementSibling.textContent)"),
        "avisos": pg.evaluate("[...document.querySelectorAll('#osPrep .uplw li')].map(l=>l.textContent)"),
        "comentario": pg.evaluate("document.querySelector('#osPrepCom')?.value||''"),
        "texto": pg.inner_text("#osPrep")}


def saved_zip(pg):
    for _ in range(40):
        time.sleep(0.25)
        z = pg.evaluate("window.__saved||null")
        if z: break
    if not z: return None, {}
    zf = zipfile.ZipFile(io.BytesIO(bytes(z["data"])))
    return z["filename"], {n: zf.read(n).decode("utf-8") for n in zf.namelist()}


def show(d):
    for l in d["linhas"]: print("   ", l)
    print("    avisos:", d["avisos"])
    print("    comentário:", d["comentario"])


def P1(p):
    print("== P1: sem legenda (exemplo inicial) → pede para abrir a legenda")
    b, pg, errs = page2(p, {}, data([], []))
    d = prep(pg)
    print("   ", d["texto"][:120].replace("\n", " | "))
    print("  ok:", "Abra ou crie a sua legenda primeiro" in d["texto"], "| erros:", errs[:3]); b.close()


def P2(p):
    print("== P2: S13E05 MeGusta · legenda inglesa incorporada traduzida pelo DeepL · IMDb pelo OpenSubtitles · guardar e copiar")
    b, pg, errs = page2(p, {}, data([], [503, 502, 501, 505, 504]))
    pg.set_input_files("#fVideo", V + "Chicago.Fire.S13E05.720p.HEVC.x265-MeGusta.mkv")
    m, dt, seen = wait_pt(pg)
    print("  autoPT:", m[:150])
    print("  VS.video / dur:", pg.evaluate("({v:__d.VS.video,dur:__d.VS.dur,hash:__d.VS.osHash})"), "| motores:", pg.evaluate("__d.trBy"))
    d = prep(pg); show(d)
    L = dict(x.split(": ", 1) for x in d["linhas"])
    form = pg.evaluate("document.querySelector('#osPrepForm')?.href||''")
    badw = pg.evaluate("[...document.querySelectorAll('#osPrep .uplw li.bad')].map(l=>l.textContent)")
    chk = {"título": L.get("Título") == "Chicago Fire — T13 E05",
           "imdb": L.get("ID no IMDB") == "1 (episódio) · série: 2",
           "idioma": L.get("Idioma", "").startswith("Português (Portugal) — escolha «Português (pt)»"),
           "nome original": L.get("Nome Original") == "Chicago.Fire.S13E05.720p.HEVC.x265-MeGusta",
           "ficheiro": L.get("Ficheiro da legenda") == "Chicago.Fire.S13E05.720p.HEVC.x265-MeGusta.pt.srt",
           "fps": L.get("FPS", "").startswith("10 (não existe na lista"),
           "caixas": L.get("Caixas a marcar") == "nenhuma",
           "tradução": L.get("Tradução", "").startswith("Automática (DeepL) — o OpenSubtitles não a aceita em português de Portugal"),
           "aviso IA": bool(badw) and "não aceita legendas traduzidas automaticamente ou por IA em português de Portugal" in badw[0],
           "origem": L.get("Origem") == "legenda em inglês incorporada no vídeo",
           "formulário": form == "https://www.opensubtitles.org/pt/upload/idmovieimdb-1/sublanguageid-por",
           "comentário": d["comentario"].startswith("Tradução automática (DeepL) para português de Portugal (AO90) a partir da legenda em inglês incorporada no vídeo.")}
    print("  verificações:", chk)
    pg.click("#osPrepSave"); name, files = saved_zip(pg)
    print("  zip:", name, "|", list(files))
    srt = next((v for k, v in files.items() if k.endswith(".srt")), "")
    txt = next((v for k, v in files.items() if k.endswith(".txt")), "")
    print("  .srt começa:", repr(srt[:60]), "| linhas:", srt.count(" --> "))
    print("  ficha (início):", txt[:420].replace("\r\n", " / "))
    print("  info:", pg.inner_text("#osPrepInfo")[:160])
    pg.fill("#osPrepCom", "Comentário editado pelo Rogério."); pg.click("#osPrepCopy"); time.sleep(0.5)
    clip = pg.evaluate("navigator.clipboard.readText().catch(e=>'ERRO '+e)")
    print("  área de transferência tem o comentário editado:", "Comentário editado pelo Rogério." in clip, "| título:", "Título: Chicago Fire — T13 E05" in clip)
    print("  comentário mantém-se ao voltar ao separador:", end=" ")
    pg.click(".tab[data-tab='edit']"); pg.click(".tab[data-tab='exp']"); time.sleep(0.3)
    print(pg.evaluate("document.querySelector('#osPrepCom').value") == "Comentário editado pelo Rogério.")
    pg.screenshot(path=S + "t25_P2.png", full_page=True)
    print("  erros:", errs[:4]); b.close()


def P3(p):
    print("== P3: PT-PT da mesma versão vinda do OpenSubtitles e não alterada → aviso para não enviar de novo")
    b, pg, errs = page2(p, {}, data([101, 301], [101, 102, 103, 201, 302, 109]))
    pg.set_input_files("#fVideo", V + "Chicago.Fire.S14E03.1080p.WEB.h264-ETHEL.mkv")
    m, dt, seen = wait_pt(pg)
    print("  autoPT:", m[:120])
    d = prep(pg); show(d)
    print("  ok:", any("não é preciso enviá-la de novo" in a or "só tem alterações de texto" in a for a in d["avisos"]) or "Sincronizada" in d["comentario"], "| erros:", errs[:3]); b.close()


def P4(p):
    print("== P4: só a legenda (sem vídeo) → avisa que falta o vídeo")
    b, pg, errs = page2(p, {}, data([], []))
    pg.set_input_files("#fSub", S + "test/ptpt.srt"); time.sleep(1.0)
    d = prep(pg); show(d)
    L = dict(x.split(": ", 1) for x in d["linhas"])
    print("  ok:", any("Abra também o vídeo" in a for a in d["avisos"]), L.get("Nome Original") == "—", L.get("Origem") == "ficheiro «ptpt.srt»",
          L.get("Tradução") == "Não (legenda original)", "| erros:", errs[:3]); b.close()


def P6(p):
    print("== P6: modo automático desligado e OpenSubtitles por autorizar → identifica o episódio ao preparar")
    b, pg, errs = page2(p, {"os": {"perm": "prompt"}}, data([], [503, 502, 501, 505, 504]), auto=False)
    pg.set_input_files("#fVideo", V + "Chicago.Fire.S13E05.720p.HEVC.x265-MeGusta.mkv")
    for _ in range(120):
        time.sleep(0.5)
        if pg.evaluate("__d.cues.length>3&&__d.subOrigin==='embedded'"): break
    print("  antes:", pg.evaluate("({st:__d.OSUB.st,pedidos:__osLog.length,origem:__d.subOrigin})"))
    d = prep(pg); show(d)
    L = dict(x.split(": ", 1) for x in d["linhas"])
    print("  ok:", L.get("ID no IMDB") == "1 (episódio) · série: 2", L.get("Idioma", "").startswith("Inglês"), L.get("Tradução") == "Não (legenda original)",
          "| pedidos:", pg.evaluate("__osLog.length"), "| erros:", errs[:3]); b.close()


if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "P1,P2,P3,P4,P6"
    with sync_playwright() as p:
        for k in w.split(","):
            globals()[k](p)
