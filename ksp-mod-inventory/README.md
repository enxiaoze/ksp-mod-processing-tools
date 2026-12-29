# KSP Mod 清单盘点与分类导出 / KSP Mod Inventory & Export

> KSP Mod 清单盘点 / KSP mod inventory

## 中文说明

一条命令把整套 KSP Mod 装机清单变成可查的分类表格。数据取自 CKAN 官方元数据，不靠猜。

### 目录结构

| 文件 | 用途 |
|---|---|
| `SKILL.md` | 数据源说明、分类规则与完整用法 |
| `scripts/ksp_mod_catalog.py` | 清单提取、分类与 Excel 导出脚本 |
| `data/mod_translations_zh.json` | Mod 简介中英对照词表（可自行扩充） |

### 数据来源

- `<KSP根目录>/CKAN/registry.json`：CKAN 权威元数据（名称、简介、标签、作者、版本）
- `GameData/` 目录：扫描 `.version` / `README.md`，补全 CKAN 未纳管的手动安装 Mod

### 使用方法

```bash
python scripts/ksp_mod_catalog.py                                   # 默认 KSP 根目录
python scripts/ksp_mod_catalog.py --ksp-root "D:/Games/KSP"         # 指定游戏根目录
python scripts/ksp_mod_catalog.py --registry path/to/registry.json  # 直接指定 registry.json
python scripts/ksp_mod_catalog.py --format both --out 输出/清单       # 同时导出 xlsx + xls
python scripts/ksp_mod_catalog.py --dump-json mods.json             # 附带导出中间数据
```

### 输出与依赖

按「组件类 / 功能类 / 其他类」自动分组并细分子类，导出带中英对照简介的 Excel（`.xlsx` 带分组折叠/筛选/配色，`.xls` 传统格式）。

依赖：Python 3.x；`openpyxl`（导出 `.xlsx` 必需）；`xlwt`（导出 `.xls` 可选）。

---

## English

Turns a full KSP mod installation into a searchable, categorized spreadsheet in one command, using authoritative CKAN metadata rather than guesswork.

### Folder Structure

| File | Purpose |
|---|---|
| `SKILL.md` | Data sources, classification rules, and full usage |
| `scripts/ksp_mod_catalog.py` | Inventory extraction, classification, and Excel export |
| `data/mod_translations_zh.json` | Bilingual mod description dictionary (extensible) |

### Data Sources

- `<KSP root>/CKAN/registry.json`: authoritative metadata (name, abstract, tags, author, version)
- `GameData/`: scanned for `.version` / `README.md` to catch manually installed mods not tracked by CKAN

### Usage

The commands above are language-independent:

- no flags: use the default KSP root
- `--ksp-root`: specify the game directory
- `--registry`: read a specific `registry.json`
- `--format both --out`: export `.xlsx` and `.xls` together
- `--dump-json`: also save intermediate JSON

### Output & Requirements

Auto-groups mods into Parts / Functional / Other with subcategories, exporting an Excel sheet with bilingual descriptions (`.xlsx` with grouping, filters, styling; `.xls` legacy BIFF8).

Requires Python 3.x, `openpyxl` for `.xlsx`, and optionally `xlwt` for `.xls`.
