# -*- coding: utf-8 -*-
"""最终质量闸：对所有改动过的 cfg（存在 .bak）逐行核查译文是否会破坏 KSP 解析。

检查项：
1) 文件必须是严格合法 UTF-8，且不含替换符 U+FFFD（编码损坏）
2) 改动行的新值不得引入 { 或 }（会破坏节点结构）
3) 改动行不得意外引入 //（会把后半行变注释）——原文已有 // 的除外
4) 改动行必须保持 `[@%]?field =` 前缀与字段名不变
"""
import os, re

GD = r"D:/yuxi/Kerbal Space Program/GameData"
# key 允许 @ / % （MM 语法）与 # （Localization token，如 #LOC_xxx = ...）
LINE_RE = re.compile(r"^(\s*)([@%]?)([#A-Za-z_][A-Za-z0-9_.\-]*)\s*=\s*(.*?)\s*$")

bad = []
nf = nl = 0
for root, _, fs in os.walk(GD):
    if os.sep + "PluginData" + os.sep in root + os.sep:
        continue
    for f in fs:
        if not f.lower().endswith(".cfg.bak"):
            continue
        bakp = os.path.join(root, f)
        curp = bakp[:-4]
        if not os.path.exists(curp):
            continue
        raw = open(curp, "rb").read()
        try:
            txt = raw.decode("utf-8")
        except UnicodeDecodeError as e:
            bad.append((f"非法 UTF-8: {e}", curp)); continue
        if "\ufffd" in txt:
            bad.append(("含替换符 U+FFFD（编码损坏）", curp)); continue
        nf += 1
        cur = txt.splitlines()
        bak = open(bakp, encoding="utf-8", errors="replace").read().splitlines()
        # 路线 C：新增了 zh-cn 本地化块 -> 行号整体位移，逐行 diff 无意义，只做编码校验
        if len(cur) != len(bak) and "zh-cn" in txt:
            continue
        for i in range(min(len(cur), len(bak))):
            if cur[i] == bak[i]:
                continue
            nl += 1
            a, b = LINE_RE.match(cur[i]), LINE_RE.match(bak[i])
            if not a or not b:
                bad.append((f"L{i+1} 行结构不可解析", curp)); continue
            if (a.group(2), a.group(3)) != (b.group(2), b.group(3)):
                bad.append((f"L{i+1} 字段/前缀被改: {b.group(0)[:40]}", curp)); continue
            nv, ov = a.group(4), b.group(4)
            if "{" in nv or "}" in nv:
                bad.append((f"L{i+1} 译文含花括号", curp)); continue
            if "//" in nv and "//" not in ov:
                bad.append((f"L{i+1} 译文引入注释符 //", curp)); continue

print(f"核查文件 {nf}   改动行 {nl}   异常 {len(bad)}")
for r, p in bad[:30]:
    print(f"  [{r}] {os.path.relpath(p, GD)}")
