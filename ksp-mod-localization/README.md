# KSP Mod 汉化技能 / KSP Mod Localization Kit

## 中文说明

> 一站式 KSP（坎巴拉太空计划）Mod 汉化技能：cfg 文本汉化 + 纯插件 DLL 字符串汉化 + KSP 官方 Localization 节点汉化，并内置「翻译记忆 / 汉化对照表」保障跨 Mod 翻译一致性。

本包可直接拷贝到支持 `SKILL.md` 规范的 AI Agent 技能目录使用，所有脚本自定位、无硬编码路径，开箱即用。

### 目录结构 / Directory Structure

```
ksp-mod-localization/
├── SKILL.md                # 技能定义：完整说明、路线、坑点复盘 / Skill definition: workflow, routes, lessons
├── _user_meta.json         # 技能元数据（来源/版本）/ Metadata (source, version)
├── glossary.json           # 主翻译记忆，7000+ 条 en→zh / Main translation memory
├── 汉化对照表.html         # 审阅对照表（深色主题，可重生成）/ Review sheet (dark theme, regenerable)
├── _PACKAGE_MANIFEST.txt   # 文件清单（自动生成）/ Auto-generated file manifest
├── README.md               # 本使用说明 / This README
├── data/                   # 种子翻译源（11 个 Mod）+ 术语覆盖 / Seed dictionaries (11 mods) + overrides
│   ├── cfg_translations.json   # 路线 A1 对照表源（400+ 条）/ Route A1 source (400+ pairs)
│   ├── kk_translations.json    # KerbalKonstructs
│   ├── ksts_translations.json  # KSTS
│   ├── tca_*.json              # ThrottleControlledAvionics（主/DLL/UI/科技树）
│   ├── psi_translations.json   # PsiWedge（Localization 节点）
│   ├── scansat_translations.json / vaborganizer_translations.json ...
│   └── *.translate.py / *.cs   # 从 .bak 恢复英中映射的重建脚本 / Rebuild scripts from .bak
└── scripts/                # 可执行脚本与工具 / Executable scripts and tools
    ├── kk_localize.py          # 路线 A：cfg 抽取/翻译/写回 / Route A: extract, translate, writeback
    ├── extract_cfg_fields.py   # 路线 A1：全字段抽取 / Route A1: full-field extraction
    ├── cfg_translate.py        # 路线 A1：机器初译 / Route A1: initial translation
    ├── apply_cfg.py / apply_cfg_trans.py  # 路线 A1：精确写回 / Route A1: precise writeback
    ├── scan_coverage_v2.py     # 全量普查 GameData 硬编码英文 / Scan GameData for hardcoded English
    ├── psi_extract.py / psi_translate.py / merge_psi.py  # 路线 A2 / Route A2
    ├── apply_dll_patch.py      # 路线 B：DLL 补丁器（B5 反射键保护）/ Route B: DLL patcher
    ├── hanhua_dll.py           # DLL 一体化工具（含 guiName）/ All-in-one DLL tool
    ├── parse_us_heap.py        # 纯 Python 的 .NET #US 堆解析器 / Pure-Python .NET #US heap parser
    ├── enum_ldstr(.exe) / enum_attrs(.exe) / enum_ctx(.exe)  # dnlib 枚举器 / dnlib enumerators
    ├── patch_gui2(.exe/.cs)    # 综合补丁（ldstr + guiName）/ Combined patcher
    ├── build_glossary.py       # 合并种子数据 → 重生成词表与对照表 / Merge seed data → regenerate glossary
    ├── reconstruct_aa.py / reconstruct_kk.py  # 从备份重建英中映射 / Rebuild maps from backups
    ├── check_braces_all.py / check_syntax.py / final_gate.py  # 三道质量闸 / Three quality gates
    ├── verify_tinygrox.py / verify_mods.py   # 覆盖判定与全量校验 / Coverage and full verification
    └── dnlib.dll               # 4.4.0 版依赖库（已随附，无需联网）/ Bundled v4.4.0 library
```

### 依赖环境 / Requirements

| 依赖 | 用途 | 备注 |
|---|---|---|
| Python 3.x | 运行全部 `.py` 脚本 | 推荐 3.10+；仅标准库，无第三方依赖 |
| .NET Framework 4.x | DLL 路线编译补丁程序（`csc.exe`） | Windows 自带：`C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe` |
| `dnlib.dll` | 解析/改写 .NET 程序集 | 已随附在 `scripts/dnlib.dll`，无需下载 |
| KSP 游戏本体 | 汉化目标为 `GameData/` 下的 Mod | 游戏语言设为 `zh-cn` 可显示 A2 路线文本 |

cfg 路线（A / A1）仅需 Python，零外部依赖；DLL 路线（B）需要 .NET 的 `csc.exe`（Windows 自带）。

### 安装方法 / Installation

把整个 `ksp-mod-localization` 文件夹复制到所用 AI Agent 的技能目录即可：

```
<Agent 技能目录>/ksp-mod-localization/
```

按 Agent 要求刷新技能列表或重启后，通过「汉化某 Mod」等自然语言指令调用，或按 `SKILL.md` 中定义的技能名调用。技能名以 `SKILL.md` 的 `name` 字段为准；如需改短名，编辑顶部 frontmatter。

### 三条路线：先扫描再选路 / Three Routes

```bash
# 步骤 0：扫描 Mod 结构，判断走哪条路线 / Step 0: inspect mod structure to pick a route
grep -rn -E "^\s*(title|buttonText|description)\s*=" --include="*.cfg" <Mod目录>   # 有可译字段 → A / Translatable fields → A
find <Mod目录> -name "Localization.cfg"                                            # 有 Localization 节点 → A2 / Localization nodes → A2
find <Mod目录> -name "*.dll" -exec strings {} \; | grep -iE "autoLOC|Localization" # 无本地化支持 → B / No localization → B
```

| 路线 | 适用 | 文本载体 | 主工具 |
|---|---|---|---|
| A / A1 | cfg 含明文英文显示字段 | title / description / buttonText / displayName / guiName | `kk_localize.py`、`extract_cfg_fields.py` + `apply_cfg*.py` |
| A2 | Mod 自带 `Localization.cfg`（官方本地化） | `en-us` 块定义的 `#LOC_xxx` | `psi_extract.py` + `psi_translate.py` + `merge_psi.py` |
| B | 纯插件 Mod，文字硬编码在 DLL | `ldstr` / `CustomAttribute guiName` | `apply_dll_patch.py` + `parse_us_heap.py` |

English: **A / A1** for cfg files with plain English display fields; **A2** for mods shipping `Localization.cfg` (`#LOC_xxx` in the `en-us` block); **B** for DLL-only mods with hardcoded strings.

判定 A1 vs A2：有 `Localization/` 文件夹 → 走 A2（`#LOC_*` 占位，真实文本在 zh-cn 块）；无 Localization 且字段值是明文英文 → 走 A1。
If `Localization/` exists → A2 (`#LOC_*` placeholders, real text in the zh-cn block); otherwise plain English field values → A1.

### 核心命令速查 / Command Reference

```bash
# 路线 A / A1（cfg 汉化）
python <技能>/scripts/kk_localize.py extract <Mod目录>     # 抽取显示字段到 TXT / Extract display fields to TXT
python <技能>/scripts/kk_localize.py writeback <Mod目录>    # 翻译后写回（自动 .bak 备份 + 校验）/ Write back with backup + verification
python <技能>/scripts/extract_cfg_fields.py                # → cfg_fields.json
python <技能>/scripts/cfg_translate.py                     # → cfg_trans_map.json（内置策展字典 / curated dictionary）
python <技能>/scripts/apply_cfg.py                          # 写回（DRY=1 可先空跑）/ Write back (DRY=1 for dry run)
python <技能>/scripts/check_braces_all.py                  # 三道闸之一：花括号平衡 / Gate 1: brace balance
python <技能>/scripts/check_syntax.py                      # 三道闸之二：语法 / Gate 2: syntax
python <技能>/scripts/final_gate.py                        # 三道闸之三：终检 / Gate 3: final check

# 路线 A2（Localization 节点）
python <技能>/scripts/psi_extract.py <Localization.cfg>            # 提取 en-us 键 + 校验引用 / Extract en-us keys + verify references
python <技能>/scripts/psi_translate.py <Localization.cfg>          # 生成 zh-cn 块 + 对照表 HTML / Generate zh-cn block + review HTML
python <技能>/scripts/merge_psi.py <Localization.cfg>              # 幂等插入 zh-cn 块（先 .bak）/ Idempotent insert (with .bak)

# 路线 B（DLL 汉化）
python <技能>/scripts/parse_us_heap.py <某.dll>                    # 提取待译串（纯 Python，无需 dnlib）/ Extract strings
python <技能>/scripts/apply_dll_patch.py <真实DLL路径> <翻译字典.json>  # 打补丁（B5 反射键保护 + 沙箱安全写回）/ Patch with B5 protection
python <技能>/scripts/parse_us_heap.py <真实DLL路径>               # 校验（读真实磁盘）/ Verify on disk

# 翻译记忆与对照表 / Translation memory
python <技能>/scripts/build_glossary.py --out <工作目录>            # 重生成词表与对照表 / Regenerate glossary + review HTML
```

PAW 控件标签（guiName）不在 #US 堆，用 `scripts/hanhua_dll.py patch` 或 `patch_gui2.exe` 处理。
PAW control labels (`guiName`) are not in the #US heap; handle them with `scripts/hanhua_dll.py patch` or `patch_gui2.exe`.

### 关键注意事项 / Important Notes

1. **只译显示文本，键名/标识符一律不译**：`name`/`author`/`manufacturer`/`ResourceName` 等，以及 `ldstr` 中与程序集内部 `Type/Field/Method` 名相同的串（B5 反射键保护已内置在 `apply_dll_patch.py`）。误译反射键会导致 `NullReferenceException`、模块失效。
   Translate display text only; never translate keys or identifiers. Mistranslating reflection keys causes `NullReferenceException` and broken modules.
2. **DLL 补丁沙箱虚拟化陷阱（致命）**：本环境对 `csc` 子进程写入 `GameData/` 做了虚拟化、不落盘。**直接用 `apply_dll_patch.py`**（Python 拷真实 DLL 到工作区 → csc 经 stdout 输出补丁字节 → Python 写回真实文件），不要自己写 `module.Write(filePath)`。
   Sandbox virtualization trap: `csc` writes to `GameData/` may be virtualized. Use `apply_dll_patch.py` (captures patched bytes from stdout and writes back with Python); do not call `module.Write(filePath)` yourself.
3. **编码判定**：#US 堆是 **UTF-16LE**，校验中文用 `cn.encode('utf-16-le') in data`，**不要用 UTF-8 字节**（会恒得 0 假阴性）。cfg 一律 UTF-8（无 BOM），保留原行尾（CRLF/LF）。
   The #US heap is **UTF-16LE**; verify Chinese with `cn.encode('utf-16-le') in data`, **not UTF-8 bytes** (false negatives). cfg files are UTF-8 without BOM; preserve line endings.
4. **备份绝不能留在 GameData 树**：KSP 的 AssemblyLoader / ModuleManager 连 `.X.bak` 点前缀目录都会扫描 → 同名程序集重复加载（`ArgumentException: same key`）。备份挪出 GameData；单文件可改 `.dll.disabled` / `.cfg.off`。
   Never leave backups in GameData: AssemblyLoader / ModuleManager scan even `.X.bak` directories, causing duplicate assembly loads (`ArgumentException: same key`). Move backups out or rename to `.dll.disabled` / `.cfg.off`.
5. **MM patch 前缀陷阱**：`Patches/`、`*_MM.cfg` 里字段写作 `@title =` / `%description =`，扫描/写回正则必须写成 `^(\s*)([@%]?)(field)\s*=`，否则整块静默漏译。
   In `Patches/` and `*_MM.cfg`, fields appear as `@title =` / `%description =`; regex must be `^(\s*)([@%]?)(field)\s*=`, otherwise blocks are silently skipped.
6. **`$...$` 变量引用不译**：MM patch 里的 `$/IspASL$` 是变量/键路径，不是显示文本；混在显示文本里时只译文本部分。
   Do not translate `$...$` references: `$/IspASL$` is a variable/key path; translate only surrounding text.
7. **A2 路线需游戏语言 = zh-cn**：且**完全重启游戏**（KSP 启动时一次性加载本地化）。VABOrganizer 类会直接读 en-us 块，需把 en-us 块值也改中文。
   Route A2 requires in-game language = zh-cn and a **full game restart** (localization loads once at startup). Classes such as VABOrganizer read en-us directly, so en-us values must also be replaced.
8. **首次启动是全量重载**：批量改 cfg 后 ModuleManager 缓存失效，100+ Mod 下首启 20~30 分钟，加载屏后半段可能数分钟不刷日志（假死不是崩溃），别杀进程——看 `KSP.log` 是否在增长。
   First launch after bulk edits is a full reload: with 100+ mods it takes 20–30 minutes and may pause logging for minutes (a stall, not a crash). Do not kill the process — check whether `KSP.log` keeps growing.

### 更新翻译记忆 / Updating Translation Memory

汉化新 Mod 后，把产物并入 `data/`（仅追加，不覆盖），重跑 `build_glossary.py`：
After localizing a new mod, append its outputs to `data/` (never overwrite), then rerun the build script:

- cfg 路线：将 `cfg_trans_map.json` 新增对并入 `data/cfg_translations.json` / Append new pairs to the cfg seed dictionary
- DLL 路线：`translations.json` 放入 `data/` / Place `translations.json` into `data/`
- A2 路线：`merge_psi.py` 会自动导出 `psi_translations.json` 到 `data/` / Exports `psi_translations.json` automatically

重复执行 `build_glossary.py --data <目录>` → 合并去重、检测冲突、刷新词表与对照表，直至 `conflicts == 0`。
Rerun with `--data` until `conflicts == 0` to merge, deduplicate, and refresh the glossary.

更多深度坑点、排错复盘、术语对照表，见 `SKILL.md`。/ For deeper pitfalls, troubleshooting, and terminology, see `SKILL.md`.
