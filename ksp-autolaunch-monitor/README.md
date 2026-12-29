# KSP 自启动与运行监控修复 / KSP Auto-Launch & Run Monitoring

> KSP 自启动与运行监控 / KSP auto-launch monitoring

## 中文说明

把「启动游戏 → 加载存档 → 跑一遍 → 退出 → 看有没有异常」变成可重复、可量化、对真实存档零风险的自动化回归流程。

### 目录结构

| 文件 | 用途 |
|---|---|
| `SKILL.md` | 完整流程、隔离环境搭建、异常分级与实战案例 |
| `scripts/` | 桌面自动化、隔离环境、日志分析、IL 检查与补丁、存档清理等脚本 |

### 核心机制

- **符号链接隔离环境**：程序体共享，`saves/` `settings/` `PluginData/` `Logs/` 使用独立副本，真实存档零风险
- **纯 Python 桌面自动化**：`ctypes` + GDI 实现截图、窗口枚举、前置、点击、按键与 `WM_CLOSE` 优雅退出，零第三方依赖
- **异常采集与归因**：按 A 类规则分阶段采集 `KSP.log` 异常，栈顶归因 + 频率判致命 + 严重度排序
- **可逆修复**：EXCD 白名单降噪、失效 SCENARIO 节点二进制级清理、配合 mod 修复技能做 DLL 决策

### 使用方法与依赖

将本目录复制到所用 AI Agent 的技能目录后，按 `SKILL.md` 中的说明执行自动启动、隔离回归与异常采集。

依赖：Windows + Python 3.x（仅标准库 `ctypes` / GDI，无 pywin32 / pyautogui 依赖）；KSP 游戏本体。

### 与其他模块的分工

- 本模块负责「动态跑起来 + 自动采集异常 + 隔离环境 + GUI 自动化」
- 具体 mod 的根因修复（DLL / 重装 / cfg 补丁）见 `ksp-bug-repair`
- 汉化相关改动见 `ksp-mod-localization`

---

## English

Turns "launch → load save → run → exit → inspect exceptions" into a repeatable, measurable regression workflow with zero risk to real saves.

### Folder Structure

| File | Purpose |
|---|---|
| `SKILL.md` | Full workflow, isolated environment setup, exception triage, and field cases |
| `scripts/` | Desktop automation, isolation, log analysis, IL inspection/patching, and save cleanup scripts |

### Key Mechanisms

- **Symlink-isolated environment**: shares game binaries while isolating saves, settings, PluginData, and Logs via symlinks
- **Pure-Python desktop automation**: screenshots, window enumeration, focus, clicks, keystrokes, and graceful `WM_CLOSE` exit via `ctypes` + GDI, with no third-party packages
- **Exception collection & triage**: collects `KSP.log` exceptions by stage, attributes them to stack tops, scores by frequency, and ranks by severity
- **Reversible fixes**: EXCD whitelist filtering, binary-level cleanup of stale SCENARIO nodes, and DLL decisions coordinated with the bug repair module

### Usage & Requirements

Copy this folder into your AI agent's skills directory, then follow `SKILL.md` to run automated launch, isolated regression, and exception collection.

Requires Windows + Python 3.x (standard library `ctypes` / GDI only; no pywin32 or pyautogui) and a KSP installation.

### Relation to Other Modules

- This module handles dynamic execution, automated exception collection, isolation, and GUI automation
- For root-cause mod fixes (DLL, reinstall, cfg patches), see `ksp-bug-repair`
- For localization changes, see `ksp-mod-localization`
