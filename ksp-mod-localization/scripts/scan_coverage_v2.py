#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KSP GameData 汉化覆盖全量普查 v2（权威版，替代 scan_coverage.py）。

相对 v1 的关键修正：
1. 识别 ModuleManager patch 语法前缀（@field / %field），v1 只认无前缀字段，
   导致 Patches/ 与 *_MM.cfg 里的 @title/@description 全部被漏检。
2. 所有以 # 开头的值统一视为 Localization token（#LOC_/#autoLOC_/#SYC-/#LOC.aa_xx ...），
   由 Tinygrox 补丁或 mod 自带 Localization 节点在运行时汉化。
3. 安全边界：fx-* / fx_* 特效纹理标识符不译。

重要结论（决定是否需要手动汉化的判据）：
  cfg 里硬编码的英文字面量【不受 Localization 节点影响】，KSP 会原样显示。
  因此只有两种情况算「已汉化」：值是 # token，或有 MM @PART patch 显式改写。
  仅凭「Tinygrox 里有同名目录」判定已覆盖是不可靠的。
"""
import os, re, json, argparse

GD = r"D:/yuxi/Kerbal Space Program/GameData"
VISIBLE = {"title", "description", "manufacturer", "comments", "FacilityName",
           "LaunchSiteName", "LaunchSiteDescription", "Category", "displayName",
           "shortName", "longName", "abbrev"}
STRUCT = {"name", "Name", "UUID", "Model", "mesh", "texture", "icon",
          "TechRequired", "entryCost", "cost", "category", "CATEGORY"}
CJK  = re.compile(r"[\u4e00-\u9fff]")
WORD = re.compile(r"[A-Za-z]{2,}")
# 关键：认 @ / % 前缀（MM 编辑语法）
LINE_RE = re.compile(r"^\s*([@%]?)([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$")

SKIP_DIRS = {"0000Tinygrox_CNPatches"}
# 内部节点/版本探测文件，其 description 玩家不可见，不译
# （如 WildBlueCore/Patches/00ModExists.cfg 的 %description = I exist）
SKIP_FILES = {"00modexists.cfg"}

def core_of(val):
    """取字段值的「核心串」——必须与 apply_cfg_trans.apply() 完全一致，
    否则扫描产出的 key 与写回时比对的 key 不匹配，会造成静默漏译。
    典型陷阱：无引号包裹但内部/末尾含 " 的值（如 OPT 的 ... branded as "SCOOP (...)."），
    用 val.strip('"') 会把末尾引号剥掉，而 apply 不会 -> 匹配失败。"""
    q = val.strip()
    return q[1:-1] if q.startswith('"') and q.endswith('"') and len(q) >= 2 else q


def is_pending(field, val):
    """是否为需要手动汉化的硬编码英文可见文本。"""
    if field not in VISIBLE or field in STRUCT or not val:
        return False
    if val.startswith("#"):          # Localization token -> 运行时汉化
        return False
    if CJK.search(val):              # 已是中文
        return False
    v = core_of(val)
    if v.startswith("fx-") or v.startswith("fx_"):   # 特效纹理标识符
        return False
    if not WORD.search(v):
        return False
    # 纯型号代号（无空格无点且不长）视为标识符，不译
    if not (" " in v or "." in v or len(v) > 25):
        return False
    return True

def scan_mod(moddir):
    pending, zh, tok = [], 0, 0
    for root, _, files in os.walk(moddir):
        for f in files:
            if not f.lower().endswith(".cfg") or f.lower() in SKIP_FILES:
                continue
            fp = os.path.join(root, f)
            try:
                lines = open(fp, encoding="utf-8", errors="replace").read().splitlines()
            except Exception:
                continue
            for i, ln in enumerate(lines, 1):
                m = LINE_RE.match(ln)
                if not m:
                    continue
                prefix, field, val = m.groups()
                if field not in VISIBLE or field in STRUCT or not val:
                    continue
                if val.startswith("#"):
                    tok += 1; continue
                if CJK.search(val):
                    zh += 1; continue
                if is_pending(field, val):
                    pending.append({"file": os.path.relpath(fp, GD), "line": i,
                                    "prefix": prefix, "field": field,
                                    "val": core_of(val)})
    return pending, zh, tok

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="pending_all_v2.json")
    args = ap.parse_args()

    rows, allpend = [], {}
    for d in sorted(os.listdir(GD)):
        p = os.path.join(GD, d)
        if not os.path.isdir(p) or d in SKIP_DIRS or ".bak" in d:
            continue
        pend, zh, tok = scan_mod(p)
        if pend or zh or tok:
            rows.append((d, len(pend), tok, zh))
        if pend:
            allpend[d] = pend

    rows.sort(key=lambda x: -x[1])
    print(f"{'mod':36} {'待译':>5} {'token':>6} {'中文':>6}")
    print("-" * 58)
    tot = 0
    for d, n, tok, zh in rows:
        if n:
            print(f"{d:36} {n:5} {tok:6} {zh:6}")
            tot += n
    print("-" * 58)
    print(f"仍有硬编码英文的 mod: {sum(1 for r in rows if r[1])} / 含文本 mod {len(rows)}")
    print(f"待译条目合计: {tot}   独特串: {len({x['val'] for v in allpend.values() for x in v})}")
    json.dump(allpend, open(args.json, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"明细已写入 {args.json}")

if __name__ == "__main__":
    main()
