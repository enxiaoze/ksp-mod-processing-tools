# KSP Mod 处理工具集 / KSP Mod Processing Toolkit

> KSP Mod 处理工具集总览 / KSP Mod Processing Toolkit overview

## 中文说明

《坎巴拉太空计划》（KSP）Mod 汉化与故障修复工具包，包含完整脚本、翻译词表与辅助工具。

### 包含内容

| 目录 | 用途 |
|---|---|
| `ksp-mod-localization` | 一站式汉化：cfg 文本汉化（Localization 节点 / MM patch）、纯插件 DLL 字符串汉化（dnlib）、翻译记忆与汉化对照表，含完整脚本与词表 |
| `ksp-bug-repair` | 闪退、mod 崩溃、缺 DLL、KSP.log / ed.log 报错、卡死冻结的诊断与修复，含源码级根因修复与全面体检流程 |
| `ksp-mod-inventory` | 从 CKAN 元数据与 GameData 盘点已安装 Mod，自动分类并导出带中英对照简介的 Excel 表格 |
| `ksp-autolaunch-monitor` | 隔离存档环境下的自动启动、加载、运行与优雅退出回归测试，自动采集并诊断运行异常 |

### 使用方法

将所需模块目录复制到所用 AI Agent 的技能目录（保留 `SKILL.md` 及配套的 `scripts/`、`data/`、`references/` 等目录），按各模块 `SKILL.md` 中的说明调用即可；部分 Agent 需要刷新技能列表或重启会话后生效。

脚本也可直接从命令行运行，按各模块 README 中的依赖环境准备 Python / .NET。

### 环境依赖

| 依赖 | 用途 | 备注 |
|---|---|---|
| Python 3.10+ | 运行全部 `.py` 脚本 | 仅标准库，无第三方依赖 |
| .NET Framework 4.x (`csc.exe`) | DLL 路线编译补丁程序 | Windows 自带 |
| `dnlib.dll` | 解析/改写 .NET 程序集 | 已随附在 `ksp-mod-localization/scripts/` |
| KSP 游戏本体 | 汉化、诊断与测试目标 | 游戏语言设为 `zh-cn` 可显示 A2 路线汉化 |

---

## English

A toolkit for Kerbal Space Program (KSP) mod localization and troubleshooting, with complete scripts, translation glossaries, and helper utilities.

### Included Modules

| Folder | Purpose |
|---|---|
| `ksp-mod-localization` | End-to-end localization: cfg text (Localization nodes / MM patches), hardcoded DLL strings (dnlib), translation memory and side-by-side glossary, with all scripts and data |
| `ksp-bug-repair` | Diagnosis and repair for crashes, mod failures, missing DLLs, KSP.log / ed.log errors, and freezes, including source-level root-cause fixes and full health checks |
| `ksp-mod-inventory` | Inventory installed mods from CKAN metadata and GameData, auto-classify them, and export an Excel sheet with bilingual descriptions |
| `ksp-autolaunch-monitor` | Automated launch, load, run, and graceful-exit regression testing in an isolated save environment, with automatic exception collection and diagnosis |

### Usage

Copy the desired module folder into your AI agent's skills directory (keeping `SKILL.md` together with its `scripts/`, `data/`, and `references/` subfolders), then invoke it as described in its `SKILL.md`. Some agents require a skill-list refresh or session restart.

Scripts can also be run directly from the command line; prepare Python / .NET as listed in each module's README.

### Requirements

| Dependency | Purpose | Notes |
|---|---|---|
| Python 3.10+ | Run all `.py` scripts | Standard library only, no third-party packages |
| .NET Framework 4.x (`csc.exe`) | Compile DLL patches | Built into Windows |
| `dnlib.dll` | Parse and patch .NET assemblies | Bundled in `ksp-mod-localization/scripts/` |
| KSP game | Target for localization, diagnosis, and testing | Set language to `zh-cn` for Route A2 localization |
