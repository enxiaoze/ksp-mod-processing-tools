# -*- coding: utf-8 -*-
"""PsiWedge 汉化：构建 zh-cn 本地化字典，生成对照表与 zh-cn 块。
仅生成审阅产物，不改动游戏文件。tags_* 搜索标签保留英文（CCK 分类依赖）。
"""
import re, json, os

WORK = r"C:/Users/Administrator/WorkBuddy/2026-08-12-20-07-57"
MOD  = r"D:/yuxi/Kerbal Space Program/GameData/PsiWedge"
LOC  = os.path.join(MOD, "Localization.cfg")

# ---- 1. 重新解析 en-us 块 ----
text = open(LOC, encoding="utf-8").read()
idx = text.find("en-us")
bo = text.find("{", idx)
depth = 0; entries = []; i = bo; n = len(text)
while i < n:
    c = text[i]
    if c == "{":
        depth += 1; i += 1; continue
    if c == "}":
        depth -= 1; i += 1
        if depth == 0: break
        continue
    le = text.find("\n", i)
    if le == -1: le = n
    line = text[i:le]; i = le + 1
    s = line.strip()
    if s.startswith("//"): continue
    m = re.match(r"#([A-Za-z0-9_]+)\s*=\s*(.*)$", s)
    if m: entries.append((m.group(1), m.group(2).strip()))

en = {k: v for k, v in entries}
print("en-us entries:", len(en))

# ---- 2. 翻译字典 ----
TR = {
 # manufacturer (专有品牌名，保留)
 "LOC_dsws_manufacturer": "Deep Psi",

 # racks
 "LOC_dsws_rack250_title": "Ps 2.5米楔形机架",
 "LOC_dsws_rack250_desc": "该机架包含一个乘员通道，小绿人可从中穿过，周围还有相当容量的空间，用于放置计算节点和资源。",
 "LOC_dsws_rack187_title": "Ps 1.875米楔形机架",
 "LOC_dsws_rack187_desc": "该机架包含一个乘员通道，小绿人可从中穿过。",
 "LOC_dsws_rackB2_title": "Ps B2 楔形机架",
 "LOC_dsws_rackB2_desc": "该机架设计用于与 Buffalo2 漫游车舱段适配。",
 "LOC_dsws_rack125_title": "Ps 1.25米楔形机架",
 "LOC_dsws_rack125_desc": "一个简单如支撑杆般的机架。可容纳 4 个楔形模块，并提供多种节点和高度选项。",

 # default kits (white)
 "LOC_dsws_kitwhite01_title": "Ps 微型套件 无人机核心",
 "LOC_dsws_kitwhite01_desc": "一款真正小巧且通用的无人机核心。能够改变其参考朝向。",
 "LOC_dsws_kitwhite02_title": "Ps 微型套件 反作用轮",
 "LOC_dsws_kitwhite02_desc": "仅含反作用轮。",
 "LOC_dsws_kitwhite03_title": "Ps 微型套件 服务器节点",
 "LOC_dsws_kitwhite03_desc": "一款可堆叠的运算核心，适用于各种场合。它并非无人机核心，却能轻松处理复杂的运算，并为自动驾驶与机电一体化脚本预留充足空间。冷却液与管路需另行准备。切勿尝试用风冷。它运行 KSP2 比你的电脑还流畅。",
 "LOC_dsws_kitwhite04_title": "Ps 微型套件 科学数据存储",
 "LOC_dsws_kitwhite04_desc": "这座真正全能的数据保险库采用最先进的非易失性闪存与硬件加密打造。它与 Ps 微型套件 服务器节点携手，组成一套安全且性能强悍的游戏——呃，物理模拟装置。为了科学！显然如此！",
 "LOC_dsws_kitwhite05_title": "Ps 微型套件 物质存储",
 "LOC_dsws_kitwhite05_desc": "若你确实有存储实物样本的需求，我们替你搞定。",
 "LOC_dsws_kitwhite06_title": "Ps 微型套件 SNX 盒",
 "LOC_dsws_kitwhite06_desc": "这个我们其实有点怕。这只加固的午餐盒本应装些零食，但我们收到报告称……里面会出现并非零食的东西。若从非官方渠道获取，请务必极度谨慎。",
 "LOC_dsws_kitwhite07_title": "Ps 微型套件 储物箱",
 "LOC_dsws_kitwhite07_desc": "这是你专属的安全储物箱！",
 "LOC_dsws_kitwhite08_title": "Ps 微型套件",
 "LOC_dsws_kitwhite08_desc": "……",

 # black kits
 "LOC_dsws_kitblack01_title": "Ps 黑盒 专用零件",
 "LOC_dsws_kitblack01_desc": "一盒消耗性零件，只能在极端且非常特定的条件下生产。若有可能，请多带一些，并像守护国家机密一样妥善保管。",
 "LOC_dsws_kitblack02_title": "Ps 黑盒 科学数据存储",
 "LOC_dsws_kitblack02_desc": "任何机密载具都离不开一块军用级加密硬盘，用来保存飞行数据与一切机密科研成果。",
 "LOC_dsws_kitblack03_title": "Ps 黑盒",
 "LOC_dsws_kitblack03_desc": "……",
 "LOC_dsws_kitblack04_title": "Ps 黑盒",
 "LOC_dsws_kitblack04_desc": "……",
 "LOC_dsws_kitblack05_title": "Ps 黑盒",
 "LOC_dsws_kitblack05_desc": "……",
 "LOC_dsws_kitblack06_title": "Ps 黑盒",
 "LOC_dsws_kitblack06_desc": "……",
 "LOC_dsws_kitblack07_title": "Ps 黑盒",
 "LOC_dsws_kitblack07_desc": "……",
 "LOC_dsws_kitblack08_title": "Ps 黑盒",
 "LOC_dsws_kitblack08_desc": "……",

 # experiment kits
 "LOC_dsws_kitexp01_title": "Ps 微型套件 实验组合",
 "LOC_dsws_kitexp01_desc": "借助小型化技术（其实没那么强的算力……）、一颗开心果派（Pistachio Pi）以及一份虽小却炽热的渴望，我们将四种最基础的实验塞进了微型套件格式。",
 "LOC_dsws_kitexp02_title": "Ps 微型套件 实验 大气光谱",
 "LOC_dsws_kitexp02_desc": "借助小型化技术，我们将大气流体光谱变化仪缩小，以适配我们的微型套件格式。",
 "LOC_dsws_kitexp03_title": "Ps 微型套件 实验 神秘黏浆盒",
 "LOC_dsws_kitexp03_desc": "这么多神秘黏浆居然装得进去，连我们也觉着神奇！",
 "LOC_dsws_kitexp04_title": "Ps 微型套件 实验",
 "LOC_dsws_kitexp04_desc": "……",
 "LOC_dsws_kitexp05_title": "Ps 微型套件 实验",
 "LOC_dsws_kitexp05_desc": "……",
 "LOC_dsws_kitexp06_title": "Ps 微型套件 实验",
 "LOC_dsws_kitexp06_desc": "……",
 "LOC_dsws_kitexp07_title": "Ps 微型套件 实验",
 "LOC_dsws_kitexp07_desc": "……",
 "LOC_dsws_kitexp08_title": "Ps 微型套件 实验",
 "LOC_dsws_kitexp08_desc": "……",

 # experiment wedges
 "LOC_dsws_wedgeSciB1_title": "SQS 水深测量",
 "LOC_dsws_wedgeSciGRES1_title": "SQS 神秘黏浆 响应演化研究",
 "LOC_dsws_wedgeSciHDS_title": "SQS 流体动力学 深层研究",
 "LOC_dsws_wedgeSciCB1_title": "SQS 烹饪手册 评估",
 "LOC_dsws_wedgeSciHA_title": "SQS 热液分析",
 "LOC_dsws_wedgeSciSFMA_title": "SQS 海床矿物分析",
 "LOC_dsws_wedgeSciTS_title": "SQS 构造学研究",
 "LOC_dsws_wedgeSciMMS_title": "SQS 海洋微生物学研究",
 "LOC_dsws_wedgeSciRRPC_title": "Ps 理性资源 分类",
 "LOC_dsws_wedgeSciWBL_title": "Ps 野蓝 实验容器",
 "LOC_dsws_wedgeSciWBS_title": "Ps 野蓝 实验容器",
 "LOC_dsws_wedgeSci_desc00": "请务必查看“显示概要”以了解该实验的要求。",
 "LOC_dsws_wedgeSci_desc01": "该部件包含多个变体实验，以高度范围或其他条件区分。请务必查看“显示概要”以了解各实验的要求。",
 "LOC_dsws_wedgeSci_desc02": "该部件预留了用于一个或多个野蓝（Wild Blue）实验的空槽位。查看“显示清单”以填充它们。",

 # part wedges
 "LOC_dsws_wedgeAntennaV_title": "Ps 楔形 天线",
 "LOC_dsws_wedgeAntennaV_desc": "一款高度先进的波束成形天线，功率堪比 RA-2 中继碟形天线。",
 "LOC_dsws_wedgeBattV_title": "Ps 楔形 电池",
 "LOC_dsws_wedgeBattV_desc": "一块电池，装在楔形里。",
 "LOC_dsws_wedgeSolarBattV_title": "Ps 楔形 太阳能电池",
 "LOC_dsws_wedgeSolarBattV_desc": "一块电池，顶部装有太阳能板。对探测器来说真是美好的一天！",
 "LOC_dsws_wedgeInventoryV_title": "Ps 楔形 物品容器",
 "LOC_dsws_wedgeInventoryV_desc": "一个非常实用的小货运容器。",
 "LOC_dsws_wedgeFoodTankV_title": "Ps 楔形 全能生命保障罐",
 "LOC_dsws_wedgeFoodTankV_desc": "用它来存储美味的东西，或是难闻的东西。两者或全部都能同时存放，但所有人都会因此紧张兮兮。",
 "LOC_dsws_wedgeFuelTankV_title": "Ps 楔形 全能储罐",
 "LOC_dsws_wedgeFuelTankV_desc": "一个结构性的蛋糕切片里能装下多少种资源？答案大概是“能”。",
 "LOC_dsws_wedgeCPUL_title": "Ps 楔形 超级计算机",
 "LOC_dsws_wedgeCPUL_desc": "这座迷你的数据中心仅凭自身就能处理大量运算。它既适用于 WBI 科研，也能成为自动驾驶与机电一体化的出色处理器。",
 "LOC_dsws_wedgeCPUS_title": "Ps 楔形 超级计算机",
 "LOC_dsws_wedgeCPUS_desc": "这座迷你的数据中心仅凭自身就能处理大量运算。它既适用于 WBI 科研，也能成为自动驾驶与机电一体化的出色处理器。",
 "LOC_dsws_wedgeNUKL_title": "Ps 楔形 紧凑型反应堆",
 "LOC_dsws_wedgeNUKL_desc": "一座强劲的小型裂变反应堆。以那种让我们的测量仪发出“咔嚓”声的常规物质为燃料。强烈建议不要把它砸到任何人头上——其实最好什么都别摔，除非是丢进我们想要研究的那片海里。",
 "LOC_dsws_wedgeNUKS_title": "Ps 楔形 放射性热电发生器",
 "LOC_dsws_wedgeNUKS_desc": "一种造型炫目的楔形 RTG（放射性热电发生器）。我们本想给它装个状态指示灯，好看清它何时在工作……以及何时没有。它无需主动冷却，但仍可能过热并停机。",
 "LOC_dsws_wedgeBayL_title": "Ps 楔形 货舱",
 "LOC_dsws_wedgeBayL_desc": "一个设计用于容纳微型套件的货舱。",
 "LOC_dsws_wedgeBayS_title": "Ps 楔形 货舱",
 "LOC_dsws_wedgeBayS_desc": "一个设计用于容纳微型套件的货舱。",
 "LOC_dsws_wedgeISRUL_title": "Ps 楔形 全能转化器",
 "LOC_dsws_wedgeISRUL_desc": "这个可配置的楔形模块可执行任意一条 ISRU 转化链，且表现出色。",
 "LOC_dsws_wedgeISRUS_title": "Ps 楔形 全能转化器",
 "LOC_dsws_wedgeISRUS_desc": "这个可配置的楔形模块可执行任意一条 ISRU 转化链，且表现出色。",
 "LOC_dsws_wedgeSolarBayL_title": "Ps 楔形 太阳能探测舱体（货舱型）",
 "LOC_dsws_wedgeSolarBayL_desc": "一个探测平台底盘，包含部分电池、RCS 推进器、一个反作用轮以及分离装置。",
 "LOC_dsws_wedgeSolarBayS_title": "Ps 楔形 太阳能探测舱体（货舱型）",
 "LOC_dsws_wedgeSolarBayS_desc": "一个探测平台底盘，包含部分电池、RCS 推进器、一个反作用轮以及分离装置。",
 "LOC_dsws_wedgeSolarInvL_title": "Ps 楔形 太阳能探测舱体（储物型）",
 "LOC_dsws_wedgeSolarInvL_desc": "一个探测平台底盘，包含部分电池、RCS 推进器、一个反作用轮以及分离装置。需借助机架挂载（RackMount）系统，才能通过该部件的储物空间安装功能模块。",
 "LOC_dsws_wedgeSolarInvS_title": "Ps 楔形 太阳能探测舱体（储物型）",
 "LOC_dsws_wedgeSolarInvS_desc": "一个探测平台底盘，包含部分电池、RCS 推进器、一个反作用轮以及分离装置。需借助机架挂载（RackMount）系统，才能通过该部件的储物空间安装功能模块。",
 "LOC_dsws_wedgeFishingDrone_title": "Ps 楔形 捕鱼无人机",
 "LOC_dsws_wedgeFishingDrone_desc": "这个楔形模块内置一台小型渔网发射器，以及无需小绿人监管即可收线捕鱼所需的人工智能。",

 # experiment titles
 "LOC_dsws_expB1_title": "水深测量 - 透光层",
 "LOC_dsws_expB2_title": "水深测量 - 弱光层",
 "LOC_dsws_expB3_title": "水深测量 - 深海层",
 "LOC_dsws_expB4_title": "水深测量 - 深渊层",
 "LOC_dsws_expB5_title": "水深测量 - 超深渊层",
 "LOC_dsws_expGRES1_title": "神秘黏浆 响应演化研究 - 透光层",
 "LOC_dsws_expGRES2_title": "神秘黏浆 响应演化研究 - 弱光层",
 "LOC_dsws_expGRES3_title": "神秘黏浆 响应演化研究 - 深海层",
 "LOC_dsws_expGRES4_title": "神秘黏浆 响应演化研究 - 深渊层",
 "LOC_dsws_expGRES5_title": "神秘黏浆 响应演化研究 - 超深渊层",
 "LOC_dsws_expHDS_title": "流体动力学 深层研究",
 "LOC_dsws_expCB1_title": "SQS 海鲜 历险记 #1",
 "LOC_dsws_expHA_title": "热液分析",
 "LOC_dsws_expSFMA_title": "海床矿物分析",
 "LOC_dsws_expTS_title": "构造学研究",
 "LOC_dsws_expMMS_title": "海洋微生物学研究",
 "LOC_dsws_expRRPC_title": "理性资源 星球分类",

 # toggles
 "LOC_dsws_expB_toggle": "记录水深测量数据",
 "LOC_dsws_expGRES_toggle": "观察神秘黏浆响应演化",
 "LOC_dsws_expHDS_toggle": "观察深层流体动力学",
 "LOC_dsws_expCB1_toggle": "练习烹饪海鲜",
 "LOC_dsws_expHA_toggle": "运行热液分析",
 "LOC_dsws_expSFMA_toggle": "运行海床矿物分析",
 "LOC_dsws_expTS_toggle": "记录构造学数据",
 "LOC_dsws_expMMS_toggle": "观察海洋微生物",
 "LOC_dsws_expRRPC_toggle": "运行理性资源星球分类",

 # experiment descs
 "LOC_dsws_expB_desc": "水下跋涉若没有测绘手段又算什么？既然已踏上这趟旅程，何不带上能采集不断加深的水域样本的东西？<br>[提供按生物群系分别的结果。]",
 "LOC_dsws_expGRES_desc": "以往以神秘黏浆为对象的实验，只关注其浸泡于浅水时的即时反应。但如果我们营造出让黏浆长时间暴露于深海某特性之下——且不溶解——的条件呢？这正是我们此刻想要探明的。",
 "LOC_dsws_expHDS_desc": "合乎情理地，既然大气中存在冷热空气环流系统，海洋中也应有冷热水的环流系统。而海洋由高密度液体组成，我们的好奇心也转向那些可能在这些未知洋流中被裹挟的有趣物质，以及地形如何塑造洋流、又被洋流塑造。<br>[提供按生物群系分别的结果。]",
 "LOC_dsws_expCB1_desc": "跟随一名新手厨师与一位助手，在以孕育生命著称的海洋中谋生，并在途中屡屡陷入麻烦。",
 "LOC_dsws_expHA_desc": "本实验旨在洞察奇妙的热流过程——无论是横向穿过海洋各层，主要还是从海床之下的炽热液态地幔向上、向外涌出。最有益的莫过于靠近热液喷口或水下活火山，并在其附近扎营。<br>[若溅落水中，提供按生物群系分别的结果。]",
 "LOC_dsws_expSFMA_desc": "理解表层土壤与沉积层的构成及运作十分重要。迄今为止我们却忽视了海底的同类结构，以及其中潜藏的、化学或其它方面的独特奥秘。<br>[提供按生物群系分别的结果。]",
 "LOC_dsws_expTS_desc": "这项研究可得花上相当一段时间……它研究大陆板块的形成与动力学、山脉的隆起，或是断层线上裂隙的撕裂，以及地震的本质与影响……特别关注发生在海平面以下之处。前提是该天体被合理推断具有活跃的板块构造。<br>[提供按生物群系分别的结果。]",
 "LOC_dsws_expMMS_desc": "并非所有生命都与我们处于同一尺度。水中存在着比藻类还微小、甚至可能具捕食性的生物。这也难怪有些小绿人害怕海滩。我们得为可能存在这样的生命形式做好准备——它们或许会在我们无意间将其吞下或于其中沐浴后，反过来把我们吃掉。但我们仍想知道，因为最微小的东西往往最令人惊叹，也出奇地有用。<br>[提供按生物群系分别的结果。]",
 "LOC_dsws_expRRPC_desc": "检测并归纳与当前天体相匹配的成分剖面。在高轨道与低轨道使用以探测大气、外逸层与地表；溅落时使用以探测海洋。",

 # misc
 "LOC_dsws_kitsNodesDesc": "节点选择",
 "LOC_dsws_kitsNodesDescPlural": "节点选择",
 "LOC_dsws_kitNodesSubtype1": "仅后部",
 "LOC_dsws_kitNodesSubtype2": "全部节点",
 "LOC_dsws_kitsNodesSubtype2Desc": "内置分离装置所需。",
 "LOC_dsws_rackNodesDesc": "阵列",
 "LOC_dsws_rackNodesDescPlural": "阵列",
 "LOC_dsws_rackNodesSubtype1": "1 排",
 "LOC_dsws_rackNodesSubtype2A": "2 排",
 "LOC_dsws_rackNodesSubtype2B": "2 排（分离装置）",
 "LOC_dsws_rackNodesSubtype4A": "4 排",
 "LOC_dsws_rackNodesSubtype4B": "4 排（分离装置）",
 "LOC_dsws_rackNodesSubtypeBDesc": "用于带内置分离装置的高型楔形的节点排布。",
 "LOC_dsws_ResearchModeDesc": "研究模式",
 "LOC_dsws_ResearchModeDescPlural": "研究模式",
 "LOC_dsws_ResearchSubtype1_title": "海洋探索科学",
 "LOC_dsws_ResearchSubtype1_desc": "<b>需要</b>：研究套件、进液口、电力。<br><b>产出</b>：实验室时间、潜水时间。",
 "LOC_dsws_ResearchSubtype2_title": "标准",
 "LOC_dsws_ResearchSubtype2_desc": "<b>需要</b>：研究套件、电力。<br><b>产出</b>：实验室时间。",
 "LOC_dsws_ResearchConv": "科学处理器",
 "LOC_dsws_ResearchConvStart": "启动科学处理器",
 "LOC_dsws_ResearchConvStop": "停止科学处理器",
 "LOC_dsws_FishingConv": "捕鱼",
 "LOC_dsws_FishingConvStart": "开始捕鱼",
 "LOC_dsws_FishingConvStop": "停止捕鱼",
 "LOC_dsws_FishingSuccessMessage": "捕到一些鱼！",
 "LOC_dsws_FishingFailMessage": "这次没有鱼上钩。",
 "LOC_dsws_FishingCriticalSuccessMessage": "捕到一大群鱼！",
 "LOC_dsws_FishingCriticalFailMessage": "渔网缠住了！",
 "LOC_dsws_wedgeBayNodesDesc": "节点位置",
 "LOC_dsws_wedgeBayNodesDescPlural": "节点位置",
 "LOC_dsws_wedgeBaySubtypeBDesc": "内置分离装置所需。",
 "LOC_dsws_wedgeAntennaDesc": "高度",
 "LOC_dsws_wedgeAntennaSubtype1Desc": "额定 3G。<br>传输消耗：120 电力/秒。",
 "LOC_dsws_wedgeAntennaSubtype2Desc": "额定 6G。<br>传输消耗：240 电力/秒。",
 "LOC_dsws_wedgeSolarBatterySubtype1Desc": "产生 2.8 电力/秒，并可储存电力。",
 "LOC_dsws_wedgeSolarBatterySubtype2Desc": "产生 5.6 电力/秒，并可储存更多电力。",
}

# ---- 3. 完整性校验：非 tags 键是否都已翻译 ----
tags_keys = [k for k in en if k.startswith("LOC_dsws_tags_")]
translated_keys = [k for k in en if k in TR]
missing = [k for k in en if k not in TR and not k.startswith("LOC_dsws_tags_")]
print("tags (保留英文):", len(tags_keys))
print("已翻译:", len(translated_keys))
print("缺失(需补):", len(missing))
for k in missing: print("  MISSING", k, "=", repr(en[k]))

# ---- 4. 生成 zh-cn 块文本 ----
lines = ["\tzh-cn", "\t{"]
for k in en:
    if k.startswith("LOC_dsws_tags_"):
        continue  # tags 不译，回退 en-us
    zh = TR.get(k, en[k])
    lines.append("\t\t#%s = %s" % (k, zh))
lines.append("\t}")

zhcn_block = "\n".join(lines) + "\n"
with open(os.path.join(WORK, "psi_zhcn_block.txt"), "w", encoding="utf-8") as f:
    f.write(zhcn_block)
print("\nzh-cn block entries:", len([k for k in en if not k.startswith("LOC_dsws_tags_")]))

# ---- 5. 生成对照表 HTML ----
rows = []
for k, v in entries:
    if k.startswith("LOC_dsws_tags_"):
        rows.append((k, v, "（保留英文·搜索标签）", "tag"))
    else:
        rows.append((k, v, TR.get(k, v), "tr"))

html = """<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<style>
:root{ --bg:#0e1116; --card:#171c24; --line:#2a3140; --fg:#e6e9ef; --mut:#8b94a3; --accent:#4ea1ff; --zh:#7ee0a8; }
body{ background:var(--bg); color:var(--fg); font-family:"Segoe UI","Microsoft YaHei",system-ui,sans-serif; margin:0; padding:24px; }
h1{ font-size:20px; margin:0 0 4px; } .sub{ color:var(--mut); margin-bottom:16px; font-size:13px; }
.stat{ display:flex; gap:12px; margin-bottom:18px; flex-wrap:wrap; }
.chip{ background:var(--card); border:1px solid var(--line); border-radius:8px; padding:8px 14px; font-size:13px; }
.chip b{ color:var(--accent); font-size:16px; }
table{ width:100%; border-collapse:collapse; font-size:13px; }
th,td{ border:1px solid var(--line); padding:7px 10px; vertical-align:top; text-align:left; }
th{ background:var(--card); color:var(--mut); font-weight:600; }
td.en{ color:var(--mut); }
td.zh{ color:var(--zh); }
td.key{ font-family:ui-monospace,Consolas,monospace; color:var(--accent); font-size:11px; width:230px; }
.tagrow td.zh{ color:var(--mut); font-style:italic; }
</style></head><body>
<h1>PsiWedge 汉化对照表</h1>
<div class="sub">Localization.cfg · en-us → zh-cn · 搜索标签(tags)保留英文</div>
<div class="stat">
"""
html += '<div class="chip">总条目 <b>%d</b></div>' % len(entries)
html += '<div class="chip">已翻译 <b>%d</b></div>' % len(translated_keys)
html += '<div class="chip">保留英文(tags) <b>%d</b></div>' % len(tags_keys)
html += "</div>\n<table><tr><th>键 (Key)</th><th>英文 (en-us)</th><th>中文 (zh-cn)</th></tr>\n"
for k, v, zh, kind in rows:
    cls = ' class="tagrow"' if kind == "tag" else ""
    html += '<tr%s><td class="key">%s</td><td class="en">%s</td><td class="zh">%s</td></tr>\n' % (
        cls, k, v.replace("<", "&lt;").replace(">", "&gt;"), zh.replace("<", "&lt;").replace(">", "&gt;"))
html += "</table></body></html>"

with open(os.path.join(WORK, "PsiWedge_汉化对照.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("HTML written: PsiWedge_汉化对照.html")
