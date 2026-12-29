# KSP Mod 下载映射 & CKAN-meta 查询配方

## 查询配方（未知精确下载地址时）

1. 列出某 mod 在 CKAN-meta 的版本文件：
   ```bash
   curl -s "https://api.github.com/repos/KSP-CKAN/CKAN-meta/contents/<IDENT>" \
     | grep -oE '"name": "[^"]*\.ckan"'
   ```
2. 读取目标版本 `.ckan` 元数据，提取真实下载 URL：
   ```bash
   curl -s "https://raw.githubusercontent.com/KSP-CKAN/CKAN-meta/master/<IDENT>/<IDENT>-<VER>.ckan" \
     | grep -oE '"download": ?"[^"]*"'
   ```
3. 下载（先 `cd` 进可写目录，用相对文件名）：
   ```bash
   cd /d/yuxi/tmp_dl && curl -L --max-time 180 -o mod.zip "<download-url>"
   ```

注意：
- 仓库是 `KSP-CKAN/CKAN-meta`（`KSP-SpaceProgram` 组织 404）。
- CKAN identifier 常与显示名、GameData 文件夹名不同。

## 已知映射（已验证）

| 显示名 | CKAN identifier | 版本文件 | 下载源 |
|---|---|---|---|
| Vessel Viewer Continued | `VesselView` | `VesselView-2-0.8.9.ckan`（epoch 2:0.8.9） | GitHub release `linuxgurugamer/VesselViewer`：`https://github.com/linuxgurugamer/VesselViewer/releases/download/0.8.9/VesselView-1.12.0-0.8.9.zip`（亦见 SpaceDock `mod/923`） |
| Kerbal Attachment System (KAS) | `KAS` | `KAS-1.12.ckan` | SpaceDock `mod/1987`：`https://spacedock.info/mod/1987/Kerbal%20Attachment%20System%20(KAS)/download/1.12` |
| Exception Detector Enhanced（诊断工具，建议常驻） | `ExceptionDetectorEnhanced` | — | GitHub release `linuxgurugamer/ExceptionDetectorEnhanced`：`https://github.com/linuxgurugamer/ExceptionDetectorEnhanced/releases/latest`（v1.5.1.4，兼容 KSP 1.8.1~1.12.99） |
| Kronal Vessel Viewer（旧） | `KVVContinued` | — | SpaceDock `mod/1092` |

## identifier 易错点
- `VesselView` ≠ "VesselViewer"（GitHub 仓库是 `linuxgurugamer/VesselViewer`，但 CKAN id 是 `VesselView`）。
- `KAS` ≠ "KerbalAttachmentSystem"（CKAN id 就是 `KAS`）。
- 翻用户导出的 CKAN mod 清单（`*.ckan` / `*.txt`，在 KSP 安装目录旁）是最快确认「实际运行的 id + 版本」的办法——grep 出 mod 名即可。

## 依赖文件夹名易错点（GameData）
CKAN identifier 常映射到带序号前缀的文件夹：
- `ClickThroughBlocker` → `000_ClickThroughBlocker`
- `ToolbarController` → `001_ToolbarControl`
- `VesselView-UI` 通常内嵌在 `VesselView/Plugins`（不是独立文件夹）
- 共享库如 `JSI/`（RasterPropMonitor / `JSIPartUtilities`、`MiniAVC.dll`）由多个 mod 提供——已存在则**不要覆盖**。

## 本案例实测直链（可直接复用）
- VesselView 0.8.9：`https://github.com/linuxgurugamer/VesselViewer/releases/download/0.8.9/VesselView-1.12.0-0.8.9.zip`
  - 解压后 `GameData/VesselView/Plugins/` 含缺失的 `VesselViewPlugin.dll`（17920 字节）与正常 `VVDiscoDisplay.dll`。
- KAS 1.12：`https://spacedock.info/mod/1987/Kerbal%20Attachment%20System%20(KAS)/download/1.12`
  - 解压后 `GameData/KAS/` 含 `Plugins/KAS.dll`（229376 字节）、完整 `Models/`（CommonConnector、HingeJoint、Piston、Port1、Pylon、RigidJoint）、`settings.cfg`、`Patches/`。

## Exception Detector Enhanced（EXCD）配置要点
- 安装路径：`GameData/ExceptionDetectorEnhanced/`（`Plugins/ExceptionDetectorEnhanced.dll` 40KB + `.pdb` 调试符号）。
- 输出日志：`Logs/ExceptionDetector/ed.log`（2026-08-23 实测路径，比 KSP.log 更结构化，含 "Throws per second" 与 "TOP N issues"；每条异常一行 Tab 分隔，适合 `awk -F'\t'` 统计。注意中文环境下部分堆栈会乱码截断显示"已触发异常"）。
- 配置：`PluginData/settings.cfg`
  - `ShowFullLog`/`HideKnowns`/`ShowInfoMessages`/`UseWhitelist`/`UseAlwayslist`/`ShowAtStartup`
  - `SinglePass{}`：只应出现一次的加载器前缀（ModuleManager、ToolbarControl、ContractConfigurator.*、kOS、Filter Extensions、TweakScale）。
  - `DoublePass{}`：出现两次属正常的加载器（PartLoader、Load(Texture/Model/Audio)）。
  - `Whitelist{}`：已知良性消息（DXT 压缩、纹理分辨率、WheelCollider Rigidbody）——诊断时可直接忽略。**可主动追加条目降噪**：对确认非致命且无源码可修的异常（如 RPM `JSI.RasterPropMonitor.OnDestroy` NRE），按 `序号 = 异常类型.方法` 格式追加（如 `4 = JSI.RasterPropMonitor.OnDestroy`），序号接着现有条目排。
  - `Alwayslist{}`：必须出现的字符串，可反查"某 mod 初始化日志缺失 = 没加载成功"。
- 依赖（可选，已有则启用工具栏按钮）：`ClickThroughBlocker`(→`000_ClickThroughBlocker`)、`ToolbarController`(→`001_ToolbarControl`)。
