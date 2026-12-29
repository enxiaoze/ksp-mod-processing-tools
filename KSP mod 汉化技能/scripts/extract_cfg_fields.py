#!/usr/bin/env python3
"""Extract display-field lines (title/description/buttonText/...) from target mods.
Records exact file path, line number, field name, and value.
Only values that are English/translatable (not already CJK, not pure identifier).
"""
import os, re, json

GD = r"D:/yuxi/Kerbal Space Program/GameData"

TARGET = ['KSCExtended','KSCHarbor','KerbalFoundries','KerbinSideRemastered','OSSNTR',
          'OrdinaryKonstruction','TundraExploration','TundraSpaceCenter','VABOrganizerJade',
          'kk_colony_blocks_and_platforms','KerbalReusabilityExpansion',
          '000_TexturesUnlimited','001_ToolbarControl','G3MagnetBoots','JSI',
          'ThrottleControlledAvionics','Waterfall']

# well-known KSP display-only fields (safe to localize value)
FIELD = re.compile(r'^\s*(title|description|buttonText|toolTip|displayName|shortName|label|tooltip|subtitle|header|menuItem|actionName|defaultActionName|info|message|warning|note|success|failure|abortMessage|windowTitle|tooltipText|leftLabel|rightLabel|optionText|toggleName|displayDescription)\s*=\s*(.+?)\s*$', re.I)
ALLCAPS = re.compile(r'^[A-Z0-9_]+$')

def has_cjk(s): return any(0x4e00 <= ord(c) <= 0x9fff for c in s)

def is_translatable(v):
    v = v.strip().strip('"')
    if not v: return False
    if has_cjk(v): return False
    if not re.search(r'[A-Za-z]{2,}', v): return False
    if ALLCAPS.match(v.strip()): return False
    # reject pure code/paths
    if any(c in v for c in '{};='): return False
    if '\\' in v or '/' in v: return False
    return True

allrecs = {}
mod_unique = {}
for mod in TARGET:
    p = os.path.join(GD, mod)
    recs = []
    for root, dirs, files in os.walk(p):
        for f in files:
            if not f.lower().endswith(('.cfg','.txt','.lang')): continue
            fp = os.path.join(root, f)
            try: lines = open(fp, encoding='utf-8', errors='replace').read().splitlines()
            except Exception: continue
            for i, line in enumerate(lines, 1):
                m = FIELD.match(line)
                if not m: continue
                field, val_raw = m.group(1), m.group(2)
                val = val_raw.strip().strip('"')
                if not is_translatable(val): continue
                rec = {'file': os.path.relpath(fp, GD), 'line': i, 'field': field,
                       'value': val, 'raw': line}
                recs.append(rec)
    allrecs[mod] = recs
    uniq = {}
    for r in recs:
        uniq[r['value']] = uniq.get(r['value'], 0) + 1
    mod_unique[mod] = dict(sorted(uniq.items(), key=lambda x: -x[1]))

json.dump(allrecs, open('cfg_fields.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)

print("=== Per-mod field counts & top unique values ===")
total = 0
for mod in TARGET:
    recs = allrecs[mod]
    uniq = mod_unique[mod]
    total += len(recs)
    print(f"\n[{mod}] lines={len(recs)} unique={len(uniq)}")
    for v,c in list(uniq.items())[:12]:
        print(f"    [{c:3d}] {v!r}")
print(f"\nTOTAL field lines: {total}")
