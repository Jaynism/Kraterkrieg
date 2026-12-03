#!/usr/bin/env python3
"""Liest sounds/<gruppe>/kk_<kennung>_<nr>.ogg und schreibt die Liste (Kennung -> Anzahl Varianten)
in kraterkrieg.html zwischen  // SND_FILES-BEGIN  und  // SND_FILES-END . Aufruf im Spielordner: python3 tools/sounds_manifest.py"""
import os, re, json, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cnt = {}
for d, _, fs in os.walk(os.path.join(root, 'sounds')):
    for f in fs:
        m = re.match(r'^kk_([a-z0-9_]+?)_(\d+)\.ogg$', f)
        if m: cnt[m.group(1)] = max(cnt.get(m.group(1), 0), int(m.group(2)))
p = os.path.join(root, 'kraterkrieg.html'); s = open(p, encoding='utf-8').read()
body = 'const SND_FILES = ' + json.dumps(dict(sorted(cnt.items())), separators=(',', ':')) + ';'
s2 = re.sub(r'(// SND_FILES-BEGIN\n).*?(\n// SND_FILES-END)', lambda m: m.group(1) + body + m.group(2), s, flags=re.S)
if s2 == s and body not in s: sys.exit('Marker nicht gefunden')
open(p, 'w', encoding='utf-8').write(s2); print(len(cnt), 'Kennungen,', sum(cnt.values()), 'Dateien')
