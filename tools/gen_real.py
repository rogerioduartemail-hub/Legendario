"""Gera um "episódio" de teste realista: frases de fala reais colocadas em tempos conhecidos,
música real por baixo (com níveis variáveis), efeitos sonoros (sirene, multidão, ruído grave),
ruído de fundo; versões 5.1 (fala no canal central) e estéreo. Escreve também a legenda verdadeira.
Uso: python3 gen_real.py <saida_dir> <duracao_s> <semente>"""
import numpy as np, subprocess, json, random, os, sys

SR = 16000
BOOST = float(os.environ.get('MUSIC_BOOST', '0'))  # dB a mais na música por baixo da fala
out, D, seed = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
os.makedirs(out, exist_ok=True)
random.seed(seed); np.random.seed(seed)
HERE = os.path.dirname(os.path.abspath(__file__))
SH = os.path.join(HERE, '..', 'asr', 'dl', 'sherpa-onnx-whisper-tiny.en', 'test_wavs')


def load(path, stream=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', path]
    if stream is not None:
        cmd += ['-map', f'0:{stream}']
    cmd += ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32).copy()


def rms(x):
    return float(np.sqrt(np.mean(x.astype(np.float64) ** 2) + 1e-12))


# ---------- frases de fala ----------
speech_src = [os.path.join(HERE, 'lib', f) for f in ['5703-47212-0000.ogg', '3436-172162-0000.ogg', '198-209-0000.ogg']]
speech_src += [os.path.join(SH, f) for f in ['0.wav', '1.wav', '8k.wav']]
speech_src += [os.path.join(HERE, 'jfk.flac')]
phr = []
for p in speech_src:
    x = load(p)
    hop = 160
    n = len(x) // hop
    e = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(e)
    thr = np.percentile(db, 95) - 22
    act = db > thr
    # preencher pausas < 200 ms
    i = 0
    while i < n:
        if not act[i]:
            j = i
            while j < n and not act[j]:
                j += 1
            if i > 0 and j < n and j - i < 20:
                act[i:j] = True
            i = j
        else:
            i += 1
    # frases = troços ativos, partidos em pausas >= 200 ms
    i = 0
    while i < n:
        if act[i]:
            j = i
            while j < n and act[j]:
                j += 1
            if j - i >= 25:  # >= 250 ms
                a, b = max(0, i * hop - 800), min(len(x), j * hop + 800)
                seg = x[a:b].copy()
                seg /= rms(x[i * hop:j * hop]) + 1e-9
                phr.append({'x': seg, 'on': (i * hop - a) / SR, 'off': (j * hop - a) / SR})
            i = j
        else:
            i += 1
# comentário do Elephants Dream (fala limpa)
try:
    x = load(os.path.join(HERE, 'mtf', 'test_files', 'test5.mkv'), 8)
    for k in range(0, len(x) - SR * 4, SR * 4):
        seg = x[k:k + SR * 4]
        if rms(seg) > 0.01:
            phr.append({'x': seg / rms(seg), 'on': 0.05, 'off': 3.95})
except Exception as ex:
    print('sem comentário:', ex)
print('frases:', len(phr), 'duração média', np.mean([p['off'] - p['on'] for p in phr]))

# ---------- linha temporal da fala ----------
N = int(D * SR)
speech = np.zeros(N, np.float32)
events = []
t = 2.0 + random.random() * 3
while t < D - 8:
    if random.random() < 0.06:
        t += random.uniform(12, 45)  # cena sem diálogo
        continue
    p = random.choice(phr)
    g = 10 ** (random.uniform(-4, 4) / 20) * 0.1  # nível da fala ~ -20 dBFS com variação
    a = int((t - p['on']) * SR)
    if a < 0 or a + len(p['x']) >= N:
        break
    speech[a:a + len(p['x'])] += p['x'] * g
    events.append([t, t + p['off'] - p['on']])
    r = random.random()
    gap = random.uniform(0.12, 0.7) if r < 0.55 else random.uniform(0.7, 3) if r < 0.9 else random.uniform(3, 9)
    t = events[-1][1] + gap

# ---------- música (real) com níveis por cena ----------
mus_files = ['Kevin_MacLeod_-_Vibe_Ace.ogg', 'admiralbob77_-_Choice_-_Drum-bass.ogg',
             'Hungarian_Dance_number_5_-_Allegro_in_F_sharp_minor_(string_orchestra).ogg',
             '442789__lena-orsa__happy-music-pistachio-ice-cream-ragtime.ogg', '147793__setuniman__sweet-waltz-0i-22mi.ogg',
             'Kevin_MacLeod_-_P_I_Tchaikovsky_Dance_of_the_Sugar_Plum_Fairy.ogg']
mus = [load(os.path.join(HERE, 'lib', f)) for f in mus_files]
mus = [m / rms(m) for m in mus]
music = np.zeros(N, np.float32)
k = 0
while k < N:
    m = random.choice(mus)
    a = random.randint(0, max(0, len(m) - SR * 20))
    L = min(len(m) - a, random.randint(SR * 15, SR * 60), N - k)
    if L < SR:
        break
    seg = m[a:a + L].copy()
    f = min(SR // 2, L // 4)
    seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    music[k:k + L] += seg
    k += L - f
# envolvente: por cena, nível relativo à fala (fala ~0.1 rms)
env = np.zeros(N, np.float32)
k = 0
while k < N:
    L = random.randint(SR * 15, SR * 50)
    r = random.random()
    lvl = 0 if r < 0.25 else 0.1 * 10 ** ((random.choice([-30, -24, -18, -14, -10]) + BOOST) / 20)
    # sem diálogo nesta cena? música mais alta
    t0, t1 = k / SR, (k + L) / SR
    if not any(e[0] < t1 and e[1] > t0 for e in events):
        lvl = 0.1 * 10 ** (random.uniform(-8, 0) / 20)
    env[k:k + L] = lvl
    k += L
# suavizar transições de nível (1 s)
ker = np.ones(SR) / SR
env = np.convolve(env, ker, mode='same').astype(np.float32)
music *= env

# ---------- efeitos ----------
fx = np.zeros(N, np.float32)
def pink(n):
    w = np.fft.rfft(np.random.randn(n)); f = np.arange(len(w)) + 1; w /= np.sqrt(f)
    y = np.fft.irfft(w, n).astype(np.float32); return y / rms(y)
k = 0
while True:
    k += int(random.uniform(20, 70) * SR)
    if k >= N - SR * 12:
        break
    typ = random.random(); L = int(random.uniform(2, 10) * SR)
    tt = np.arange(L) / SR
    if typ < 0.35:  # sirene
        f = 900 + 400 * np.sin(2 * np.pi * 0.5 * tt)
        y = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)).astype(np.float32) * 0.5
        lvl = 0.1 * 10 ** (random.uniform(-16, -6) / 20)
    elif typ < 0.7:  # multidão / fogo (ruído rosa modulado)
        y = pink(L) * (0.7 + 0.3 * np.sin(2 * np.pi * random.uniform(0.3, 3) * tt)).astype(np.float32)
        lvl = 0.1 * 10 ** (random.uniform(-18, -6) / 20)
    else:  # motor grave
        y = np.convolve(np.random.randn(L), np.ones(80) / 80, mode='same').astype(np.float32); y /= rms(y)
        lvl = 0.1 * 10 ** (random.uniform(-16, -4) / 20)
    w = np.minimum(1, np.minimum(tt, tt[::-1]) / 0.3).astype(np.float32)
    fx[k:k + L] += y * w * lvl
hiss = pink(N) * 0.1 * 10 ** (-40 / 20)
# vozes de fundo (multidão, rádio): várias frases sobrepostas, sempre presentes, a BABBLE_DB dB abaixo da fala principal
BAB = os.environ.get('BABBLE_DB')
if BAB:
    bab = np.zeros(N, np.float32)
    for st in range(6):
        k = int(random.uniform(0, 3) * SR)
        while k < N - SR * 6:
            p = random.choice(phr); L = len(p['x'])
            if k + L >= N: break
            bab[k:k + L] += p['x']; k += L + int(random.uniform(0.1, 1.5) * SR)
    bab *= 0.1 * 10 ** (-float(BAB) / 20) / (rms(bab) + 1e-9)
    # nível variável por cena (rádio/multidão ora mais ora menos)
    envb = np.repeat(np.random.uniform(0.3, 1.6, N // (SR * 20) + 1), SR * 20)[:N].astype(np.float32)
    envb = np.convolve(envb, np.ones(SR) / SR, mode='same').astype(np.float32)
    fx += bab * envb

# ---------- canais ----------
def delay(x, ms):
    d = int(SR * ms / 1000); return np.concatenate([np.zeros(d, np.float32), x[:-d]]) if d else x
FL = music + 0.6 * fx + hiss
FR = delay(music, 7) + 0.6 * delay(fx, 3) + delay(hiss, 1)
FC = speech + 0.2 * music + 0.3 * fx + 0.5 * hiss
SL = 0.5 * delay(music, 15) + 0.4 * fx
SR_ = 0.5 * delay(music, 22) + 0.4 * delay(fx, 5)
LFE = np.convolve(music + fx, np.ones(64) / 64, mode='same').astype(np.float32) * 0.5
L = FL + 0.707 * FC + 0.707 * SL
R = FR + 0.707 * FC + 0.707 * SR_
peak = max(np.abs(L).max(), np.abs(R).max(), 1e-6)
sc = 0.9 / peak if peak > 0.9 else 1.0
if not os.environ.get('NO_SIX'):
    six = np.stack([FL, FR, FC, LFE, SL, SR_], 1) * sc
    six.astype(np.float32).tofile(os.path.join(out, 'six.f32')); del six
two = np.stack([L, R], 1) * sc
two.astype(np.float32).tofile(os.path.join(out, 'two.f32'))

# ---------- legendas verdadeiras ----------
cues = []
i = 0
while i < len(events):
    s, e = events[i]; j = i
    while j + 1 < len(events) and events[j + 1][0] - events[j][1] < 0.25 and events[j + 1][1] - s < 6:
        j += 1; e = events[j][1]
    cues.append([s - random.uniform(0, 0.12), e + random.uniform(0.2, 0.9)])
    i = j + 1
for a in range(len(cues) - 1):
    if cues[a][1] > cues[a + 1][0] - 0.08:
        cues[a][1] = cues[a + 1][0] - 0.08
    if cues[a][1] - cues[a][0] < 1.0:
        cues[a][1] = min(cues[a][0] + 1.0, cues[a + 1][0] - 0.08)
json.dump({'events': events, 'cues': cues, 'D': D}, open(os.path.join(out, 'truth.json'), 'w'))
print('eventos', len(events), 'legendas', len(cues), 'fala %', round(100 * sum(e[1] - e[0] for e in events) / D, 1))
