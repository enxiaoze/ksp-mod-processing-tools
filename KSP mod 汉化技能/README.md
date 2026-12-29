# KSP Mod 汉化技能（分享包）/ KSP Mod Localization Kit

> 一站式 KSP（坎巴拉太空计划）Mod 汉化技能：cfg 文本汉化 + 纯插件 DLL 字符串汉化 + KSP 官方 Localization 节点汉化，并内置「翻译记忆 / 汉化对照表」保障跨 Mod 翻译一致性。
> An all-in-one localization kit for Kerbal Space Program (KSP) mods: cfg text, hardcoded DLL strings, and official Localization nodes, with built-in translation memory and a side-by-side glossary to keep terminology consistent across mods.

本包可直接拷贝到支持 `SKILL.md` 规范的 AI Agent 技能目录使用，所有脚本**自定位、无硬编码路径**，开箱即用。
Copy this folder into any AI agent skills directory that supports the `SKILL.md` convention. All scripts are **self-locating with no hardcoded paths** and work out of the box.

---

## 一、目录结构 / Directory Structure

```
KSP-Mod-汉化技能-分享包/
├── SKILL.md                # 技能定义（完整说明、路线、坑点复盘）——技能的"大脑" / Skill definition: full guide, routes, lessons learned
├── _user_meta.json         # 技能元数据（来源/版本标记）/ Skill metadata (source / version)
├── glossary.json           # 主翻译记忆（跨 Mod 复用，7000+ 条 en→zh）/ Main translation memory (7000+ en→zh entries reused across mods)
├── 汉化对照表.html         # 由 glossary 生成的审阅对照表（深色主题，可重生成）/ Review sheet generated from glossary (dark theme, regenerable)
├── _PACKAGE_MANIFEST.txt   # 本包文件清单（自动生成）/ Auto-generated package file manifest
├── README.md               # 本使用说明 / This README
├── data/                   # 种子翻译源（11 个 Mod 的 en→zh 字典）+ 术语覆盖 / Seed translation sources (11 mods, en→zh) + terminology overrides
│   ├── cfg_translations.json   # CFG 路线 A1 对照表源（400+ 条，来源标 CFG）/ Route A1 cfg translation source (400+ entries, tagged CFG)
│   ├── kk_translations.json    # KerbalKonstructs
│   ├── ksts_translations.json  # KSTS
│   ├── tca_*.json             # ThrottleControlledAvionics（主/DLL/UI/科技树）/ Main, DLL, UI, tech tree
│   ├── psi_translations.json  # PsiWedge（Localization 节点）/ Localization nodes
│   ├── scansat_translations.json / vaborganizer_translations.json ...
│   └── *.translate.py / *.cs  # 部分 Mod 的重建脚本（从 .bak 恢复英中映射）/ Rebuild scripts restoring en→zh maps from .bak files
└── scripts/                # 全部可执行脚本与工具 / All executable scripts and tools
    ├── kk_localize.py          # 路线 A：cfg 文本抽取/翻译/写回 / Route A: cfg text extraction / translation / writeback
    ├── extract_cfg_fields.py   # 路线 A1：全字段抽取 / Route A1: full-field extraction
    ├── cfg_translate.py        # 路线 A1：机器初译（内置策展字典）/ Route A1: initial machine translation (curated dictionary)
    ├── apply_cfg.py / apply_cfg_trans.py  # 路线 A1：精确写回引擎 / Route A1: precise writeback engine
    ├── scan_coverage_v2.py     # 全量普查 GameData 硬编码英文 / Full GameData scan for hardcoded English
    ├── psi_extract.py / psi_translate.py / merge_psi.py  # 路线 A2：Localization 节点 / Route A2: Localization nodes
    ├── apply_dll_patch.py      # 路线 B（推荐）：健壮 DLL 补丁器（内置 B5 反射键保护）/ Route B (recommended): robust DLL patcher with B5 reflection-key protection
    ├── hanhua_dll.py           # DLL 一体化工具（含 guiName custom-attribute）/ All-in-one DLL tool (incl. guiName custom attributes)
    ├── parse_us_heap.py        # 纯 Python 的 .NET #US 堆解析器（提取/校验）/ Pure-Python .NET #US heap parser (extract / verify)
    ├── enum_ldstr(.exe) / enum_attrs(.exe) / enum_ctx(.exe)  # dnlib 枚举器（ldstr / guiName）/ dnlib enumerators
    ├── patch_gui2(.exe/.cs)    # 综合补丁（ldstr + guiName）/ Combined patcher (ldstr + guiName)
    ├── build_glossary.py       # 合并种子数据 → 重生成 汉化对照表.html + glossary.json / Merge seed data → regenerate glossary
    ├── reconstruct_aa.py / reconstruct_kk.py  # 从备份重建英中映射 / Rebuild en→zh maps from backups
    ├── check_braces_all.py / check_syntax.py / final_gate.py  # 三道质量闸 / Three quality gates
    ├── verify_tinygrox.py / verify_mods.py   # 覆盖判定与全量校验 / Coverage assessment and full verification
    └── dnlib.dll               # dnlib 4.4.0 库（DLL 路线依赖，已随附，无需联网）/ dnlib 4.4.0 library (bundled; no download needed)
```

---

## 二、依赖环境 / Requirements

| 依赖 / Dependency | 用途 / Purpose | 备注 / Notes |
|---|---|---|
| **Python 3.x** | 运行全部 `.py` 脚本 / Run all `.py` scripts | 推荐 3.10+；脚本为标准库 + 无第三方依赖 / 3.10+ recommended; standard library only |
| **.NET Framework 4.x** | DLL 路线编译补丁程序（`csc.exe`）/ Compile DLL patches | Windows 自带：`C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe` / Built into Windows |
| **dnlib.dll** | 解析/改写 .NET 程序集 / Parse and rewrite .NET assemblies | **已随附在 `scripts/dnlib.dll`**，无需下载 / Bundled at `scripts/dnlib.dll`, no download needed |
| **KSP 游戏本体 / KSP game** | 汉化目标为 `GameData/` 下的 Mod / Targets mods under `GameData/` | 游戏内语言需设为 `zh-cn` 才显示 A2 路线文本 / Set in-game language to `zh-cn` for Route A2 text |

> 注：cfg 路线（A / A1）仅需 Python，零外部依赖。DLL 路线（B）需要 .NET 的 `csc.exe`（Windows 自带）。
> Note: cfg routes (A / A1) require Python only, with zero external dependencies. Route B (DLL) needs .NET `csc.exe` (built into Windows).

---

## 三、安装方法 / Installation

把整个 `KSP-Mod-汉化技能-分享包` 文件夹复制到所用 AI Agent 的**技能目录**即可：
Copy the entire `KSP-Mod-汉化技能-分享包` folder into your AI agent's **skills directory**:

```
<Agent 技能目录>/KSP-Mod-汉化技能-分享包/
```

按所用 Agent 的要求刷新技能列表或重启后，通过「汉化某 Mod」等自然语言指令调用，或按 `SKILL.md` 中定义的技能名调用。
After refreshing the skill list or restarting your agent, invoke it with a natural-language request such as "localize this mod", or by the skill name defined in `SKILL.md`.

（技能名以 `SKILL.md` 的 `name` 字段为准；如需改短名，编辑 `SKILL.md` 顶部 frontmatter。）
(The skill name is set by the `name` field in `SKILL.md`; edit the top frontmatter to shorten it.)

---

## 四、三条路线：先扫描再选路 / Three Routes: Scan First, Then Choose

```bash
# 步骤 0：扫描 Mod 结构，判断走哪条路线 / Step 0: inspect mod structure to pick a route
grep -rn -E "^\s*(title|buttonText|description)\s*=" --include="*.cfg" <Mod目录>   # 有可译字段 → A / Translatable fields → A
find <Mod目录> -name "Localization.cfg"                                            # 有 Localization 节点 → A2 / Localization nodes → A2
find <Mod目录> -name "*.dll" -exec strings {} \; | grep -iE "autoLOC|Localization" # 无本地化支持 → B / No localization support → B
```

| 路线 / Route | 适用 / Applies to | 文本载体 / Text carrier | 主工具 / Primary tools |
|---|---|---|---|
| **A / A1** | cfg 含明文英文显示字段 / cfg has plain English display fields | `title`/`description`/`buttonText`/`displayName`/`guiName`… | `kk_localize.py` / `extract_cfg_fields.py` + `apply_cfg*.py` |
| **A2** | Mod 自带 `Localization.cfg`（官方本地化）/ Mod ships `Localization.cfg` | `en-us` 块定义的 `#LOC_xxx` / `#LOC_xxx` in `en-us` block | `psi_extract.py` + `psi_translate.py` + `merge_psi.py` |
| **B** | 纯插件 Mod，文字硬编码在 DLL / DLL-only mod with hardcoded strings | `ldstr` / `CustomAttribute guiName` | `apply_dll_patch.py` + `parse_us_heap.py` |

> **判定 A1 vs A2 / A1 vs A2 rule**：有 `Localization/` 文件夹 → 走 A2（`#LOC_*` 占位，真实文本在 zh-cn 块）；无 Localization 且字段值是明文英文 → 走 A1。
> If `Localization/` exists → Route A2 (`#LOC_*` placeholders, real text in the zh-cn block); if no Localization and field values are plain English → Route A1.

---

## 五、核心命令速查 / Command Reference

### 路线 A / A1（cfg 汉化）/ Route A / A1 (cfg localization)
```bash
python <技能>/scripts/kk_localize.py extract <Mod目录>     # 抽取 title/buttonText/description 到 TXT / Extract fields to TXT
# 人工/机器翻译后写回：/ Write back after manual or machine translation:
python <技能>/scripts/kk_localize.py writeback <Mod目录>    # 自动 .bak 备份 + 校验 / Auto .bak backup + verification
# 全字段自动化（A1）：/ Full-field automation (A1):
python <技能>/scripts/extract_cfg_fields.py                # → cfg_fields.json
python <技能>/scripts/cfg_translate.py                     # → cfg_trans_map.json（内置策展字典）/ Curated dictionary built in
python <技能>/scripts/apply_cfg.py                          # 写回（DRY=1 可先空跑）/ Write back (DRY=1 for dry run)
python <技能>/scripts/check_braces_all.py                  # 三道闸之一：花括号平衡 / Gate 1: brace balance
python <技能>/scripts/check_syntax.py                      # 三道闸之二：语法 / Gate 2: syntax
python <技能>/scripts/final_gate.py                        # 三道闸之三：终检 / Gate 3: final check
```

### 路线 A2（Localization 节点）/ Route A2 (Localization nodes)
```bash
python <技能>/scripts/psi_extract.py <Localization.cfg>            # 提取 en-us 键 + 校验引用 / Extract en-us keys + verify references
python <技能>/scripts/psi_translate.py <Localization.cfg>          # 生成 zh-cn 块 + 对照表 HTML / Generate zh-cn block + review HTML
python <技能>/scripts/merge_psi.py <Localization.cfg>              # 幂等插入 zh-cn 块（先 .bak）/ Idempotently insert zh-cn block (with .bak)
```

### 路线 B（DLL 汉化）/ Route B (DLL localization)
```bash
# 1. 提取待译串（纯 Python，无需 dnlib）/ Extract strings to translate (pure Python, no dnlib needed)
python <技能>/scripts/parse_us_heap.py <某.dll>
# 2. 生成 {英文:中文} 字典（JSON），用 apply_dll_patch.py 打补丁（内置 B5 反射键保护 + 沙箱安全写回）
#    Build an {English: Chinese} JSON dictionary and patch with apply_dll_patch.py (B5 protection + sandbox-safe writeback)
python <技能>/scripts/apply_dll_patch.py <真实DLL路径> <翻译字典.json>
# 3. 校验（读真实磁盘，不信子进程自报）/ Verify by reading the real file on disk, not child-process reports
python <技能>/scripts/parse_us_heap.py <真实DLL路径>
```
> PAW 控件标签（guiName）不在 #US 堆，用 `scripts/hanhua_dll.py patch` 或 `patch_gui2.exe` 处理。
> PAW control labels (`guiName`) are not in the #US heap; handle them with `scripts/hanhua_dll.py patch` or `patch_gui2.exe`.

### 翻译记忆 / 对照表 / Translation Memory & Review Sheet
```bash
python <技能>/scripts/build_glossary.py --out <工作目录>   # 重生成 glossary.json + 汉化对照表.html / Regenerate glossary.json + review HTML
```

---

## 六、关键注意事项（必读，避免踩坑）/ Important Notes (Read Before Starting)

1. **只译显示文本，键名/标识符一律不译**：`name`/`author`/`manufacturer`/`ResourceName` 等，以及 `ldstr` 中与程序集内部 `Type/Field/Method` 名相同的串（B5 反射键保护已内置在 `apply_dll_patch.py`）。误译反射键会导致 `NullReferenceException`、模块失效。
   **Translate display text only; never translate keys or identifiers** such as `name`, `author`, `manufacturer`, `ResourceName`, or `ldstr` strings matching assembly `Type/Field/Method` names (B5 reflection-key protection is built into `apply_dll_patch.py`). Mistranslating reflection keys causes `NullReferenceException` and broken modules.
2. **DLL 补丁沙箱虚拟化陷阱（致命）**：本环境对 `csc` 子进程写入 `GameData/` 做了虚拟化、不落盘。**直接用 `apply_dll_patch.py`**（它用 Python 拷真实 DLL 到工作区 → csc 经 stdout 输出补丁字节 → Python 写回真实文件），不要自己写 `module.Write(filePath)`。
   **Sandbox virtualization trap for DLL patches (critical)**: in some environments, writes to `GameData/` by `csc` child processes are virtualized and never reach disk. **Use `apply_dll_patch.py` directly** (it copies the real DLL to the workspace, has csc emit patched bytes on stdout, and writes them back with Python); do not call `module.Write(filePath)` yourself.
3. **编码判定**：#US 堆是 **UTF-16LE**，校验中文用 `cn.encode('utf-16-le') in data`，**不要用 UTF-8 字节**（会恒得 0 假阴性）。cfg 一律 UTF-8（无 BOM），保留原行尾（CRLF/LF）。
   **Encoding**: the #US heap uses **UTF-16LE**; verify Chinese with `cn.encode('utf-16-le') in data`, **not UTF-8 bytes** (which always yields false negatives). cfg files are UTF-8 without BOM; preserve original line endings (CRLF/LF).
4. **备份绝不能留在 GameData 树**：KSP 的 AssemblyLoader / ModuleManager 连 `.X.bak` 点前缀目录都会扫描 → 同名程序集重复加载（`ArgumentException: same key`）。备份挪出 GameData；单文件可改 `.dll.disabled` / `.cfg.off`。
   **Never leave backups inside the GameData tree**: KSP's AssemblyLoader / ModuleManager scan even dot-prefixed `.X.bak` directories, causing duplicate assembly loads (`ArgumentException: same key`). Move backups outside GameData, or rename single files to `.dll.disabled` / `.cfg.off`.
5. **MM patch 前缀陷阱**：`Patches/`、`*_MM.cfg` 里字段写作 `@title =` / `%description =`，扫描/写回正则必须写成 `^(\s*)([@%]?)(field)\s*=`，否则整块静默漏译。
   **ModuleManager prefix trap**: in `Patches/` and `*_MM.cfg`, fields appear as `@title =` / `%description =`; scan/writeback regex must be `^(\s*)([@%]?)(field)\s*=`, otherwise entire blocks are silently skipped.
6. **`$...$` 变量引用不译**：MM patch 里的 `$/IspASL$` 是变量/键路径，不是显示文本；混在显示文本里时只译文本部分。
   **Do not translate `$...$` references**: `$/IspASL$` in MM patches is a variable/key path, not display text; translate only the surrounding text.
7. **A2 路线需游戏语言 = zh-cn**：且**完全重启游戏**（KSP 启动时一次性加载本地化）。VABOrganizer 类会直接读 en-us 块，需把 en-us 块值也改中文。
   **Route A2 requires in-game language = zh-cn** and a **full game restart** (KSP loads localization once at startup). Classes such as VABOrganizer read the en-us block directly, so en-us values must also be replaced with Chinese.
8. **首次启动是全量重载**：批量改 cfg 后 ModuleManager 缓存失效，100+ Mod 下首启 20~30 分钟，加载屏后半段可能数分钟不刷日志（假死不是崩溃），别杀进程——看 `KSP.log` 是否在增长。
   **First launch after bulk edits is a full reload**: ModuleManager cache invalidates; with 100+ mods the first launch takes 20–30 minutes, and the loading screen may not log for minutes (a stall, not a crash). Do not kill the process — check whether `KSP.log` is still growing.

---

## 七、更新翻译记忆（沉淀复用）/ Updating Translation Memory

汉化新 Mod 后，把产物并入 `data/`（仅追加，不覆盖），重跑 `build_glossary.py`：
After localizing a new mod, merge its outputs into `data/` (append only, never overwrite), then rerun `build_glossary.py`:

- cfg 路线：`cfg_trans_map.json` 新增对并入 `data/cfg_translations.json` / Route cfg: append new pairs from `cfg_trans_map.json` to `data/cfg_translations.json`
- DLL 路线：`translations.json` 放入 `data/` / Route DLL: place `translations.json` into `data/`
- A2 路线：`merge_psi.py` 会自动导出 `psi_translations.json` 到 `data/` / Route A2: `merge_psi.py` automatically exports `psi_translations.json` to `data/`

重复执行 `build_glossary.py --data <目录>` → 合并去重、检测冲突、刷新 `glossary.json` 与 `汉化对照表.html`，直至 `conflicts == 0`。
Rerun `build_glossary.py --data <directory>` to merge, deduplicate, detect conflicts, and refresh `glossary.json` and `汉化对照表.html` until `conflicts == 0`.

---

更多深度坑点、排错复盘、术语对照表，见 `SKILL.md`（技能完整定义）。
For deeper pitfalls, troubleshooting notes, and terminology tables, see `SKILL.md` (the full skill definition).
