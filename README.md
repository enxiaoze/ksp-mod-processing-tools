# KSP WorkBuddy 技能集

《坎巴拉太空计划》（KSP）Mod 汉化与 Bug 修复相关的 WorkBuddy 自建技能，包含完整脚本、翻译词表与辅助工具。

## 包含技能

| 目录 | 用途 |
|---|---|
| `KSP mod 汉化技能` | KSP Mod 汉化一站式技能：cfg 文本汉化（Localization 节点 / MM patch）、纯插件 DLL 字符串汉化（dnlib）、翻译记忆与汉化对照表，含完整脚本与词表 |
| `ksp-bug-repair` | KSP 闪退、mod 崩溃、缺 DLL、KSP.log / ed.log 报错、卡死冻结的诊断与修复技能，含源码级根因修复与全面体检流程 |
| `ksp-mod-inventory` | KSP Mod 清单/盘点技能 |
| `ksp自启动监控修复技能` | KSP 自动启动与运行监控修复技能 |

## 安装方法

将本仓库中的技能目录复制到 WorkBuddy 用户级技能目录即可：

```bash
cp -R <repo>/* ~/.workbuddy/skills/
```

复制后重启会话或刷新技能列表即可生效。

## 整理说明

- 原 `ksp-mod-han-hua` 与 `KSP mod 汉化技能` 的 `SKILL.md` 完全一致（重复副本），已去重仅保留后者；其独有的 `.bak_*`、`.pyc` 等临时/备份文件未收录。
- 过期的 `ksp-cfg-localization.stale_20260816` 备份目录未收录。
- 上传前已扫描，未包含 API key、密码、访问令牌或个人本机绝对路径。
