# -*- coding: utf-8 -*-
"""全量扫描 18 个本轮 mod 的所有 cfg 花括号平衡（发现 mod 自身语法隐患）。"""
import os
GD = r"D:/yuxi/Kerbal Space Program/GameData"
MODS = ["Omicron","KerbinSideRemastered","OPT_Reconfig","KSCExtended","OPT_Legacy",
        "TundraExploration","KerbalReusabilityExpansion","kk_colony_blocks_and_platforms",
        "TundraSpaceCenter","OrdinaryKonstruction","HullCameraVDS","PlanetaryBaseInc",
        "SpaceTuxIndustries","ThrottleControlledAvionics","KerbalFoundries","JSI",
        "Waterfall","OSSNTR","VansKSC"]
bad=[]; n=0
for mod in MODS:
    p=os.path.join(GD,mod)
    if not os.path.isdir(p): continue
    for root,_,fs in os.walk(p):
        for f in fs:
            if not f.lower().endswith(".cfg"): continue
            fp=os.path.join(root,f); n+=1
            t=open(fp,encoding="utf-8",errors="replace").read()
            t="\n".join(x.split("//")[0] for x in t.splitlines())
            o,c=t.count("{"),t.count("}")
            if o!=c: bad.append((os.path.relpath(fp,GD),o,c))
print(f"扫描 cfg: {n}   括号不平衡: {len(bad)}")
for p,o,c in bad: print(f"  {{={o} }}={c}  {p}")
