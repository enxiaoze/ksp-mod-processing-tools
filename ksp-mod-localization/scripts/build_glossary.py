#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the KSP Mod localization consistency table (translation memory / glossary).

Merges English->Chinese translation sources from multiple Mods into:
  - <skill_dir>/glossary.json   (persistent, cross-session memory)
  - <out>/汉化对照表.html        (reviewable HTML deliverable)

This script is self-locating: SKILL_DIR is derived from __file__, so it works
in any environment without hardcoded user paths.

Usage:
  python scripts/build_glossary.py [--data DIR] [--out DIR]

  --data  Directory containing the 4 source JSON files (default: <skill>/data).
          KSTS-style dicts / AA / KK list formats are all accepted.
  --out   Where to write 汉化对照表.html (default: current working directory).
"""
import json, os, re, html, datetime, argparse

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(SCRIPT_DIR)
DEFAULT_DATA = os.path.join(SKILL_DIR, "data")

def norm(s):
    return (s or "").strip()

def real_zh(z):
    """Normalize a translation for semantic comparison: drop surrounding
    whitespace and trailing punctuation (half/fullwidth) so pure spacing diffs
    aren't flagged as real consistency conflicts."""
    return (z or "").strip().rstrip(":,; ：，；、.。 ").strip()

# ---- source loaders (accept dict or list formats) ----
def load_ksts_dict(path, src):
    d = json.load(open(path, encoding="utf-8"))
    return [{"en": k, "zh": v, "source": src} for k, v in d.items()]

def load_ksts_help(path, src):
    lst = json.load(open(path, encoding="utf-8"))
    if isinstance(lst, dict):
        lst = [list(x) for x in lst.items()]
    return [{"en": e, "zh": z, "source": src} for e, z in lst]

def load_list(path, src, extra=None):
    out = []
    for it in json.load(open(path, encoding="utf-8")):
        rec = {"en": it["en"], "zh": it["zh"], "source": src}
        if extra:
            rec.update({k: it.get(k) for k in extra})
        out.append(rec)
    return out

def main():
    ap = argparse.ArgumentParser(description="Build KSP localization glossary + HTML table")
    ap.add_argument("--data", default=DEFAULT_DATA,
                    help="dir with source JSONs (default: <skill>/data)")
    ap.add_argument("--out", default=os.getcwd(),
                    help="output dir for 汉化对照表.html (default: cwd)")
    args = ap.parse_args()

    data = args.data
    def p(name):
        return os.path.join(data, name)

    all_pairs = []
    all_pairs += load_ksts_dict(p("ksts_translations.json"), "KSTS")
    all_pairs += load_ksts_help(p("ksts_help_translations.json"), "KSTS")
    all_pairs += load_list(p("aa_translations.json"), "AA", ["dll"])
    all_pairs += load_list(p("kk_translations.json"), "KK", ["field", "cfg"])
    if os.path.exists(p("psi_translations.json")):
        all_pairs += load_ksts_dict(p("psi_translations.json"), "PsiWedge")
    # ---- newly localized Mods (this batch) ----
    all_pairs += load_ksts_dict(p("scansat_translations.json"), "SCANsat")
    all_pairs += load_ksts_dict(p("kre_translations.json"), "KRE")
    all_pairs += load_ksts_dict(p("vaborganizer_translations.json"), "VABOrganizer")
    all_pairs += load_ksts_dict(p("tca_translations.json"), "TCA")
    all_pairs += load_ksts_dict(p("ctb_translations.json"), "CTB")
    all_pairs += load_ksts_dict(p("tb_translations.json"), "TB")
    # ---- harvested EN->ZH from all mod Localization folders (preserve step) ----
    if os.path.exists(p("harvested_translations.json")):
        all_pairs += load_ksts_dict(p("harvested_translations.json"), "Harvest")
    # ---- this session's directly-patched DLL mods ----
    if os.path.exists(p("session_batch_translations.json")):
        all_pairs += load_ksts_dict(p("session_batch_translations.json"), "Batch")
    # ---- CFG route A1: directly-edited cfg display-field values ----
    if os.path.exists(p("cfg_translations.json")):
        all_pairs += load_ksts_dict(p("cfg_translations.json"), "CFG")

    # ---- merge by normalized English key ----
    entries = {}
    for pr in all_pairs:
        en = norm(pr["en"])
        if not en:
            continue
        rec = entries.setdefault(en, {
            "en": en, "zh_values": {}, "sources": set(), "category": None,
        })
        rec["zh_values"][pr["zh"]] = rec["zh_values"].get(pr["zh"], 0) + 1
        rec["sources"].add(pr["source"])

    def classify(en, zh_values):
        translated = [z for z in zh_values if z != en]
        if translated:
            canon = max(translated, key=lambda z: zh_values[z])
            status = "translated"
        else:
            canon = en
            status = "kept"
        internal = (status == "kept" and (" " in en or len(en) > 12))
        category = "internal" if internal else "ui"
        return canon, status, category

    for en, rec in entries.items():
        canon, status, category = classify(en, rec["zh_values"])
        rec["zh"] = canon
        rec["status"] = status
        rec["category"] = category
        real = {}
        for z in rec["zh_values"]:
            real.setdefault(real_zh(z), z)
        rec["conflicts"] = [v for k, v in real.items() if k != real_zh(canon)]
        rec["sources"] = sorted(rec["sources"])

    # ---- apply canonical overrides (resolves consistency conflicts durably) ----
    # data/glossary_overrides.json : { EN: canonical_ZH } -- the human-chosen,
    # most 通俗易懂 translation. Loaded LAST so it wins, and conflicts are cleared.
    ov_path = p("glossary_overrides.json")
    if os.path.exists(ov_path):
        for oen, oz in json.load(open(ov_path, encoding="utf-8")).items():
            oen = norm(oen)
            if not oen:
                continue
            rec = entries.get(oen)
            if rec is None:
                rec = entries[oen] = {
                    "en": oen, "zh_values": {}, "sources": set(), "category": None,
                }
            rec["zh"] = oz
            rec["status"] = "translated" if oz != oen else "kept"
            rec["conflicts"] = []
            rec["zh_values"][oz] = rec["zh_values"].get(oz, 0) + 1

    total = len(entries)
    ui = [r for r in entries.values() if r["category"] == "ui"]
    internal = [r for r in entries.values() if r["category"] == "internal"]
    translated = [r for r in entries.values() if r["status"] == "translated"]
    kept = [r for r in entries.values() if r["status"] == "kept"]
    conflicts = [r for r in entries.values() if r["conflicts"]]

    # ---- write persistent glossary.json ----
    glossary = {
        "version": 1,
        "updated": datetime.date.today().isoformat(),
        "sources": sorted({s for r in entries.values() for s in r["sources"]}),
        "stats": {
            "total": total, "ui": len(ui), "internal": len(internal),
            "translated": len(translated), "kept": len(kept),
            "conflicts": len(conflicts),
        },
        "entries": {en: {
            "zh": r["zh"], "status": r["status"], "category": r["category"],
            "sources": r["sources"], "conflicts": r["conflicts"],
        } for en, r in entries.items()},
    }
    os.makedirs(SKILL_DIR, exist_ok=True)
    gpath = os.path.join(SKILL_DIR, "glossary.json")
    with open(gpath, "w", encoding="utf-8") as f:
        json.dump(glossary, f, ensure_ascii=False, indent=1)
    print("Wrote glossary.json ->", gpath)
    print(f"total={total} ui={len(ui)} internal={len(internal)} "
          f"translated={len(translated)} kept={len(kept)} conflicts={len(conflicts)}")

    # ---- generate HTML 对照表 ----
    def esc(s):
        return html.escape(str(s), quote=True)

    ui_sorted = sorted(ui, key=lambda r: r["en"].lower())
    conflict_sorted = sorted(conflicts, key=lambda r: r["en"].lower())

    def row(r):
        conflict_cls = " class=\"conflict\"" if r["conflicts"] else ""
        note = ""
        if r["conflicts"]:
            note = "冲突：" + " / ".join(esc(c) for c in r["conflicts"])
        elif r["status"] == "kept":
            note = "保留原文"
        return (f"<tr{conflict_cls}><td class=\"en\">{esc(r['en'])}</td>"
                f"<td class=\"zh\">{esc(r['zh'])}</td>"
                f"<td>{esc(r['status'])}</td>"
                f"<td>{esc(', '.join(r['sources']))}</td>"
                f"<td class=\"note\">{note}</td></tr>")

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>KSP Mod 汉化对照表</title>
<style>
  :root {{ --bg:#1e1e1e; --panel:#252526; --fg:#e0e0e0; --muted:#9aa0a6;
          --accent:#4aa3ff; --border:#3a3a3a; --conflict:#ff6b6b; --keep:#8b9; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--fg);
          font-family:"Microsoft YaHei","Segoe UI",system-ui,sans-serif; padding:24px; }}
  h1 {{ font-size:22px; margin:0 0 4px; }}
  .sub {{ color:var(--muted); font-size:13px; margin-bottom:20px; }}
  .stats {{ display:flex; flex-wrap:wrap; gap:12px; margin-bottom:22px; }}
  .stat {{ background:var(--panel); border:1px solid var(--border); border-radius:8px;
           padding:12px 16px; min-width:96px; }}
  .stat .n {{ font-size:22px; font-weight:700; color:var(--accent); }}
  .stat .l {{ font-size:12px; color:var(--muted); margin-top:2px; }}
  .stat.warn .n {{ color:var(--conflict); }}
  section {{ margin-bottom:28px; }}
  h2 {{ font-size:16px; border-left:3px solid var(--accent); padding-left:8px; margin:0 0 10px; }}
  table {{ width:100%; border-collapse:collapse; background:var(--panel);
           border:1px solid var(--border); border-radius:8px; overflow:hidden; }}
  th, td {{ text-align:left; padding:7px 10px; font-size:13px; border-bottom:1px solid var(--border);
            vertical-align:top; }}
  th {{ background:#2d2d30; color:var(--muted); font-weight:600; position:sticky; top:0; }}
  tr:last-child td {{ border-bottom:none; }}
  td.en {{ color:#ffd479; font-family:"Consolas",monospace; max-width:340px; }}
  td.zh {{ color:#d6f5d6; }}
  td.note {{ color:var(--muted); }}
  tr.conflict td.en {{ color:var(--conflict); }}
  tr.conflict td.note {{ color:var(--conflict); }}
  .badge {{ display:inline-block; background:#333; border-radius:4px; padding:1px 6px;
            font-size:11px; color:var(--muted); margin-right:4px; }}
  .legend {{ font-size:12px; color:var(--muted); margin:6px 0 0; }}
</style></head>
<body>
<h1>KSP Mod 汉化内容对照表</h1>
<div class="sub">跨 Mod 翻译记忆（术语库）· 覆盖 {esc(" / ".join(glossary['sources']))} · 生成于 {esc(glossary['updated'])}</div>

<div class="stats">
  <div class="stat"><div class="n">{total}</div><div class="l">条目总数</div></div>
  <div class="stat"><div class="n">{len(translated)}</div><div class="l">已翻译</div></div>
  <div class="stat"><div class="n">{len(kept)}</div><div class="l">保留原文</div></div>
  <div class="stat"><div class="n">{len(ui)}</div><div class="l">用户可见</div></div>
  <div class="stat warn"><div class="n">{len(conflicts)}</div><div class="l">一致性冲突</div></div>
</div>

<section>
  <h2>⚠ 一致性冲突（同一英文 → 不同中文，需复核）</h2>
  {"".join(row(r) for r in conflict_sorted) if conflict_sorted else '<p class="legend">无冲突，各 Mod 的翻译完全一致。</p>'}
</section>

<section>
  <h2>已汉化内容对照表（用户可见字段）</h2>
  <p class="legend">说明：<span class="badge">translated</span>已翻译 <span class="badge">kept</span>保留原文（专有缩写/单位，如 VAB、km）· 红色行为冲突项</p>
  <table>
    <thead><tr><th>英文 (原文)</th><th>中文 (译文)</th><th>状态</th><th>来源</th><th>备注</th></tr></thead>
    <tbody>
      {"".join(row(r) for r in ui_sorted)}
    </tbody>
  </table>
</section>
</body></html>"""

    os.makedirs(args.out, exist_ok=True)
    out_html = os.path.join(args.out, "汉化对照表.html")
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html_doc)
    print("Wrote", out_html)

    if conflicts:
        print("\n=== CONFLICTS (need review) ===")
        for r in conflict_sorted:
            print(f"  {r['en']!r}: {r['zh']!r}  vs  {r['conflicts']!r}  [{','.join(r['sources'])}]")
    else:
        print("\nNo consistency conflicts found.")

if __name__ == "__main__":
    main()
