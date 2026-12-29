# -*- coding: utf-8 -*-
"""按阶段聚合并分类本次 KSP 运行产生的 A 类异常（ERR/EXC/FATAL）。"""
import re, collections

P = r'D:/yuxi/ksp_iso_test/KSP.log'
lines = open(P, encoding='utf-8', errors='ignore').read().splitlines()

def sec(t):
    h, m, s = t.split(':')
    return int(h) * 3600 + int(m) * 60 + float(s)

B_LOAD = sec('20:09:55')   # 载入存档点击时刻
B_RUN = sec('20:10:30')    # 场景运行
B_QUIT = sec('20:13:30')   # 退出开始

phases = collections.Counter()
types = collections.Counter()
samples = {}
pat = re.compile(r'^\[(ERR|EXC|FATAL) (\d\d:\d\d:\d\d\.\d+)\] (.*)$')

def classify(ln, msg):
    if 'MASRadar.FixedUpdate' in ln: return 'MASRadar.FixedUpdate NRE (每帧刷屏)'
    if 'ADDON BINDER' in msg: return 'ADDON BINDER 程序集解析失败'
    if '[Restock]' in msg: return 'Restock 找不到模型/纹理'
    if 'HierarchyUtil' in msg: return 'HierarchyUtil CompileID 失败'
    if 'ClickThroughBlocker' in msg: return 'CTB Harmony 补丁失败'
    if 'Cannot find a Module of typename' in msg: return 'ScenarioModule 类型缺失'
    if 'ScenarioModule is null' in msg: return 'ScenarioModule is null (伴生)'
    if 'ModuleLight threw during OnStart' in msg: return 'ModuleLight OnStart NRE'
    if 'SyncModuleControlSurface threw' in msg: return 'SyncModuleControlSurface OnStart NRE'
    if 'SCANsat threw during OnStart' in msg: return 'SCANsat OnStart NRE'
    if "Material doesn't have a texture property" in msg: return '材质缺 _Emissive/_BumpMap 属性'
    if 'Texture ' in msg and 'not found' in msg: return 'KSR 贴图缺失'
    if 'Cannot find fx group' in msg: return 'fx group 缺失 (decoupler)'
    if 'Triggers on concave MeshColliders' in msg: return '凹面 MeshCollider 触发器'
    if 'Terminating stock loader coroutine' in msg: return '终止原版 loader 协程 (预期)'
    if 'WildBlueCore' in ln: return 'WildBlueCore OnDestroy NRE'
    if 'NullReferenceException' in msg: return '其它 NRE'
    return '其它: ' + msg[:55]

for ln in lines:
    m = pat.match(ln)
    if not m: continue
    lvl, ts, msg = m.groups()
    t = sec(ts)
    if t < B_LOAD: ph = '启动'
    elif t < B_RUN: ph = '加载存档'
    elif t < B_QUIT: ph = '场景运行'
    else: ph = '退出'
    phases[ph] += 1
    k = classify(ln, msg)
    types[(ph, k)] += 1
    samples.setdefault((ph, k), msg[:170])

print('=== 各阶段 A 类异常总数 ===')
for ph in ['启动', '加载存档', '场景运行', '退出']:
    print('  %-8s %d' % (ph, phases.get(ph, 0)))
print('  合计     %d' % sum(phases.values()))
print()
print('=== 按阶段 + 类型聚合 (Top 40) ===')
for (ph, k), c in types.most_common(40):
    print('  [%-6s] %6d  %s' % (ph, c, k))
