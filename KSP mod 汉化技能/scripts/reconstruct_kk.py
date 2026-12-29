#!/usr/bin/env python3
"""Reconstruct KerbalKonstructs English->Chinese from cfg field pairing.

For every .cfg present in both the desktop backup (English original) and the
in-game patched copy (Chinese), extract user-visible fields (title, description,
buttonText) in order and pair them. Outputs kk_translations.json.
"""
import json, os, re

BACKUP = r"C:/Users/Administrator/Desktop/备份/KerbalKonstructs"
GAME = r"D:/yuxi/Kerbal Space Program/GameData/KerbalKonstructs"
FIELDS = ("title", "description", "buttonText")
field_re = re.compile(r"^\s*(" + "|".join(FIELDS) + r")\s*=\s*(.*?)\s*$", re.IGNORECASE)

def extract_fields(path):
    out = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            m = field_re.match(line)
            if m:
                out.append((m.group(1).lower(), m.group(2)))
    return out

def rel_paths(root):
    res = {}
    for dp, _, files in os.walk(root):
        for fn in files:
            if fn.lower().endswith(".cfg"):
                full = os.path.join(dp, fn)
                res[os.path.relpath(full, root)] = full
    return res

backup_cfgs = rel_paths(BACKUP)
game_cfgs = rel_paths(GAME)

pairs = []
for rel, bpath in backup_cfgs.items():
    if rel not in game_cfgs:
        continue
    gpath = game_cfgs[rel]
    ben = extract_fields(bpath)
    gzh = extract_fields(gpath)
    n = min(len(ben), len(gzh))
    for i in range(n):
        bf, bv = ben[i]
        gf, gv = gzh[i]
        if bf != gf:
            continue  # structure mismatch safety
        if bv == gv:
            continue  # unchanged
        pairs.append({"en": bv, "zh": gv, "field": bf, "cfg": rel})

out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kk_translations.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(pairs, f, ensure_ascii=False, indent=1)

print("KK pairs:", len(pairs))
# summary by field
from collections import Counter
print("by field:", dict(Counter(p["field"] for p in pairs)))
print("--- sample ---")
for p in pairs[:10]:
    print(f"[{p['field']}] {p['en']!r} -> {p['zh']!r}")
