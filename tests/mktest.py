"""Gera site/test.html a partir de site/legendario.html (jszip local + gancho de depuração __d).
Uso, a partir de qualquer pasta: python3 tests/mktest.py"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, 'site', 'legendario.html')
s = open(p, encoding='utf-8').read()
assert s.startswith('<title>Legendário</title>')
s = s.replace('<title>Legendário</title>', '<!doctype html><html><head><meta charset="utf-8"></head><body><title>Legendário</title>', 1)
s = s.replace('<script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js"></script>', '<script src="jszip.min.js"></script>', 1)
hook = 'window.__d={get video(){return video},get aud(){return aud},seekTo:x=>seekTo(x),get audOk(){return audOk},get cues(){return cues},get VS(){return VS},get RT(){return RT},get TM(){return TM},now:()=>now(),get fileName(){return fileName},get undo(){return undo},get SP(){return SP},get RA(){return RA},get OSUB(){return OSUB},get subOrigin(){return subOrigin},osParseQ:q=>osParseQ(q),osItems:p=>osItems(p),osMatch:(i,q)=>osMatch(i,q),osErrText:e=>osErrText(osErr(e)),get trBy(){return [...trBy]},upText:()=>upText()};\n'
i = s.rstrip().rfind('})();')
s = s[:i] + hook + s[i:]
open(os.path.join(ROOT, 'site', 'test.html'), 'w', encoding='utf-8').write(s)
print('test.html ok', len(s))
