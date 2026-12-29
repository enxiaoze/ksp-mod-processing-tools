#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Localize VansKSC (Kerbal Konstructs statics/launch-site mod) via route A1:
directly edit the display-field values in its .cfg files.

Translatable fields:
  FacilityName          -> translate name part BEFORE '@' (keep '@ID' suffix)
  LaunchSiteName        -> full value
  LaunchSiteDescription -> full value
  Category              -> full value (KK launch-site UI grouping label)
Untouched (identifiers / proper nouns / structural):
  Group, UUID, pointername, LaunchSiteAuthor, FacilityType, LaunchSiteType,
  Name, CelestialBody, Orientation, RelativePosition, ModelScale, ...
"""
import os, re, shutil, sys

GD = r"D:/yuxi/Kerbal Space Program/GameData"
MOD = "VansKSC"
MODDIR = os.path.join(GD, MOD)

# value -> zh  (display fields only)
TR = {
    # FacilityName prefixes (kept before '@ID')
    "LandingGuide": "着陆引导",
    "TouchdownGuideL": "左接地引导",
    "TouchdownGuideR": "右接地引导",
    # LaunchSiteName
    "3250m X-Cross Runway HDG 150": "3250米 X形交叉跑道 航向150",
    "3250m X-Cross Runway HDG 90": "3250米 X形交叉跑道 航向90",
    "4800m Narrow Runway HDG 90": "4800米 窄跑道 航向90",
    "5000m Wide Runway HDG 90": "5000米 宽跑道 航向90",
    "Big Helipad East": "大直升机停机坪 东",
    "Big Helipad West": "大直升机停机坪 西",
    "Helipad": "直升机停机坪",
    "Pier HDG 0": "栈桥 航向0",
    "Pier HDG 90": "栈桥 航向90",
    # LaunchSiteDescription
    "A 3250m runway to crash planes on.": "一条3250米跑道，用来摔飞机。",
    "A 4700m runway with a 500m overrun on either end. Perfect for crashing planes.":
        "一条 4700 米跑道，两端各有一段 500 米缓冲道。非常适合让飞机坠毁。",
    "A chonker of a helipad.": "一个巨无霸般的直升机停机坪。",
    "A gigantic 5000m runway.": "一条巨大的5000米跑道。",
    "A universal spawn point. Place this under terrain and activate it as a launch site. Can be made invisible.":
        "通用出生点：放置于地形下方并激活，即可作为发射点使用；可设为不可见。",
    "A water launchsite.": "一个水上发射场。",
    "A water spawn location.": "一个水上出生点。",
    "Helicopter pad.": "直升机停机坪。",
    # Category (KK launch-site UI grouping labels)
    "Runway": "跑道",
    "Waterlaunch": "水上发射",
}

FIELDS = ("FacilityName", "LaunchSiteName", "LaunchSiteDescription", "Category")
LINE_RE = re.compile(r"^(\s*)(" + "|".join(FIELDS) + r")\s*=\s*(.*?)(\s*)$")
DRY = ("--dry" in sys.argv)

def has_cjk(s):
    return any(0x4e00 <= ord(c) <= 0x9fff for c in s)

def translate_value(field, val):
    v = val.strip().strip('"')
    if not v:
        return None  # empty, keep
    if has_cjk(v):
        return None  # already Chinese, keep
    if field == "FacilityName" and "@" in v:
        name, sep, fid = v.partition("@")
        if name in TR:
            return f"{TR[name]}@{fid}"
        return None
    if v in TR:
        return TR[v]
    return None  # not in map -> leave untouched

changed_files = 0
changed_lines = 0
for root, dirs, files in os.walk(MODDIR):
    for f in files:
        if not f.lower().endswith(".cfg"):
            continue
        fp = os.path.join(root, f)
        lines = open(fp, encoding="utf-8", errors="replace").read().splitlines()
        new_lines = []
        file_changed = False
        for ln in lines:
            m = LINE_RE.match(ln)
            if not m:
                new_lines.append(ln)
                continue
            indent, field, val, tail = m.groups()
            newval = translate_value(field, val)
            if newval is None or newval == val.strip().strip('"'):
                new_lines.append(ln)
                continue
            # preserve quote style
            quote = '"' if val.strip().startswith('"') else ""
            if quote:
                nv = f'{indent}{field} = "{newval}"{tail}'
            else:
                nv = f"{indent}{field} = {newval}{tail}"
            new_lines.append(nv)
            file_changed = True
            changed_lines += 1
            if DRY:
                print(f"  [DRY] {os.path.relpath(fp, GD)} :: {field} = {val.strip()} -> {newval}")
        if file_changed and not DRY:
            bak = fp + ".bak"
            if not os.path.exists(bak):
                shutil.copy2(fp, bak)
            open(fp, "w", encoding="utf-8").write("\n".join(new_lines) + "\n")
            changed_files += 1

print(f"\nDRY={DRY}  files changed: {changed_files}  lines changed: {changed_lines}")
