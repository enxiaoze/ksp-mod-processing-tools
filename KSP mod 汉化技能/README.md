# KSP Mod 汉化技能（分享包）

> 一站式 KSP（坎巴拉太空计划）Mod 汉化技能：cfg 文本汉化 + 纯插件 DLL 字符串汉化 + KSP 官方 Localization 节点汉化，并内置「翻译记忆 / 汉化对照表」保障跨 Mod 翻译一致性。

本包可直接拷贝到 WorkBuddy 的技能目录使用，所有脚本**自定位、无硬编码路径**，开箱即用。

---

## 一、目录结构

```
KSP-Mod-汉化技能-分享包/
├── SKILL.md                # 技能定义（完整说明、路线、坑点复盘）——技能的"大脑"
├── _user_meta.json         # 技能元数据（来源/版本标记）
├── glossary.json           # 主翻译记忆（跨 Mod 复用，7000+ 条 en→zh）
├── 汉化对照表.html         # 由 glossary 生成的审阅对照表（深色主题，可重生成）
├── _PACKAGE_MANIFEST.txt   # 本包文件清单（自动生成）
├── README.md               # 本使用说明
├── data/                   # 种子翻译源（11 个 Mod 的 en→zh 字典）+ 术语覆盖
│   ├── cfg_translations.json   # CFG 路线 A1 对照表源（400+ 条，来源标 CFG）
│   ├── kk_translations.json    # KerbalKonstructs
│   ├── ksts_translations.json  # KSTS
│   ├── tca_*.json             # ThrottleControlledAvionics（主/DLL/UI/科技树）
│   ├── psi_translations.json  # PsiWedge（Localization 节点）
│   ├── scansat_translations.json / vaborganizer_translations.json ...
│   └── *.translate.py / *.cs  # 部分 Mod 的重建脚本（从 .bak 恢复英中映射）
└── scripts/                # 全部可执行脚本与工具
    ├── kk_localize.py          # 路线 A：cfg 文本抽取/翻译/写回
    ├── extract_cfg_fields.py   # 路线 A1：全字段抽取
    ├── cfg_translate.py        # 路线 A1：机器初译（内置策展字典）
    ├── apply_cfg.py / apply_cfg_trans.py  # 路线 A1：精确写回引擎
    ├── scan_coverage_v2.py     # 全量普查 GameData 硬编码英文
    ├── psi_extract.py / psi_translate.py / merge_psi.py  # 路线 A2：Localization 节点
    ├── apply_dll_patch.py      # 路线 B（推荐）：健壮 DLL 补丁器（内置 B5 反射键保护）
    ├── hanhua_dll.py           # DLL 一体化工具（含 guiName custom-attribute）
    ├── parse_us_heap.py        # 纯 Python 的 .NET #US 堆解析器（提取/校验）
    ├── enum_ldstr(.exe) / enum_attrs(.exe) / enum_ctx(.exe)  # dnlib 枚举器（ldstr / guiName）
    ├── patch_gui2(.exe/.cs)    # 综合补丁（ldstr + guiName）
    ├── build_glossary.py       # 合并种子数据 → 重生成 汉化对照表.html + glossary.json
    ├── reconstruct_aa.py / reconstruct_kk.py  # 从备份重建英中映射
    ├── check_braces_all.py / check_syntax.py / final_gate.py  # 三道质量闸
    ├── verify_tinygrox.py / verify_mods.py   # 覆盖判定与全量校验
    └── dnlib.dll               # dnlib 4.4.0 库（DLL 路线依赖，已随附，无需联网）
```

---

## 二、依赖环境

| 依赖 | 用途 | 备注 |
|------|------|------|
| **Python 3.x** | 运行全部 `.py` 脚本 | 推荐 3.10+；脚本为标准库 + 无第三方依赖 |
| **.NET Framework 4.x** | DLL 路线编译补丁程序（`csc.exe`） | Windows 自带：`C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe` |
| **dnlib.dll** | 解析/改写 .NET 程序集 | **已随附在 `scripts/dnlib.dll`**，无需下载 |
| **KSP 游戏本体** | 汉化目标为 `GameData/` 下的 Mod | 游戏内语言需设为 `zh-cn` 才显示 A2 路线文本 |

> 注：cfg 路线（A / A1）仅需 Python，零外部依赖。DLL 路线（B）需要 .NET 的 `csc.exe`（Windows 自带）。

---

## 三、安装方法

把整个 `KSP-Mod-汉化技能-分享包` 文件夹复制到 WorkBuddy 的**用户级技能目录**即生效：

```
Windows:  C:\Users\<你的用户名>\.workbuddy\skills\KSP-Mod-汉化技能-分享包
macOS/Linux: ~/.workbuddy/skills/KSP-Mod-汉化技能-分享包
```

重启 WorkBuddy 后，对话中输入「/ksp-mod-han-hua」或「汉化某 Mod」即可调用。
（技能名以 `SKILL.md` 的 `name` 字段为准；如需改短名，编辑 `SKILL.md` 顶部 frontmatter。）

---

## 四、三条路线：先扫描再选路

```bash
# 步骤 0：扫描 Mod 结构，判断走哪条路线
grep -rn -E "^\s*(title|buttonText|description)\s*=" --include="*.cfg" <Mod目录>   # 有可译字段 → A
find <Mod目录> -name "Localization.cfg"                                            # 有 Localization 节点 → A2
find <Mod目录> -name "*.dll" -exec strings {} \; | grep -iE "autoLOC|Localization" # 无本地化支持 → B
```

| 路线 | 适用 | 文本载体 | 主工具 |
|------|------|---------|--------|
| **A / A1** | cfg 含明文英文显示字段 | `title`/`description`/`buttonText`/`displayName`/`guiName`… | `kk_localize.py` / `extract_cfg_fields.py` + `apply_cfg*.py` |
| **A2** | Mod 自带 `Localization.cfg`（官方本地化） | `en-us` 块定义的 `#LOC_xxx` | `psi_extract.py` + `psi_translate.py` + `merge_psi.py` |
| **B** | 纯插件 Mod，文字硬编码在 DLL | `ldstr` / `CustomAttribute guiName` | `apply_dll_patch.py` + `parse_us_heap.py` |

> **判定 A1 vs A2**：有 `Localization/` 文件夹 → 走 A2（`#LOC_*` 占位，真实文本在 zh-cn 块）；无 Localization 且字段值是明文英文 → 走 A1。

---

## 五、核心命令速查

### 路线 A / A1（cfg 汉化）
```bash
python <技能>/scripts/kk_localize.py extract <Mod目录>     # 抽取 title/buttonText/description 到 TXT
# 人工/机器翻译后写回：
python <技能>/scripts/kk_localize.py writeback <Mod目录>    # 自动 .bak 备份 + 校验
# 全字段自动化（A1）：
python <技能>/scripts/extract_cfg_fields.py                # → cfg_fields.json
python <技能>/scripts/cfg_translate.py                     # → cfg_trans_map.json（内置策展字典）
python <技能>/scripts/apply_cfg.py                          # 写回（DRY=1 可先空跑）
python <技能>/scripts/check_braces_all.py                  # 三道闸之一：花括号平衡
python <技能>/scripts/check_syntax.py                      # 三道闸之二：语法
python <技能>/scripts/final_gate.py                        # 三道闸之三：终检
```

### 路线 A2（Localization 节点）
```bash
python <技能>/scripts/psi_extract.py <Localization.cfg>            # 提取 en-us 键 + 校验引用
python <技能>/scripts/psi_translate.py <Localization.cfg>          # 生成 zh-cn 块 + 对照表 HTML
python <技能>/scripts/merge_psi.py <Localization.cfg>              # 幂等插入 zh-cn 块（先 .bak）
```

### 路线 B（DLL 汉化）
```bash
# 1. 提取待译串（纯 Python，无需 dnlib）
python <技能>/scripts/parse_us_heap.py <某.dll>
# 2. 生成 {英文:中文} 字典（JSON），用 apply_dll_patch.py 打补丁（内置 B5 反射键保护 + 沙箱安全写回）
python <技能>/scripts/apply_dll_patch.py <真实DLL路径> <翻译字典.json>
# 3. 校验（读真实磁盘，不信子进程自报）
python <技能>/scripts/parse_us_heap.py <真实DLL路径>
```
> PAW 控件标签（guiName）不在 #US 堆，用 `scripts/hanhua_dll.py patch` 或 `patch_gui2.exe` 处理。

### 翻译记忆 / 对照表
```bash
python <技能>/scripts/build_glossary.py --out <工作目录>   # 重生成 glossary.json + 汉化对照表.html
```

---

## 六、关键注意事项（必读，避免踩坑）

1. **只译显示文本，键名/标识符一律不译**：`name`/`author`/`manufacturer`/`ResourceName` 等，以及 `ldstr` 中与程序集内部 `Type/Field/Method` 名相同的串（B5 反射键保护已内置在 `apply_dll_patch.py`）。误译反射键会导致 `NullReferenceException`、模块失效。
2. **DLL 补丁沙箱虚拟化陷阱（致命）**：本环境对 `csc` 子进程写入 `GameData/` 做了虚拟化、不落盘。**直接用 `apply_dll_patch.py`**（它用 Python 拷真实 DLL 到工作区 → csc 经 stdout 输出补丁字节 → Python 写回真实文件），不要自己写 `module.Write(filePath)`。
3. **编码判定**：#US 堆是 **UTF-16LE**，校验中文用 `cn.encode('utf-16-le') in data`，**不要用 UTF-8 字节**（会恒得 0 假阴性）。cfg 一律 UTF-8（无 BOM），保留原行尾（CRLF/LF）。
4. **备份绝不能留在 GameData 树**：KSP 的 AssemblyLoader / ModuleManager 连 `.X.bak` 点前缀目录都会扫描 → 同名程序集重复加载（`ArgumentException: same key`）。备份挪出 GameData；单文件可改 `.dll.disabled` / `.cfg.off`。
5. **MM patch 前缀陷阱**：`Patches/`、`*_MM.cfg` 里字段写作 `@title =` / `%description =`，扫描/写回正则必须写成 `^(\s*)([@%]?)(field)\s*=`，否则整块静默漏译。
6. **`$...$` 变量引用不译**：MM patch 里的 `$/IspASL$` 是变量/键路径，不是显示文本；混在显示文本里时只译文本部分。
7. **A2 路线需游戏语言 = zh-cn**：且**完全重启游戏**（KSP 启动时一次性加载本地化）。VABOrganizer 类会直接读 en-us 块，需把 en-us 块值也改中文。
8. **首次启动是全量重载**：批量改 cfg 后 ModuleManager 缓存失效，100+ Mod 下首启 20~30 分钟，加载屏后半段可能数分钟不刷日志（假死不是崩溃），别杀进程——看 `KSP.log` 是否在增长。

---

## 七、更新翻译记忆（沉淀复用）

汉化新 Mod 后，把产物并入 `data/`（仅追加，不覆盖），重跑 `build_glossary.py`：
- cfg 路线：`cfg_trans_map.json` 新增对并入 `data/cfg_translations.json`
- DLL 路线：`translations.json` 放入 `data/`
- A2 路线：`merge_psi.py` 会自动导出 `psi_translations.json` 到 `data/`

重复执行 `build_glossary.py --data <目录>` → 合并去重、检测冲突、刷新 `glossary.json` 与 `汉化对照表.html`，直至 `conflicts == 0`。

---

更多深度坑点、排错复盘、术语对照表，见 `SKILL.md`（技能完整定义）。
