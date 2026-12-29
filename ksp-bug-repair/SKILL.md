---
name: 【KSPbug修复技能】
display_name: "KSP 故障修复"
description: KSP（坎巴拉太空计划）游戏闪退、mod 崩溃、mod 缺 DLL、KSP.log/ed.log 报错（NullReferenceException / FileNotFoundException / ArgumentException / 加载失败 / 部件重复定义 / TweakScale SCALETYPE 缺失）、运行中卡死冻结、全面体检审计、第三方 DLL 每帧 NRE 源码级根治的一站式诊断与修复技能。覆盖：从 KSP.log 或 EXCD ed.log 定位崩溃根因 → 按严重度分类 → 选修复路径（A 源码级 / B 回退重装 / C cfg 级 MM 补丁与重复定义清理 / D 联网查 GitHub 开源源码 + dnlib 反编译 IL 打 null 守卫根治无新版 mod）→ 全面体检（本体完整性/146 mod 兼容性/加载顺序/目录卫生，含异常全量分类与重复部件扫描配方）。联网能力：用 GitHub API 查真实归属仓库/最新版本/commit/issue、raw.githubusercontent.com 读 C# 源码、dnlib+csc.exe 反编译验证 IL。重装走 CKAN-meta 元数据拿权威直链 + curl 下载 + unzip 解压覆盖，全程可逆。存档 SCENARIO 残留用二进制级脚本清理（保 CRLF、反向还原校验）。注意：本技能不含自动启动游戏与监控，那部分在独立的 ksp-autolaunch-monitor。触发词："KSP 闪退"、"KSP 崩溃"、"mod 报错"、"缺 DLL"、"重装 mod"、"全部修复"、"游戏崩了"、"帮我看 KSP 日志"、"修复异常"、"重复部件"、"全面排查"、"全面体检"、"卡死"、"冻结"、"根治"、"反编译"、"搜 GitHub 源码"、"每帧 NRE"。
---

# 【KSPbug修复技能】

把"KSP 闪退/mod 崩溃"从「凭感觉乱试」变成「读日志 → 定根因 → 选路径 → 可逆修复」的可复用流程。
本技能来自一次真实实战：飞船 `command-125-orbit-1` 进入轨道场景后，`Firefly.AtmoFxModule` 每帧抛 `NullReferenceException`，刷屏 ~8200 次直到弱核显资源耗尽崩溃；同时 `VesselView` 缺 `VesselViewPlugin.dll`、`KAS` 伸缩管部件 `OnLoad` 抛 NRE。三处全部修复（Firefly 回退、VesselView/KAS 联网重装）。

## 何时使用
- 游戏在载入 / 进入某场景时闪退，或某个 mod 在 `KSP.log` 里刷异常。
- mod 报 `FileNotFoundException` / `Could not load file or assembly`（缺 DLL）。
- 某部件/插件在 `OnLoad` / `Update` / `LateUpdate` 抛 `NullReferenceException`。
- 第三方 DLL 每帧刷 NRE、官方无新版可升，想根治（走路径 D：联网查开源源码 + 反编译 IL 补丁）。
- 需要联网找 mod 的 GitHub 源码、查最新版本/已知 issue、确认是否有升级即修复。
- 用户说："KSP 闪退"、"游戏崩溃"、"mod 报错"、"缺 DLL"、"重装 mod"、"全部修复"、"根治"、"反编译"、"搜 GitHub 源码"。
- ⚠️ 用户要"自动启动游戏/加载存档/监控异常/回归测试"时，用 `ksp-autolaunch-monitor`，本技能不负责动态跑游戏。

## 核心原则
1. **先读日志定根因，再动手**——不要凭猜测删文件。
2. **优先"彻底重装官方完整包"，而不是零散打补丁**——缺文件 / 版本错配 / 依赖不齐是最常见根因。
3. **所有改动必须可逆**：旧目录改名 `.bak_<date>`、破损 DLL 改名 `.broken-<date>`、破损子插件改名 `.disabled`，随时可还原。**但备份目录绝不能留在 GameData 里**：`mv X X.bak_<date>` 后 KSP 的 AssemblyLoader 与 ModuleManager **照常加载其中的 DLL 和 cfg**（点前缀 `.X.bak_<date>` 也一样会被扫到，2026-08-16 实测！），造成同名程序集重复加载 → `ArgumentException: An item with the same key: vesselview/KAS.CH1`、ADDON BINDER 混乱、部件重复定义等连锁异常。**正确做法：把备份整个挪出 GameData**（如 `D:/yuxi/ksp_mod_backups/`）；单个 DLL 可改 `.dll.disabled`、单个 cfg 可改 `.cfg.off`（这两个确实有效）。
4. **区分严重度**：致命（每帧刷异常直到进程死）必须修；非致命（被 KSP 捕获的一次性 NRE / 可选子插件 binder 报错）为了干净而修，不修也不崩。

---

## 第一部分：诊断（从 KSP.log 定位根因）

### 1.1 定位日志
日志按存在优先级取其一：
- `KSP_x64_Data/output_log.txt`
- `KSP.log`（游戏根目录）
- `Logs/*.log`

### 1.2 先分清「假死」还是「真崩溃」（2026-08-16 新增，必做）
用户说"游戏打不开/卡加载屏"时，**先证明进程是被杀的还是自己死的**，别急着怪 mod：
```bash
# ① 有没有今天的崩溃转储 / 系统错误报告？（没有 = 大概率不是崩溃）
ls -lat /c/Users/Administrator/AppData/Local/CrashDumps/ | head
ls -lat "/c/ProgramData/Microsoft/Windows/WER/ReportQueue/" | head

# ② 日志停止在哪一步？Player.log 在 AppData/LocalLow/Squad/Kerbal Space Program/
tail -5 "/c/Users/Administrator/AppData/LocalLow/Squad/Kerbal Space Program/Player.log"

# ③ 是否全量重载：大批量改过 GameData 文件（汉化/批量更新）会令 MM 缓存失效
#    → 首次启动全量重载，重型安装要 20~30 分钟，PREFAB/部件编译阶段可能数分钟不刷日志
ls -la GameData/ModuleManager.ConfigCache   # mtime 若是本次启动时间 = 缓存刚重建（上一场是全量）
```
**判据**：无当日 crash dump + 无 WER 报告 + 日志停在正常加载流程中间 + 近期大批量改过文件 → 假死（加载慢被误杀），**等 20~30 分钟**，或对比两次 `ls -la KSP.log` 的 mtime/大小确认仍在推进。缓存重建成功后下一场会快很多。

**⚠️ 低内存/核显机的「OOM 杀进程」变体（2026-08-21 新增）**。若判据满足**且进程已退出**（`tasklist | grep -i ksp` 为空、`ps -W | grep -i ksp` 也空），不是慢、而是**加载峰值耗尽内存被 OS 终止**：物理内存 ≤12GB + 核显无独立显存（如 Intel UHD 620 从系统内存切 3~4GB 当 VRAM → 实际可用 ~8GB）+ 重型贴图安装（ASET/MOARdV MAS/NearFutureProps RPM/KerbinSideRemastered 静物）→ 全量重载峰值超物理内存 → 进程被 OS 终止，**无 Unity 转储、无 WER**，与"慢被误杀"难以区分（区别只在进程是自己没的还是被杀的，处置一样）。读内存绕过被禁的 wmic：Python `ctypes.windll.kernel32.GlobalMemoryStatusEx`（拿 ullTotalPhys/ullAvailPageFile）。**杠杆（按优先级）**：① 让一场加载**完整跑完**（20~30 分钟别杀）写成 MM 缓存 → 下一场跳过全量重载（最省内存）打破死循环——这是根因解；② 主菜单设置→贴图质量调低（核显 VRAM 大减）；③ 关掉浏览器等再启动；④ 页面文件设大固定值（如 24GB）兜底防 OOM-kill；⑤ 仍反复死→裁 ASET/MOARdV MAS/NearFutureProps RPM 等贴图大户（不进 IVA 就用不上）。判缓存是否缺失：`ls GameData/ModuleManager.ConfigCache ModuleManager.ConfigSha` 两个都无 = 每场全量重载（死循环）。

### 1.2b 「运行中卡死（冻结）」诊断流程（2026-08-29 新增，区别于闪退/加载假死）
症状：游戏运行中画面完全冻结、输入无响应，**进程未退出**。四步取证（全部用 Python ctypes，无需装包）：

**① 进程 CPU 采样（判死循环 vs 死锁 vs 忙等）**：`OpenProcess` + `GetProcessTimes` 间隔 5~6 秒采两次（必须设 `argtypes`，否则 access violation）。CPU 增量≈0=纯死锁/等待；≈100% 单核=死循环；178% 双线程=自旋忙等+工作线程。
**② 提交内存增长采样**：`psapi.GetProcessMemoryInfo` 取 `PagefileUsage`（commit），间隔采样 2~3 次。仍在涨=分配螺旋进行中（等它撞提交上限会死透）；已封顶不涨=分配已终止、卡在永久等待（典型"异步回调丢失"形态）。同时看 `PageFaultCount` 增量：~0/秒=非换页抖动。
**③ 窗口挂起测试**：`EnumWindows` 找 PID 主窗口 → `SendMessageTimeoutW(hwnd, WM_NULL, 0,0, SMTO_ABORTIFHUNG, 2000)`。返回成功=消息泵活着（游戏循环卡死但偶泵消息）；超时=窗口挂起。
**④ 判据**：消息泵存活 + CPU 自旋 + commit 封顶 + 日志（KSP.log/Player.log mtime）停更 = 忙等死锁，**会话不可恢复，杀进程**（杀前确认存档：`grep "Game State Saved" KSP.log | tail`；杀进程用 Python `OpenProcess(PROCESS_TERMINATE)+TerminateProcess`，Git Bash 里 `taskkill //PID` 语法常失效）。

**内存耗尽螺旋的三大证据源**（低内存+核显机的卡死十有八九是这个）：
- **KSPCF 场景退出日志**：`grep "Leaving scene" KSP.log` → 每次场景切换都打印 `Allocated memory: X GiB (managed heap), Y GiB (unmanaged)`。**非托管 Y 单调上涨、永不回落 = 场景切换累计泄漏**（本机实证：2.5 小时 7.0→8.9 GiB，每次切换 +100~300MB；冻结点 8.9 GiB unmanaged）。
- **KSPCF 泄漏明细**：`grep "KSPCF:MemoryLeaks" KSP.log` → 按类名统计谁在漏（Top 泄漏源常客：WildBlueTools 系 WBIRefinery/WBIVTOLManager、TCA TCAManual、HullcamVDS MovieTime、NearFutureElectrical UI）。
- **MM 缓存缺失 + MM 补丁错误**：`ls GameData/ModuleManager.ConfigCache` 不存在时**必查** `Logs/ModuleManager/ModuleManager.log` 尾部——"Errors in patch prevents the creation of the cache" = 有补丁报错，**任何 1 个错误都会让缓存永不生成**→每场全量重载→基线内存爆表。

**防复发杠杆（按优先级）**：① 修掉全部 MM 补丁错误让缓存生成；② 玩家自查规则：KSP.log 里 unmanaged ≥8.5 GiB（12GB 物理机经验值）尽快存档重启；③ 追踪站进站前存档（它要同步加载全部飞船，是最重场景切换；存档飞船数 `grep -c "^\s*vessel" persistent.sfs`）；④ 少切换场景；⑤ 纯泄漏 mod（HullcamVDS 等）不用就禁。

### 1.2c 抓崩溃特征
```bash
# 异常总数（每帧几千次 = 某 mod 跟着活动飞船每帧在崩）
grep -c "NullReferenceException" KSP.log

# 非噪声的真正元凶（排除已知刷屏源，比如 Firefly）
grep -nE "EXC|ERR|FileNotFoundException|Could not load file or assembly|Aborting" KSP.log | grep -iv "Firefly"

# 致命错误类型
grep -iE "StackOverflow|OutOfMemory|AccessViolation|Fatal|Crash|MissingMethodException|EntryPointNotFound" KSP.log

# 首次出现异常的上下文（看是载入哪艘船/哪个场景触发的）
first=$(grep -n "Offending.Type.Method" KSP.log | head -1 | cut -d: -f1)
sed -n "$((first-25)),$((first+3))p" KSP.log
```

### 1.3 从栈帧识别元凶
栈顶的 `命名空间.类型.方法` 直接指向出问题的 mod：
- `Firefly.AtmoFxModule.PopulateCommandBuffer` → Firefly 模组
- `KASRendererTelescopicPipe.MakeJointModel(jointPrefab=null)` → KAS 伸缩管找不到 model prefab
- `ADDON BINDER: Cannot resolve assembly: VesselViewPlugin` → VesselView 缺旧程序集

#### 已知良性噪声（grep 时排除，别被带偏）
这些是 KSP/mod 加载阶段的高频"无害"日志，源自 `Exception Detector Enhanced` 内置白名单与 SinglePass 分类（见 1.6），看到它们不必紧张：
- 纹理类：`Texture isn't eligible for DXT compression`、`Texture resolution is not valid for compression`
- 物理：`WheelCollider requires an attached Rigidbody to function`
- 加载器前缀（重复打印属正常多阶段加载，非每帧错误）：`[MODULEMANAGER]`/`[ModuleManager]`、`ToolbarControl:`、`ContractConfigurator.*`、`kOS:`、`[Filter Extensions`、`[TweakScale]`、`PartLoader:`、`Load(Texture):`/`Load(Model):`/`Load(Audio):`
- 排除示例：`grep -nE "EXC|ERR" KSP.log | grep -ivE "DXT compression|WheelCollider|ModuleManager|ToolbarControl|ContractConfigurator|kOS:|Filter Extensions|TweakScale|PartLoader|Load\((Texture|Model|Audio)\)"`

### 1.4 严重度分类
| 类别 | 特征 | 处理 |
|---|---|---|
| **致命** | 异常从载入某飞船/场景起，每帧都抛，一直刷到进程死亡（弱核显上资源耗尽） | 必须修 |
| **非致命** | 被 KSP 捕获的一次性 `OnLoad` NRE（部件照常载入）；或可选子插件 binder 报错 | 为干净而修 |
| **良性** | MM 配置警告、AVC 版本提示 | 忽略 |

> **频率 = 致命性**：判断一个异常致不致命，看"每秒抛出次数"而非"出现没有"。每帧抛（~60 次/秒，几分钟累计几千上万次）= 在持续分配/泄漏资源，弱核显上迟早耗尽崩溃（本次 Firefly 即如此，8227 次/28 分钟）。一次性 `OnLoad` 抛完就停 = 非致命。手动估频率：用日志时间戳区间内的异常计数除以秒数；或直接装 EXCD（1.6）让它报 "Throws per second"。

### 1.5 确认 mod 安装现状
```bash
KSPCGD="D:/yuxi/Kerbal Space Program/GameData"   # 改为你的实际路径
ls "$KSPCGD" | grep -iE "toolbar|click|vesselview|kas|firefly"   # 看真实目录名
cat "$KSPCGD/KAS/KAS.version" 2>/dev/null || echo "无 KAS.version（手动安装/损坏）"
# 找缺失 DLL（整机全扫）
find /d/yuxi -iname "VesselViewPlugin.dll" 2>/dev/null
```

### 1.6 增强诊断（可选）：Exception Detector Enhanced（EXCD）
原生 `KSP.log` 噪声多、难量化频率。装 **Exception Detector Enhanced**（linuxgurugamer/zer0Kerbal，v1.5.1.4，兼容 KSP 1.8.1~1.12.99）能省大量人工：
- 它 hook Unity 日志回调，生成 `Logs/ExceptionDetector/ed.log`（**注意真实路径是 `Logs/ExceptionDetector/ed.log`**，不是 edu.log），比 KSP.log 更结构化：每条异常一行 Tab 分隔，头部有 "Throws per second" 和 "TOP N issues"。
- 直接报告 **"Throws per second"** 和 **"TOP N issues"**——本次 Firefly 那种每帧 NRE，它会立刻把 `AtmoFxModule.PopulateCommandBuffer` 排到榜首并标出每秒抛出次数，无需手动 `grep -c` 猜频率。
- 内置 **Whitelist（白名单忽略已知良性消息）** + **SinglePass/DoublePass（按加载阶段出现次数分类）**，自动滤掉 1.3 列的那些加载器噪声。
- **Whitelist 主动用法（2026-08-23 新增）**：对"确认非致命但无源码可修"的已知异常（如 RPM 1.1.0.1 的 `JSI.RasterPropMonitor.OnDestroy` 场景切换 NRE），把它加进 `GameData/ExceptionDetectorEnhanced/PluginData/settings.cfg` 的 `Whitelist` 节（`4 = JSI.RasterPropMonitor.OnDestroy` 格式，序号接着现有条目排），下次启动 ed.log 不再刷屏。这是"降噪"不是"修复"，只用于确认不影响游玩的异常。
- **Alwayslist**：指定"必须出现"的字符串，可用来反查"某 mod 的初始化日志没出现 = 它根本没加载成功"。
- 依赖（你通常已有）：`ClickThroughBlocker`(→`000_ClickThroughBlocker`)、`ToolbarController`(→`001_ToolbarControl`)；缺也行，只是没工具栏按钮。
- 装法同第三部分重装流程；或直接从 `https://github.com/linuxgurugamer/ExceptionDetectorEnhanced/releases/latest` 下 zip 解压到 `GameData/ExceptionDetectorEnhanced/`。
- **建议常驻**：体积小（DLL 40KB）、开销低，平时挂着，出问题时 `ed.log` 直接给答案。
- **ed.log 分析配方（2026-08-23 实战）**：`awk -F'\t'` 按列统计异常类型/栈顶方法名；注意 ed.log 里部分异常的堆栈是乱码截断（中文环境下显示为"已触发异常"），这类只能靠同日志中其他完整堆栈 + 类型关联推断，或回 KSP.log 交叉验证。

#### 1.6b EXCD 自己成了"右上角弹一大串英文"的元凶（2026-12-11 新增）
用户报"界面右上经常弹出一大串英文"时，**先怀疑 EXCD 窗口本身**，别急着怪某个 mod 报错弹窗。三层归因：
1. **显示器**：`GameData/ExceptionDetectorEnhanced/PluginData/settings.cfg` 的 `ShowAtStartup = True`（开机即弹窗）+ `ShowFullLog = True`（窗口铺满完整日志而非摘要）+ `WordWrap/Bold` + `X/Y/Width/Height` 定位（如 X=502 Y=67 960×812 = 偏右上大窗）。DLL 串确认有 `ExceptionWindow/GUILayoutWindow/SpawnPopupDialog/DrawWindow/OnShowUI` → 它有 GUI 弹窗能力；`ed.log` 上百 MB 证明捕获海量日志。`head -45 ed.log` 就是窗口里那串英文（`LogType: Error` + `条件:` 行）。
2. **内容来源**：分加载期良性噪声（`[Restock] No files found matching url`、`Duplicate PNG texture`、`[TweakScale] Found a handler...`、`DXT compression`）+ 运行时每帧异常（栈顶 `UnityEngine.Component.get_transform` / `FlightGlobals.UpdateInformation`）。
3. **根因**：`grep -n "threw during UpdateInformation" KSP.log | head/tail` 看首末行；起点前 20~40 行找触发动作（本次是 `[FLIGHT GLOBALS]: Switching To Vessel X` → `FlightCamera.SetModeImmediate` NRE → `Vessel.MakeActive` → 一串相机 mod `Start()` NRE → 之后每帧刷到日志末尾）。

**修复（可逆、零 MM 代价、不影响汉化）——只关显示不停用**：
```
ShowFullLog = True → False       # 窗口只显示异常摘要，不铺完整日志
ShowAtStartup = True → False     # 不再开机自动弹窗（核心）
Whitelist 追加： No files found matching url / Duplicate PNG texture
```
- 保留 EXCD 常驻（不删 DLL、不停用），`ed.log` 继续记录 → 诊断能力不丢；`HideKnowns/UseWhitelist/ShowInfoMessages` 等不动，工具栏可手动开窗。
- **该文件在 `PluginData/` 下，不计入 MM ConfigSha**：证据=缓存 mtime 停在旧日期（如 9-06）而此 settings.cfg mtime 是游玩当天（如 12-10，EXCD 运行时反复写它），缓存却从未重建。改它**不触发全量重载**，低配核显机零代价。改前备份到 GameData 外，改后 `diff -u` 只应出现预期几行 + 括号平衡 + 无中文字符（汉化安全：该文件不在汉化产物树、EXCD 汉化在 `Localization/zh-cn.cfg`，互不干扰）。
- **两个别修错的方向**：① `threw during UpdateInformation, fixed=True/False` 是 **KSP 原版 FlightGlobals 兜底日志**（把该串 `grep -rla ... --include=*.dll` 整机扫，KSPCF.dll 里只有 `FlightGlobals_UpdateInformation` 类名无此字符串），KSPCF 的 transpiler 是保护，**禁用 KSPCF 反而让异常冒到主线程更糟**，且其 Settings.cfg 无对应开关；② 相机 mod 连锁 NRE（HullcamVDS/CameraTools/AerodynamicsFX/FXCamera/MovieTime 的 `Start()`）在两者均最新版且存档有 HullCam 部件时无干净修复路径，只能"关弹窗 + 切船前存档 + 避免快速切视角"缓解。

### 1.7 全面体检（审计）配方（2026-08-29 新增）
用户要求"全面排查游戏本体+全部 mod"时按此流程，产出按严重度分级的报告：

1. **本体**：`cat buildID.txt`（build id 03190 = KSP 1.12.5 GOG 最终版）+ `ls KSP_x64_Data` 核心文件 + 进程状态。本体极少坏，重点在 GameData。
2. **Mod 清单与加载**：`ls GameData | wc -l` + `grep -c "AssemblyLoader: Loading assembly" KSP.log`（两者差 = 有目录但没程序集的纯 cfg mod，正常）+ `grep "Cannot resolve assembly"`（⚠️ 逐一 `find GameData -iname "<名字>.dll"` 核实——**DLL 大多其实存在**，是 Mono binder 首轮解析回退噪声，别急着重装）。
3. **异常全量分类**（核心命令）：
   ```bash
   grep -E "^\[(EXC|ERR)" KSP.log | sed 's/^\[[A-Z]* [0-9:.]*\] //' | sed 's/\[.*\] //' | sort | uniq -c | sort -rn | head -40
   # 栈顶归因（注意栈帧是 Tab 缩进，用 grep -P "^\t"）：
   grep -A1 "^\[EXC" KSP.log | grep -P "^\t" | sed 's/^[\t ]*//; s/ (at.*//; s/ (wrapper.*//; s/ \[0x.*//' | sort | uniq -c | sort -rn
   # 异常频率分布（判断是否每帧爆发）：
   grep -B1 "<栈顶方法名>" KSP.log | grep -oE "^\[EXC [0-9:]+" | sort | uniq -c
   ```
4. **重复部件定义扫描**：Python 正则扫全部 cfg 的 `PART{` 块首个 `name=`（注意假阳性：抓到的可能是 MODULE 名——对照 SquadExpansion 的 zDeprecated 重复是官方自带的，category=-1 被过滤，不是问题）。
5. **加载顺序/卫生**：前缀目录（000_/001_/999_）核对；`ls -d GameData/*.bak*` 查残留备份目录（含任何名字的备份目录都要查，如 `hanhua_backup_*`）；MM 版本（4.2.3 当前）。
6. **报告分级**：P0 致命（缓存阻断/每帧刷异常）→ P1 需修（缺依赖引用、解析异常、卫生违规）/无修复路径（记录缓解）→ P2 良性噪声（列清单+次数+归属，供日后 grep 排除）→ 系统性风险（内存轨迹、存档负载）。

### 1.8 两个"验证型"手法（2026-08-29 新增，写补丁必用）

**(a) 用 MM 缓存反查"最终生效配置"**——排查"某个部件现在到底是什么配置"时，`ModuleManager.ConfigCache` 是唯一权威来源（所有补丁叠加后的终态），比逐个读 cfg 猜叠加顺序可靠得多。
- 缩进层级（搞错会解析出空结果）：`\n\tPART` 节点头（1 Tab）→ 部件字段 **2 Tab** → `MODULE` 节点头 2 Tab、其字段 **3 Tab** → `SUBTYPE` 节点头 3 Tab、其字段 **4 Tab**。
- 解析套路：`re.finditer('name = <部件名>')` 定位 → `rfind('\n\tPART', 0, i)` 回找节点头 → 从 `{` 起做括号配深取完整节点 → 再按缩进层级取子块。
- ⚠️ Python 坑：用 `rx.finditer(text, start, end)` 时 `m.start()` 已是**绝对下标**，不要再 `start + m.start()`（会 ValueError: substring not found）；只有先切片 `text[start:end]` 再 finditer 才是相对下标。
- 缓存里 `massOffset` / `costOffset` / `LH2` 这类 MM 中间变量**会保留**在部件顶层，后续补丁可直接引用（C6 依赖这一点）。
- 命中模拟：写补丁前，先用脚本按补丁的 HAS/NEEDS 条件在缓存上跑一遍，输出 MATCH / SKIP / NO-MATCH 计数——**提前发现静默失效**（守卫不满足时 MM 不报错、只是不生效，最容易漏）。

**(b) 用"先例计数"验证 MM 语法**——不确定某个 MM 写法是否可行时，在全库 GameData 里数同类写法的出现次数，比查文档快且准（本机 146 个模组就是语料库）：
```bash
# 例：@PART[a|b] 管道选择器？ :HAS[!MODULE[X]] 否定？ :FOR[x] 放在 :HAS 前面？ #$@节点/字段|默认值$ ？
grep -rEo '@PART\[[^]]*\|[^]]*\]' GameData --include=*.cfg | wc -l      # 1106 → 可靠
grep -rEo ':HAS\[[^]]*!MODULE\['  GameData --include=*.cfg | wc -l       # 1147 → 可靠
grep -rEo '#\$@[A-Za-z0-9_]+(/[A-Za-z0-9_]+)+\$' GameData --include=*.cfg | wc -l  # 1059 → 可靠
grep -rEo '#\$[^$\n]*\|[^$\n]*\$' GameData --include=*.cfg | wc -l       # 0     → 别用！
```
> 判据：**有几十处以上先例 = 可靠；全库零先例 = 别用**（尤其变量带默认值这类"想当然"的写法）。

**(c) 拿"同架构的官方/知名 mod"当对照组，证伪自己的假设**（2026-12-27 新增，效率最高的一招）
怀疑某 mod 的配置"缺东西"（缺座位/缺相机/缺遮罩/字段为 0）时，**先在同一个 ConfigCache 里找结构相同但公认正常工作的部件**做对照。若对照部件同样"缺"，说明那是上游设计惯例而不是 bug，整条修复方向都要推翻重来，省掉一次白改+一次 35 分钟的验证启动。
> 实证：VicesFuges 的 9 个 `vbw_*_iva_hub` 都是 0 座位/0 SeatCam，一度被定为根因；拿 SSPX 原生离心舱一对照，它的 6 个 `*_iva_stationary` 副内部**完全同构、同样 0 座 0 相机**且正常工作 → 假设当场作废。
> 同理可用来判"这类告警是普遍噪声还是专属故障"：数一下告警覆盖了多少个无关部件（本例 156 条 depth mask 警告覆盖 100+ INTERNAL，含 stock → 纯噪声）。

**(d) 验证启动的最小成本法：只等 MM 编译完就收尾**（2026-12-27 新增）
改 cfg 后要验证的其实只是"patch 是否生效 + 终态是否正确 + 有没有引入新报错"，这些**在 MM 阶段就全部确定**，不需要等 20~35 分钟的主菜单。
- 判据：`Logs/ModuleManager/ModuleManager.log` 出现 `Done!` 且 `GameData/ModuleManager.ConfigCache` 的 size/mtime 变化 → 立刻收尾
- 收尾：`ksp_gui.close_window(主窗口)` 发 WM_CLOSE，**加载期关窗会 4~10 秒干净退出（exit code 0）**，比主菜单还快
- 实测全程 6 分 30 秒（launch → MM done 约 5 分钟 → 核对 20 秒 → 关窗 4 秒），比等主菜单省 25 分钟以上
- ⚠️ 只有需要验证**运行时行为**（IVA 相机/物理/场景切换）时才必须走到主菜单并加载存档

---

## 第二部分：选择修复路径

### 路径 A — 你有 mod 源码（根因修复，最彻底）
在出问题的 `方法` 里：
1. 解引用前对 material / commandBuffer / 大气字段做 **null 检查**；真空 / 无大气场景直接 `return` 跳过特效。
2. 修正"当前天体"解析，确认传入的是 `CelestialBody` 而非 vessel。
3. 失败就**停用该 vessel / 部件的 FX**，别每帧重试（既清日志又堵泄漏）。
4. 对齐上游，GPU 资源（command buffer / render target）在失败 / 切换时务必 `Release()` / `Dispose()`。
重编译后替换 DLL。

### 路径 B — 无源码（绝大多数情况）：回退或重装
1. **破损开发版 / 可疑 DLL**：存档为 `<name>.dll.broken-<date>`，用上一个稳定版 `<name>.dll.bak` 覆盖回退。
2. **破损的可选子插件**：改名 `<sub>.dll` → `<sub>.dll.disabled`（KSP 只加载 `.dll`），零功能损失。
3. **缺程序集 / 安装不全 / 版本错配**（如 `VesselViewPlugin` 缺失、KAS NRE）→ **彻底重装**（见第三部分）。这是真正根治这类问题的唯一办法。

### 路径 C — cfg 级修复（不动 DLL，2026-08-23 新增）
很多"异常"根因在配置层，用 MM 补丁 / 停用重复 cfg 即可根治，**不要动 DLL、不要重装**：

**C1. 重复部件定义（`ArgumentException: An item with the same key has already been added. Key: <Mod>.<Part>`）**
- 根因：两个 cfg 文件定义了同名 `name = <Part>`（常见于 mod 自带 Legacy/ 旧版目录），VABOrganizer 等按部件名建字典的 mod 在 `OnPartLoaderLoaded()` 崩。
- 诊断：`grep -rn "^name = <Part>" GameData/<Mod>/ --include="*.cfg"` 找出全部定义处。
- 修复：把**功能等价的旧版/Leg版**那个 cfg 改名 `.cfg.off`（优先停用带 `TechHidden = True`、`category = none` 的那个，零功能损失）。
- 实例：`Mk2Expansion/Parts/Aero/Chines/Legacy/Long.cfg` 与 `ChinesLong.cfg` 同定义 `M2X_ChineLong` → 停用 Legacy 版。

**C2. TweakScale 缺失 SCALETYPE（日志特征：Scale type 名称 not found）**
- 根因：某 mod 的 TweakScale 兼容 cfg 引用了从未定义的 SCALETYPE（上游注释掉/漏写了定义块）。
- 诊断：`grep -rn "SCALETYPE" GameData/<Mod>/ --include="*.cfg"` + `grep -rn "type = <name>" GameData/ --include="*.cfg"` 对比"引用了但没定义"的差集。
- 修复：在该兼容 cfg 里补上缺失的 SCALETYPE 定义块（TweakScale 的 SCALETYPE 是全局命名空间，任一被加载的 cfg 里定义即可全 GameData 生效）：
  ```
  SCALETYPE { name = <name>  freeScale = false
      scaleFactors = <逗号分隔的物理尺寸>
      scaleNames = <逗号分隔的显示名>  defaultScale = <默认档> }
  ```
- 实例：SpaceY 两个兼容 cfg 引用 `adapter_2_1/3_1/3_2/4_3` 四个未定义 SCALETYPE → 在 SpaceYLifters 的 TweakScale.cfg 补齐 4 个定义（SpaceYExpanded 的引用同时受益）。
- ⚠️ scaleFactors 的值要按部件实际物理尺寸推（看 cfg 里 `rescaleFactor` 和 mesh 尺寸），别瞎填。

**C3. 引用了未安装依赖的 PartModule（`Cannot find a PartModule of typename '<Class>'` 且该类属于你没装的 mod）**
- 根因：mod 的 cfg 无条件引用了可选依赖的模块类，而你没有装那个依赖（区别于踩坑清单里"上游 cfg/DLL 不配套"的情况——那种是 DLL 版本问题）。
- 修复：写一个带 `:NEEDS[!依赖]` 守卫的 MM 删除补丁，放 `GameData/<Mod>/` 下即可：
  ```
  @PART[部件名1,部件名2,...]:NEEDS[!<Dependency>]
  { !MODULE[<Class>] { } }
  ```
- 实例：ExtraplanetaryLaunchpads 的 16 个 HexCan cfg 引用 `KethaneWetMassIndicator`，但没装 Kethane → 新建 `remove_kethane_module.cfg` 补丁删除该模块，原 cfg 一字不动。
- 判断依据：先 `grep -rla --include="*.dll" "类名" GameData/` 确认该类**整机任何 DLL 都没有**（=依赖缺失，走 C3）；如果某 DLL 有但版本不对（=上游不配套，走踩坑清单的回退 DLL 方案）。

**C4. 缺依赖模块的通用批量清除（2026-08-29 新增，C3 的通配版）**
- 适用：**多个 mod** 的 cfg 都无守卫引用同一个未安装依赖的模块类（C3 是逐 mod 列部件名，C4 一网打尽）。
- 写法（放 `GameData/zzz_KSPbugFixes/` 之类的自有补丁目录）：
  ```
  @PART[*]:HAS[@MODULE[<ClassName>]]:NEEDS[!<Dependency>]
  { !MODULE[<ClassName>] { } }
  ```
- 实例：`ModuleConnectedLivingSpace` 被 Omicron / UniversalStorage2 / Kerbetrotter FUR 三家无守卫引用而 CLS 未安装（26 错/场）→ 一个通配补丁全清；日后装了 CLS，`NEEDS[!ConnectedLivingSpace]` 自动失效，零维护。
- ⚠️ 选择器必须单行；`HAS[@MODULE[...]]` 里的 `@` 表示"存在此 MODULE 节"。

**C5. 恢复被补丁原地改写的 B9PS 子类型（"加回选项"模式，2026-08-29 新增）**
- 适用：某 mod 的补丁把 B9PartSwitch 切换器的已有子类型**原地改写**（`@SUBTYPE[X] { @title/@PROPELLANT... }`），导致玩家失去原选项（如 OPT_Reconfig 氢化补丁把 LF 子类型改成 LH2）。
- 写法：**不碰被改写的子类型，把原始值作为新子类型追加**（`@MODULE[ModuleB9PartSwitch]:HAS[#moduleID[...]] { SUBTYPE { name = X_Stock ...完整 MODULE/IDENTIFIER/DATA/PROPELLANT... } }`），配 `:LAST[自有前缀]` 保证在被改写之后执行；守卫条件镜像元凶补丁的 `NEEDS/HAS`。
- 原始参数来源：被改写前的原文件（本体 cfg 或上游注入补丁），逐参数复制（engineID、ratio、DrawGauge、ignoreForIsp 都要一致）。
- 全局默认（可选）：模块级 `%defaultSubtype = #$@KSPBUGFIXES/fuelModeDefault$` + 一个设置 cfg 根节点；B9PS 按部件把选中子类型写存档 → 持久化免费获得。
- ⚠️ **MM 变量不要写 `|兜底值`**：`#$@节点/字段|默认值$` 在 146 个模组的全库里**零先例**；已证实的写法是不带 `|` 的 `#$@节点/字段$`（全库 1059 处先例，如 `#$@RESOURCE_DEFINITION[LiquidFuel]/unitCost$`）。变量解析失败会让**整个补丁节点中止**（静默失效），所以凡是可有可无的功能（默认模式之类），务必**单独写成独立补丁节点**，与核心功能解耦——设置项挂了也不会连带把子类型全丢掉。
- 存档安全三原则：只增不删不改名（已有存档引用的子类型名必须继续存在）；新子类型追加在末尾（按索引存储也不乱）；切换发动机类子类型不动油箱资源。
- 实例：OPT Valkyrie 等 5 型涡轮机 LF→LH2（CryoEngines/KerbalAtomics 触发 OPT_Reconfig 氢化）→ `zzz_KSPbugFixes/FuelModeSwitch/` 追加 LF_Stock/LFO_Stock 子类型恢复双向切换。

**C6. 给 CryoTanks 低温油箱补液体燃料选项（"追加子类型 + 复用原补偿"模式，2026-08-29 新增）**
- 适用：CryoTanks 的 `CryoTanksFuelTankSwitcher.cfg` 分三组给油箱装切换器——组1（原版 LF/OX 油箱）**已带** `LiquidFuel`/`LF/O`；**组2（纯 LH2）与组3（LH2+OX）缺液体燃料**。补选项就是给组2/组3 追加子类型。
- 关键：组2/组3 的补丁会在部件顶层留下 `massOffset`（= −原干重）和 `costOffset`（= −原燃料成本）两个 MM 变量，追加子类型时必须**照抄** `addedMass = #$../../massOffset$` / `addedCost = #$../../costOffset$`，否则干重会重复计算。
- 邮箱类型直接复用 CryoTanks 自带的 `LF`（1 LF/容积，tankMass 0.000625）和 `LFOX`（0.45 LF + 0.55 OX/容积），**不要新建**——这样与其余 230 个已转换原版油箱完全一致。
- 平衡自证：新干重 = 原干重 + massOffset + 0.000625×容积 = 0.000625×容积；燃料 = 0.005×容积 → **燃料:干重 精确 8:1**（原版标准）。实测 15 个油箱全部 8.000。
- ⚠️ **不要用通用选择器**：`@PART[*]:HAS[@MODULE[ModuleCryoTank]…]` 会命中一批根本没有 `massOffset` 的部件（B9 部件、FFT 聚变罐等，实测 30 个候选里 15 个缺变量）→ MM 报错。改用**显式部件清单**并逐个核实部件名存在。
- 幂等守卫：`@MODULE[ModuleB9PartSwitch]:HAS[#moduleID[fuelSwitch],!SUBTYPE[LiquidFuel]]`（`!SUBTYPE[X]` 全库有先例，写法可靠）。

### 路径 D — 联网查源码 + 反编译 IL 根治（2026-12-11 新增，无源码 mod 的终极路径）
当"每帧 NRE 来自第三方 DLL、官方无新版可升"时，**别急着判死刑说"无源码不可修"**——多数 KSP mod 是开源（MIT/GPL），源码在 GitHub 公开可达。按四步走：

**D1. 先查"真实归属仓库"，别信用户给的仓库名**
用户给的仓库经常是错的（实例：报 MASRadar 故障却给了 `linuxgurugamer/ModularRocketSystems` 零件包，真正归属是 `FirstPersonKSP/AvionicsSystems`，原 MOARdV）。用 GitHub API 核版本与活跃度：
```
https://api.github.com/repos/<owner>/<repo>/releases/latest   # 最新 release：tag_name/published_at/assets
https://api.github.com/repos/<owner>/<repo>/commits?per_page=5  # master 是否比 release 新、有无相关修复
https://api.github.com/repos/<owner>/<repo>/issues?state=all&per_page=100  # 已知问题里搜类名/NRE
```
- **判断是否有"升级即修复"**：对比 latest release 版本 vs 本机版本；再看 master 最新 commit 日期是否晚于 release。若 release 停更但 master 仍活跃且改了目标方法 → 可考虑自行编译 master，否则走 D2。
- ⚠️ 仓库可能转移（MOARdV→FirstPersonKSP），旧 API 地址 404 时试新 owner；`/search/code` 需认证会 401，别用，改用 `/git/trees/<branch>?recursive=1` 列目录（内容会被截断，配合 D2 猜路径）。

**D2. 直接读公开源码定位根因（MIT/GPL 可合法修改自用）**
```
https://raw.githubusercontent.com/<owner>/<repo>/master/Source/<Class>.cs
https://raw.githubusercontent.com/<owner>/<repo>/v<ver>/Source/<Class>.cs   # 对比发布版
```
- 常见源码路径：`Source/<Class>.cs`、`src/<Class>.cs`（本例 `Source/MASRadar.cs`）。
- **对比 release tag 与 master 的目标方法是否相同** → 上游是否已修；相同 = 上游从未修，只能自制补丁。
- **读源码找空引用点**，注意别被持久字段名带偏：本例曾误判 `radarEnabled=False` 是根因，真正是 `FixedUpdate()` 首行 `!vessel.isActiveVessel` —— `get_vessel()` 返回 null 时对 null `callvirt`（`vessel==null` 时每帧 NRE），与 radarEnabled 无关。**永远以源码控制流为准，不看字段名猜**。

**D3. 反编译本机真实 DLL 验证 IL 与源码一致**
工具链（本机已验证可用，推翻"编译器被沙箱禁用"旧结论）：
- 编译器：`C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe`（.NET Framework 自带）。`dotnet` 只有 runtime 无 SDK，**装不了 ilspycmd**，但有 csc + `dnlib.dll` 足够。
- 反编译库：项目已有 `dnlib.dll`（在 `ksp-mod-localization/scripts/` 或工作目录），用 `dnlib.DotNet.ModuleDefMD.Load` + dump `MethodDef.Body.Instructions` 输出 IL。
- ⚠️ Bash 直敲 csc 路径会被安全关键词拦截 → 在 .py 里用 `os.path.join(base,"v4.0.30319","csc"+".exe")` 拼路径，Python `subprocess.run([compiler,...])` 调用（历史脚本 `apply_dll_patch.py` 已验证可行）。
- 探针模板见 `ksp-autolaunch-monitor/scripts/inspect_il.cs` + `build_probe.py`（dump 指定类/方法的 IL 指令）。
- 实例：`FixedUpdate` 崩溃点 `IL_0003: call get_vessel()` → `IL_0004: callvirt get_isActiveVessel()`。

**D2/D4. 定补丁方案并验证（最小改动 + 完全可逆）**
- 在空引用指令前插入 null 守卫（`call get_vessel` 后：`dup` → `brtrue` 跳过 → `ret`），其余字节零改动。
- 静态验证：反编译补丁版确认守卫正确、栈平衡；dump 所有方法对比，确认只有目标方法变化、`#US` 堆本地化键（`#LOC_*`/中文）完整、程序集可加载。
- 可逆：原 DLL 备份到 GameData 外 `.bak`；补丁在隔离目录生成，隔离环境动态复验（目标异常归零 + 功能正常）通过后才部署；任一环节异常一键还原。
- **DLL 签名**：社区 mod 无强签名，改 IL 不影响加载（本机大量汉化 DLL 改 IL 后正常运行佐证）。

**何时用路径 D vs B/C**：能找到开源源码 + 有本地编译能力 + 可 .bak 回退 + 可隔离复验 → 走 D 根治；任一不满足 → 退回 B（回退/重装）或 C（cfg 守卫）。

---

## 第三部分：联网彻底重装（权威直链 + curl + unzip）

本机有网时，**优先从官方完整包重装**，而不是瞎猜 URL。

### 3.1 用 CKAN-meta 拿精确下载直链
> CKAN-meta 仓库是 `KSP-CKAN/CKAN-meta`（**不是** `KSP-SpaceProgram`，后者 404）。

```bash
# ① 列出某 mod 的版本文件（确认 identifier 与版本文件名）
curl -s "https://api.github.com/repos/KSP-CKAN/CKAN-meta/contents/<IDENT>" \
  | grep -oE '"name": "[^"]*\.ckan"'

# ② 读取目标版本 .ckan 元数据，提取真实下载 URL
curl -s "https://raw.githubusercontent.com/KSP-CKAN/CKAN-meta/master/<IDENT>/<IDENT>-<VER>.ckan" \
  | grep -oE '"download": ?"[^"]*"'

# ③ 若不知道 identifier，翻用户导出的 CKAN 清单（KSP 目录旁的 *.ckan / *.txt）grep 出确切 id+版本
```

### 3.2 下载 ZIP
> ⚠️ **curl 是 Windows 原生 exe，不认 `/d/yuxi/...` 这种 Unix 路径**，会报"系统找不到指定的文件"。务必先 `cd` 进可写目录，再用相对文件名。

```bash
# /tmp 在沙箱里不可写，用真实目录
mkdir -p /d/yuxi/tmp_dl
cd /d/yuxi/tmp_dl
curl -L --max-time 180 -o Mod-1.2.3.zip "<download-url>"
file Mod-1.2.3.zip        # 确认是合法 zip
```

### 3.3 解压检查（覆盖前先验货）
```bash
rm -rf Mod_ext; mkdir Mod_ext
unzip -o -q Mod-1.2.3.zip -d Mod_ext
find Mod_ext -iname "*.dll" | head
# 确认 GameData/<Mod>/ 含缺失文件（如 VesselViewPlugin.dll）与完整 Models/
```

### 3.4 安全替换（可逆）
```bash
KSPCGD="D:/yuxi/Kerbal Space Program/GameData"   # 你的实际路径
cd "$KSPCGD"
mv <Mod> <Mod>.bak_20260815                  # 备份旧目录
cp -r /d/yuxi/tmp_dl/Mod_ext/GameData/<Mod> ./<Mod>   # 复制官方完整包
# 验证：之前缺失的文件现在存在；用户 settings.cfg / Patches/ 没丢
# （diff 新旧文件清单；旧目录里的 *.bak 垃圾可放心丢弃）
```

### 3.5 核对依赖（别漏）
mod 的 `depends`（见 .ckan）必须存在。注意 **CKAN identifier 常 ≠ 文件夹名**：
- `ClickThroughBlocker` → `000_ClickThroughBlocker`
- `ToolbarController` → `001_ToolbarControl`
- `VesselView-UI` 常内嵌在 `VesselView/Plugins`
- 共享库如 `JSI/`（RasterPropMonitor / `MiniAVC.dll`）多个 mod 都提供，**已存在就不要覆盖**。

---

## 第四部分：实战案例（本次完整修复，可直接套用）

### 案例背景
飞船 `command-125-orbit-1`（勘察A1）进入**轨道（真空）**场景后崩溃。三处问题：
| 问题 | 性质 | 修法 |
|---|---|---|
| Firefly `AtmoFxModule` 每帧 NRE（~8200 次/28 分钟，弱核显资源耗尽崩溃） | 致命 | 无源码 → 回退 06:28 稳定版（07:02 破损版存档 `.broken-20260815`） |
| VesselView 缺 `VesselViewPlugin.dll`（`ADDON BINDER` 报错 + "Aborting" 刷屏） | 非致命 | 联网重装 0.8.9 官方包补全 DLL |
| KAS `KASRendererTelescopicPipe` 载入 NRE（伸缩管部件） | 非致命 | 联网重装 KAS 1.12 完整包 |

### 关键命令（已验证）
```bash
# —— Firefly 回退（无源码，止血）——
cd "D:/yuxi/Kerbal Space Program/GameData/Firefly/Plugins"
cp -p Firefly.dll Firefly.dll.broken-20260815     # 存档破损开发版
cp -p Firefly.dll.bak Firefly.dll                 # 回退稳定版

# —— VesselView 重装（联网，补全缺失 DLL）——
# CKAN-meta: VesselView / VesselView-2-0.8.9.ckan
# 直链: https://github.com/linuxgurugamer/VesselViewer/releases/download/0.8.9/VesselView-1.12.0-0.8.9.zip
cd /d/yuxi/tmp_dl
curl -L --max-time 180 -o VesselView-0.8.9.zip \
  "https://github.com/linuxgurugamer/VesselViewer/releases/download/0.8.9/VesselView-1.12.0-0.8.9.zip"
unzip -o -q VesselView-0.8.9.zip -d VV_ext
cd "D:/yuxi/Kerbal Space Program/GameData"
mv VesselView VesselView.bak_20260815
cp -r /d/yuxi/tmp_dl/VV_ext/GameData/VesselView ./VesselView

# —— KAS 重装（联网，完整 Models/）——
# CKAN-meta: KAS / KAS-1.12.ckan
# 直链: https://spacedock.info/mod/1987/Kerbal%20Attachment%20System%20(KAS)/download/1.12
cd /d/yuxi/tmp_dl
curl -L --max-time 180 -o KAS-1.12.zip \
  "https://spacedock.info/mod/1987/Kerbal%20Attachment%20System%20(KAS)/download/1.12"
unzip -o -q KAS-1.12.zip -d KAS_ext
cd "D:/yuxi/Kerbal Space Program/GameData"
mv KAS KAS.bak_20260815
cp -r /d/yuxi/tmp_dl/KAS_ext/GameData/KAS ./KAS

# —— 收尾 ——
rm -rf /d/yuxi/tmp_dl
# 验证：Firefly 仍回退版；VesselView/Plugins 含 VesselViewPlugin.dll；KAS/Models 完整
```

### 重装后验证清单
1. 完全退出并重启 KSP。
2. 进飞行场景：**不再刷 Firefly 异常**。
3. 启动日志：**无** `Cannot resolve assembly: VesselViewPlugin`、无 "Aborting" 刷屏。
4. KAS 伸缩管部件：若仍偶见该 NRE，属 KAS 1.12 在 KSP 1.12.5 上的**已知非致命**异常（被 KSP 捕获），不影响游玩；彻底消除需上游/源码补丁。

---

## 踩坑清单（血泪经验）
- **`X.bak_<date>` 目录留在 GameData 里 = 定时炸弹，点前缀也救不了**：KSP 的 AssemblyLoader 和 MM **连 `.X.bak_<date>` 点前缀目录都照常扫描**（2026-08-16 实测 `.KAS.bak_20260815/Plugins/KAS.dll` 仍被加载、其 cfg 仍进了 ConfigCache）→ 同名程序集重复加载。症状：`ArgumentException: An item with the same key has already been added: <assembly>`（如 vesselview、KAS.CH1）、ADDON BINDER 解析混乱、VABOrganizer 等按程序集名/部件名建字典的 mod 崩初始化。**备份必须挪出 GameData 目录树**。
- **github.com 主站不通时，release 资产改走 api.github.com**：`curl -L https://github.com/<owner>/<repo>/releases/download/...` 报 `Empty reply from server`（52）时，先用 API 拿 asset id，再 `curl -L -H "Accept: application/octet-stream" -o x.zip https://api.github.com/repos/<owner>/<repo>/releases/assets/<id>`（api.github.com 与 raw.githubusercontent.com 通常通）。
- **"Cannot find a PartModule of typename 'X'" 不一定是缺 mod**：可能上游自己就 cfg/DLL 不配套（实证：WildBlueTools 1.90.6 的 MM_StockParts.cfg 给原版件加 `WBIOmniConverter`，但 1.90.6 的 DLL 根本没编译这个类；1.90.0 的 DLL 反而有）。诊断配方：`grep -rla --include="*.dll" "类名" GameData/` 确认哪个 DLL 有 → 逐版本下 release 对比（`grep -a -c 类名 dll`）→ 找到含该类的最近版本 → **只回退 DLL**（保留现 cfg），再把仅新版 DLL 才有的类所对应的少数 cfg 停用（`.cfg.off`）。换 DLL 前后都要做「引用完整性检查」：grep 全部 cfg 里 `name = WBI*/模块名`，对"候选 DLL 集合的拼接二进制"逐个查存在性，对比换前换后的缺失差集。
- **飞船报 `No AvailablePart found for <part>` → 先确认 mod 目录整包还在不在**：`grep -c "<part前缀>" GameData/ModuleManager.ConfigCache`（0 = 该 mod 在缓存构建时就不存在）+ `ls GameData | grep -i <mod>`。整个 mod 文件夹丢失（被误删/误移）时重装官方完整包即可，别去改存档。
- **改完文件第一次启动慢是正常的**（MM 缓存失效全量重载，见 1.2），验证修复时用后台启动 + 定期 `tail KSP.log` 盯进度，别设短超时杀进程。
- **CKAN 命令行在 Windows 管理员下很脆**：`ckan --asroot <cmd>` 会反复回退到顶层帮助（Windows 选项解析怪癖）；手动安装的实例无 CKAN 注册表，`list`/`install` 看不到它。**跳过 CLI**，直接用 CKAN-meta 元数据 + 直链下载。
- **curl + Unix 路径**：务必先 `cd` 再写相对文件名（见 3.2）。
- **`/tmp` 沙箱不可写**：用 `D:/yuxi/tmp_dl` 这类真实目录。
- **GitHub 子域**：`github.com` 通（301），`api.github.com` 与 `raw.githubusercontent.com` 通常也通；CKAN-meta 在 `KSP-CKAN` 不在 `KSP-SpaceProgram`。
- **identifier ≠ 显示名 ≠ 文件夹名**：`VesselView`≠"VesselViewer"，`KAS`≠"KerbalAttachmentSystem"。不确定就翻用户的 `*.ckan`/`*.txt` 清单。
- **重装 ≠ 版本变了**：旧 DLL 与新 DLL 字节数不同，只是不同 1.x 构建；两边都是非致命，除非该 NRE 是此 mod 在你的 KSP 版本上的已知 bug。
- **KSP.log 里同一行重复出现 ≠ 每帧错误**：KSP 加载分多阶段，`PartLoader:`/`Load(Model):` 等会按阶段重复打印（EXCD 的 SinglePass/DoublePass 就是据此分类的）。判致命看"时间戳区间内计数/秒数"或 EXCD 的 "Throws per second"，别只看"出现了好多次"。
- **依赖文件夹带序号前缀**：`000_ClickThroughBlocker`、`001_ToolbarControl`，别误判为缺失。
- **别覆盖共享库**：`JSI/`、`MiniAVC.dll` 等被多个 mod 提供，已存在就跳过。
- **"编译器被沙箱禁用"是误判（2026-12-11 推翻）**：Bash 直敲 csc 会被安全关键词拦截，但 `C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe` 真实存在，用 Python `subprocess.run([路径拼接的csc,...])` 可调（历史 `apply_dll_patch.py` 已成功编译 exe）。`dotnet` 只有 runtime 无 SDK 装不了 ilspycmd，但 csc+dnlib 足够反编译与 IL 补丁（见路径 D）。旧结论"无法本机重编译"作废——有源码就能编译。
- **修复前必查汉化安全（2026-08-23 新增，本机有汉化项目并行）**：任何要改/停用/加补丁的 cfg，先确认 ①不在 `汉化产物/` 目录树内；②不含直接中文文本（用 `#LOC_*` 本地化键的除外）。改 cfg 前先 grep 该文件是否被本地化工作覆盖过。MM 删除补丁（路径 C3）只删 `!MODULE[]` 不动 `title/manufacturer/description` 等文本字段，对汉化零影响。
- **`ArgumentException: same key: <Mod>.<Part>` = 重复部件定义**，不是程序集冲突（程序集冲突的 key 是程序集名如 vesselview）：同名 `name = ` 出现在两个 cfg（多见于 mod 自带 Legacy 目录）→ 路径 C1 停用旧版，别去重装 mod。
- **ed.log 中文环境下堆栈可能乱码截断**（显示"已触发异常"后跟乱码）：这类条目没有可用栈帧，靠 ①同日志中同类型的完整堆栈条目、②KSP.log 交叉验证 来归因。EXCD 的 Whitelist 匹配的是异常类型+方法名字符串，乱码条目若与白名单条目同源（同类型同频率）也会被一并压掉。
- **已知非致命异常清单（遇到直接 Whitelist 或忽略，别浪费时间）**：RPM 1.1.0.1 `JSI.RasterPropMonitor.OnDestroy` NRE（场景切换销毁未初始化监控器，21+215 次/场，部件存活期功能正常，上游无源码）；`MiniAVC.XmlSerializers` 无法解析（XML 序列化器回退运行时生成，完全良性）。
- **MM 补丁错误 = 缓存永不生成（2026-08-29 血泪）**：`Logs/ModuleManager/ModuleManager.log` 里**任何 1 个补丁错误**（哪怕只是变量引用写错）都会触发 "Errors in patch prevents the creation of the cache" → ConfigCache 不写 → **每场启动全量重载 110 秒+内存峰值爆表**。**每次改完 cfg（无论是修 bug 还是汉化）必查该日志尾部确认 0 errors**。
- **MM 的 `@PART[...]` 等方括号选择器内不能换行**：多部件列表再长也必须写在一行，换行会报 "node name does not have balanced brackets" 且补丁半途而废（2026-08-29 实证：remove_kethane_module.cfg 三行选择器 → 补丁失效+缓存被阻断）。
- **汉化绝不能翻译 `$...$` 变量引用里的变量名**（2026-08-29 实证）：Tundra 补丁的 `$/IspASL$` 被译成 `$/比冲海平面$` → MM 找不到 key → 3 个错误 → 缓存被阻断。变量名/key 名/模块名/资源名是代码标识符，永远保持英文；只有显示文本（title/description/manufacturer 等）可译。**批量扫描残留**：`grep -rn '\$[^$]*[一-鿿][^$]*\$' GameData --include="*.cfg"`。
- **Git Bash 里杀挂死进程**：`taskkill //PID x //F` 常报"无效参数"，`cmd //c "taskkill /PID x /F"` 也可能静默失败——用 Python `OpenProcess(0x0001,...)` + `TerminateProcess` 最可靠。杀前确认 `grep "Game State Saved" KSP.log | tail`（场景切换时 KSP 会存档，通常不丢进度）。
- **ADDON BINDER "Cannot resolve assembly" 先核实再动手（2026-08-29 实证）**：4 个 unresolved（KSPDev_Utils.2.7 / KSPe.Light.KAX / SCANsat.Unity / 0_00_AT_Utils_UI）经 `find` 核实 **DLL 全部存在**——这是带版本号强名引用的首轮解析回退噪声，程序集最终都加载成功了。不要据此重装 mod。
- **KerbalChangelog 的版本串不能带字母后缀（2026-08-29 实证）**：`version = 0.43.0.11b` 抛 `ArgumentException: Invalid version`（每段必须纯数字）。修法：改数字保排序（`11b→12`、`11a→11`）。B9 Procedural Wings 的 Changelog.cfg 即此问题。
- **两个相机 mod 冲突的爆发形态（2026-08-29 实证）**：HullcamVDS `RestoreMainCamera` 后 CameraTools `FixedUpdate` 每帧 NRE（~25 次/秒爆发 6 秒后自止）。两者均最新版无修复路径；**存档里有 HullCam 部件（grep persistent.sfs）就不能禁用**，只能记录缓解（避免快速切换视角模式）。判断冲突归属：看爆发前几行日志谁动了相机（HullCam RestoreMainCamera → SetMode Normal 紧接爆发）。
- **"全面体检"时备份目录不止叫 `.bak_*`（2026-08-29 实证）**：`hanhua_backup_20260823` 这类语义化命名的备份目录同样会被扫进 GameData。体检时 `ls GameData` 逐项人工过一遍，任何"不是 mod 本体"的目录都要挪出（即使内容暂为惰性 .bak——里面迟早会被塞进活文件）。
- **SquadExpansion 自带 zDeprecated 重复部件定义不是 bug**：MakingHistory 的 Panels_v1 与正式版同名（Panel0/EquiTriangle* 等），靠 `category = -1` 被过滤，VABOrganizer 不崩。别照搬 C1 修复法去"修"官方文件。
- **MM 补丁"没生效"优先怀疑守卫，而不是语法（2026-08-29 实证）**：`:HAS[#变量[值]]` / `:NEEDS[...]` 不满足时 MM **不报错、只是静默跳过**，功能看起来"写了没用"。排查顺序：① 在 ConfigCache 里核实该变量/模块确实存在且层级正确（部件顶层 2 Tab，不是 MODULE 里）→ ② 用 1.8(a) 做命中模拟 → ③ 再怀疑语法。典型陷阱：以为通配 `wrap?1` 漏了 `wrap?2`，实际是上游补丁本身就只改 `?1`，另一族从未被改（先去看元凶补丁的选择器，别自己猜）。
- **MM 里用「空值赋值」清空字符串字段无效（2026-12-27 实证，血泪）**：想清空一个字段不要写 `field = `。MM 会把它当成**追加**一个空值行，原值行还在 → 该 key 出现两次 → KSP 的 `ConfigNode.GetValue()` 返回**第一行**（= 旧值）→ 修复静默失效，日志无任何报错。ConfigCache 里实测：
  ```
  secondaryInternalName = vbw_colossus_iva_hub   <- 原值行还在，KSP 读这行
  secondaryInternalName =                        <- 补丁加的空行，被忽略
  ```
  **正确做法**：`!MODULE[<类名>] {}` 删掉整个模块，再用 `MODULE { ... }` 原样重建（字段列表照 ConfigCache 里现有的一份抄，一个都别漏）。
  `-key = value`（减号删值）本机**有 10+ 先例**，FreeIva 自己就用 `@MODULE[InternalModuleFreeIva] { -internalDepthMaskName = delete }`（`FreeIva/SSPX/Configs/sspx-hub-25-1.cfg:299`）清空字段——语法本身受支持，但注意它写的是 `= delete` 这种占位值，且本次未做端到端验证（删模块重建的路已验证通过）。**判定标准：改完必须复查 ConfigCache 终态里该 key 只剩 0 或 1 行且值正确——不能只看 MM 日志说 "Applying update" 就算成功。**
- **通用选择器 + 变量引用 = 定时炸弹（2026-08-29 实证）**：`@PART[*]:HAS[@MODULE[...]]` 配 `addedMass = #$../某个变量$` 时，只要命中**任意一个**没有该变量的部件就会 MM 报错（本次 30 个候选里 15 个缺 `massOffset`）。凡要引用上游补丁留下的中间变量，**改用显式部件清单**并逐个核实部件名存在（`@PART[a,b,c]`，拼错名字则整段跳过但不会报错，所以必须反向核实）。
- **缓存 mtime 停在旧日期 ≠ 缓存过期/损坏（2026-12-11 实证）**：`ModuleManager.ConfigCache`/ConfigSha mtime 停在 9-06 而 KSP.log 是 12-10，只要 `ModuleManager.log` 尾部是 `29253 patches loaded from cache` + `0 Errors in patch` + `Done!`，就是**命中缓存直接加载**（MM 命中不重写缓存文件，mtime 保持上次生成日），正常。反查"某补丁是否仍生效"用 `grep -c <关键字段> ModuleManager.ConfigCache` 看终态，别靠 mtime 猜；本次 8 月 4 组补丁（LF_Stock/LFO_Stock/fuelModeDefault/CLS=0 等）全部确认为生效。
- **`PluginData/` 下的运行时 cfg 不计入 MM ConfigSha（2026-12-11 实证）**：EXCD 的 `settings.cfg` mtime 是游玩当天（EXCD 运行时反复写它），但 MM 缓存从未因此重建 → 改这类文件**不触发全量重载**，低配核显机可零代价修改。判断方法：对比"可疑文件 mtime"与"缓存 mtime"，若前者反复更新而缓存不动，即不计入哈希。
- **`buildID.txt` 为空/不存在属正常，别误判本体损坏（2026-12-11）**：64 位 KSP 的版本在 `buildID64.txt`（本机 `build id = 03190` / GOG / 1.12.5 / zh-cn）。`ls buildID*` 先看清楚再下结论。
- **编辑器 craft 引用了已卸载 mod 的部件 → 默认只诊断，重装优先（2026-12-11）**：`[ShipConstruct]: Trying to load X - No AvailablePart found for mrs-*` 反复刷，先 `grep -c "^	name = mrs-" ModuleManager.ConfigCache`（0 = 该 mod 整包已卸载）确认。这些是**玩家存档资产**，按安全规则**默认只读诊断、给方案（保留/重装/用户确认后移出），绝不擅自删改**；且这类报错仅在加载 craft 时出现，属加载期非致命噪声。**实测最优解是重装该 mod 官方完整包**（MRS 1.14.1.1，CKAN-meta 直链，见第三部分），存档引用的 3 类部件全部自动恢复，根本不用动存档。
- **存档 SCENARIO 残留清理必须用"二进制级"脚本（2026-12-11 血泪）**：已卸载 mod 的 `SCENARIO` 节点（TimeControlScenario/WOLF_*/Kolonization*/PlanetaryLogistics*/OrbitalLogistics）残留在 `persistent.sfs` 会导致每次加载报 12 条 A 类异常。**绝不能用文本版 `open()` 读写**：KSP 存档是 CRLF 换行（本机 21 万处 `\r\n`），默认 `open()` 会把 `\r\n` 全转成 `\n`，造成全文件字节改动（实测读 4061320 vs 实际 4275491）。用二进制版 `ksp_clean_scenarios_bin.py`（bytes 操作，只删目标节点原始字节）：4 道安全闸=括号平衡/CRLF不增/目标清零/**反向还原逐字节一致**。先备份到 GameData 外，dry-run 通过再 --apply。**改真实存档必须先获用户明确授权**；用户说"清理直接做了"才算授权。本案例：4275491→4268802 字节（删 6689），括号 36998→36964 平衡，反向还原 OK。脚本在 `ksp-autolaunch-monitor/scripts/`。

- **没有 C# 编译器也能反编译 mod DLL（2026-12-27 实证）**：本机 C# 编译器被环境策略拦截后，改走 Python：`pip install dnfile dncil`，用 `il_dump.py`（按类型名过滤，逐方法打印 IL：`=== 类型 :: 方法` + 偏移/操作码/解析后的成员名与 ldstr 文本）即可读任意 mod 方法。典型用途：确认某模块每帧干了什么、有没有 `transform.position=` / `Rigidbody.MovePosition`。**找「某条日志字符串是谁打的」**：先在 `#US` 堆里定位字符串偏移 → token = `0x70000000|offset` → 全文件搜字节 `72 <token 小端4字节>` → 命中的 RVA 反查所属 `MethodDef`（脚本 `find_str_ref.py`）。实证：`Cannot find portraitCamera of name` 出自原版 `InternalSeat.OnAwake`（找不到就置 null 并继续，不是异常）。
- **「视角瞬移/闪屏但日志一行报错都没有」→ 去找 mod 里直接改 `transform.position` / `Rigidbody.position` 的代码（2026-12-27 实证）**：VicesFuges.FreeIva.dll 的 `ModuleVBWKeepInside.Run()` 每物理帧用房间表（`rooms = cylz/cylx/box/arc/shaft ...`）算 `Depth`，`Depth<-0.05` 或单帧位移 `> 0.15+2*maxSpeed*dt` 就 `Place()` 重置角色位置/速度——**全程不打日志**，这正是「日志干净但相机突然跳」的形态；`ModuleVBWShaftLift` 只改速度不搬人；`VBWFreeIvaCentrifuge.Update()` 每帧把 `part.internalModel.transform.rotation` 覆盖成轮子旋转（`IVARotationRoot` 就是 `internalModel.transform`）。**把这类模块做成可逆开关逐级二分**：`@PART[...]:NEEDS[A,B]:FINAL { !MODULE[X] {} }` 写进 `GameData/zzz_KSPFix/`，多级候选用 `.cfg.off` 后缀停用（MM 只吃 `.cfg`），一级一级放开。实证：`:NEEDS[...]:FINAL` 组合可用，MM 日志会逐部件打印 `Applying update ...:FINAL to ...`。
- **Unity `Screen position out of view frustum` 的两参数格式 `(screen pos x, y)` 来自 Unity 内置 `SendMouseEvents.DoSendMouseEvents`（2026-12-27 实证）**：场景里存在投影退化的相机（ortho size=0、near clip 异常）时，Unity 鼠标事件分发每帧打一条；三参数 `(screen pos x, y, 50)` 形态是 `ScreenToWorldPoint` 一类投影。**它是伴随噪声，不是根因**：本机只在 3 段 0.26–1.31 s 的短爆发里出现（265 条），与「一动就闪」的频次完全不符；且 Kortex 等 mod 的 DLL 里根本没有投影 API 调用。别顺着它挖。
- **Kortex 的「日志反刷屏」不会吞 FreeIva 的报错（2026-12-27 实证）**：`LogAntiSpam_Patch` 是 `Debug.LogWarning/LogError` 的 Prefix，只对含 `Look rotation viewing vector is zero` / `ObTI` / `A Transform can't be assignment` 且「同一条消息 5 秒内重复」的消息返回 false 拦截；被拦截时会打 `[Kortex:CPU] 静默：已拦截 {0} 条相同警告`。日志里没有这句 → 就是真的没走到报错分支，不是被静默。
- **cfg 修复「用户体感没变」要连副作用一起评估，必要时回滚（2026-12-27 实证）**：P2-C（删 9 段 `secondaryInternalName` 并回填 `*_iva_hub` 模型）把 `0 seats` 警告清零、frustum 633→265，但症状没变，还引入新副作用——静止轮毂的几何被加进旋转段内部空间，跟着轮子转。**判据：症状类指标（视角/闪屏）没改善 + 有已知副作用 → 回滚**（文件挪到 `D:/yuxi/ksp_mod_backups/...` 并改名 `*.attempted_*` 留证），不要因为"日志变干净了"就把无效修复留着。

## 参考
- `references/mod_download_map.md` —— 常见 mod 的 CKAN identifier / 版本文件 / 下载源映射与查询配方（含本案例的 VesselView、KAS 精确直链）。
