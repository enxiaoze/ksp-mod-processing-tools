# -*- coding: utf-8 -*-
"""清理 persistent.sfs 中引用已卸载 mod 的失效 SCENARIO 节点。
在隔离存档副本上运行；用花括号配对精确定位，不误删相邻节点。
用法: python ksp_clean_scenarios.py <persistent.sfs路径> [--apply]
"""
import sys, re, shutil, os

TARGETS = {
    'TimeControlScenario', 'WOLF_CrewTransferScenario', 'WOLF_ScenarioModule',
    'KolonizationScenario', 'PlanetaryLogisticsScenario', 'ScenarioOrbitalLogistics',
}

def find_block(text, name):
    """定位 name = <name> 所在的 SCENARIO 块 [start,end)，用括号配对。"""
    m = re.search(r'\bname\s*=\s*' + re.escape(name) + r'\s*$', text, re.M)
    if not m:
        return None
    idx = m.start()
    start = text.rfind('SCENARIO', 0, idx)
    if start < 0:
        return None
    brace = text.find('{', start)
    if brace < 0:
        return None
    depth = 0
    for j in range(brace, len(text)):
        if text[j] == '{':
            depth += 1
        elif text[j] == '}':
            depth -= 1
            if depth == 0:
                return (start, j + 1)
    return None

def main():
    if len(sys.argv) < 2:
        print('usage: ksp_clean_scenarios.py <persistent.sfs> [--apply]'); sys.exit(1)
    path = sys.argv[1]
    apply = '--apply' in sys.argv
    text = open(path, encoding='utf-8', errors='ignore').read()
    ranges = []
    for name in sorted(TARGETS):
        r = find_block(text, name)
        print('%-32s %s' % (name, ('block %d..%d (%d chars)' % (r[0], r[1], r[1]-r[0])) if r else 'NOT FOUND'))
        if r:
            ranges.append(r)
    if not ranges:
        print('nothing to clean'); return
    ranges.sort()
    # 合并/去重检查
    for i in range(1, len(ranges)):
        if ranges[i][0] < ranges[i-1][1]:
            print('ERROR: overlapping blocks, abort'); sys.exit(1)
    out = text
    for s, e in reversed(ranges):
        out = out[:s] + out[e:]
    # 验证：括号平衡、目标节点清零、大小合理
    print()
    print('braces before: %d/%d' % (text.count('{'), text.count('}')))
    print('braces after : %d/%d' % (out.count('{'), out.count('}')))
    for name in sorted(TARGETS):
        left = len(re.findall(r'\bname\s*=\s*' + re.escape(name) + r'\s*$', out, re.M))
        print('remaining %-28s %d' % (name, left))
    print('size: %d -> %d bytes' % (len(text.encode('utf-8')), len(out.encode('utf-8'))))
    if text.count('{') != text.count('}') or out.count('{') != out.count('}'):
        print('ERROR: brace imbalance, abort'); sys.exit(1)
    if apply:
        bak = path + '.bak_scenarios'
        if not os.path.exists(bak):
            shutil.copy2(path, bak)
            print('backup ->', bak)
        open(path, 'w', encoding='utf-8', newline='').write(out)
        print('APPLIED:', path)
    else:
        print('DRY RUN only (add --apply to write)')

if __name__ == '__main__':
    main()
