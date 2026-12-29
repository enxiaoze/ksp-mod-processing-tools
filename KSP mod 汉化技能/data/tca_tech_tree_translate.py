import re, sys

BASE = r"D:/yuxi/Kerbal Space Program/GameData/ThrottleControlledAvionics"
SRC = BASE + "/TCATechTree.cfg.bak"
OUT = BASE + "/TCATechTree.cfg"

# name -> (title_zh, description_zh)  基于 .bak 干净英文的纯中文重译
TR = {
  "TCAModuleVTOLControl": (
    "垂直起降手动控制模块",
    "使用“垂直起降手动控制模块”升级 TCA™。该模块让你像操控直升机一样控制垂直起降飞行器，通过倾转动作实现，但不会有翻转失控的风险。需要：姿态控制模块。"
  ),
  "TCAModuleMacroProcessor": (
    "宏处理器模块",
    "使用“宏处理器模块”升级 TCA™。该模块可编写飞行器计算机程序，依据其他所有 TCA 功能执行任意任务。"
  ),
  "TCAModuleBallisticJump": (
    "弹道跳跃自动驾驶",
    "使用“弹道跳跃自动驾驶”升级 TCA™。该自动驾驶可利用长程亚轨道弹道（类似弹道火箭）在行星表面导航，最适合低重力、无大气的行星。需要：着陆自动驾驶、轨道机动自动驾驶。"
  ),
  "TCAModuleCruiseControl": (
    "巡航控制模块",
    "使用“巡航控制模块”升级 TCA™。该模块维持飞行器的航向与速度。需要：水平速度控制模块。"
  ),
  "TCAModuleToOrbitAutopilot": (
    "入轨自动驾驶",
    "使用“入轨自动驾驶”升级 TCA™。该自动驾驶采用双机动技术，将飞行器送入指定半径与倾角的圆轨道，支持上升/下降以及顺行/逆行轨道。需要：轨道机动自动驾驶。"
  ),
  "TCAModuleVerticalSpeedControl": (
    "垂直速度控制模块",
    "使用“垂直速度控制模块”升级 TCA™。该模块控制飞行器速度的垂直分量。"
  ),
  "TCAModuleFlightStabilizer": (
    "飞行稳定模块",
    "使用“飞行稳定模块”升级 TCA™。该模块可防止因 SAS/T-SAS 关闭而导致的飞行器意外翻转。需要：水平速度控制模块。"
  ),
  "TCAModuleRendezvousAutopilot": (
    "交会自动驾驶",
    "使用“交会自动驾驶”升级 TCA™。该自动驾驶执行一系列机动，使飞行器抵达环绕同一行星的目标。它可从轨道、亚轨道轨迹、甚至地面发起；若从地面发起，会先在恰当时机将飞行器送入合适轨道。需要：轨道速度匹配自动驾驶。"
  ),
  "ThrottleControlledAvionics": (
    "节流控制航电子系统（TCA）",
    "使用 TCA™ 技术升级飞行器主控，实现实时发动机平衡。"
  ),
  "TCAModuleSquadControl": (
    "编队控制模块",
    "使用“编队控制模块”升级 TCA™。该模块可将多艘飞行器编成编队，并从任意一艘操控其中所有 TCA。"
  ),
  "TCAModuleHorizontalSpeedControl": (
    "水平速度控制模块",
    "使用“水平速度控制模块”升级 TCA™。该模块控制飞行器速度的水平分量。需要：姿态控制模块。"
  ),
  "TCAModuleAttitudeControl": (
    "姿态控制模块",
    "使用“姿态控制模块”升级 TCA™。该模块以总推力矢量作为参考来控制飞行器姿态。"
  ),
  "TCAModuleThrottleControl": (
    "推进控制模块",
    "使用“推进控制模块”升级 TCA™。该模块对主节流阀与平移提供自动控制，主要被其他模块调用，也可通过键盘控制垂直速度与高度。"
  ),
  "TCAModuleAutoLander": (
    "着陆自动驾驶",
    "使用“着陆自动驾驶”升级 TCA™。该自动驾驶会尝试将飞行器降落在最近的合适平坦表面。需要：锚定模块、高度控制模块、导航模块。"
  ),
  "TCAModuleManeuverAutopilot": (
    "轨道机动自动驾驶",
    "使用“轨道机动自动驾驶”升级 TCA™。该模块利用可用发动机（无论朝向）自动执行预定轨道机动。需要：姿态控制模块、推进控制模块。"
  ),
  "TCAModulePointNavigator": (
    "导航模块",
    "使用“导航模块”升级 TCA™。该模块可沿用户设定的导航点路径自动导航。需要：水平速度控制模块。"
  ),
  "TCAModuleAltitudeControl": (
    "高度控制模块",
    "使用“高度控制模块”升级 TCA™。该模块在飞行中维持飞行器高度。需要：垂直速度控制模块。"
  ),
  "TCAModuleCollisionPreventionSystem": (
    "碰撞预防系统",
    "使用“碰撞预防系统”升级 TCA™。该模块通过动态调整航向，尽量避免与其他飞行器碰撞。需要：水平速度控制模块。"
  ),
  "TCAModuleRadar": (
    "雷达模块",
    "使用“雷达模块”升级 TCA™。该模块利用飞行器雷达（每艘都有，对吧？）获取地表上方高度，并避免与山丘、山脉和建筑碰撞。"
  ),
  "TCAModuleDeorbitAutopilot": (
    "离轨自动驾驶",
    "使用“离轨自动驾驶”升级 TCA™。该自动驾驶执行从离轨机动到在目标附近平坦表面触地的完整入轨至着陆流程。需要：着陆自动驾驶、轨道机动自动驾驶。"
  ),
  "TCAModuleAnchor": (
    "锚定模块",
    "使用“锚定模块”升级 TCA™。该模块使飞行器悬停在地面某固定点上方。需要：水平速度控制模块。"
  ),
  "TCAModuleVTOLAssist": (
    "垂直起降辅助模块",
    "使用“垂直起降辅助模块”升级 TCA™。该模块辅助垂直起飞与降落，处理刹车、起落架，并尽量避免因地面倾斜而翻倒。需要：水平速度控制模块。"
  ),
  "TCAModuleMatchVelocityAutopilot": (
    "轨道速度匹配自动驾驶",
    "使用“轨道速度匹配自动驾驶”升级 TCA™。该模块尝试使飞行器与目标轨道速度匹配，可选在最近接近点进行。需要：轨道机动自动驾驶。"
  ),
}

with open(SRC, encoding="utf-8") as f:
    lines = f.readlines()

cur = None
out = []
translated = 0
for line in lines:
    m = re.match(r"\s*name\s*=\s*(.+?)\s*$", line)
    if m:
        cur = m.group(1).strip()
    if cur in TR and re.match(r"\s*title\s*=", line):
        indent = line[:len(line) - len(line.lstrip())]
        out.append(indent + "title = " + TR[cur][0] + "\n")
        translated += 1
        continue
    if cur in TR and re.match(r"\s*description\s*=", line):
        indent = line[:len(line) - len(line.lstrip())]
        out.append(indent + "description = " + TR[cur][1] + "\n")
        translated += 1
        continue
    out.append(line)

if len(sys.argv) > 1 and sys.argv[1] == "dry":
    sys.stdout.write("".join(out))
    print("\n--- DRY RUN, not written. parts=" + str(len(TR)))
else:
    with open(OUT, "w", encoding="utf-8") as f:
        f.writelines(out)
    print("WROTE " + OUT + "  translated_fields=" + str(translated) + "  parts=" + str(len(TR)))
