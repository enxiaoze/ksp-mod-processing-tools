#!/usr/bin/env python3
"""Apply cfg_trans_map.json to real GameData cfg files (route A1).
Replaces display-field VALUES with Chinese, preserving key, indentation, quotes.
Skips values mapped to None (identifiers / #LOC keys). Creates .bak once per file.
"""
import os, re, json, shutil

GD = r"D:/yuxi/Kerbal Space Program/GameData"
allrecs = json.load(open('cfg_fields.json', encoding='utf-8'))
tm = json.load(open('cfg_trans_map.json', encoding='utf-8'))

FIELD = re.compile(r'^\s*(title|description|buttonText|toolTip|displayName|shortName|label|tooltip|subtitle|header|menuItem|actionName|defaultActionName|info|message|warning|note|success|failure|abortMessage|windowTitle|tooltipText|leftLabel|rightLabel|optionText|toggleName|displayDescription)\s*=\s*(.+?)\s*$', re.I)

DRY = os.environ.get('DRY','0') == '1'

# group records by file
from collections import defaultdict
byfile = defaultdict(list)
for mod, recs in allrecs.items():
    for r in recs:
        byfile[r['file']].append(r)

total_changes = 0
files_touched = 0
for rel, recs in byfile.items():
    fp = os.path.join(GD, rel)
    try:
        lines = open(fp, encoding='utf-8', errors='replace').read().splitlines()
    except Exception as e:
        print(f"SKIP read error {rel}: {e}"); continue
    changed = False
    for r in recs:
        ln = r['line']
        if ln < 1 or ln > len(lines): continue
        orig = lines[ln-1]
        m = FIELD.match(orig)
        if not m: continue
        field, rawval = m.group(1), m.group(2)
        val = rawval.strip().strip('"')
        new = tm.get(val)
        if not new or new == val: continue
        # preserve quote style
        quoted = rawval.strip().startswith('"') and rawval.strip().endswith('"')
        prefix = orig[:orig.index('=')+1]
        # rebuild: keep whitespace before '=' and after '=' (single space typical)
        newraw = ('"' + new + '"') if quoted else new
        lines[ln-1] = f"{prefix} {newraw}"
        changed = True
        total_changes += 1
    if changed:
        files_touched += 1
        if DRY:
            print(f"[DRY] would modify {rel}: {sum(1 for r in recs if tm.get(r['value']) and tm.get(r['value'])!=r['value'])} changes")
            continue
        bak = fp + '.bak'
        if not os.path.exists(bak):
            shutil.copy2(fp, bak)
        with open(fp, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines) + '\n')
        print(f"MODIFIED {rel}")

print(f"\nTotal value changes: {total_changes}  | files touched: {files_touched}")
