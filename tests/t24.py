"""v17/v20: OpenSubtitles pelo conector — pesquisa (impressão digital + nome), lista, «Usar», modo automático, falhas.
Conector simulado com respostas na forma do servidor oficial 2.0 (desde 2026-11-22): structuredContent com «results»,
download com «content» e «quota», erros como isError (rejeição com code, resultado isError ou só texto).
Os pedidos e respostas simulados podem ser gravados com a variável OS_DUMP (um JSON por linha), para os validar
com os esquemas do próprio servidor (ver tests/README.md)."""
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__)) + '/'  # pasta dos testes
_W = _os.environ.get('LEGENDARIO_MEDIA', _T + 'media').rstrip('/') + '/'  # dados de ensaio
from playwright.sync_api import sync_playwright
import time, sys, json

S = _W+''
V = S + 'os_test/'
R = S + 'real/'

MOCK = r"""
window.__log=[];window.__osLog=[];window.__calls={deepl:0,claude:0,perm:0,manage:0,os:0};
window.__cfg=Object.assign({lat:120,fail:null,perm:"granted",listed:true,noSample:false},JSON.parse(localStorage.getItem("__cfg")||"{}"));
window.__cfg.os=Object.assign({listed:true,perm:"granted",lat:200,quota:100,searchErr:null,dlErr:null,errMode:"reject",reject:null},window.__cfg.os||{});
window.__osData=JSON.parse(localStorage.getItem("__osData")||'{"items":{},"hash":[],"name":[],"srt":{}}');
/* servidor 2.0: resultado estruturado (SearchOutput) + resumo em texto */
const mkOut=(a,args)=>({total_count:a.length,total_pages:1,page:1,per_page:args.per_page||20,results:a,resolved_feature:null,guessed:null,
  filters:Object.assign({},args.languages?{languages:args.languages.map(l=>l.toLowerCase()).sort().join(",")}:{},args.moviehash?{moviehash:args.moviehash}:{},
    args.season_number!=null?{season_number:args.season_number}:{},args.episode_number!=null?{episode_number:args.episode_number}:{},{order_by:"download_count",order_direction:"desc"}),
  hints:a.length?[]:["No subtitles found."]});
const osFail=(C,msg)=>{const t=msg;  /* três maneiras de um erro do servidor chegar à página */
  if(C.errMode==="result")return {isError:true,content:[{type:"text",text:t}],payload:t};
  if(C.errMode==="text")return {content:[{type:"text",text:t}],payload:t};
  throw {code:"tool_error",message:t};};
window.claude={use:async(name)=>{
  if(name==="mcp")return {
    callTool:async(srv,tool,args)=>{
      if(srv==="OpenSubtitles"){const C=window.__cfg.os,D=window.__osData;window.__calls.os++;const log={tool,args:JSON.parse(JSON.stringify(args))};window.__osLog.push(log);
        await new Promise(r=>setTimeout(r,C.lat));
        if(C.reject)throw {code:C.reject,message:"simulado"};
        if(tool==="search_subtitles"){if(C.searchErr)return osFail(C,C.searchErr);
          const a=(args.moviehash?D.hash:D.name).map(id=>Object.assign({},D.items[id],{moviehash_match:!!args.moviehash}));
          const o=mkOut(a,args);log.out=o;
          return {content:[{type:"text",text:a.length+" subtitles found; page 1/1, showing "+a.length+"."}],payload:o};}
        if(tool==="download_subtitle"){if(C.dlErr)return osFail(C,C.dlErr);
          C.quota--;const it=D.items[args.file_id],txt=D.srt[args.file_id];
          const o={file_id:args.file_id,file_name:it.files[0].file_name+".srt",format:"srt",mime_type:"application/x-subrip",
            link:"https://dl.opensubtitles.org/download/simulado",content:txt,size_bytes:new TextEncoder().encode(txt).length,truncated:false,
            quota:{remaining:C.quota,requests:100-C.quota,reset_time:"2 hours",reset_time_utc:"2026-12-01T00:00:00Z"}};log.out=o;
          return {content:[{type:"text",text:"Downloaded "+o.file_name+"; "+C.quota+" downloads left."},{type:"resource",resource:{uri:"opensubtitles://file/"+args.file_id+".srt",mimeType:"application/x-subrip",text:txt}}],payload:o};}
        throw {code:"tool_error",message:"ferramenta desconhecida"};}
      window.__calls.deepl++;window.__log.push({srv,tool,n:args.text.length,first:args.text[0]});
      await new Promise(r=>setTimeout(r,window.__cfg.lat));
      if(window.__cfg.fail)throw {code:window.__cfg.fail,message:"simulado"};
      return {payload:{translations:[{targetLang:args.targetLangs[0],translations:args.text.map(t=>({detectedSourceLanguage:"EN",text:"PT: "+t}))}]}};},
    listTools:async(s)=>{const sv=[];
      if(window.__cfg.listed)sv.push({server:"DeepL",authStatus:"connected",tools:[{name:"translate-text",description:""}]});
      if(window.__cfg.os.listed)sv.push({server:"OpenSubtitles",authStatus:"connected",tools:["search_subtitles","download_subtitle","get_subtitle_details","search_features","list_languages","guess_filename","get_user_info"].map(n=>({name:n,description:""}))});
      return {servers:s?sv.filter(x=>x.server===s):sv};}};
  if(name==="permissions")return {state:async(n)=>n==="mcp:OpenSubtitles"?window.__cfg.os.perm:window.__cfg.perm,
    request:async(ns)=>{window.__calls.perm++;return {};},manage:async()=>{window.__calls.manage++;}};
  if(name==="sample"){if(window.__cfg.noSample)return null;return {json:async(prompt)=>{window.__calls.claude++;await new Promise(r=>setTimeout(r,window.__cfg.lat));
    const arr=JSON.parse(prompt.slice(prompt.lastIndexOf("\n[")+1));return arr.map(o=>({i:o.i,t:"CL: "+o.t}));}};}
  return null;}};
"""

PTPT = ["Estás a ver o que eu digo? Não é isso.", "O autocarro já passou, mas eu vou a pé.", "Deixei o telemóvel em casa, que chatice.",
        "Estamos a trabalhar nisso, Comandante.", "Não sei se ela vai voltar para o quartel.", "Vamos lá, pessoal, temos uma chamada.",
        "A rapariga está bem, mas o miúdo não.", "Isso foi muito bom, obrigado por tudo.", "Então, já tomaste o pequeno-almoço?",
        "O bebê está bem, não te preocupes."]
PTBR = ["Você está vendo o que eu digo? Não é isso.", "O ônibus já passou, mas eu vou a pé.", "Deixei o celular em casa, que saco.",
        "Estamos trabalhando nisso, Comandante.", "A gente vai voltar pra casa agora.", "Tá tudo bem com você?",
        "Ela está dormindo no sofá desde ontem.", "Isso foi muito legal, obrigado por tudo.", "Você viu o que aconteceu lá fora?",
        "Estou falando sério, não é brincadeira."]
EN = ["You see what I mean? That is not it.", "The bus already left, but I will walk.", "I left my phone at home, what a pain.",
      "We are working on it, Chief.", "I do not know if she will come back.", "Let's go, people, we have a call."]


def srt(cues, pool):
    def ts(x):
        ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
        return f"{h:02}:{m:02}:{s:02},{ms:03}"
    return "\n".join(f"{i+1}\n{ts(c['s'])} --> {ts(c['e'])}\n{pool[i % len(pool)]}\n" for i, c in enumerate(cues))


def item(fid, lang, rel, dl, title="Chicago Fire", se=14, ep=3, mt=False, hi=False, fpo=False, com="", ai=False):
    """Um resultado de search_subtitles do servidor 2.0 (SubtitleResult). O servidor 2.0 não devolve comentários
    («com» fica só como referência do caso real). Os episódios recentes (T14) vêm sem ano, como na API."""
    return {"subtitle_id": str(fid * 10), "file_id": fid, "files": [{"file_id": fid, "file_name": rel, "cd_number": 1}],
            "language": lang, "release": rel, "fps": 23.976, "download_count": dl, "rating": None, "votes": 0,
            "hearing_impaired": hi, "hd": True, "ai_translated": ai, "machine_translated": mt, "foreign_parts_only": fpo,
            "from_trusted": False, "moviehash_match": False, "uploader": {"id": 1, "name": "x", "rank": None},
            "upload_date": "2025-10-10T00:00:00Z",
            "feature": {"feature_id": 1000 + fid, "type": "episode", "title": "Título do episódio", "year": None if se == 14 else 2025,
                        "imdb_id": 1, "tmdb_id": 1, "season_number": se, "episode_number": ep, "parent_title": title,
                        "parent_imdb_id": 2, "parent_feature_id": 3},
            "url": "https://www.opensubtitles.com/x"}


T1 = json.load(open(R + 'ep1/truth_cues.json'))
T4 = json.load(open(R + 'ep4/truth_cues.json'))
CF = "Chicago.Fire.S14E03."
ITEMS = {101: item(101, "pt-PT", CF + "1080p.WEB.h264-ETHEL", 120), 102: item(102, "pt-PT", CF + "720p.HDTV.x264-SYNCOPY", 900),
         103: item(103, "pt-PT", CF + "WEB.MT", 5000, mt=True), 201: item(201, "pt-BR", CF + "1080p.WEB.h264-ETHEL", 3000),
         301: item(301, "en", CF + "1080p.WEB.h264-ETHEL", 800), 302: item(302, "en", CF + "720p.HDTV.x264-SYNCOPY", 2000),
         109: item(109, "pt-PT", "Chicago.Med.S14E03.WEB", 9999, title="Chicago Med"),
         401: item(401, "pt-BR", "Serie.Teste.S02E05.720p.WEB-GRP", 50, title="Serie Teste", se=2, ep=5),
         402: item(402, "en", "Serie.Teste.S02E05.720p.WEB-GRP", 500, title="Serie Teste", se=2, ep=5),
         501: item(501, "pt-BR", "Chicago.Fire.S13E05.720p.HDTV.x264-SYNCOPY", 1327, se=13, ep=5,
                   com="41:10 | Compatível com:\r\nChicago.Fire.S13E05.720p.HDTV.x264-SYNCOPY\r\nChicago.Fire.S13E05.720p.HEVC.x265-MeGusta"),
         502: item(502, "pt-BR", "Chicago.Fire.S13E05.720p.WEB.H264-SKYFiRE", 2485, se=13, ep=5),
         503: item(503, "pt-BR", "Chicago.Fire.S13E05.1080p.WEB.H264-NHTFS", 0, se=13, ep=5, ai=True),
         504: item(504, "en", "Chicago.Fire.S13E05.1080p.WEB.H264-NHTFS", 5608, se=13, ep=5),
         505: item(505, "en", "Chicago.Fire.S13E05.1080p.WEB.H264-NHTFS(SDH)", 1679, se=13, ep=5, hi=True)}
SRT = {101: srt(T1, PTPT), 102: srt(T1, PTPT), 103: srt(T1, PTPT), 201: srt(T1, PTBR), 301: srt(T1, EN), 302: srt(T1, EN), 109: srt(T1, PTPT),
       401: srt(T4, PTBR), 402: srt(T4, EN), 501: srt(T1, PTBR), 502: srt(T1, PTBR), 503: srt(T1, PTBR), 504: srt(T1, EN), 505: srt(T1, EN)}

# mensagens reais do servidor 2.0 (src/api/client.ts e src/tools/download-subtitle.ts)
MSG_503 = "The OpenSubtitles API is temporarily unavailable (503). Try again later."
MSG_406 = ("You have downloaded your allowed 20 subtitles for 24h.Your quota will be renewed in 5 hours and 2 minutes "
           "(2026-12-01 05:00:00 UTC) ts=1796000000 Quota resets at 2026-12-01T05:00:00Z.")
MSG_429 = "Rate limit reached at the OpenSubtitles API; retry after 10 s. Throttle limit reached"
MSG_403 = ("Access denied (403): Invalid API key. The API key is invalid or not allowed to use this service; check the key "
           "configured in the MCP client (free keys: https://www.opensubtitles.com/consumers).")
MSG_LOGIN = ("Downloads use your own OpenSubtitles account quota, so this server needs your OpenSubtitles login, set once in the MCP "
             "client configuration (not in the chat): headers 'X-OpenSubtitles-Username' + 'X-OpenSubtitles-Password' (free account at "
             "https://www.opensubtitles.com), or 'X-OpenSubtitles-Token: <token>'. An own 'Api-Key' header is optional.")
MSG_BADLOGIN = "OpenSubtitles login failed: wrong username or password in the MCP server configuration."
MSG_ARGS = "Input validation error: Invalid arguments for tool search_subtitles: languages: expected array, received string"


def data(hash_ids, name_ids):
    return {"items": {str(k): v for k, v in ITEMS.items()}, "hash": [str(i) for i in hash_ids], "name": [str(i) for i in name_ids],
            "srt": {str(k): v for k, v in SRT.items()}}


def page(p, cfg, osdata):
    b = p.chromium.launch(); ctx = b.new_context(); pg = ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" and "ERR_TUNNEL" not in m.text and "Failed to load resource" not in m.text else None)
    pg.add_init_script(MOCK)
    pg.goto("http://localhost:8765/test.html")
    pg.evaluate("([c,d])=>{localStorage.setItem('__cfg',JSON.stringify(c));localStorage.setItem('__osData',JSON.stringify(d));}", [cfg, osdata])
    pg.reload(); time.sleep(1.2)
    return b, pg, errs


def close(b, pg):
    """grava os pedidos e as respostas simuladas (OS_DUMP) e fecha o navegador"""
    out = _os.environ.get('OS_DUMP')
    if out:
        with open(out, 'a', encoding='utf-8') as fh:
            for x in pg.evaluate("__osLog"):
                fh.write(json.dumps(x, ensure_ascii=False) + "\n")
    b.close()


def wait_pt(pg, secs=150):
    t0 = time.time(); m = ""; seen = []
    while time.time() - t0 < secs:
        m = pg.inner_text("#ptMsg") if pg.is_visible("#ptMsg") else ""
        if m and (not seen or seen[-1] != m[:60]): seen.append(m[:60])
        if m.startswith("Concluído") or (m and not pg.is_visible("#bPTStop") and time.time() - t0 > 6): break
        time.sleep(0.4)
    return m, round(time.time() - t0, 1), seen


def oslog(pg):
    return pg.evaluate("__osLog.map(x=>x.tool+':'+JSON.stringify(x.args))")


def rows(pg):
    return pg.evaluate("[...document.querySelectorAll('#osBox .osr')].map(r=>r.querySelector('.oslang').textContent+' '+r.querySelector('.osrel').textContent+' ['+r.querySelector('button').textContent+']')")


def A(p):
    print("== A: modo automático · filme com legenda inglesa inserida · há PT-PT da mesma versão no OpenSubtitles")
    b, pg, errs = page(p, {}, data([101, 301], [101, 102, 103, 201, 302, 109]))
    t0 = time.time(); pg.set_input_files("#fVideo", V + "Chicago.Fire.S14E03.1080p.WEB.h264-ETHEL.mkv")
    m, dt, seen = wait_pt(pg)
    print("  etapas:", seen)
    print("  final (", dt, "s):", m[:330])
    print("  pedidos:", oslog(pg))
    print("  lista:", rows(pg))
    print("  estado OSUB:", pg.evaluate("({st:__d.OSUB.st,used:__d.OSUB.used,quota:__d.OSUB.quota,origin:__d.subOrigin,n:__d.cues.length,file:__d.fileName,first:__d.cues[0]&&__d.cues[0].t,last:__d.cues.find(c=>/beb/.test(c.t))?.t,deepl:__calls.deepl,undo:__d.undo.length})"))
    print("  texto da faixa:", pg.inner_text("#osBox")[:220].replace("\n", " | "))
    print("  legendas no vídeo:", pg.inner_text("#vSubs")[:120])
    pg.screenshot(path=S + "t24_A.png", full_page=False)
    print("  erros:", errs[:4]); close(b, pg)


def B(p):
    print("== B: modo automático · legenda inglesa inserida · no OpenSubtitles só há PT-BR e EN → traduz a inglesa (DeepL)")
    b, pg, errs = page(p, {}, data([301], [201, 302, 109]))
    pg.set_input_files("#fVideo", V + "Chicago.Fire.S14E03.1080p.WEB.h264-ETHEL.mkv")
    m, dt, seen = wait_pt(pg)
    print("  etapas:", seen)
    print("  final (", dt, "s):", m[:260])
    print("  pedidos:", [x.split(':')[0] for x in oslog(pg)], "| lista:", rows(pg))
    print("  estado:", pg.evaluate("({origin:__d.subOrigin,tr:__d.cues.filter(c=>c.orig!=null).length,n:__d.cues.length,deepl:__calls.deepl})"))
    print("  erros:", errs[:4]); close(b, pg)


def C(p):
    print("== C: modo automático · filme SEM legendas · OpenSubtitles tem PT-BR e EN → usa PT-BR e converte (Claude)")
    b, pg, errs = page(p, {}, data([], [401, 402]))
    pg.set_input_files("#fVideo", V + "Serie.Teste.S02E05.720p.WEB-GRP.mkv")
    m, dt, seen = wait_pt(pg)
    print("  etapas:", seen)
    print("  final (", dt, "s):", m[:300])
    print("  pedidos:", oslog(pg))
    print("  estado:", pg.evaluate("({origin:__d.subOrigin,n:__d.cues.length,tr:__d.cues.filter(c=>c.orig!=null).length,first:__d.cues[0]&&__d.cues[0].t,file:__d.fileName,claude:__calls.claude,deepl:__calls.deepl})"))
    print("  erros:", errs[:4]); close(b, pg)


def D(p):
    print("== D: modo automático DESLIGADO · lista em segundo plano (já autorizado) · «Usar» à mão")
    b, pg, errs = page(p, {}, data([101, 301], [101, 102, 103, 201, 302, 109]))
    pg.evaluate("localStorage.setItem('legendario_auto2','0')"); pg.reload(); time.sleep(1.2)
    pg.set_input_files("#fVideo", V + "Chicago.Fire.S14E03.1080p.WEB.h264-ETHEL.mkv")
    for i in range(120):
        time.sleep(0.5)
        if pg.evaluate("__d.OSUB.st==='done'&&__d.cues.length>0"): break
    print("  lista:", rows(pg))
    print("  antes:", pg.evaluate("({origin:__d.subOrigin,first:__d.cues[0]&&__d.cues[0].t,calls:__osLog.length})"))
    pg.click("#osBox button[data-osuse='201']")
    for i in range(40):
        time.sleep(0.25)
        if pg.evaluate("__d.subOrigin==='os'"): break
    time.sleep(0.6)
    print("  depois:", pg.evaluate("({origin:__d.subOrigin,first:__d.cues[0]&&__d.cues[0].t,file:__d.fileName,quota:__d.OSUB.quota,tr:__d.cues.filter(c=>c.orig!=null).length})"))
    print("  faixa:", pg.inner_text("#osBox")[:160].replace("\n", " | "))
    print("  linha em uso:", [r for r in rows(pg) if "Em uso" in r])
    print("  «Anular» repõe:", end=" "); pg.click("#bUndo"); time.sleep(0.3); print(pg.evaluate("__d.cues[0]&&__d.cues[0].t"), "| origem:", pg.evaluate("__d.subOrigin"), "| ficheiro:", pg.evaluate("__d.fileName"), "| em uso:", [r for r in rows(pg) if "Em uso" in r])
    print("  pesquisa à mão com outro texto:", end=" ")
    pg.fill("#osQ", "Chicago Fire 2x05"); pg.click("#osGo")
    for i in range(40):
        time.sleep(0.25)
        if pg.evaluate("__d.OSUB.st==='done'"): break
    print([x for x in oslog(pg)][-1][:120])
    pg.screenshot(path=S + "t24_D.png", full_page=False)
    print("  erros:", errs[:4]); close(b, pg)


def E(p):
    print("== E: conector OpenSubtitles NÃO ligado → aviso na faixa; o resto funciona como antes")
    b, pg, errs = page(p, {"os": {"listed": False}}, data([101], [101]))
    pg.set_input_files("#fVideo", V + "Chicago.Fire.S14E03.1080p.WEB.h264-ETHEL.mkv")
    m, dt, seen = wait_pt(pg)
    print("  final:", m[:150])
    print("  faixa:", pg.inner_text("#vOS")[:260].replace("\n", " | "))
    print("  pedidos OS:", pg.evaluate("__osLog.length"), "| botão Procurar visível:", pg.is_visible("#osGo"), "| origem:", pg.evaluate("__d.subOrigin"))
    print("  erros:", errs[:4]); close(b, pg)


def F(p):
    print("== F: falhas (mensagens reais do servidor 2.0)")
    for label, cfg in [("pesquisa: serviço indisponível (503)", {"os": {"searchErr": MSG_503}}),
                       ("pesquisa: erro devolvido como resultado isError", {"os": {"searchErr": MSG_503, "errMode": "result"}}),
                       ("pesquisa: erro devolvido só como texto", {"os": {"searchErr": MSG_ARGS, "errMode": "text"}}),
                       ("download: quota esgotada (406)", {"os": {"dlErr": MSG_406}}),
                       ("download: conector sem chave nem início de sessão", {"os": {"dlErr": MSG_LOGIN}}),
                       ("página sem autorização (not_in_manifest)", {"os": {"reject": "not_in_manifest"}}),
                       ("ainda por autorizar (prompt) → 1.ª chamada pede", {"os": {"perm": "prompt"}})]:
        b, pg, errs = page(p, cfg, data([101, 301], [101, 102, 201, 302]))
        pg.set_input_files("#fVideo", V + "Chicago.Fire.S14E03.1080p.WEB.h264-ETHEL.mkv")
        m, dt, seen = wait_pt(pg)
        print(f"  [{label}]")
        print("    final:", m[:200])
        print("    faixa:", pg.inner_text("#osBox")[:240].replace("\n", " | "))
        print("    origem:", pg.evaluate("__d.subOrigin"), "| traduzidas:", pg.evaluate("__d.cues.filter(c=>c.orig!=null).length"), "| erros:", errs[:3])
        close(b, pg)


def G(p):
    print("== G: forma real (S13E05): sem PT-PT; PT-BR de várias versões; tradução IA e SDH no fim")
    b, pg, errs = page(p, {}, data([], [503, 502, 501, 505, 504]))
    pg.set_input_files("#fVideo", V + "Chicago.Fire.S13E05.720p.HEVC.x265-MeGusta.mkv")
    m, dt, seen = wait_pt(pg)
    print("  final:", m[:200])
    print("  pedidos:", oslog(pg))
    print("  lista:", rows(pg))
    print("  notas:", pg.evaluate("[...document.querySelectorAll('#osBox .osmeta')].map(x=>x.textContent)"))
    print("  origem:", pg.evaluate("__d.subOrigin"), "| traduzidas:", pg.evaluate("__d.cues.filter(c=>c.orig!=null).length"), "| erros:", errs[:3])
    close(b, pg)


def U(p):
    print("== U: leitura da pesquisa e do texto")
    b, pg, errs = page(p, {}, data([], []))
    for q in ["Chicago Fire S14E03", "Chicago.Fire.S14E03", "The Office 3x07", "Oppenheimer 2023", "Dune (2021)", "Só um nome"]:
        print("  ", q, "→", pg.evaluate("q=>__d.osParseQ(q)", q))
    print("   forma do servidor 2.0:", pg.evaluate("r=>__d.osItems({total_count:1,results:[r]})", item(7, "pt-pt", "R1", 5)))
    print("   forma da API:", pg.evaluate("""()=>__d.osItems({data:[{attributes:{language:'pt-PT',release:'R1',download_count:5,moviehash_match:true,feature_details:{parent_title:'X',season_number:1,episode_number:2},files:[{file_id:7,file_name:'R1'}]}}]})"""))
    print("   forma do servidor 1.x (texto):", pg.evaluate("""()=>__d.osItems('## Search Results: 1 subtitles found\\n\\n**Raw data:**\\n```json\\n{"subtitles":[{"language":"en","movie_info":{"parent_title":"X","season_number":1,"episode_number":2},"quality_info":{"download_count":3},"upload_info":{"release":"R2"},"files":[{"file_id":8,"file_name":"R2"}]}]}\\n```')"""))
    print("   sem resultados (2.0 e 1.x):", pg.evaluate("()=>[__d.osItems({total_count:0,results:[]}),__d.osItems('## Search Results: 0 subtitles found\\n\\n**Raw data:**\\n```json\\n{\\\"total_results\\\":0,\\\"subtitles\\\":[]}\\n```')]"))
    print("   texto que não é uma lista:", pg.evaluate("t=>{try{__d.osItems(t);return 'sem erro';}catch(e){return __d.osErrText(e);}}", MSG_LOGIN))
    print("   título:", pg.evaluate("()=>[__d.osMatch({title:'Chicago Fire',se:14,ep:3},{query:'chicago fire',season_number:14,episode_number:3}),__d.osMatch({title:'Chicago Med',se:14,ep:3},{query:'Chicago Fire',season_number:14,episode_number:3}),__d.osMatch({title:'Fire',se:14,ep:3},{query:'Chicago Fire',season_number:14,episode_number:3})]"))
    for label, msg in [("1.x 429", "Error: Request failed with status code 429"), ("1.x chave", "Error: Invalid API key"), ("2.0 quota 406", MSG_406),
                       ("2.0 limite de pedidos 429", MSG_429), ("2.0 chave 403", MSG_403), ("2.0 sem credenciais", MSG_LOGIN),
                       ("2.0 início de sessão errado", MSG_BADLOGIN), ("2.0 indisponível 503", MSG_503), ("2.0 argumentos", MSG_ARGS)]:
        print(f"   erro {label}:", pg.evaluate("m=>__d.osErrText({code:'tool_error',message:m})", msg))
    print("   erro do próprio Claude:", pg.evaluate("()=>__d.osErrText({code:'server_unavailable'})"))
    print("  erros:", errs[:3]); close(b, pg)


if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "U"
    with sync_playwright() as p:
        for k in w.split(","):
            globals()[k](p)
