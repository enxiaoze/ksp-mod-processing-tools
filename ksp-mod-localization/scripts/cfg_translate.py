#!/usr/bin/env python3
"""A1 translator for cfg display fields. Generates value->zh map (no game writes yet).
Strategy: exact phrase dict -> regex pattern transformers -> term substitution.
Skips true internal identifiers.
"""
import json, re

GD = r"D:/yuxi/Kerbal Space Program/GameData"
allrecs = json.load(open('cfg_fields.json', encoding='utf-8'))

# ---- values to SKIP entirely (internal identifiers) ----
SKIP = {'plugin','custom01','custom02','#autoLOC_8007114','fx-katniss-noise-4',
        'rcs','sas','lights_out','lights_on'}

# ---- exact phrase dict (curated, highest priority) ----
PHRASE = {
 # VABOrganizerJade categories
 'Fusion Engines':'聚变发动机','Antimatter Engines':'反物质发动机','Antimatter Fuel':'反物质燃料',
 'Fusion Fuel':'聚变燃料','Static Radiators':'静态散热器','Static Solar Panels':'静态太阳能板',
 'Plasma Engines':'等离子发动机','ThermoElectric Converters':'热电转换器','Thermal Nozzles':'热喷管',
 'Accelerators':'加速器','Refining':'精炼','Solar Thermal Panels':'太阳能热电板','Fusion Fuel Tanks':'聚变燃料箱',
 # JSI
 'JSI External Radial-mount Camera':'JSI 外置径向安装摄像机','plugin':'插件',
 # G3MagnetBoots
 'EVA Magnetic Boots':'EVA 磁吸靴','BATTERIES NOT INCLUDED':'不含电池','G3 Magnet Boots':'G3 磁吸靴',
 'Unlocks the use of magnetic boots on EVA. BATTERIES NOT INCLUDED.':'解锁 EVA 时使用磁吸靴的功能。不含电池。',
 # 001_ToolbarControl
 'For Science!':'为了科学！','Kronal Vessel Viewer':'Kronal 载具查看器','Button Priority':'按钮优先级','Trajectories':'轨迹',
 # KSCExtended / KSCHarbor
 'Makes Refueling Stations provide Oxium, Nitronite, Propellium, Raptium and RHK1.':'使补给站提供 Oxium、Nitronite、Propellium、Raptium 和 RHK1。',
 'Makes Refueling Stations provide Hydrogen and Methane.':'使补给站提供氢气和甲烷。',
 'Makes Refueling Stations provide Nitronite, Propellium, Raptium and RHK1.':'使补给站提供 Nitronite、Propellium、Raptium 和 RHK1。',
 'Makes Refueling Stations provide LqdHydrogen and LqdMethane.':'使补给站提供液氢和液甲烷。',
 # TundraExploration misc
 'First Flight':'首次飞行','Second Flight':'第二次飞行','Third Flight':'第三次飞行','Fourth Flight':'第四次飞行',
 'Fifth Flight':'第五次飞行','Sixth Flight':'第六飞行','None':'无','Reversed':'反向','Extra':'额外',
 'Silver Shield':'银色护盾','Black Shield':'黑色护盾', 'No Endcap':'无端盖',
 # named statics / buildings (KerbinSide / OSSNTR / KK)
 'Snowkerbs':'Snowkerbs','SnowkerbFirst':'SnowkerbFirst',
 'Alons-y!':'出发！','Top Secret Area 15':'绝密区域 15','--Redacted--':'【已编辑】',
 'Wind Sock':'风向标','Wind Turbine':'风力涡轮机','Magic Blue Box':'魔法蓝盒',
 'Memorial of the Absent Astronaut':'缺席宇航员的纪念碑',
 'Regional Airport Terminal (RIGHT)':'区域机场航站楼（右）','Regional Airport Terminal (LEFT)':'区域机场航站楼（左）',
 'Taxiway-V':'滑行道-V','Large Frontage Taxiway':'大型沿跑道滑行道','Small Frontage Taxiway':'小型沿跑道滑行道',
 'Panneled Viaduct':'带板高架桥','Road Slope Dead End':'道路斜坡死胡同',
 'A size 1 crawlerway with a split track!':'一条带分岔轨道的 1 号履带路！',
 'A large landing pad for reusable rockets':'用于可重复使用火箭的大型着陆台',
 'Paved bridge anchor to start and end bridges.':'用于起止桥梁的铺装桥锚。',
 'A radio tower for radio transmissions.':'用于无线电传输的无线电塔。',
 'Water Towers 1':'水塔 1','Watertower Standalone':'独立水塔',
 'Transmitter Mast':'发射桅杆','Universal Spawn Point':'通用生成点',
 'Administration Building':'行政楼','Tier 4 Vertical Assembly Building':'第 4 级垂直装配大楼',
 'Horizontal Integration Facility':'水平集成设施','Orbiter Processing Complex':'轨道器处理综合体',
 'Payload Intergration Complex':'有效载荷集成综合体','Research Complex':'研究综合体',
 'Tracking Station Complex':'跟踪站综合体','Plumbrook Research Facility':'Plumbrook 研究设施','Atlas VIF':'Atlas VIF',
 'Hi Ger_space!':'你好 Ger_space！','Hi Damon!':'你好 Damon！',
 'What do you want this to be?':'你想让它是什么？','Double Row of Houses':'双排住宅',
 'LMCC-S Launch and Mission Control Center':'LMCC-S 发射与任务控制中心',
 "FSO-BKN1C 'Mouse-Click'":"FSO-BKN1C「鼠标点击」","FSO-BKN1D1 'Detector'":"FSO-BKN1D1「探测器」",
 'Parking Lot, Small Hex':'停车场，小型六边形','Parking Lot, Small Hex, 3-storey':'停车场，小型六边形，3 层',
 'FSO-WDI Windsock':'FSO-WDI 风向标',
 'Container Outpost Type 1':'集装箱前哨 1 型','Container Outpost Type 2':'集装箱前哨 2 型',
 'Container Outpost Edge Platform':'集装箱前哨边缘平台',
 'Cell Mast Standalone A':'独立蜂窝桅杆 A','Cell Mast Standalone B':'独立蜂窝桅杆 B',
 'Thick Edged Blank Tile':'厚边空白模块','Thin Edged Blank Tile':'薄边空白模块',
 'Thick Edge Blank Small Tile':'厚边小型空白模块','Thin Edge Blank Small Tile':'薄边小型空白模块',
 'Small Radome Outpost':'小型雷达罩前哨','Fuel Depot Outpost':'燃料仓库前哨','Transmitter Outpost':'发射机前哨',
 'Road Intersection':'道路交叉口','Road Tile Adapter':'道路模块适配器','Road T-Junction':'道路 T 形交叉',
 'Research Station A':'研究站 A','Research Station B':'研究站 B','Research Station C':'研究站 C',
 'Research Station D':'研究站 D','Research Station E':'研究站 E','Research Station F':'研究站 F','Research Station G':'研究站 G',
 'Landing Zone 1':'着陆区 1','Landing Zone 2':'着陆区 2','Landing Zone Small':'小型着陆区',
 'S1 Crawlerway Corner':'S1 履带路拐角','S2 Crawlerway Corner':'S2 履带路拐角',
 'S1 Crawlerway Split Left':'S1 履带路左分叉','S1 Crawlerway Split Right':'S1 履带路右分叉',
 'S2 Crawlerway Split Left':'S2 履带路左分叉','S2 Crawlerway Split Right':'S2 履带路右分叉',
 'anomaly2':'anomaly2','anomaly3':'anomaly3','anomalyM':'anomalyM',
 'Ohmmmm Ohmmmm Ohmmmm Oooossaaa!':'Ohmmmm Ohmmmm Ohmmmm Oooossaaa！',
 'A half triangle filler section for filling gaps between sections.':'用于填补段落之间空隙的半三角形填充段。',
 # ---- FINAL sweep: genuine display strings ----
 'Decal on':'贴花 开','Decal off':'贴花 关','Foil on':'箔 开','Foil off':'箔 关',
 'Arms On':'机械臂 开','Arms Off':'机械臂 关','On':'开',
 'White':'白色','Black':'黑色','Bare':'裸露','Orange':'橙色','Orange Foam':'橙色泡沫',
 'Stock White':'原版 白色','Stock Dark Grey':'原版 深灰','Stock Black':'原版 黑色','Stock Light Grey':'原版 浅灰',
 'Silver Metallic':'银色金属','Steel Metallic':'钢制金属','Gold Metallic':'金色金属','Bronze Metallic':'青铜金属',
 'Brass Metallic':'黄铜金属','Platinum Metallic':'铂金金属',
 'No QD':'无快拆','No strip':'无条带','Docking':'对接','4 Fins':'4 片尾翼','2 Fins':'2 片尾翼',
 'LiquidFuel':'液体燃料','Ore':'矿石','Snacks':'零食','Snacks + Soil':'零食 + 土壤','Soil':'土壤',
 'FreshAir':'新鲜空气','Air Combo':'组合空气','Stale Air':'污浊空气','LifeSupport':'生命支持',
 'Food':'食物','Oxygen':'氧气','Waste':'废物','WasteWater':'废水','CarbonDioxide':'二氧化碳',
 'Supplies':'补给','Mulch':'腐殖质','Fertilizer':'肥料','All Sewage':'全部污水','Essentials':'必需品',
 'Ammonia':'氨','Nitrogen':'氮','Kerolox':'煤油/液氧','Hydrolox':'氢/氧','Space Dust Collecter Data':'太空尘埃收集数据',
 'Heat Sinks':'散热片','Measuring Tools':'测量工具','Gravitic Generators':'引力发生器','Graviolium':'引力矿（Graviolium）',
 'Gravitic Engines':'引力发动机','Warp Core':'曲速核心','Warp Coils':'曲速线圈','Warp Rings':'曲速环',
 'Jump Point':'跳跃点','Printers & Recyclers':'打印机与回收器','Smelters':'冶炼厂','Workshops':'车间','Ingredient Items':'原料物品',
 'Funny, It Worked Last Time... Droneship':'有趣，上次还好好的……无人船',"Tundra's Landing Barge":"Tundra 着陆驳船",
 'Classic rockets need classic launchclamps.':'经典火箭需要经典的发射夹。',
 'Classic rockets need classic erectors.':'经典火箭需要经典的起竖架。',
 'Monoprop RCS block to push your precious from dangerous things.':'用于将你的宝贝推离危险物的单组元 RCS 模块。',
 'Advanced Monoprop RCS block to push your precious from dangerous things.':'用于将你的宝贝推离危险物的高级单组元 RCS 模块。',
 'Advanced Haddock Gas Thruster':'高级 Haddock 燃气推进器',
 'Slightly larger than those sold by Lackluster Labs Manufacturing. Lights up at night.':'比 Lackluster Labs Manufacturing 出售的略大。夜间会亮起。',
 'Nissen Hut 8m':'尼森棚屋 8 米',
 'Shows the direction the wind is blowing.':'显示风向。','glowy...':'发光……',
 'Ballistic Jump Autopilot':'弹道跳跃自动驾驶','To Orbit Autopilot':'入轨自动驾驶','Rendezvous Autopilot':'交会自动驾驶',
 'Throttle Controlled Avionics Subsystem':'节流控制航空电子子系统','Landing Autopilot':'着陆自动驾驶',
 'Orbital Maneuver Autopilot':'轨道机动自动驾驶','Collision Prevention System':'碰撞预防系统',
 'Deorbit Autopilot':'离轨自动驾驶','Orbital Match Velocity Autopilot':'轨道速度匹配自动驾驶',
 'Volumetric shock cones':'体积式激波锥','Fixed set of 20 particles':'固定 20 粒子集','Fixed set of 40 particles':'固定 40 粒子集',
 'A Unity Shuriken particle system':'Unity Shuriken 粒子系统',
 'Additive shader-driven deformation material':'叠加着色器驱动变形材质','Distortion shader':'扭曲着色器',
 'Additive bone-driven deformation material.':'叠加骨骼驱动变形材质。','Additive billboard shader.':'叠加广告牌着色器。',
 'Additive volumetric shock cone deformation material':'叠加体积式激波锥变形材质',
 'Additive volumetric deformation material':'叠加体积变形材质',
 'Repeated additive shader-driven deformation material':'重复叠加着色器驱动变形材质',
 'Additive shader-driven animated noise mimicing particle behavior':'叠加着色器驱动动画噪声模拟粒子行为',
 # ---- KRE (KerbalReusabilityExpansion) part titles/descriptions ----
 'Attachment unit for landing legs.':'着陆腿的附件单元。',
 'Originally developed in an attempt to cook oversized waffles this part proved itself to reliably slow down and steer rocket stages on descent. Note that the small arrow needs to point towards space.':'最初是为制作超大华夫饼而开发的，但该部件证明了自己能可靠地减速并操控下降中的火箭级。注意小箭头需指向太空。',
 'LT-37L Landing Gear':'LT-37L 起落架','LT-37M Landing Gear':'LT-37M 起落架',
 'Glenn Leg Mount Large':'Glenn 着陆腿支架 大型','Glenn Leg Mount Medium':'Glenn 着陆腿支架 中型',
 'Glenn Legs Large':'Glenn 着陆腿 大型','Glenn Legs Medium':'Glenn 着陆腿 中型',
 'Large deployable landing legs. Attachment unit sold seperately.':'大型可展开着陆腿。附件单元另售。',
 'Medium-sized deployable landing legs. Attachment unit sold seperately.':'中型可展开着陆腿。附件单元另售。',
 'Light landing legs for smaller stages. Warranty void if used for non-suborbital flights. This is not a drill.':'用于较小火箭级的轻型着陆腿。用于非亚轨道飞行则保修失效。这不是演习。',
 'Light landing legs for smaller stages.':'用于较小火箭级的轻型着陆腿。',
 'Falcon Landing Gear Large':'Falcon 起落架 大型','Large landing legs for first stages.':'用于一级的大型着陆腿。',
 'Falcon Landing Gear Medium':'Falcon 起落架 中型','Medium-sized landing legs for first stages.':'用于一级的中型着陆腿。',
 'Falcon Landing Gear Small':'Falcon 起落架 小型','Small landing legs for first stages.':'用于一级的小型着陆腿。',
 'Deployable Wing':'可展开机翼','Deployable Wing Base':'可展开机翼基座','Attachment unit for deployable wing surfaces.':'可展开翼面的附件单元。',
 'Advanced Vernier Thruster Large':'高级游标推进器 大型','Advanced Vernier Thruster Medium':'高级游标推进器 中型',
 'Aerodynamic Docking Port':'气动对接端口','A docking port disguised as an aerodynamic nose cone. Fully compatible with the Clamp-O-Tron Docking Port system.':'伪装成气动头锥的对接端口。完全兼容 Clamp-O-Tron 对接端口系统。',
 'SuperDraco Engine':'SuperDraco 发动机','High thrust for lousy efficency. Perfect for landing capsules and providing in-flight abort capability.':'高推力、低效率。非常适合着陆舱并提供飞行中中止能力。',
 'SuperDraco Engine RCS':'SuperDraco 发动机 RCS','High thrust for lousy efficency. Perfect for landing capsules and providing in-flight abort capability. Comes with multidirectional RCS thrusters.':'高推力、低效率。非常适合着陆舱并提供飞行中中止能力。附带多向 RCS 推进器。',
 'Dragon Fuel Tank':'Dragon 燃料箱','A small heat-resistant fuel tank.':'一个小型耐热燃料箱。',
 'Grid Fin Large':'栅格翼 大型','Grid Fin Medium':'栅格翼 中型','Grid Fin Small':'栅格翼 小型',
 'Dragon Heat Shield':'Dragon 隔热罩','A medium structural heat shield. Includes depolyable landing legs that make for a more elegant touchdown. The shroud acts as decoupler.':'一个中型结构隔热罩。包含可展开着陆腿，使着陆更优雅。罩体充当分离机构。',
 'New Shepard Landing Leg Medium':'New Shepard 着陆腿 中型','New Shepard Landing Leg Small':'New Shepard 着陆腿 小型',
 'Shepard Leg Medium':'Shepard 着陆腿 中型','Shepard Leg Small':'Shepard 着陆腿 小型',
 'Falcon Landing Gear Mk2 Large':'Falcon Mk2 起落架 大型','Large Mk2 landing legs for first stages.':'用于一级的大型 Mk2 着陆腿。',
 'Falcon Landing Gear Mk2 Medium':'Falcon Mk2 起落架 中型','Medium-sized Mk2 landing legs for first stages.':'用于一级的中型 Mk2 着陆腿。',
 'Trunk':'货舱','Trunk Fin':'货舱翼','A small wing designed to make spacecraft look cool. It was later discovered to also help with aerodynamic stability in case of an in-flight abort.':'一个为让航天器看起来很酷而设计的小翼。后来发现它也能在飞行中止时帮助气动稳定。',
}

# ---- regex pattern transformers (systematic families) ----
PATTERNS = [
 (r'^Launch Pad (\d+)$', lambda m: f'发射台 {m.group(1)}'),
 (r"^Tundra's Launch Complex (\d+)$", lambda m: f"Tundra 发射综合体 {m.group(1)}"),
 (r'^Launch Pad (\d+)-(\d+) Blockhouse$', lambda m: f'发射台 {m.group(1)}-{m.group(2)} 掩体'),
 (r"^Tundra's Launch Complex (\d+)-(\d+) Blockhouse$", lambda m: f"Tundra 发射综合体 {m.group(1)}-{m.group(2)} 掩体"),
 (r'^Crawler-way (\d+) Degree (Right|Left) Curve$', lambda m: f'履带路 {m.group(1)} 度{"右" if m.group(2)=="Right" else "左"}弯'),
 (r'^Unpaved (\d+) Degree (Right|Left) Curve$', lambda m: f'未铺装 {m.group(1)} 度{"右" if m.group(2)=="Right" else "左"}弯'),
 (r'^Paved (\d+) Degree (Right|Left) Curve$', lambda m: f'铺装 {m.group(1)} 度{"右" if m.group(2)=="Right" else "左"}弯'),
 (r'^Crawler-way (T-Section|to Road Split|90 Degree|45 Degree|30 Degree|15 Degree|Split Left|Split Right)$',
   lambda m: {'T-Section':'履带路 T 形段','to Road Split':'履带路至道路分叉','90 Degree':'履带路 90 度','45 Degree':'履带路 45 度','30 Degree':'履带路 30 度','15 Degree':'履带路 15 度','Split Left':'履带路左分叉','Split Right':'履带路右分叉'}[m.group(1)]),
 (r'^Road to Crawler-way Split$','道路至履带路分叉'),
 (r'^Crawler-way to Road Split$','履带路至道路分叉'),
 (r'^A (\d+)m Road with channels on each side\.$', lambda m: f'一条 {m.group(1)} 米两侧带沟渠的道路。'),
 (r'^A (\d+)m Road with a channel on one side\.$', lambda m: f'一条 {m.group(1)} 米一侧带沟渠的道路。'),
 (r'^Paved to Dirt Road$','铺装转土路'),
 (r'^Kerbcrete (\d+)M (Cube|Ramp|Slab) - (Grey|Duna|Eve|Minmus)$',
   lambda m: f'Kerbcrete {m.group(1)}米{"立方块" if m.group(2)=="Cube" else "坡道" if m.group(2)=="Ramp" else "板"} - {m.group(3)}'),
 (r'^Kerbcrete$','Kerbcrete（混凝土）'),
 (r'^Adjustable Landing Gear \((Large|Medium|Small|Small - Side)\)$',
   lambda m: f'可调节起落架（{"大型" if m.group(1)=="Large" else "中型" if m.group(1)=="Medium" else "小型" if m.group(1)=="Small" else "小型-侧置"}）'),
 (r'^(White|Beige White|Light Gray|Dark Gray|Black|Red|Green|Blue|Brown|Drab Olive|Olive|Orange|Yellow|Cyan|Magenta|Purple) Paint$',
   lambda m: f'{m.group(1)} 涂料'),
 (r'^(\d+) Small houses arranged on a small hex base\.$', lambda m: f'{m.group(1)} 栋排列于小型六边形底座上的小住宅。'),
 (r'^S1 Crawlerway (\d+)m$', lambda m: f'S1 履带路 {m.group(1)} 米'),
 (r'^S2 Crawlerway (\d+)m$', lambda m: f'S2 履带路 {m.group(1)} 米'),
 (r'^A (\d+)m Road with a channel on one side\.$', lambda m: f'一条 {m.group(1)} 米一侧带沟渠的道路。'),
]

# ---- term substitution dictionary (ordered, longer first) ----
TERMS = [
 (r'\bLiquid Fuel\b','液体燃料'),(r'\bOxidizer\b','氧化剂'),(r'\bFuel Tank\b','燃料箱'),
 (r'\bFuel\b','燃料'),(r'\bMonoPropellant\b','单组元推进剂'),(r'\bXenonGas\b','氙气'),
 (r'\bHydrogen\b','氢'),(r'\bMethane\b','甲烷'),(r'\bMethalox\b','甲烷/液氧'),
 (r'\bLqdHydrogen\b','液氢'),(r'\bLqdMethane\b','液甲烷'),(r'\bGlykerol\b','甘油醇'),
 (r'\bPlasma\b','等离子'),(r'\bAntimatter\b','反物质'),(r'\bElectricCharge\b','电能'),
 (r'\bIntakeAir\b','进气'),(r'\bSolidFuel\b','固体燃料'),
 (r'\bEngine\b','发动机'),(r'\bVacuum Engine\b','真空发动机'),(r'\bLauncher\b','发射器'),
 (r'\bCommand Pod\b','指令舱'),(r'\bPod\b','舱'),(r'\bTank\b','油箱'),
 (r'\bNozzle\b','喷管'),(r'\bMvac Nozzle\b','Mvac 喷管'),(r'\bShroud\b','整流罩'),
 (r'\bAerodynamic Shroud\b','气动整流罩'),
 (r'\bLanding Gear\b','起落架'),(r'\bGear\b','起落架'),(r'\bHydraulic Leg\b','液压腿'),
 (r'\bLeg\b','着陆腿'),(r'\bTrack\b','履带'),(r'\bExtending Leg\b','伸缩腿'),
 (r'\bFolding\b','折叠'),(r'\bFoldable\b','可折叠'),(r'\bAdjustable\b','可调节'),
 (r'\bHydraulic\b','液压'),(r'\bExtendable\b','可伸展'),(r'\bExtending\b','伸缩'),
 (r'\bAuxiliary\b','辅助'),(r'\bAux\b','辅助'),(r'\bPower Unit\b','动力单元'),
 (r'\bMagnetic\b','磁'),(r'\bMagnet\b','磁'),(r'\bOmnidirectional\b','全向'),
 (r'\bBeacon Light\b','信标灯'),(r'\bBeacon\b','信标'),(r'\bLight\b','灯'),
 (r'\bDish\b','碟形天线'),(r'\bComm Dish\b','通信天线'),(r'\bObservatory\b','天文台'),
 (r'\bWindmills\b','风车'),(r'\bWindmill\b','风车'),(r'\bTower\b','塔'),
 (r'\bLightning Towers\b','避雷塔'),(r'\bControl Tower\b','控制塔'),
 (r'\bLaunch Control\b','发射控制'),(r'\bControl Centre\b','控制中心'),
 (r'\bControl Center\b','控制中心'),(r'\bMission Control\b','任务控制'),
 (r'\bMed Comm\b','医疗通信'),(r'\bMed Vehicle\b','医疗载具'),(r'\bVehicle Spawn\b','载具生成点'),
 (r'\bSpawn\b','生成点'),(r'\bHangar\b','机库'),(r'\bHeliport\b','直升机停机坪'),
 (r'\bHelipad\b','直升机停机坪'),(r'\bRunway\b','跑道'),(r'\bRoad\b','道路'),
 (r'\bBridge\b','桥'),(r'\bBridge Anchor\b','桥锚'),(r'\bTruss\b','桁架'),
 (r'\bPlatform\b','平台'),(r'\bLauncher Platform\b','发射平台'),
 (r'\bTruss Platform\b','桁架平台'),(r'\bRadiator\b','散热器'),(r'\bExotic Radiators\b','异域散热器'),
 (r'\bSolar Panel\b','太阳能板'),(r'\bSolar\b','太阳能'),(r'\bPanel\b','面板'),
 (r'\bModule\b','模块'),(r'\bBoots\b','靴'),(r'\bCamera\b','摄像机'),
 (r'\bConvertible Storage\b','可变形存储'),(r'\bStorage\b','存储'),(r'\bConvertible\b','可变形'),
 (r'\bStandalone\b','独立'),(r'\bPaved\b','铺装'),(r'\bUnpaved\b','未铺装'),
 (r'\bFlexible\b','柔性'),(r'\bStatic\b','静态'),(r'\bDynamic\b','动态'),
 (r'\bExotic\b','异域'),(r'\bPrimitive\b','原始'),(r'\bBasic\b','基础'),
 (r'\bSimple\b','简单'),(r'\bComplex\b','复杂'),(r'\bVariable\b','可变'),
 (r'\bRefurbished\b','翻新'),(r'\bTemporary\b','临时'),(r'\bEssential\b','必备'),
 (r'\bRepurposed\b','改装'),(r'\bPrefab\b','预制'),(r'\bGeneric\b','通用'),
 (r'\bIndustrial\b','工业'),(r'\bConstruction\b','建造'),(r'\bGeneral purpose\b','通用'),
 (r'\bExternal\b','外部'),(r'\bRadial\b','径向'),(r'\bRadial-mount\b','径向安装'),
 (r'\bMulti-function\b','多功能'),(r'\bMultiFunction\b','多功能'),(r'\bOriginal\b','原始'),
 (r'\bGround level\b','地面'),(r'\bGround\b','地面'),(r'\bVacuum\b','真空'),
 (r'\bUpper stage\b','上面级'),(r'\bUpper\b','上'),(r'\bLower\b','下'),
 (r'\bHeavy\b','重型'),(r'\bTall\b','高'),(r'\bLong\b','长'),(r'\bShort\b','短'),
 (r'\bLarge\b','大型'),(r'\bMedium\b','中型'),(r'\bSmall\b','小型'),
 (r'\bMini\b','迷你'),(r'\bBig\b','大'),(r'\bExtra\b','额外'),
 (r'\bObservatory Base\b','天文台基地'),(r'\bBase\b','基地'),(r'\bBuilding\b','建筑'),
 (r'\bHouses\b','住宅'),(r'\bHouse\b','住宅'),(r'\bMaintenance\b','维护'),
 (r'\bFuel tank farm\b','燃油箱场'),(r'\bTank farm\b','油箱场'),(r'\bDam\b','水坝'),
 (r'\bReservoir\b','水库'),(r'\bFiller\b','填充段'),(r'\bSection\b','段'),
 (r'\bTriangle\b','三角形'),(r'\bChannel\b','沟渠'),(r'\bAnchor\b','锚'),
 (r'\bEndcap\b','端盖'),(r'\bVariant\b','变体'),(r'\bColor\b','颜色'),
 (r'\bCorner\b','角'),(r'\bCurve\b','弯道'),(r'\bSplit\b','分叉'),
 (r'\bBlockhouse\b','掩体'),(r'\bTrees\b','树'),(r'\bTree\b','树'),
 (r'\bHill\b','山丘'),(r'\bTourism\b','旅游'),(r'\bCommand\b','指令'),
 (r'\bCenter\b','中心'),(r'\bCentre\b','中心'),(r'\bComplex\b','综合体'),
 (r'\bPad\b','发射台'),(r'\bAircraft\b','飞机'),(r'\bPlane\b','飞机'),
 (r'\bVehicle\b','载具'),(r'\bSlab\b','板'),(r'\bRamp\b','坡道'),
 (r'\bCube\b','立方块'),(r'\bRod\b','杆'),(r'\bCap\b','端盖'),
 (r'\bDegree\b','度'),(r'\bLeft\b','左'),(r'\bRight\b','右'),
 (r'\bClosed\b','关闭'),(r'\bOpen\b','开启'),(r'\bBot\b','底'),(r'\bTop\b','顶'),
 (r'\bBottom\b','底'),(r'\bDual\b','双'),(r'\bSingle\b','单'),
 (r'\bCrash\b','坠毁'),(r'\bPlanes\b','飞机'),(r'\bPlane\b','飞机'),
 (r'\bWarranty void if buzzed\b','被低空掠过则保修失效'),
 (r'\bSmall Vehicle\b','小型载具'),(r'\bMed\b','医疗'),
 (r'\bCrawlerway\b','履带路'),(r'\bTaxiway\b','滑行道'),(r'\bTerminal\b','航站楼'),
 (r'\bIntersection\b','交叉口'),(r'\bJunction\b','交叉'),(r'\bAdapter\b','适配器'),
 (r'\bTile\b','模块'),(r'\bBlank\b','空白'),(r'\bWatertower\b','水塔'),(r'\bWater Tower\b','水塔'),
 (r'\bWind Turbine\b','风力涡轮机'),(r'\bWindsock\b','风向标'),(r'\bWind Sock\b','风向标'),
 (r'\bTransmitter\b','发射机'),(r'\bMast\b','桅杆'),(r'\bSpawn Point\b','生成点'),
 (r'\bOutpost\b','前哨'),(r'\bResearch\b','研究'),(r'\bFacility\b','设施'),
 (r'\bHorizontal\b','水平'),(r'\bVertical\b','垂直'),(r'\bIntegration\b','集成'),
 (r'\bProcessing\b','处理'),(r'\bPayload\b','有效载荷'),(r'\bTracking Station\b','跟踪站'),
 (r'\bLanding Zone\b','着陆区'),(r'\bLanding Pad\b','着陆台'),(r'\bReusable\b','可重复使用'),
 (r'\bRocket\b','火箭'),(r'\bRegion\b','区域'),(r'\bSecret\b','秘密'),
 (r'\bMemorial\b','纪念碑'),(r'\bAstronaut\b','宇航员'),(r'\bAbsent\b','缺席'),
 (r'\bMagic\b','魔法'),(r'\bBox\b','盒'),(r'\bBridge\b','桥'),(r'\bSlope\b','斜坡'),
 (r'\bDead End\b','死胡同'),(r'\bRadio\b','无线电'),(r'\bTransmission\b','传输'),
 (r'\bFrontage\b','沿街'),(r'\bViaduct\b','高架桥'),(r'\bPier\b','码头'),
 (r'\bDepot\b','仓库'),(r'\bContainer\b','集装箱'),(r'\bPlatform\b','平台'),
 (r'\bEdge\b','边'),(r'\bStorey\b','层'),(r'\bTier\b','级'),(r'\bStation\b','站'),
 (r'\bRadome\b','雷达罩'),(r'\bCell\b','蜂窝'),(r'\bCorner\b','拐角'),
 (r'\bfor\b','用于'),(r'\bwith\b','带'),(r'\band\b','和'),(r'\bused\b','用于'),
 (r'\buse\b','使用'),(r'\bdesigned\b','设计'),(r'\bprovide\b','提供'),(r'\bsupport\b','支撑'),
 (r'\bvehicle\b','载具'),(r'\bvehicles\b','载具'),(r'\bwater\b','水'),(r'\bradar\b','雷达'),
]

try:
    MANUAL = json.load(open('cfg_manual.json', encoding='utf-8'))
except Exception:
    MANUAL = {}

def translate(val):
    if val in SKIP: return None
    if '#' in val: return None   # #LOC / #autoLOC keys are KSP localization refs, do NOT translate
    if val in MANUAL: return MANUAL[val]
    if val in PHRASE: return PHRASE[val]
    # patterns
    for pat, repl in PATTERNS:
        if isinstance(repl, str):
            if re.match(pat, val): return repl
        else:
            m = re.match(pat, val)
            if m: return repl(m)
    # term substitution
    out = val
    for rx, zh in TERMS:
        out = re.sub(rx, zh, out, flags=re.I)
    # tidy parentheses with spaces
    out = out.replace('( ','（').replace(' )', '）').replace('(','（').replace(')','）')
    out = re.sub(r'\s+', ' ', out).strip()
    return out

# build map
trans_map = {}
residual = []
for mod, recs in allrecs.items():
    for r in recs:
        v = r['value']
        if v in trans_map: continue
        t = translate(v)
        trans_map[v] = t

# stats
def cjk_ratio(s):
    if not s: return 0
    c=sum(1 for c in s if 0x4e00<=ord(c)<=0x9fff)
    letters=sum(1 for c in s if c.isalpha())
    return c/max(1,letters)
leftover=[]
for v,t in trans_map.items():
    if t is None: continue
    if cjk_ratio(t) < 0.25 and re.search(r'[A-Za-z]{3,}', t):
        leftover.append((v,t))
print(f"total unique values: {len(trans_map)}")
print(f"translated (non-skip): {sum(1 for v,t in trans_map.items() if t)}")
print(f"skipped: {sum(1 for v,t in trans_map.items() if t is None)}")
print(f"residual (still >75% english letters): {len(leftover)}")
print("\n--- residual samples (need manual) ---")
for v,t in leftover[:60]:
    print(f"  {v!r} -> {t!r}")

json.dump(trans_map, open('cfg_trans_map.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print("\nWrote cfg_trans_map.json")
