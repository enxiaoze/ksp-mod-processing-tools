# KSP 故障修复 / KSP Bug Repair

把「KSP 闪退 / mod 崩溃」从凭感觉乱试变成「读日志 → 定根因 → 选路径 → 可逆修复」的可复用流程。
Turns KSP crashes and mod failures from trial-and-error into a repeatable workflow: read logs → identify root cause → choose a repair path → apply a reversible fix.

## 目录结构 / Folder Structure

| 文件 / File | 说明 / Description |
|---|---|
| `SKILL.md` | 完整诊断与修复流程、判定规则与实战案例 / Full diagnostic and repair workflow, decision rules, and field cases |
| `references/mod_download_map.md` | CKAN-meta 查询配方与 Mod 下载映射 / CKAN-meta query recipes and mod download mappings |

## 覆盖范围 / Scope

- 游戏载入或进入场景时闪退、mod 在 `KSP.log` 中刷异常 / Crashes on load or scene entry, mod exceptions in `KSP.log`
- 缺 DLL：`FileNotFoundException` / `Could not load file or assembly` / Missing DLLs
- `OnLoad` / `Update` / `LateUpdate` 中的 `NullReferenceException`、每帧刷屏的第三方 DLL NRE / Per-frame NREs in third-party DLLs
- 卡死冻结、加载失败、部件重复定义、TweakScale SCALETYPE 缺失 / Freezes, load failures, duplicate part definitions, missing TweakScale SCALETYPE
- 全面体检：本体完整性、mod 兼容性、加载顺序、目录卫生 / Full health check: game integrity, mod compatibility, load order, directory hygiene

## 修复路径 / Repair Paths

| 路径 / Path | 做法 / Approach |
|---|---|
| A · 源码级 / Source-level | 联网查开源仓库源码，用 dnlib + csc.exe 反编译 IL 打 null 守卫根治 / Fetch upstream source, decompile IL with dnlib + csc.exe, and patch null guards |
| B · 回退重装 / Rollback & reinstall | 用 CKAN-meta 元数据取权威直链，下载并覆盖安装，全程可逆 / Resolve official download URLs via CKAN-meta, download and reinstall reversibly |
| C · cfg 级 / Config-level | ModuleManager 补丁与重复部件定义清理 / ModuleManager patches and duplicate part cleanup |
| D · 诊断归类 / Triage | 从 `KSP.log` / `ed.log` 定位根因并按严重度排序 / Locate root causes in `KSP.log` / `ed.log` and rank by severity |

## 使用方法 / Usage

将本目录复制到所用 AI Agent 的技能目录后，按 `SKILL.md` 中的说明提供日志或现象描述即可启动诊断。
Copy this folder into your AI agent's skills directory, then provide a log file or symptom description following `SKILL.md` to start diagnosis.

## 环境依赖 / Requirements

- Python 3.x（日志分析与脚本）/ Python 3.x (log analysis and scripts)
- .NET Framework 4.x `csc.exe` 与 `dnlib.dll`（仅源码级 IL 补丁需要）/ .NET Framework 4.x `csc.exe` and `dnlib.dll` (source-level IL patching only)
- 联网（查 GitHub 源码、CKAN-meta）/ Internet access (GitHub source lookup, CKAN-meta)

> 本模块不含游戏自动启动与运行监控，该部分见 `ksp自启动监控修复技能`。
> This module does not cover automated game launch and monitoring; see `ksp自启动监控修复技能` for that.
