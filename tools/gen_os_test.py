"""Gera os dados de ensaio dos testes do OpenSubtitles (t24.py, t25.py, t24s.py) sem as fontes de áudio do gen_real.py.

Usa o vídeo versionado tests/media/test/speech_seq3.mkv (fala do LibriSpeech, CC BY 4.0) e os tempos das falas como
«legenda verdadeira». Cria, na pasta indicada (por omissão tests/media):
  real/ep1/truth_cues.json, real/ep4/truth_cues.json
  os_test/Chicago.Fire.S14E03.1080p.WEB.h264-ETHEL.mkv   (com legenda inglesa incorporada)
  os_test/Chicago.Fire.S13E05.720p.HEVC.x265-MeGusta.mkv (com legenda inglesa incorporada)
  os_test/Serie.Teste.S02E05.720p.WEB-GRP.mkv            (sem legendas)
Os resultados dos testes que medem a sincronização (t12, t13, t14b, ...) continuam a precisar dos episódios do gen_real.py.

Uso: python3 tools/gen_os_test.py [pasta]   (requer ffmpeg)
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'tests', 'media')
src = os.path.join(ROOT, 'tests', 'media', 'test', 'speech_seq3.mkv')
# tempos das falas (s) no speech_seq3.mkv, obtidos por transcrição (Whisper tiny.en)
SEG = [(0.0, 7.2), (7.2, 9.0), (9.0, 16.1), (16.1, 21.9), (21.9, 30.0), (30.0, 38.9), (38.9, 43.4), (43.4, 45.6),
       (45.6, 52.3), (52.3, 58.1), (58.1, 66.2), (66.2, 75.0), (75.0, 79.5), (79.5, 81.7), (81.7, 88.4), (88.4, 94.2),
       (94.2, 100.3), (100.3, 106.4)]
CUES = [{'s': round(s + 0.2, 3), 'e': round(e - 0.1, 3)} for s, e in SEG]
EN = ["You see what I mean? That is not it.", "The bus already left, but I will walk.", "I left my phone at home, what a pain.",
      "We are working on it, Chief.", "I do not know if she will come back.", "Let's go, people, we have a call."]


def ts(x):
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def run(*args):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *args], check=True)


for ep in ('ep1', 'ep4'):
    d = os.path.join(out, 'real', ep)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'truth_cues.json'), 'w') as fh:
        json.dump(CUES, fh)

os_dir = os.path.join(out, 'os_test')
os.makedirs(os_dir, exist_ok=True)
srt_path = os.path.join(os_dir, '_en.srt')
with open(srt_path, 'w', encoding='utf-8') as fh:
    fh.write("\n".join(f"{i+1}\n{ts(c['s'])} --> {ts(c['e'])}\n{EN[i % len(EN)]}\n" for i, c in enumerate(CUES)))
for name, title in (('Chicago.Fire.S14E03.1080p.WEB.h264-ETHEL.mkv', 'S14E03'), ('Chicago.Fire.S13E05.720p.HEVC.x265-MeGusta.mkv', 'S13E05')):
    # o título diferente dá a cada ficheiro uma impressão digital diferente
    run('-i', src, '-i', srt_path, '-map', '0:v', '-map', '0:a', '-map', '1:0', '-c:v', 'copy', '-c:a', 'copy', '-c:s', 'srt',
        '-metadata', f'title={title}', '-metadata:s:s:0', 'language=eng', os.path.join(os_dir, name))
run('-i', src, '-map', '0:v', '-map', '0:a', '-c', 'copy', os.path.join(os_dir, 'Serie.Teste.S02E05.720p.WEB-GRP.mkv'))
os.remove(srt_path)
print('Dados de ensaio do OpenSubtitles criados em', out)
