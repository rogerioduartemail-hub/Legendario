"""Gera o index.html do artifact a partir de site/legendario.html, para publicar com publish_files.

O artifact guarda a página com o esqueleto HTML que a ferramenta de publicação antiga acrescentava: uma linha
«<!doctype html>…<body>», depois site/legendario.html e, no fim, «\\n</body></html>».

Uso:
  python3 tools/artifact_index.py <saida.html>               (versão atual)
  python3 tools/artifact_index.py <saida.html> --ref HEAD~1   (reconstrói uma versão anterior)
Mostra o SHA-256, para comparar com o que list_files indica para index.html antes e depois de publicar.
"""
import hashlib
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKELETON = ('<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover">'
            '<style>:root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}'
            'html{scroll-padding-top:env(safe-area-inset-top,0px)}body{margin:0;padding:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif;background:#fff;color:#000}'
            'img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}</style></head><body>')

out = sys.argv[1]
ref = sys.argv[sys.argv.index('--ref') + 1] if '--ref' in sys.argv else None
if ref:
    page = subprocess.run(['git', '-C', ROOT, 'show', f'{ref}:site/legendario.html'], capture_output=True, check=True).stdout
else:
    with open(os.path.join(ROOT, 'site', 'legendario.html'), 'rb') as fh:
        page = fh.read()
assert page.startswith('<title>Legendário</title>'.encode('utf-8')), 'a página tem de começar por <title>Legendário</title>'
doc = SKELETON.encode('utf-8') + b'\n' + page + b'\n</body></html>'
with open(out, 'wb') as fh:
    fh.write(doc)
print(out, len(doc), 'bytes, sha256', hashlib.sha256(doc).hexdigest())
