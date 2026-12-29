#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import importlib.util, os, re
spec = importlib.util.spec_from_file_location("pus", "parse_us_heap.py")
pus = importlib.util.module_from_spec(spec); spec.loader.exec_module(pus)
GD = r"D:/yuxi/Kerbal Space Program/GameData"
def cjk(s): return any(0x4e00<=ord(c)<=0x9fff for c in s)
def dll_cn(path):
    try:
        strs,_ = pus.parse_us_heap(path)
        return (len(strs), sum(1 for s in strs if cjk(s)))
    except Exception as e:
        return (None, "ERR "+str(e)[:30])
def cfg_cn(folder):
    n=0
    for root,dirs,fs in os.walk(folder):
        for f in fs:
            if f.lower().endswith(('.cfg','.txt','.json','.lang')):
                try:
                    n += len(re.findall(r'[一-鿿]', open(os.path.join(root,f),encoding='utf-8',errors='replace').read()))
                except: pass
    return n

print("=== settings.cfg LANGUAGE ===")
sc = open(r"D:/yuxi/Kerbal Space Program/settings.cfg",encoding='utf-8',errors='replace').read()
m = re.search(r'LANGUAGE\s*=\s*(\S+)', sc)
print("LANGUAGE =", m.group(1) if m else "NOT FOUND")

print("\n=== 8 mods real-disk Chinese status ===")
mods = [
 ("SCANsat (cfg A2)", None, os.path.join(GD,"SCANsat")),
 ("KSTS (cfg+DLL)", os.path.join(GD,"KSTS/Plugins/KSTS.dll") if os.path.exists(os.path.join(GD,"KSTS/Plugins/KSTS.dll")) else None, os.path.join(GD,"KSTS")),
 ("TCA main (DLL)", os.path.join(GD,"ThrottleControlledAvionics/Plugins/ThrottleControlledAvionics.dll"), None),
 ("TCA.UI (DLL)", os.path.join(GD,"ThrottleControlledAvionics/Plugins/TCA.UI.dll"), None),
 ("KK (DLL)", os.path.join(GD,"KerbalKonstructs/KerbalKonstructs.dll"), None),
 ("CTB (DLL)", os.path.join(GD,"000_ClickThroughBlocker/Plugins/ClickThroughBlocker.dll"), None),
 ("TB (DLL)", os.path.join(GD,"001_ToolbarControl/Plugins/ToolbarControl.dll"), None),
 ("KRE (cfg)", None, os.path.join(GD,"KerbalReusabilityExpansion")),
 ("VABOrganizer (cfg)", None, os.path.join(GD,"VABOrganizer")),
]
for name, dll, cfg in mods:
    if dll:
        tot, cn = dll_cn(dll)
        print("  %-22s DLL strings=%s  Chinese=%s" % (name, tot, cn))
    if cfg:
        print("  %-22s cfg CJK chars=%s" % (name, cfg_cn(cfg)))
