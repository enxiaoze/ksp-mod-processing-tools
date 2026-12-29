---
name: ksp-mod-inventory
display_name: "KSP Mod 清单盘点与分类导出"
description: KSP（坎巴拉太空计划）Mod 清单盘点技能：从 CKAN 的 registry.json 提取全部已安装 Mod 的名称/简介/标签/作者/版本，扫描 GameData 补全 CKAN 未纳管的手动安装 Mod，按「组件类 / 功能类 / 其他类」自动分类并细分子类，导出带中英对照简介的 Excel 工作表（.xlsx + .xls）。适用于：盘点装了哪些 mod、生成 mod 清单表格、按类型统计 mod、导出 mod 说明中英对照表、排查手动安装遗留 mod。关键词：mod 清单、mod 盘点、mod 列表、CKAN registry、mod 分类、导出 XLS/Excel、中英对照。
agent_created: true
---

# KSP Mod 清单盘点与分类导出

> 一条命令把整套 KSP Mod 装机清单变成可查的分类表格。数据取自 CKAN 官方元数据，不靠猜。

## 核心认知：数据在哪里

**CKAN 的权威数据源是 `<KSP根目录>/CKAN/registry.json`**（本机约 3.7 MB）。不要去解析
`ckan-windows.exe`，也不要调用它的 CLI —— registry.json 是纯 JSON，直接读最快最全。

顶层结构：

| 键 | 说明 |
|---|---|
| `installed_modules` | **主数据源**。dict，key=mod identifier，每项含 `source_module` |
| `installed_files` | 已安装文件 → 所属 mod 的映射。用于反查 CKAN 接管了哪些 GameData 目录 |
| `installed_dlls` | CKAN 检测到但非其安装的 DLL（即手动安装 mod 的痕迹） |
| `available_modules` | 通常为空（元数据缓存不落在这里） |

`installed_modules[*].source_module` 的可用字段（本机 152 项实测覆盖率）：

```
identifier 100% | name 100% | abstract 100% | author 100% | version 100% | license 100%
tags 99% | resources 99% | release_date 99% | depends 74% | localizations 47%
description 2%（极少数才有长描述，别依赖它）| kind 1%（仅 DLC 标 "dlc"）
```

要点：
- **简介字段是 `abstract`（短），不是 `description`**。`description` 只有个别 mod 有。
- `abstract` 绝大多数是英文；官方 DLC 的 abstract 可能已本地化成中文（本机 2 条）。
- `author` 可能是字符串也可能是数组，必须做 `_as_list()` 归一化。
- `license` 同样可能是数组。

## 分类方法：靠 tags，不靠猜名字

CKAN 的 `tags` 是官方维护的标签，是分类的最佳依据。本机实测标签频次：

```
plugin 78 | parts 52 | config 34 | library 31 | crewed 29 | information 16
first-person 13 | buildings 11 | convenience 9 | graphics 6 | control 5
resources 4 | editor 4 | comms 2 | science 2 | physics 2 | agency/uncrewed/sound 1
```

三大分组的判定优先级（**先命中先返回，顺序不能乱**）：

| 序 | 条件 | 归类 | 理由 |
|---|---|---|---|
| 0 | 人工校正表 `CATEGORY_OVERRIDES` | — | 标签不足以反映性质的少数派 |
| 1 | `kind == "dlc"` | 其他类 | 官方扩展包 |
| 2 | tags 含 `parts` 或 `buildings` | **组件类** | 新增实体内容 |
| 3 | 含 `first-person` 且不含 `plugin`/`information` | **组件类** | IVA 座舱内饰/道具素材包 |
| 4 | tags 含 `library` | 其他类 | 前置依赖，无直接玩法 |
| 5 | 含 `config` 且不含 `plugin`、不含 `graphics` | 其他类 | 纯配置补丁（graphics 例外：UI 主题算功能） |
| 6 | tags 含任一功能标签 | **功能类** | plugin/information/control/convenience/physics/science/editor/comms/graphics/sound/resources |
| 7 | 关键词兜底 → 否则其他类 | — | 无标签项 |

**顺序为何重要**：`buildings` 类 mod 几乎都带 `config` 标签（如 KSCExtended `[config|buildings]`），
若规则 5 先跑就会被误判成配置补丁；IVA 内饰包也多为 `[config|crewed|first-person]`，同理。

已知需人工校正的（写在脚本 `CATEGORY_OVERRIDES` 里）：

| identifier | 校正为 | 原因 |
|---|---|---|
| `ASETProps` | 组件类 | 标签带 plugin/library，实为座舱道具素材包 |
| `CryoTanks-Core` / `NearFutureSolar-Core` | 其他类 | 官方说明「不含零件，单独安装无效果」，是纯前置 |
| `TweakScaleRescaled-SafetyNet` | 其他类 | 存档保护兜底件，非玩法功能 |
| `SystemHeat` | 功能类 | 本质是热管理机制框架，零件只是附带 |

> 判断 `XXX-Core` / `XXX API` / `XXX Redist` 这类：看 abstract 里有没有
> "Contains no parts and does nothing by itself" —— 有就是纯前置，归其他类。

## 手动安装 Mod 的补扫

CKAN 只管自己装的。手动丢进 GameData 的 mod 必须靠目录差集找出来：

```python
# registry.json 的 installed_files 的 key 形如 "GameData/<ModDir>/..."
owned = {path.split('/')[1].lower() for path in reg['installed_files']
         if path.replace('\\','/').lower().startswith('gamedata/')}
manual = [d for d in os.listdir(gamedata) if d.lower() not in owned]
```

**必须排除的噪音**（否则会把原版内容和备份当成 mod）：
- `Squad`、`SquadExpansion` —— 原版游戏本体与官方 DLC 内容
- `ModuleManager.ConfigCache/.Physics/.TechTree/.ConfigSHA` —— MM 运行时缓存
- `*backup*` / `hanhua_backup_*` —— 汉化备份目录（本机存在）
- `999_Scale_Redist.dll`、`WBIPlayMode.cfg`、`__persist_test__.txt` —— 单文件重分发/标记件

手动 mod 的元数据来源：
1. `*.version`（KSP-AVC 格式 JSON）取 `NAME` / `VERSION` / `URL`。
   **坑**：`VERSION` 有时是 dict（`{MAJOR,MINOR,PATCH}`），有时直接是字符串，两种都要兼容；
   文件常带 BOM，用 `encoding="utf-8-sig"`。
2. `README.md` 首段作为英文简介兜底（跳过 `#` 标题行、图片、表格、代码块，去掉 markdown 链接）。
3. 手动 mod 没有 tags，在 `MANUAL_TAGS` 里补标签才能参与分类。

## 中英对照

`data/mod_translations_zh.json` 已收录 **156 条** mod 简介中文译文（key = identifier）：

```json
{ "ModuleManager": { "zh": "在互不冲突的前提下修改 KSP 的配置文件。" },
  "B9_Aerospace": { "zh": "……", "en_override": "……" } }
```

- `zh`：中文译文（必填）
- `en_override`：当原始 abstract 非英文（如已本地化的 DLC）或需自撰英文说明时，覆盖英文列

未收录的 mod 会填「（待补译）」并在控制台列出 identifier，便于增量补译 —— **不要静默跳过**。

翻译风格与 `ksp-mod-localization` 技能的术语保持一致（零件/座舱内视角（IVA）/机库（VAB/SPH）/
小绿人/变轨速度（Delta-V）/航天中心（KSC）/原版），JSON 内 `_meta.glossary` 存了对照词表。

## 使用

```bash
# 默认读 D:\yuxi\Kerbal Space Program，同时导出 xlsx + xls
python scripts/ksp_mod_catalog.py

# 指定游戏目录 / 输出位置 / 只要 xlsx
python scripts/ksp_mod_catalog.py --ksp-root "D:/Games/KSP" --out 输出/清单 --format xlsx

# 附带导出中间数据，便于核对分类结果
python scripts/ksp_mod_catalog.py --dump-json mods.json
```

依赖：`pip install openpyxl`（必需）、`pip install xlwt`（仅 `.xls` 需要）。
xlwt 1.3.0 在 Python 3.13 下可正常写 BIFF8，但只支持有限的命名颜色
（`dark_blue`/`dark_red`/`gray50`/`pale_blue`/`light_turquoise`…），**不能用十六进制色值**。

## 输出表格结构

Sheet1「Mod 分类总表」：标题区 → 元信息行 → 表头（第 4 行）→ 每个分组一条彩色横幅 + 明细行。
列：序号 / 分组类别 / 子类 / Mod 名称 / 标识符 / 内容介绍（中文）/ 内容介绍（英文）/ 原始标签 / 作者 / 版本 / 数据来源。
冻结表头、开自动筛选、明细行设 `outlineLevel=1` 可折叠、子类切换处加浅底纹分隔。

Sheet2「分类统计」：各分组及子类的数量与占比。

行高需手工估算（openpyxl 无自动行高）：`14 * (最长文本字数 // 34 + 1) + 6`，上限 150。

## 本机基线（2026-08 实测）

152 个 CKAN mod + 4 个手动安装（B9_Aerospace、B9AnimationModules、RocketPartsLogistics、
Unknown_Part_Skipper-v5.1.1）= **156** 项；分类结果 组件类 70 · 功能类 41 · 其他类 45。
数字明显偏离时先怀疑噪音过滤或分类规则被改动。
