# -*- coding: utf-8 -*-
"""合并 PsiWedge 汉化：把生成的 zh-cn 块插入 Localization.cfg（先备份），并校验。
同时导出 en->zh 翻译字典供翻译记忆使用。
"""
import re, json, os, shutil

WORK = r"C:/Users/Administrator/WorkBuddy/2026-08-12-20-07-57"
SKILL_DATA = r"C:/Users/Administrator/.workbuddy/skills/ksp-mod-han-hua/data"
MOD  = r"D:/yuxi/Kerbal Space Program/GameData/PsiWedge"
LOC  = os.path.join(MOD, "Localization.cfg")
BAK  = LOC + ".bak"

zhcn_block = open(os.path.join(WORK, "psi_zhcn_block.txt"), encoding="utf-8").read()

# ---- 备份 ----
if not os.path.exists(BAK):
    shutil.copy2(LOC, BAK)
    print("backup ->", BAK)
else:
    print("backup already exists, skip copy")

text = open(LOC, encoding="utf-8").read()

# 幂等保护：若已含 zh-cn 块则跳过插入，避免重复写入
if "zh-cn" in text:
    print("zh-cn block already present; skip insert (idempotent).")
    new_text = text
else:
    # 末尾为 en-us 闭合 '}\n}'（0 缩进的 } 是 Localization 闭合）
    i = text.rfind("}")
    assert i != -1
    new_text = text[:i] + zhcn_block + text[i:]
    open(LOC, "w", encoding="utf-8").write(new_text)
    print("merged zh-cn block into Localization.cfg")

# ---- 校验：解析 en-us 与 zh-cn 两个块 ----
def parse_block(t, name):
    idx = t.find(name)
    assert idx != -1, "block %s not found" % name
    bo = t.find("{", idx)
    depth = 0; entries = []; i2 = bo; n = len(t)
    while i2 < n:
        c = t[i2]
        if c == "{":
            depth += 1; i2 += 1; continue
        if c == "}":
            depth -= 1; i2 += 1
            if depth == 0: break
            continue
        le = t.find("\n", i2)
        if le == -1: le = n
        line = t[i2:le]; i2 = le + 1
        s = line.strip()
        if s.startswith("//"): continue
        m = re.match(r"#([A-Za-z0-9_]+)\s*=\s*(.*)$", s)
        if m: entries.append((m.group(1), m.group(2).strip()))
    return dict(entries)

en = parse_block(text, "en-us")
zh = parse_block(new_text, "zh-cn")
print("en-us entries:", len(en))
print("zh-cn entries:", len(zh))

# 每个 zh-cn 键必须在 en-us 中
missing_in_en = [k for k in zh if k not in en]
print("zh-cn keys missing from en-us:", len(missing_in_en))
for k in missing_in_en: print("  !!", k)

# 非 tags 的 zh-cn 必须为中文（含 CJK）；但两类"保留原文"是合法的：
#  1) 原文即符号占位（如 ……，不含任何英文字母）
#  2) 已知保留词（品牌名 manufacturer=Deep Psi 等）
def has_cjk(s): return bool(re.search(r"[\u4e00-\u9fff]", s))
def has_alpha(s): return bool(re.search(r"[A-Za-z]", s))
KEPT_KEYS = {"LOC_dsws_manufacturer"}
non_tags = [k for k in zh if not k.startswith("LOC_dsws_tags_")]
still_en = [k for k in non_tags
            if not has_cjk(zh[k]) and has_alpha(en.get(k, zh[k])) and k not in KEPT_KEYS]
print("non-tag zh-cn entries:", len(non_tags))
print("non-tag zh-cn still in English (untranslated):", len(still_en))
for k in still_en: print("  !! EN:", k, "=", repr(zh[k]))
# 合法保留项：符号占位 + 已知保留键
symbol_kept = [k for k in non_tags if not has_cjk(zh[k]) and not has_alpha(en.get(k, zh[k]))]
brand_kept = [k for k in non_tags if not has_cjk(zh[k]) and has_alpha(en.get(k, zh[k])) and k in KEPT_KEYS]
print("  (legit kept: symbol-placeholder=%d, brand-name=%d)" % (len(symbol_kept), len(brand_kept)))

# tags 应当回退（zh-cn 中不应出现 tags 键）
tags_in_zh = [k for k in zh if k.startswith("LOC_dsws_tags_")]
print("tags leaked into zh-cn (should be 0):", len(tags_in_zh))

ok = (len(missing_in_en) == 0 and len(still_en) == 0 and len(tags_in_zh) == 0)
print("VERIFY:", "PASS" if ok else "FAIL")
assert ok, "verification failed"

# ---- 导出 en->zh 字典（供翻译记忆） ----
out = {}
for k, v in en.items():
    if k.startswith("LOC_dsws_tags_"):
        out[v] = v  # tags 保留英文
    else:
        out[v] = zh.get(k, v)
with open(os.path.join(WORK, "psi_translations.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("wrote psi_translations.json (", len(out), "pairs )")
shutil.copy2(os.path.join(WORK, "psi_translations.json"),
             os.path.join(SKILL_DATA, "psi_translations.json"))
print("copied to skill data/")
