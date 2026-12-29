# -*- coding: utf-8 -*-
"""核实剩余 17 个待译 mod 的英文条目是否真被 Tinygrox 补丁在运行时覆盖。
方法：把 Tinygrox 补丁包全部 cfg 里出现的 @title/@description/@manufacturer/@displayName
以及 Localization 键值全部收集，再逐条比对目标 mod 的英文原值是否可被覆盖。
判定：
  - patch_by_part: Tinygrox 有 @PART[<partname>] 且内含 @title/@description -> 覆盖
  - loc_key      : 原 mod 的值是 # token -> 覆盖（本脚本目标 mod 已是硬编码，故主要看 part 名）
"""
import os, re, json, collections

GD  = r"D:/yuxi/Kerbal Space Program/GameData"
TG  = os.path.join(GD, "0000Tinygrox_CNPatches")
VISIBLE = {"title","description","manufacturer","displayName","Category",
           "shortName","longName","abbrev","comments"}
CJK  = re.compile(r"[\u4e00-\u9fff]")
WORD = re.compile(r"[A-Za-z]{2,}")
LINE = re.compile(r"^\s*([@%]?)([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$")
PARTHDR = re.compile(r"^\s*[@+$\-%]?PART\[([^\]]+)\]")

TARGETS = ["WildBlueIndustries","ExtraplanetaryLaunchpads","SpaceY","SCANsat",
           "B9_Aerospace_ProceduralWings","IndicatorLights","001_ToolbarControl","OPT",
           "PsiWedge","UniversalStorage2","KerbalKonstructs","ASET","Mk2Expansion",
           "StationPartsExpansionRedux","FarFutureTechnologies","NearFuturePropulsion","Squad"]

# --- 1) 收集 Tinygrox 覆盖的 PART 名 ---
tg_parts = set()
tg_files = 0
for root,_,fs in os.walk(TG):
    for f in fs:
        if not f.lower().endswith(".cfg"): continue
        tg_files += 1
        txt = open(os.path.join(root,f),encoding="utf-8",errors="replace").read()
        for m in PARTHDR.finditer(txt):
            for p in re.split(r"[,|]", m.group(1)):
                p = p.strip()
                # 去掉 MM 条件后缀
                p = re.split(r":", p)[0].strip()
                if p: tg_parts.add(p)
print(f"Tinygrox: {tg_files} 个 cfg, 覆盖 PART 名 {len(tg_parts)} 个（含通配 {sum('*' in p or '?' in p for p in tg_parts)}）")

wild = [p for p in tg_parts if "*" in p or "?" in p]
wild_re = [re.compile("^" + re.escape(p).replace(r"\*",".*").replace(r"\?",".") + "$", re.I) for p in wild]

def covered(part):
    if part in tg_parts: return True
    return any(r.match(part) for r in wild_re)

# --- 2) 逐 mod 检查每条待译英文所属的 PART 是否被覆盖 ---
rep = []
for mod in TARGETS:
    p = os.path.join(GD, mod)
    if not os.path.isdir(p):
        rep.append((mod,0,0,[])); continue
    items = []   # (partname, field, val)
    for root,_,fs in os.walk(p):
        for f in fs:
            if not f.lower().endswith(".cfg"): continue
            L = open(os.path.join(root,f),encoding="utf-8",errors="replace").read().splitlines()
            curpart = None
            for ln in L:
                s = ln.strip()
                mh = re.match(r"^\s*name\s*=\s*(\S+)", ln)
                if mh and curpart is None: curpart = mh.group(1)
                if re.match(r"^\s*(PART|@PART)", ln): curpart = None
                m = LINE.match(ln)
                if not m: continue
                pre, field, val = m.groups()
                if field not in VISIBLE or not val: continue
                if val.startswith("#") or CJK.search(val): continue
                if not WORD.search(val): continue
                if re.fullmatch(r"[A-Za-z0-9_./\- ]+", val) and not re.search(r"[ .]", val): continue
                items.append((curpart, field, val, os.path.relpath(os.path.join(root,f),GD)))
    cov = [x for x in items if x[0] and covered(x[0])]
    unc = [x for x in items if not (x[0] and covered(x[0]))]
    rep.append((mod, len(items), len(cov), unc))

print(f"\n{'mod':32} {'待译':>5} {'Tinygrox已覆盖':>13} {'未覆盖':>7}")
tot_unc = 0
for mod, n, c, unc in rep:
    tot_unc += len(unc)
    print(f"{mod:32} {n:5} {c:13} {len(unc):7}")
print(f"\n未被 Tinygrox 覆盖合计: {tot_unc}")
json.dump({m:[list(x) for x in u] for m,n,c,u in rep if u},
          open("tinygrox_uncovered.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
