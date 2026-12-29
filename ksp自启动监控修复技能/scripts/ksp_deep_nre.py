# -*- coding: utf-8 -*-
"""深挖场景运行阶段 NRE 的调用来源，以及可修复项定位。"""
import re, collections
P = r'D:/yuxi/ksp_iso_test/KSP.log'
lines = open(P, encoding='utf-8', errors='ignore').read().splitlines()

# 找所有 EXC 块的首行（[EXC time] 类型: 消息），其后紧跟堆栈行
exc_starts = []
for i, ln in enumerate(lines):
    if re.match(r'^\[EXC \d\d:\d\d:\d\d\.\d+\]', ln):
        exc_starts.append(i)

# 统计每个异常的首个堆栈帧
frame_counter = collections.Counter()
for i in exc_starts:
    first = lines[i+1].strip() if i+1 < len(lines) else ''
    # 取 "at XXX" 行或类型行
    frame_counter[first[:120]] += 1

print('=== 场景运行阶段 EXC 堆栈首帧 Top 25 ===')
for k, c in frame_counter.most_common(25):
    print('  %6d  %s' % (c, k))

print()
print('=== MASRadar NRE 的完整堆栈样本（首2个）===')
shown = 0
for i in exc_starts:
    if 'MASRadar' in lines[i]:
        for ln in lines[i:i+8]: print('   ', ln)
        print('   ---')
        shown += 1
        if shown >= 2: break

print()
print('=== 可修复线索：缺失的 PartModule / ScenarioModule 类型 ===')
mods = collections.Counter()
for ln in lines:
    m = re.search(r"Cannot find a PartModule of typename '([^']+)'", ln)
    if m: mods[m.group(1)] += 1
for k, c in mods.most_common(): print('  %4d  %s' % (c, k))

print()
print('=== ScenarioModule 缺失类型 ===')
scen = collections.Counter()
for ln in lines:
    m = re.search(r"Cannot find a Module of typename '([^']+)'", ln)
    if m: scen[m.group(1)] += 1
for k, c in scen.most_common(): print('  %4d  %s' % (c, k))
