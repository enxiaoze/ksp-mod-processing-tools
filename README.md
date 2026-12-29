# KSP Mod 处理工具集

《坎巴拉太空计划》（KSP）Mod 汉化与 Bug 修复相关的工具与技能包，包含完整脚本、翻译词表与辅助工具。

## 包含技能

| 目录 | 用途 |
|---|---|
| `KSP mod 汉化技能` | KSP Mod 汉化一站式技能：cfg 文本汉化（Localization 节点 / MM patch）、纯插件 DLL 字符串汉化（dnlib）、翻译记忆与汉化对照表，含完整脚本与词表 |
| `ksp-bug-repair` | KSP 闪退、mod 崩溃、缺 DLL、KSP.log / ed.log 报错、卡死冻结的诊断与修复技能，含源码级根因修复与全面体检流程 |
| `ksp-mod-inventory` | KSP Mod 清单/盘点技能 |
| `ksp自启动监控修复技能` | KSP 自动启动与运行监控修复技能 |

## 使用方法

将所需技能目录复制到所用 AI Agent 的技能目录（保留 `SKILL.md` 及配套的 `scripts/`、`data/` 等目录），按各技能 `SKILL.md` 中的说明调用即可；部分 Agent 需要刷新技能列表或重启会话后生效。

本仓库的脚本均不依赖特定平台，按 `README.md` 与各技能 `SKILL.md` 中的依赖环境准备 Python / .NET 即可运行。

## 整理说明

- 原 `ksp-mod-han-hua` 与 `KSP mod 汉化技能` 的 `SKILL.md` 完全一致（重复副本），已去重仅保留后者；其独有的 `.bak_*`、`.pyc` 等临时/备份文件未收录。
- 过期的 `ksp-cfg-localization.stale_20260816` 备份目录未收录。
- 上传前已扫描，未包含 API key、密码、访问令牌或个人本机绝对路径。
