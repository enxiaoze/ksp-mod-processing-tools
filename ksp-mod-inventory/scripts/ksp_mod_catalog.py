#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
KSP Mod 清单提取 / 分类 / 中英对照导出工具
==========================================

功能
----
1. 读取 CKAN 配置文件 (CKAN/registry.json)，提取每个 mod 的名称、内容介绍(abstract)、
   标签、作者、版本等字段；
2. 扫描 GameData 目录，补全 CKAN 未纳管的手动安装 mod（读取 .version / README.md 元数据）；
3. 按 mod 性质自动归类到「组件类」「功能类」「其他类」三大分组，并进一步细分子类；
4. 为「内容介绍」提供中英文对照（中文译文来自 mod_translations_zh.json，可自行扩充）；
5. 导出为 Excel 工作表：.xlsx（推荐，带分组折叠/筛选/配色）与 .xls（BIFF8 传统格式）。

用法
----
    python ksp_mod_catalog.py                                  # 使用默认 KSP 根目录
    python ksp_mod_catalog.py --ksp-root "D:/Games/KSP"        # 指定游戏根目录
    python ksp_mod_catalog.py --registry path/to/registry.json # 直接指定配置文件
    python ksp_mod_catalog.py --gamedata path/to/GameData      # 仅扫描目录
    python ksp_mod_catalog.py --format both --out 输出/清单     # 同时导出 xlsx + xls
    python ksp_mod_catalog.py --dump-json mods.json            # 附带导出中间数据

依赖
----
    pip install openpyxl        # 导出 .xlsx（必需）
    pip install xlwt           # 导出 .xls（可选，仅 --format xls/both 时需要）
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import re
import sys
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, Iterable, List, Optional, Sequence

# --------------------------------------------------------------------------- #
# 常量定义
# --------------------------------------------------------------------------- #

DEFAULT_KSP_ROOT = r"D:\yuxi\Kerbal Space Program"

CAT_PART = "组件类"
CAT_FUNC = "功能类"
CAT_OTHER = "其他类"

# 分组的展示顺序 + 说明 + 主题色（用于 Excel 分组横幅）
CATEGORY_ORDER: List[tuple] = [
    (CAT_PART, "为游戏新增实体内容：火箭/飞机零件、地面建筑、座舱内饰道具等", "C0504D"),
    (CAT_FUNC, "改变或扩展玩法与工具：自动驾驶、信息显示、视觉特效、便利增强等", "1F6FB5"),
    (CAT_OTHER, "不直接产生玩法内容的支撑项：前置库、配置补丁、本地化、官方 DLC 等", "6E6E6E"),
]

# 「功能类」判定所依据的标签
FUNCTIONAL_TAGS = {
    "plugin", "information", "control", "convenience",
    "physics", "science", "editor", "comms", "graphics", "sound", "resources",
}

# 少数 mod 的标签不足以反映其真实性质，此处做人工校正
CATEGORY_OVERRIDES: Dict[str, str] = {
    # 标签含 plugin/library，但本质是座舱道具素材包
    "ASETProps": CAT_PART,
    # 纯前置插件本体，官方说明明确「不含零件，单独安装无效果」
    "CryoTanks-Core": CAT_OTHER,
    "NearFutureSolar-Core": CAT_OTHER,
    "TweakScaleRescaled-SafetyNet": CAT_OTHER,
    # 本质是一套热管理机制框架，零件只是附带
    "SystemHeat": CAT_FUNC,
}

# GameData 中需要忽略的条目（原版内容、缓存、备份等）
GAMEDATA_IGNORE = {
    "squad", "squadexpansion", "modulemanager.physics", "modulemanager.techtree",
    "modulemanager.configcache", "modulemanager.configsha", "modulemanager.shacache",
    "wbiplaymode.cfg", "__persist_test__.txt", ".ds_store", "thumbs.db",
}
GAMEDATA_IGNORE_PATTERNS = (
    re.compile(r"^hanhua_backup", re.I),      # 汉化备份目录
    re.compile(r"backup", re.I),
    re.compile(r"^999_scale_redist", re.I),   # 单文件重分发件
    re.compile(r"^modulemanager\..*\.dll$", re.I),
)

# 手动安装 mod 的补充标签（CKAN 之外，无 tags 字段可用）
MANUAL_TAGS: Dict[str, List[str]] = {
    "B9_Aerospace": ["parts"],
    "B9AnimationModules": ["plugin", "library"],
    "RocketPartsLogistics": ["parts", "resources"],
    "Unknown_Part_Skipper-v5.1.1": ["plugin"],
}


# --------------------------------------------------------------------------- #
# 数据模型
# --------------------------------------------------------------------------- #

@dataclass
class ModInfo:
    """单个 mod 的规范化信息。"""
    identifier: str
    name: str
    abstract_en: str = ""
    abstract_zh: str = ""
    tags: List[str] = field(default_factory=list)
    authors: List[str] = field(default_factory=list)
    version: str = ""
    license: str = ""
    homepage: str = ""
    kind: str = ""
    source: str = "CKAN"
    category: str = ""
    subcategory: str = ""

    @property
    def author_text(self) -> str:
        return "、".join(self.authors) if self.authors else "—"

    @property
    def tag_text(self) -> str:
        return " / ".join(self.tags) if self.tags else "—"


# --------------------------------------------------------------------------- #
# 分类逻辑
# --------------------------------------------------------------------------- #

def classify(mod: ModInfo) -> str:
    """按 mod 性质返回三大分组之一。

    判定优先级（先命中先返回）：
      0. 人工校正表
      1. 官方 DLC                     -> 其他类
      2. 含 parts / buildings 标签    -> 组件类（新增实体内容）
      3. 座舱内饰道具包（first-person 且非插件/信息类）-> 组件类
      4. 含 library 标签              -> 其他类（前置依赖）
      5. 纯配置补丁（config 且非插件）-> 其他类
      6. 含任一功能类标签             -> 功能类
      7. 关键词兜底 / 归入其他类
    """
    if mod.identifier in CATEGORY_OVERRIDES:
        return CATEGORY_OVERRIDES[mod.identifier]

    tags = set(mod.tags)

    # 1. 官方 DLC
    if mod.kind == "dlc":
        return CAT_OTHER

    # 2. 直接新增零件或建筑实体
    if tags & {"parts", "buildings"}:
        return CAT_PART

    # 3. IVA 座舱内饰 / 道具素材包（不含插件逻辑、不做信息显示）
    if "first-person" in tags and not tags & {"plugin", "information"}:
        return CAT_PART

    # 4. 前置函数库 / 依赖
    if "library" in tags:
        return CAT_OTHER

    # 5. 纯配置补丁（graphics 例外：UI 主题类算功能增强）
    if "config" in tags and "plugin" not in tags and "graphics" not in tags:
        return CAT_OTHER

    # 6. 功能插件
    if tags & FUNCTIONAL_TAGS:
        return CAT_FUNC

    # 7. 关键词兜底
    text = f"{mod.identifier} {mod.name} {mod.abstract_en}".lower()
    if re.search(r"\bparts?\b|part pack|fuselage|cockpit|engine|antenna|rover", text):
        return CAT_PART
    if re.search(r"plugin|autopilot|display|ui\b|interface|tool", text):
        return CAT_FUNC
    return CAT_OTHER


def subcategorize(mod: ModInfo) -> str:
    """在三大分组内部给出更细的子类，便于表格内二级归拢。"""
    tags = set(mod.tags)

    if mod.category == CAT_PART:
        if "buildings" in tags:
            return "建筑与发射场"
        if "first-person" in tags and "parts" not in tags:
            return "座舱内饰与道具"
        if mod.identifier.startswith("RecycledParts"):
            return "复刻零件包"
        if "crewed" in tags:
            return "载人与居住零件"
        return "通用零件包"

    if mod.category == CAT_FUNC:
        if "control" in tags:
            return "飞行控制与自动驾驶"
        if "information" in tags:
            return "信息显示与数据"
        if "graphics" in tags:
            return "视觉与界面"
        if "physics" in tags:
            return "物理与结构"
        if tags & {"science", "resources"}:
            return "科学与资源"
        if tags & {"editor", "convenience"}:
            return "编辑器与便利工具"
        if "sound" in tags:
            return "音效与氛围"
        return "玩法功能插件"

    # 其他类
    if mod.kind == "dlc":
        return "官方 DLC"
    if "chinese" in mod.identifier.lower() or "汉化" in mod.name:
        return "本地化与汉化"
    if "library" in tags or re.search(r"(Core|API|Redist|Utils)$", mod.identifier):
        return "基础库与前置依赖"
    if "config" in tags:
        return "配置与平衡补丁"
    return "其他支持组件"


# --------------------------------------------------------------------------- #
# 数据源 1：CKAN registry.json
# --------------------------------------------------------------------------- #

def _as_list(value: Any) -> List[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, (list, tuple)):
        return [str(v) for v in value]
    return [str(value)]


def load_from_ckan(registry_path: str) -> List[ModInfo]:
    """从 CKAN registry.json 的 installed_modules 中提取 mod 信息。"""
    with open(registry_path, "r", encoding="utf-8") as fh:
        registry = json.load(fh)

    installed = registry.get("installed_modules") or {}
    mods: List[ModInfo] = []

    for entry in installed.values():
        sm = entry.get("source_module") or {}
        identifier = sm.get("identifier") or ""
        if not identifier:
            continue

        resources = sm.get("resources") or {}
        homepage = (
            resources.get("homepage")
            or resources.get("spacedock")
            or resources.get("repository")
            or ""
        )

        mods.append(ModInfo(
            identifier=identifier,
            name=sm.get("name") or identifier,
            abstract_en=(sm.get("abstract") or "").strip(),
            tags=list(sm.get("tags") or []),
            authors=_as_list(sm.get("author")),
            version=str(sm.get("version") or ""),
            license="、".join(_as_list(sm.get("license"))) or "—",
            homepage=homepage,
            kind=sm.get("kind") or "",
            source="CKAN 纳管",
        ))

    return mods


def ckan_owned_dirs(registry_path: str) -> set:
    """返回 CKAN 已接管的 GameData 一级目录名（小写），用于识别手动安装 mod。"""
    with open(registry_path, "r", encoding="utf-8") as fh:
        registry = json.load(fh)

    owned = set()
    for path in registry.get("installed_files") or {}:
        norm = path.replace("\\", "/")
        parts = norm.split("/")
        if len(parts) >= 2 and parts[0].lower() == "gamedata":
            owned.add(parts[1].lower())
    return owned


# --------------------------------------------------------------------------- #
# 数据源 2：GameData 目录扫描
# --------------------------------------------------------------------------- #

def _read_avc_version(path: str) -> Dict[str, str]:
    """解析 KSP-AVC 的 .version 文件（内容为 JSON，字段结构不完全统一）。"""
    try:
        with open(path, "r", encoding="utf-8-sig", errors="replace") as fh:
            data = json.load(fh)
    except Exception:
        return {}

    if not isinstance(data, dict):
        return {}

    ver = data.get("VERSION")
    if isinstance(ver, dict):
        nums = [str(ver.get(k)) for k in ("MAJOR", "MINOR", "PATCH", "BUILD")
                if ver.get(k) is not None]
        version = ".".join(nums)
    else:
        version = str(ver or "")

    return {
        "name": str(data.get("NAME") or ""),
        "version": version,
        "homepage": str(data.get("URL") or data.get("DOWNLOAD") or ""),
    }


def _read_readme_summary(mod_dir: str, max_chars: int = 400) -> str:
    """从 README 中抽取首段作为英文简介兜底。"""
    for pattern in ("README.md", "README.txt", "readme.md", "readme.txt"):
        candidate = os.path.join(mod_dir, pattern)
        if not os.path.isfile(candidate):
            continue
        try:
            with open(candidate, "r", encoding="utf-8", errors="replace") as fh:
                lines = fh.read().splitlines()
        except Exception:
            continue

        buf: List[str] = []
        for line in lines:
            stripped = line.strip()
            if not stripped:
                if buf:
                    break
                continue
            if stripped.startswith("#"):          # 跳过标题
                if buf:
                    break
                continue
            if stripped.startswith(("!", "[!", "|", "---", "```")):
                continue
            buf.append(stripped)
            if sum(len(x) for x in buf) > max_chars:
                break
        if buf:
            text = " ".join(buf)
            text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)   # 去 markdown 链接
            return text[:max_chars].strip()
    return ""


def _should_ignore(entry: str) -> bool:
    low = entry.lower()
    if low in GAMEDATA_IGNORE:
        return True
    return any(p.search(entry) for p in GAMEDATA_IGNORE_PATTERNS)


def scan_gamedata(gamedata_dir: str, skip: Optional[set] = None) -> List[ModInfo]:
    """扫描 GameData，返回未被 CKAN 接管的 mod（即手动安装项）。"""
    skip = skip or set()
    mods: List[ModInfo] = []

    if not os.path.isdir(gamedata_dir):
        return mods

    for entry in sorted(os.listdir(gamedata_dir)):
        full = os.path.join(gamedata_dir, entry)
        if entry.lower() in skip or _should_ignore(entry):
            continue
        if not os.path.isdir(full):
            continue

        meta: Dict[str, str] = {}
        for root, _dirs, files in os.walk(full):
            if root.count(os.sep) - full.count(os.sep) > 2:      # 限制深度
                continue
            for fname in files:
                if fname.lower().endswith(".version"):
                    meta = _read_avc_version(os.path.join(root, fname))
                    break
            if meta:
                break

        mods.append(ModInfo(
            identifier=entry,
            name=meta.get("name") or entry.replace("_", " "),
            abstract_en=_read_readme_summary(full),
            tags=list(MANUAL_TAGS.get(entry, [])),
            version=meta.get("version", ""),
            license="—",
            homepage=meta.get("homepage", ""),
            source="GameData 手动安装",
        ))

    return mods


# --------------------------------------------------------------------------- #
# 中英对照
# --------------------------------------------------------------------------- #

def apply_translations(mods: Sequence[ModInfo], table_path: str) -> tuple:
    """写入中文译文；返回 (命中数, 缺失的 identifier 列表)。"""
    table: Dict[str, Any] = {}
    if table_path and os.path.isfile(table_path):
        with open(table_path, "r", encoding="utf-8") as fh:
            table = json.load(fh)

    hit, missing = 0, []
    for mod in mods:
        item = table.get(mod.identifier)
        if isinstance(item, str):
            item = {"zh": item}
        if item and item.get("zh"):
            mod.abstract_zh = item["zh"].strip()
            hit += 1
        else:
            # 未收录时保留占位，方便后续补译
            mod.abstract_zh = "（待补译）"
            missing.append(mod.identifier)

        if item and item.get("en_override"):
            mod.abstract_en = item["en_override"].strip()
        if not mod.abstract_en:
            mod.abstract_en = "—"

    return hit, missing


# --------------------------------------------------------------------------- #
# 汇总与排序
# --------------------------------------------------------------------------- #

COLUMNS: List[tuple] = [
    ("序号", 6),
    ("分组类别", 10),
    ("子类", 16),
    ("Mod 名称", 34),
    ("标识符 (ID)", 30),
    ("内容介绍（中文）", 62),
    ("内容介绍（英文）", 62),
    ("原始标签", 22),
    ("作者", 20),
    ("版本", 12),
    ("数据来源", 16),
]


def build_catalog(mods: List[ModInfo]) -> Dict[str, List[ModInfo]]:
    """完成分类并按 分组 -> 子类 -> 名称 排序，返回分组字典。"""
    for mod in mods:
        mod.category = classify(mod)
        mod.subcategory = subcategorize(mod)

    grouped: Dict[str, List[ModInfo]] = {name: [] for name, _d, _c in CATEGORY_ORDER}
    for mod in mods:
        grouped.setdefault(mod.category, []).append(mod)

    for items in grouped.values():
        items.sort(key=lambda m: (m.subcategory, m.name.lower()))
    return grouped


def row_values(idx: int, mod: ModInfo) -> List[Any]:
    return [
        idx,
        mod.category,
        mod.subcategory,
        mod.name,
        mod.identifier,
        mod.abstract_zh,
        mod.abstract_en,
        mod.tag_text,
        mod.author_text,
        mod.version or "—",
        mod.source,
    ]


# --------------------------------------------------------------------------- #
# 导出：.xlsx
# --------------------------------------------------------------------------- #

def export_xlsx(grouped: Dict[str, List[ModInfo]], out_path: str, meta: Dict[str, Any]) -> str:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    ws = wb.active
    ws.title = "Mod 分类总表"

    ncol = len(COLUMNS)
    last_col = get_column_letter(ncol)

    thin = Side(style="thin", color="D9D9D9")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    # ---- 标题区 ----
    ws.merge_cells(f"A1:{last_col}1")
    c = ws["A1"]
    c.value = "Kerbal Space Program —— Mod 分类清单（中英对照）"
    c.font = Font(name="微软雅黑", size=16, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor="1F3864")
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 34

    ws.merge_cells(f"A2:{last_col}2")
    c = ws["A2"]
    c.value = (
        f"数据来源：{meta['source_desc']}    "
        f"总计 {meta['total']} 个 mod（组件类 {meta['count_part']} · "
        f"功能类 {meta['count_func']} · 其他类 {meta['count_other']}）    "
        f"生成时间：{meta['generated_at']}"
    )
    c.font = Font(name="微软雅黑", size=9, color="404040")
    c.fill = PatternFill("solid", fgColor="EDF1F8")
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[2].height = 22

    # ---- 表头 ----
    header_row = 4
    for i, (title, width) in enumerate(COLUMNS, start=1):
        cell = ws.cell(row=header_row, column=i, value=title)
        cell.font = Font(name="微软雅黑", size=10, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="2E5C8A")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.row_dimensions[header_row].height = 28

    # ---- 数据区（按分组写入横幅 + 明细）----
    ws.sheet_properties.outlinePr.summaryBelow = False
    row = header_row + 1
    seq = 0

    for cat_name, cat_desc, cat_color in CATEGORY_ORDER:
        items = grouped.get(cat_name) or []
        if not items:
            continue

        # 分组横幅
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=ncol)
        banner = ws.cell(row=row, column=1)
        banner.value = f"▍{cat_name}　（{len(items)} 项）　—— {cat_desc}"
        banner.font = Font(name="微软雅黑", size=11, bold=True, color="FFFFFF")
        banner.fill = PatternFill("solid", fgColor=cat_color)
        banner.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        for col in range(1, ncol + 1):
            ws.cell(row=row, column=col).border = border
        ws.row_dimensions[row].height = 24
        row += 1

        prev_sub = None
        for mod in items:
            seq += 1
            for col, value in enumerate(row_values(seq, mod), start=1):
                cell = ws.cell(row=row, column=col, value=value)
                cell.border = border
                cell.font = Font(name="微软雅黑", size=9)
                if col in (6, 7):                       # 中英文介绍：左对齐换行
                    cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
                elif col in (4, 5, 8, 9):
                    cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
                else:
                    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

            # 子类切换处加浅色分隔底纹，强化分组层次
            if mod.subcategory != prev_sub:
                for col in range(1, ncol + 1):
                    ws.cell(row=row, column=col).fill = PatternFill("solid", fgColor="F2F6FA")
                prev_sub = mod.subcategory

            # 行高按最长文本估算（约 34 字/行）
            longest = max(len(mod.abstract_zh), len(mod.abstract_en) // 2)
            ws.row_dimensions[row].height = min(150, max(20, 14 * (longest // 34 + 1) + 6))
            ws.row_dimensions[row].outlineLevel = 1
            row += 1

    # 冻结表头 + 自动筛选
    ws.freeze_panes = ws.cell(row=header_row + 1, column=1)
    ws.auto_filter.ref = f"A{header_row}:{last_col}{row - 1}"

    # ---- 第二张表：统计概览 ----
    _write_stats_sheet(wb, grouped, meta)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)) or ".", exist_ok=True)
    wb.save(out_path)
    return out_path


def _write_stats_sheet(wb, grouped: Dict[str, List[ModInfo]], meta: Dict[str, Any]) -> None:
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    ws = wb.create_sheet("分类统计")
    ws.merge_cells("A1:D1")
    c = ws["A1"]
    c.value = "分组统计概览"
    c.font = Font(name="微软雅黑", size=14, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor="1F3864")
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 30

    row = 3
    for col, title in enumerate(("分组类别", "子类", "数量", "占比"), start=1):
        cell = ws.cell(row=row, column=col, value=title)
        cell.font = Font(name="微软雅黑", size=10, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="2E5C8A")
        cell.alignment = Alignment(horizontal="center", vertical="center")

    total = meta["total"] or 1
    row += 1
    for cat_name, _desc, color in CATEGORY_ORDER:
        items = grouped.get(cat_name) or []
        if not items:
            continue

        cell = ws.cell(row=row, column=1, value=cat_name)
        cell.font = Font(name="微软雅黑", size=10, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=color)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.cell(row=row, column=2, value="合计").alignment = Alignment(horizontal="center")
        ws.cell(row=row, column=3, value=len(items)).alignment = Alignment(horizontal="center")
        pct = ws.cell(row=row, column=4, value=len(items) / total)
        pct.number_format = "0.0%"
        pct.alignment = Alignment(horizontal="center")
        for col in range(1, 5):
            ws.cell(row=row, column=col).font = Font(
                name="微软雅黑", size=10, bold=True,
                color="FFFFFF" if col == 1 else "000000")
        row += 1

        subs: Dict[str, int] = {}
        for mod in items:
            subs[mod.subcategory] = subs.get(mod.subcategory, 0) + 1
        for sub, cnt in sorted(subs.items(), key=lambda kv: -kv[1]):
            ws.cell(row=row, column=2, value=sub).alignment = Alignment(horizontal="left", indent=1)
            ws.cell(row=row, column=3, value=cnt).alignment = Alignment(horizontal="center")
            pct = ws.cell(row=row, column=4, value=cnt / total)
            pct.number_format = "0.0%"
            pct.alignment = Alignment(horizontal="center")
            for col in range(2, 5):
                ws.cell(row=row, column=col).font = Font(name="微软雅黑", size=9)
            row += 1
        row += 1

    for i, width in enumerate((16, 26, 10, 10), start=1):
        ws.column_dimensions[get_column_letter(i)].width = width


# --------------------------------------------------------------------------- #
# 导出：.xls（传统 BIFF8 格式）
# --------------------------------------------------------------------------- #

def export_xls(grouped: Dict[str, List[ModInfo]], out_path: str, meta: Dict[str, Any]) -> str:
    import xlwt

    wb = xlwt.Workbook(encoding="utf-8")
    ws = wb.add_sheet("Mod 分类总表", cell_overwrite_ok=True)
    ncol = len(COLUMNS)

    def style(bg=None, color="black", bold=False, size=200, wrap=True, halign="left"):
        parts = [
            f"font: name 微软雅黑, height {size}, bold {'on' if bold else 'off'}, color {color}",
            f"alignment: horizontal {halign}, vertical top, wrap {'on' if wrap else 'off'}",
            "borders: left thin, right thin, top thin, bottom thin",
        ]
        if bg:
            parts.append(f"pattern: pattern solid, fore_colour {bg}")
        return xlwt.easyxf("; ".join(parts))

    s_title = style(bg="dark_blue", color="white", bold=True, size=320, halign="center")
    s_meta = style(bg="pale_blue", size=180, halign="center")
    s_head = style(bg="blue_gray", color="white", bold=True, size=200, halign="center")
    s_cell = style(size=180)
    s_cell_c = style(size=180, halign="center")
    s_alt = style(bg="light_turquoise", size=180)
    s_alt_c = style(bg="light_turquoise", size=180, halign="center")
    banner_colors = {CAT_PART: "dark_red", CAT_FUNC: "dark_blue", CAT_OTHER: "gray50"}

    ws.write_merge(0, 0, 0, ncol - 1,
                   "Kerbal Space Program —— Mod 分类清单（中英对照）", s_title)
    ws.row(0).height_mismatch = True
    ws.row(0).height = 480

    ws.write_merge(1, 1, 0, ncol - 1,
                   f"数据来源：{meta['source_desc']}    总计 {meta['total']} 个 mod"
                   f"（组件类 {meta['count_part']} · 功能类 {meta['count_func']} · "
                   f"其他类 {meta['count_other']}）    生成时间：{meta['generated_at']}",
                   s_meta)

    header_row = 3
    for i, (title, width) in enumerate(COLUMNS):
        ws.write(header_row, i, title, s_head)
        ws.col(i).width = min(int(width * 256 * 1.15), 65535 // 2)
    ws.row(header_row).height_mismatch = True
    ws.row(header_row).height = 400

    row = header_row + 1
    seq = 0
    for cat_name, cat_desc, _color in CATEGORY_ORDER:
        items = grouped.get(cat_name) or []
        if not items:
            continue

        s_banner = style(bg=banner_colors.get(cat_name, "gray50"),
                         color="white", bold=True, size=220)
        ws.write_merge(row, row, 0, ncol - 1,
                       f"▍{cat_name}　（{len(items)} 项）　—— {cat_desc}", s_banner)
        ws.row(row).height_mismatch = True
        ws.row(row).height = 340
        row += 1

        prev_sub = None
        for mod in items:
            seq += 1
            alt = mod.subcategory != prev_sub
            for col, value in enumerate(row_values(seq, mod)):
                centered = col in (0, 1, 2, 9, 10)
                if alt:
                    st = s_alt_c if centered else s_alt
                else:
                    st = s_cell_c if centered else s_cell
                ws.write(row, col, value, st)
            if alt:
                prev_sub = mod.subcategory

            longest = max(len(mod.abstract_zh), len(mod.abstract_en) // 2)
            ws.row(row).height_mismatch = True
            ws.row(row).height = min(3000, max(300, 260 * (longest // 34 + 1)))
            row += 1

    ws.set_panes_frozen(True)
    ws.set_horz_split_pos(header_row + 1)

    # 统计表
    ws2 = wb.add_sheet("分类统计")
    ws2.write(0, 0, "分组类别", s_head)
    ws2.write(0, 1, "子类", s_head)
    ws2.write(0, 2, "数量", s_head)
    r = 1
    for cat_name, _d, _c in CATEGORY_ORDER:
        items = grouped.get(cat_name) or []
        if not items:
            continue
        ws2.write(r, 0, cat_name, s_cell_c)
        ws2.write(r, 1, "合计", s_cell_c)
        ws2.write(r, 2, len(items), s_cell_c)
        r += 1
        subs: Dict[str, int] = {}
        for mod in items:
            subs[mod.subcategory] = subs.get(mod.subcategory, 0) + 1
        for sub, cnt in sorted(subs.items(), key=lambda kv: -kv[1]):
            ws2.write(r, 1, sub, s_cell)
            ws2.write(r, 2, cnt, s_cell_c)
            r += 1
    for i, w in enumerate((18, 28, 10)):
        ws2.col(i).width = w * 256

    os.makedirs(os.path.dirname(os.path.abspath(out_path)) or ".", exist_ok=True)
    wb.save(out_path)
    return out_path


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #

def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="读取 KSP mod 信息，分类并导出中英对照 Excel 工作表",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("--ksp-root", default=DEFAULT_KSP_ROOT, help="KSP 游戏根目录")
    p.add_argument("--registry", default=None, help="CKAN registry.json 路径（默认由根目录推导）")
    p.add_argument("--gamedata", default=None, help="GameData 目录（默认由根目录推导）")
    p.add_argument("--translations", default=None,
                   help="中文对照表 JSON（默认取脚本同目录 mod_translations_zh.json）")
    p.add_argument("--out", default=None, help="输出文件路径（不含扩展名）")
    p.add_argument("--format", choices=("xlsx", "xls", "both"), default="both",
                   help="导出格式，默认 both")
    p.add_argument("--no-gamedata-scan", action="store_true", help="跳过 GameData 手动安装扫描")
    p.add_argument("--dump-json", default=None, help="额外导出中间数据为 JSON")
    return p.parse_args(argv)


def _default_translation_path(here: str) -> str:
    """在脚本同目录、../data、./data 中依次查找译文表（兼容技能目录结构）。"""
    candidates = [
        os.path.join(here, "mod_translations_zh.json"),
        os.path.join(here, "data", "mod_translations_zh.json"),
        os.path.join(os.path.dirname(here), "data", "mod_translations_zh.json"),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    return candidates[0]


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))

    registry = args.registry or os.path.join(args.ksp_root, "CKAN", "registry.json")
    gamedata = args.gamedata or os.path.join(args.ksp_root, "GameData")
    translations = args.translations or _default_translation_path(here)
    out_base = args.out or os.path.join(os.getcwd(), "KSP_Mod_分类清单")

    mods: List[ModInfo] = []
    sources: List[str] = []

    # 1) CKAN 配置文件
    if os.path.isfile(registry):
        mods.extend(load_from_ckan(registry))
        sources.append(f"CKAN registry.json（{len(mods)} 项）")
        print(f"[1/4] 已从 CKAN 配置读取 {len(mods)} 个 mod -> {registry}")
    else:
        print(f"[1/4] 未找到 CKAN 配置：{registry}", file=sys.stderr)

    # 2) GameData 手动安装补扫
    if not args.no_gamedata_scan and os.path.isdir(gamedata):
        skip = ckan_owned_dirs(registry) if os.path.isfile(registry) else set()
        manual = scan_gamedata(gamedata, skip=skip)
        if manual:
            mods.extend(manual)
            sources.append(f"GameData 手动安装（{len(manual)} 项）")
        print(f"[2/4] GameData 扫描到 {len(manual)} 个未纳管 mod："
              f"{', '.join(m.identifier for m in manual) or '无'}")
    else:
        print("[2/4] 已跳过 GameData 扫描")

    if not mods:
        print("错误：未读取到任何 mod 信息，请检查 --ksp-root / --registry 参数。", file=sys.stderr)
        return 1

    # 3) 中英对照
    hit, missing = apply_translations(mods, translations)
    print(f"[3/4] 中文译文命中 {hit}/{len(mods)} 条"
          + (f"，待补译：{', '.join(missing)}" if missing else "，无缺漏"))

    # 4) 分类 + 导出
    grouped = build_catalog(mods)
    meta = {
        "total": len(mods),
        "count_part": len(grouped.get(CAT_PART) or []),
        "count_func": len(grouped.get(CAT_FUNC) or []),
        "count_other": len(grouped.get(CAT_OTHER) or []),
        "generated_at": _dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "source_desc": " + ".join(sources) if sources else "—",
    }

    written: List[str] = []
    if args.format in ("xlsx", "both"):
        written.append(export_xlsx(grouped, out_base + ".xlsx", meta))
    if args.format in ("xls", "both"):
        try:
            written.append(export_xls(grouped, out_base + ".xls", meta))
        except ImportError:
            print("提示：未安装 xlwt，已跳过 .xls 导出（pip install xlwt）", file=sys.stderr)

    if args.dump_json:
        with open(args.dump_json, "w", encoding="utf-8") as fh:
            json.dump([asdict(m) for m in mods], fh, ensure_ascii=False, indent=2)
        written.append(args.dump_json)

    print(f"[4/4] 分类结果：组件类 {meta['count_part']} · "
          f"功能类 {meta['count_func']} · 其他类 {meta['count_other']}（共 {meta['total']}）")
    for path in written:
        print(f"      已导出 -> {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
