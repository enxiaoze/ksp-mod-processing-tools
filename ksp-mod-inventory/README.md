# KSP Mod 清单盘点与分类导出 / KSP Mod Inventory & Export

一条命令把整套 KSP Mod 装机清单变成可查的分类表格。数据取自 CKAN 官方元数据，不靠猜。
Turns a full KSP mod installation into a searchable, categorized spreadsheet in one command, using authoritative CKAN metadata rather than guesswork.

## 目录结构 / Folder Structure

| 文件 / File | 说明 / Description |
|---|---|
| `SKILL.md` | 数据源说明、分类规则与完整用法 / Data sources, classification rules, and full usage |
| `scripts/ksp_mod_catalog.py` | 清单提取、分类与 Excel 导出脚本 / Inventory extraction, classification, and Excel export script |
| `data/mod_translations_zh.json` | Mod 简介中英对照词表（可自行扩充）/ Bilingual mod description dictionary (extensible) |

## 数据来源 / Data Sources

- `<KSP根目录>/CKAN/registry.json`：CKAN 权威元数据（名称、简介、标签、作者、版本）/ Authoritative CKAN metadata (name, abstract, tags, author, version)
- `GameData/` 目录：扫描 `.version` / `README.md`，补全 CKAN 未纳管的手动安装 Mod / Scanned for `.version` / `README.md` to catch manually installed mods not tracked by CKAN

## 使用方法 / Usage

```bash
python scripts/ksp_mod_catalog.py                                   # 默认 KSP 根目录 / Default KSP root
python scripts/ksp_mod_catalog.py --ksp-root "D:/Games/KSP"         # 指定游戏根目录 / Specify game root
python scripts/ksp_mod_catalog.py --registry path/to/registry.json  # 直接指定 registry.json / Direct registry path
python scripts/ksp_mod_catalog.py --format both --out 输出/清单       # 同时导出 xlsx + xls / Export both formats
python scripts/ksp_mod_catalog.py --dump-json mods.json             # 附带导出中间数据 / Also dump intermediate JSON
```

## 输出 / Output

按「组件类 / 功能类 / 其他类」自动分组并细分子类，导出带中英对照简介的 Excel（`.xlsx` 带分组折叠/筛选/配色，`.xls` 传统格式）。
Auto-groups mods into Parts / Functional / Other with subcategories, exporting an Excel sheet with bilingual descriptions (`.xlsx` with grouping, filters, styling; `.xls` legacy BIFF8).

## 环境依赖 / Requirements

- Python 3.x / Python 3.x
- `openpyxl`（导出 `.xlsx` 必需）/ `openpyxl` (required for `.xlsx`)
- `xlwt`（导出 `.xls` 可选）/ `xlwt` (optional, for `.xls`)
