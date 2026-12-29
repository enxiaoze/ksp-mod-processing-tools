#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""通用 cfg 汉化替换器（路线 A1 引擎）。
对指定 mod 的所有 .cfg：若某可见字段的值（去引号后）精确命中 trans 字典的键，
则替换为中文值，保留缩进与引号风格，自动为改动文件留 .bak。
用法: python apply_cfg_trans.py <mod> <trans_map.json> [--dry]
trans_map.json: { "英文原值": "中文译值", ... }
"""
import os, re, json, sys, shutil

GD = r"D:/yuxi/Kerbal Space Program/GameData"
VISIBLE = {"title", "description", "manufacturer", "comments", "FacilityName",
           "LaunchSiteName", "LaunchSiteDescription", "Category", "displayName",
           "shortName", "longName", "abbrev", "abbreviation",
           # 模块可见字段（FStextureSwitch2 / USI 转换器 / 通用动作名）
           "textureDisplayNames", "ConverterName",
           "StartActionName", "StopActionName", "actionName",
           # B9PS / 实验 / 变体 / 提示（WildBlue 等 Mod 用）
           "switcherDescription", "switcherDescriptionPlural", "TooltipTitle",
           "TooltipPrimaryField", "experimentActionName", "resetActionName",
           "reviewActionName", "collectActionName", "storeActionName",
           "ToggleActionName", "guiName", "menuName", "effectDescription",
           "desc", "headName", "buttonText", "tooltip", "resourceOutputName",
           "displayseatName", "MeshMenuName", "NodeMenuName",
           "stagingEnableText", "stagingDisableText", "defaultControlPointDisplayName",
           "baseDisplayName", "primaryEngineModeDisplayName",
           "secondaryEngineModeDisplayName", "moduleType",
           "startEventGUIName", "endEventGUIName", "actionGUIName",
           "toggleName", "eventOnName", "eventOffName",
           "extendActionName", "retractActionName", "deployActionName"}
# 支持 ModuleManager patch 语法前缀：
#   无前缀 = 定义   @field = 编辑   %field = 编辑或创建
# 刻意不处理 !field / -field（删除操作）与 @field ^= (正则替换)、@field,N =（索引赋值），
# 这些语义不是「一个可直接替换的显示字符串」。
LINE_RE = re.compile(r"^(\s*)([@%]?)([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)(\s*)$")

def apply(mod, trans, dry=False):
    moddir = os.path.join(GD, mod)
    if not os.path.isdir(moddir):
        print(f"[跳过] 目录不存在: {moddir}")
        return 0, 0
    changed_files = 0
    changed_lines = 0
    for root, _, files in os.walk(moddir):
        for f in files:
            if not f.lower().endswith(".cfg"):
                continue
            fp = os.path.join(root, f)
            # 版本探测哑节点（如 00ModExists.cfg 的 %description = I exist）玩家不可见，跳过
            if "modexists" in f.lower():
                continue
            try:
                raw = open(fp, "rb").read()
                text = raw.decode("utf-8", errors="replace")
                eol = "\r\n" if "\r\n" in text else "\n"   # 勿用 nl：下面用 nl 存「新行文本」
                had_trailing = text.endswith("\n") or text.endswith("\r")
                lines = text.splitlines()
            except Exception:
                continue
            new = []
            fc = False
            for ln in lines:
                m = LINE_RE.match(ln)
                if not m:
                    new.append(ln)
                    continue
                indent, prefix, field, val, tail = m.groups()
                if field not in VISIBLE:
                    new.append(ln)
                    continue
                q = val.strip()
                quote = '"' if q.startswith('"') else ""
                core = q[1:-1] if quote else q
                if core in trans:
                    nv = trans[core]
                    if nv == core:
                        new.append(ln)
                        continue
                    nl = (f'{indent}{prefix}{field} = "{nv}"{tail}' if quote
                          else f"{indent}{prefix}{field} = {nv}{tail}")
                    new.append(nl)
                    fc = True
                    changed_lines += 1
                    if dry:
                        print(f"  [DRY] {os.path.relpath(fp, GD)} :: {field} = {core} -> {nv}")
                else:
                    new.append(ln)
            if fc and not dry:
                bak = fp + ".bak"
                if not os.path.exists(bak):
                    shutil.copy2(fp, bak)
                out = eol.join(new) + (eol if had_trailing else "")
                open(fp, "wb").write(out.encode("utf-8"))
                changed_files += 1
    return changed_files, changed_lines

if __name__ == "__main__":
    mod = sys.argv[1]
    tmap = json.load(open(sys.argv[2], encoding="utf-8"))
    dry = "--dry" in sys.argv
    cf, cl = apply(mod, tmap, dry)
    print(f"\nDRY={dry}  mod={mod}  files changed: {cf}  lines changed: {cl}")
