# KSP 自启动与运行监控修复 / KSP Auto-Launch & Run Monitoring

把「启动游戏 → 加载存档 → 跑一遍 → 退出 → 看有没有异常」变成可重复、可量化、对真实存档零风险的自动化回归流程。
Turns "launch → load save → run → exit → inspect exceptions" into a repeatable, measurable regression workflow with zero risk to real saves.

## 目录结构 / Folder Structure

| 文件 / File | 说明 / Description |
|---|---|
| `SKILL.md` | 完整流程、隔离环境搭建、异常分级与实战案例 / Full workflow, isolated environment setup, exception triage, and field cases |
| `scripts/` | 桌面自动化、隔离环境、日志分析、IL 检查与补丁、存档清理等脚本 / Desktop automation, isolation, log analysis, IL inspection/patching, and save cleanup scripts |

## 核心机制 / Key Mechanisms

- **符号链接隔离环境 / Symlink-isolated environment**：程序体共享，`saves/` `settings/` `PluginData/` `Logs/` 使用独立副本，真实存档零风险 / Shares game binaries while isolating saves, settings, PluginData, and Logs via symlinks
- **纯 Python 桌面自动化 / Pure-Python desktop automation**：`ctypes` + GDI 实现截图、窗口枚举、前置、点击、按键与 `WM_CLOSE` 优雅退出，零第三方依赖 / Screenshots, window enumeration, focus, clicks, keystrokes, and graceful `WM_CLOSE` exit with no third-party packages
- **异常采集与归因 / Exception collection & triage**：按 A 类规则分阶段采集 `KSP.log` 异常，栈顶归因 + 频率判致命 + 严重度排序 / Collects `KSP.log` exceptions by stage, attributes to stack tops, scores by frequency, and ranks by severity
- **可逆修复 / Reversible fixes**：EXCD 白名单降噪、失效 SCENARIO 节点二进制级清理、配合 mod 修复技能做 DLL 决策 / EXCD whitelist filtering, binary-level cleanup of stale SCENARIO nodes, and DLL decisions coordinated with the bug repair module

## 使用方法 / Usage

将本目录复制到所用 AI Agent 的技能目录后，按 `SKILL.md` 中的说明执行自动启动、隔离回归与异常采集。
Copy this folder into your AI agent's skills directory, then follow `SKILL.md` to run automated launch, isolated regression, and exception collection.

## 环境依赖 / Requirements

- Windows + Python 3.x（仅标准库 `ctypes` / GDI，无 pywin32 / pyautogui 依赖）/ Windows + Python 3.x (standard library `ctypes` / GDI only; no pywin32 or pyautogui)
- KSP 游戏本体 / KSP game installation

## 与其他模块的分工 / Relation to Other Modules

- 本模块负责「动态跑起来 + 自动采集异常 + 隔离环境 + GUI 自动化」/ Handles dynamic execution, automated exception collection, isolation, and GUI automation
- 具体 mod 的根因修复（DLL / 重装 / cfg 补丁）见 `ksp-bug-repair` / For root-cause mod fixes (DLL, reinstall, cfg patches), see `ksp-bug-repair`
- 汉化相关改动见 `KSP mod 汉化技能` / For localization changes, see `KSP mod 汉化技能`
