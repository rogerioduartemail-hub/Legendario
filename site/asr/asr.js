/* Reconhecimento de fala com Whisper (tiny.en, exportação sherpa-onnx) sobre onnxruntime (web ou node).
   Uso: const A = await Asr.create({ort, enc: ArrayBuffer, dec: ArrayBuffer, tokens: string[] (base64)});
        const cues = await A.transcribe(float32Pcm16k, {vad: Uint8Array(10 ms), onProgress, shouldStop}); */
(function (root) {
  const SR = 16000, NFFT = 400, HOP = 160, NMEL = 80, CHUNK = 30 * SR, NFRAMES = 3000, NB = NFFT / 2 + 1;
  const EOT = 50256, SOT = 50257, NOTS = 50362, TS0 = 50363, V = 51864, MAXTOK = 224, SPACE = 220;

  /* ---------- log-mel ---------- */
  function slaneyMel() {
    const fsp = 200 / 3, minLogHz = 1000, minLogMel = minLogHz / fsp, logstep = Math.log(6.4) / 27;
    const h2m = f => f >= minLogHz ? minLogMel + Math.log(f / minLogHz) / logstep : f / fsp;
    const m2h = m => m >= minLogMel ? minLogHz * Math.exp(logstep * (m - minLogMel)) : fsp * m;
    const mmin = h2m(0), mmax = h2m(SR / 2), pts = [];
    for (let i = 0; i < NMEL + 2; i++) pts.push(m2h(mmin + (mmax - mmin) * i / (NMEL + 1)));
    const filt = [];
    for (let i = 0; i < NMEL; i++) {
      const lo = pts[i], mid = pts[i + 1], hi = pts[i + 2], en = 2 / (hi - lo), w = new Float32Array(NB);
      let a = NB, b = -1;
      for (let k = 0; k < NB; k++) {
        const f = k * SR / NFFT, v = Math.max(0, Math.min((f - lo) / (mid - lo), (hi - f) / (hi - mid))) * en;
        w[k] = v; if (v > 0) { if (k < a) a = k; if (k > b) b = k; }
      }
      filt.push({ w, a, b });
    }
    return filt;
  }
  const N1 = 16, N2 = 25;
  function makeStft() {
    const win = new Float64Array(NFFT); for (let n = 0; n < NFFT; n++) win[n] = 0.5 - 0.5 * Math.cos(2 * Math.PI * n / NFFT);
    const e1r = new Float64Array(N1 * N1), e1i = new Float64Array(N1 * N1), e2r = new Float64Array(N2 * N2), e2i = new Float64Array(N2 * N2);
    for (let a = 0; a < N1; a++) for (let c = 0; c < N1; c++) { const t = -2 * Math.PI * ((a * c) % N1) / N1; e1r[a * N1 + c] = Math.cos(t); e1i[a * N1 + c] = Math.sin(t); }
    for (let b = 0; b < N2; b++) for (let d = 0; d < N2; d++) { const t = -2 * Math.PI * ((b * d) % N2) / N2; e2r[b * N2 + d] = Math.cos(t); e2i[b * N2 + d] = Math.sin(t); }
    const twr = new Float64Array(N2 * N1), twi = new Float64Array(N2 * N1);
    for (let b = 0; b < N2; b++) for (let c = 0; c < N1; c++) { const t = -2 * Math.PI * b * c / NFFT; twr[b * N1 + c] = Math.cos(t); twi[b * N1 + c] = Math.sin(t); }
    const xw = new Float64Array(NFFT), Zr = new Float64Array(N2 * N1), Zi = new Float64Array(N2 * N1);
    return function (p, off, out, o2) { // potência dos 201 primeiros bins
      for (let n = 0; n < NFFT; n++) xw[n] = p[off + n] * win[n];
      for (let b = 0; b < N2; b++) for (let c = 0; c < N1; c++) {
        let sr = 0, si = 0; for (let a = 0; a < N1; a++) { const x = xw[N2 * a + b], k = a * N1 + c; sr += x * e1r[k]; si += x * e1i[k]; }
        const k2 = b * N1 + c; Zr[k2] = sr * twr[k2] - si * twi[k2]; Zi[k2] = sr * twi[k2] + si * twr[k2];
      }
      for (let c = 0; c < N1; c++) for (let d = 0; d < N2; d++) {
        const k = c + N1 * d; if (k >= NB) continue;
        let sr = 0, si = 0; for (let b = 0; b < N2; b++) { const zr = Zr[b * N1 + c], zi = Zi[b * N1 + c], e = b * N2 + d; sr += zr * e2r[e] - zi * e2i[e]; si += zr * e2i[e] + zi * e2r[e]; }
        out[o2 + k] = sr * sr + si * si;
      }
    };
  }
  let _filt = null, _stft = null;
  /* pcm: Float32Array (<= 30 s); devolve Float32Array [80*3000] */
  function logMel(pcm) {
    if (!_filt) { _filt = slaneyMel(); _stft = makeStft(); }
    const n = Math.min(pcm.length, CHUNK), pad = NFFT / 2, total = CHUNK + 2 * pad, p = new Float32Array(total);
    for (let i = 0; i < n; i++) p[pad + i] = pcm[i];
    for (let i = 1; i <= pad; i++) { p[pad - i] = p[pad + i] || 0; } // reflexão à esquerda
    const mel = new Float32Array(NMEL * NFRAMES), pw = new Float64Array(NB);
    let mx = -1e30;
    for (let t = 0; t < NFRAMES; t++) {
      _stft(p, t * HOP, pw, 0);
      for (let m = 0; m < NMEL; m++) {
        const f = _filt[m]; let s = 0; for (let k = f.a; k <= f.b; k++) s += f.w[k] * pw[k];
        const l = Math.log10(Math.max(s, 1e-10)); mel[m * NFRAMES + t] = l; if (l > mx) mx = l;
      }
    }
    const lo = mx - 8; for (let i = 0; i < mel.length; i++) mel[i] = (Math.max(mel[i], lo) + 4) / 4;
    return mel;
  }

  /* ---------- descodificação ---------- */
  function logSumExp(a, from, to) { let m = -Infinity; for (let i = from; i < to; i++) if (a[i] > m) m = a[i]; if (m === -Infinity) return m; let s = 0; for (let i = from; i < to; i++) s += Math.exp(a[i] - m); return m + Math.log(s); }
  function applyRules(lg, seq) {
    for (let i = SOT; i < TS0; i++) lg[i] = -Infinity; // todos os símbolos especiais exceto EOT
    if (seq.length === 0) { lg[EOT] = -Infinity; lg[SPACE] = -Infinity; }
    const last = seq.length >= 1 && seq[seq.length - 1] >= TS0, pen = seq.length < 2 || seq[seq.length - 2] >= TS0;
    if (last) { if (pen) for (let i = TS0; i < V; i++) lg[i] = -Infinity; else for (let i = 0; i < EOT; i++) lg[i] = -Infinity; }
    const tss = seq.filter(t => t >= TS0);
    if (tss.length) { const lt = tss[tss.length - 1], ts = (last && !pen) ? lt : lt + 1; for (let i = TS0; i < Math.min(ts, V); i++) lg[i] = -Infinity; }
    if (seq.length === 0) { for (let i = 0; i < TS0; i++) lg[i] = -Infinity; for (let i = TS0 + 51; i < V; i++) lg[i] = -Infinity; }
    // log-softmax e regra da probabilidade dos carimbos
    const lse = logSumExp(lg, 0, V), tsl = logSumExp(lg, TS0, V) - lse; let mt = -Infinity; for (let i = 0; i < TS0; i++) if (lg[i] > mt) mt = lg[i]; mt -= lse;
    if (tsl > mt) for (let i = 0; i < TS0; i++) lg[i] = -Infinity;
  }
  function argmax(a) { let b = 0, v = -Infinity; for (let i = 0; i < a.length; i++) if (a[i] > v) { v = a[i]; b = i; } return b; }

  async function create({ ort, enc, dec, tokens, sessionOptions, layers, dim }) {
    layers = layers || 4; dim = dim || 384;
    const so = Object.assign({ executionProviders: ['wasm'], graphOptimizationLevel: 'all', logSeverityLevel: 3 }, sessionOptions || {});
    const es = await ort.InferenceSession.create(enc instanceof ArrayBuffer ? new Uint8Array(enc) : enc, so);
    const ds = await ort.InferenceSession.create(dec instanceof ArrayBuffer ? new Uint8Array(dec) : dec, so);
    const tb = tokens.map(t => typeof atob === 'function' ? Uint8Array.from(atob(t), c => c.charCodeAt(0)) : new Uint8Array(Buffer.from(t, 'base64')));
    const td = new TextDecoder('utf-8');
    const text = ids => { let n = 0; for (const i of ids) if (tb[i]) n += tb[i].length; const u = new Uint8Array(n); let o = 0; for (const i of ids) if (tb[i]) { u.set(tb[i], o); o += tb[i].length; } return td.decode(u).replace(/\s+/g, ' ').trim(); };

    async function decodeWindow(pcm) {
      const mel = logMel(pcm);
      const eo = await es.run({ mel: new ort.Tensor('float32', mel, [1, NMEL, NFRAMES]) });
      const ck = eo.n_layer_cross_k, cv = eo.n_layer_cross_v;
      const csz = layers * 448 * dim;
      let sk = new ort.Tensor('float32', new Float32Array(csz), [layers, 1, 448, dim]), sv = new ort.Tensor('float32', new Float32Array(csz), [layers, 1, 448, dim]);
      const seq = []; let offset = 0, cur = [SOT];
      for (let step = 0; step < MAXTOK; step++) {
        const o = await ds.run({
          tokens: new ort.Tensor('int64', BigInt64Array.from(cur.map(BigInt)), [1, cur.length]),
          in_n_layer_self_k_cache: sk, in_n_layer_self_v_cache: sv, n_layer_cross_k: ck, n_layer_cross_v: cv,
          offset: new ort.Tensor('int64', BigInt64Array.from([BigInt(offset)]), [1])
        });
        sk = o.out_n_layer_self_k_cache; sv = o.out_n_layer_self_v_cache; offset += cur.length;
        const all = o.logits.data, lg = Float32Array.from(all.subarray((cur.length - 1) * V, cur.length * V));
        applyRules(lg, seq);
        const t = argmax(lg);
        if (t === EOT) break;
        seq.push(t); cur = [t];
        if (seq.length > 24) { const n = seq.length, L = 8; let rep = true; for (let i = 0; i < L; i++) if (seq[n - 1 - i] !== seq[n - 1 - i - L]) { rep = false; break; } if (rep) { seq.length -= L; break; } }
      }
      return seq;
    }

    /* devolve segmentos [{s,e (s no âmbito da janela), text}] e se a janela terminou com carimbo isolado */
    function parse(seq) {
      const segs = []; let buf = [], lastTs = 0, endedOnTs = false;
      for (const t of seq) {
        if (t >= TS0) { const ts = (t - TS0) * 0.02; if (buf.length) { const x = text(buf); if (x) segs.push({ s: lastTs, e: ts, text: x }); buf = []; } lastTs = ts; endedOnTs = true; }
        else { buf.push(t); endedOnTs = false; }
      }
      let open = null; if (buf.length) { const x = text(buf); if (x) open = { s: lastTs, text: x }; }
      const n = seq.length, singleEnd = n >= 2 && seq[n - 1] >= TS0 && seq[n - 2] < TS0;
      return { segs, open, lastTs, endedOnTs, singleEnd };
    }

    /* ---------- transcrição de um áudio longo ---------- */
    async function transcribe(pcm, opts) {
      opts = opts || {}; const vad = opts.vad || null, total = pcm.length / SR, out = [];
      const spFrac = (a, b) => { if (!vad) return 1; const i = Math.max(0, Math.floor(a * 100)), j = Math.min(vad.length, Math.ceil(b * 100)); if (j <= i) return 0; let s = 0; for (let k = i; k < j; k++) s += vad[k]; return s / (j - i); };
      const nextSpeech = t => { if (!vad) return t; let i = Math.max(0, Math.floor(t * 100)); while (i < vad.length && !vad[i]) i++; return i >= vad.length ? total : i / 100; };
      let seek = 0, lastText = '', stall = 0;
      while (seek < total - 0.5) {
        if (opts.shouldStop && opts.shouldStop()) break;
        if (vad) { const ns = nextSpeech(seek); if (ns >= total) break; if (ns - seek > 0.5) seek = Math.max(seek, ns - 0.3); }
        const end = Math.min(total, seek + 30), a = Math.floor(seek * SR);
        const win = pcm.subarray(a, Math.min(pcm.length, a + CHUNK));
        const w = win instanceof Float32Array ? win : Float32Array.from(win, v => v / 32768);
        const seq = await decodeWindow(w), r = parse(seq);
        for (const g of r.segs) {
          const s = seek + g.s, e = Math.min(seek + g.e, end);
          if (e <= s || g.text === lastText) continue;
          if (spFrac(s, e) < 0.12) continue; // alucinação sobre silêncio ou música
          out.push({ s, e, text: g.text }); lastText = g.text;
        }
        let adv;
        if (r.singleEnd) adv = 30;                 // o modelo considera a janela terminada
        else if (r.lastTs > 0.5) adv = r.lastTs;   // recomeça no último carimbo (segmento aberto é refeito)
        else adv = 30;
        if (r.open && end >= total) { const s = seek + r.open.s, e = Math.min(end, s + Math.max(1.5, r.open.text.length / 15)); if (spFrac(s, e) >= 0.12 && r.open.text !== lastText) { out.push({ s, e, text: r.open.text }); lastText = r.open.text; } }
        if (adv < 1) { stall++; adv = stall > 1 ? 30 : Math.max(adv, 1); } else stall = 0;
        seek += adv;
        if (opts.onProgress) opts.onProgress(Math.min(1, seek / total), out);
        if (opts.yield) await new Promise(r => setTimeout(r, 0));
      }
      return out;
    }
    return { transcribe, decodeWindow, parse, logMel, text };
  }
  root.Asr = { create, logMel };
})(typeof self !== 'undefined' ? self : globalThis);
