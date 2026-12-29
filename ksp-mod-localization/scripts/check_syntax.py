# -*- coding: utf-8 -*-
"""对本轮所有改动过的 cfg（存在 .bak 的）做完整性校验：
1) 花括号平衡  2) 与 .bak 行数一致  3) 仅可见字段值发生变化（结构未被误改）"""
import os, re
GD = r"D:/yuxi/Kerbal Space Program/GameData"
# 自动发现所有存在 .cfg.bak 的 mod 目录，避免漏检
MODS = sorted(d for d in os.listdir(GD)
              if os.path.isdir(os.path.join(GD, d)) and ".bak" not in d
              and any(f.lower().endswith(".cfg.bak")
                      for _, _, fs in os.walk(os.path.join(GD, d)) for f in fs))
# 关键：认 @ / % 前缀（ModuleManager 编辑语法），否则 patch 行会被误报为结构改动
LINE_RE = re.compile(r"^\s*([@%]?[A-Za-z_][A-Za-z0-9_]*)\s*=")

def strip_comment(s):
    i = s.find("//")
    return s[:i] if i >= 0 else s

bad = []; nfiles = 0; ndiff = 0
for mod in MODS:
    p = os.path.join(GD, mod)
    if not os.path.isdir(p): continue
    for root,_,fs in os.walk(p):
        for f in fs:
            if not f.lower().endswith(".cfg.bak"): continue
            bakp = os.path.join(root,f)
            curp = bakp[:-4]
            if not os.path.exists(curp): 
                bad.append(("原文件丢失", curp)); continue
            # PluginData 下的 cfg 是游戏运行时自动重写的设置文件，行数/节点数会自行变化
            if os.sep + "PluginData" + os.sep in curp:
                continue
            nfiles += 1
            cur = open(curp,encoding="utf-8",errors="replace").read().splitlines()
            bak = open(bakp,encoding="utf-8",errors="replace").read().splitlines()
            # 1) 括号平衡
            t = "\n".join(strip_comment(x) for x in cur)
            if t.count("{") != t.count("}"):
                bad.append((f"括号不平衡 {t.count('{')}/{t.count('}')}", curp)); continue
            tb = "\n".join(strip_comment(x) for x in bak)
            if t.count("{") != tb.count("{"):
                # 路线 C：给 Localization 节点新增 zh-cn 块，括号数合理 +1
                if "zh-cn" in t and "zh-cn" not in tb and t.count("{") == tb.count("{") + 1:
                    continue
                bad.append(("括号数与备份不符", curp)); continue
            # 2) 行数一致
            if len(cur) != len(bak):
                if abs(len(cur)-len(bak)) > 1:   # 允许末尾换行差 1
                    bad.append((f"行数不一致 {len(cur)}/{len(bak)}", curp)); continue
            # 3) 差异行必须都是 key = value 形式且 key 相同
            n = min(len(cur), len(bak))
            for i in range(n):
                if cur[i] == bak[i]: continue
                ndiff += 1
                a, b = LINE_RE.match(cur[i]), LINE_RE.match(bak[i])
                if not a or not b or a.group(1) != b.group(1):
                    bad.append((f"L{i+1} 非字段值改动: {bak[i].strip()[:50]} -> {cur[i].strip()[:50]}", curp))
print(f"校验改动文件: {nfiles}   改动行: {ndiff}   异常: {len(bad)}")
for r,p in bad[:30]:
    print(f"  [{r}] {os.path.relpath(p,GD)}")
