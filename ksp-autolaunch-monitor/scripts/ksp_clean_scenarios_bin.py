# -*- coding: utf-8 -*-
"""二进制级清理 persistent.sfs 中引用已卸载 mod 的失效 SCENARIO 节点。

与文本版 ksp_clean_scenarios.py 的区别：
- 全程 bytes 操作，保留原始 CRLF / 编码 / 字节序，绝不把 \r\n 改成 \n；
- 只删除目标节点的原始字节区间，其余字节 1:1 不变（可反向验证）；
- 用花括号配对精确定位，不误删相邻节点。

用法:
    python ksp_clean_scenarios_bin.py <persistent.sfs路径>            # dry-run
    python ksp_clean_scenarios_bin.py <persistent.sfs路径> --apply     # 写入
"""
import sys, re, shutil, os

TARGETS = {
    'TimeControlScenario', 'WOLF_CrewTransferScenario', 'WOLF_ScenarioModule',
    'KolonizationScenario', 'PlanetaryLogisticsScenario', 'ScenarioOrbitalLogistics',
}


def find_block(buf, name):
    """定位 name = <name> 所在的 SCENARIO 块 [start,end)，字节级括号配对。"""
    pat = rb'\bname\s*=\s*' + name.encode('ascii') + rb'\s*$'
    m = re.search(pat, buf, re.M)
    if not m:
        return None
    idx = m.start()
    start = buf.rfind(b'SCENARIO', 0, idx)
    if start < 0:
        return None
    brace = buf.find(b'{', start)
    if brace < 0:
        return None
    depth = 0
    for j in range(brace, len(buf)):
        c = buf[j:j + 1]
        if c == b'{':
            depth += 1
        elif c == b'}':
            depth -= 1
            if depth == 0:
                return (start, j + 1)
    return None


def main():
    if len(sys.argv) < 2:
        print('usage: ksp_clean_scenarios_bin.py <persistent.sfs> [--apply]')
        sys.exit(1)
    path = sys.argv[1]
    apply = '--apply' in sys.argv
    buf = open(path, 'rb').read()
    ranges = []
    for name in sorted(TARGETS):
        r = find_block(buf, name)
        print('%-32s %s' % (
            name,
            ('block %d..%d (%d bytes)' % (r[0], r[1], r[1] - r[0])) if r else 'NOT FOUND'
        ))
        if r:
            ranges.append(r)
    if not ranges:
        print('nothing to clean')
        return
    ranges.sort()
    for i in range(1, len(ranges)):
        if ranges[i][0] < ranges[i - 1][1]:
            print('ERROR: overlapping blocks, abort')
            sys.exit(1)

    out = buf
    for s, e in reversed(ranges):
        out = out[:s] + out[e:]

    print()
    print('braces  before: %d/%d' % (buf.count(b'{'), buf.count(b'}')))
    print('braces  after : %d/%d' % (out.count(b'{'), out.count(b'}')))
    print('CRLF    before: %d  after: %d' % (buf.count(b'\r\n'), out.count(b'\r\n')))
    for name in sorted(TARGETS):
        left = len(re.findall(rb'\bname\s*=\s*' + name.encode('ascii') + rb'\s*$', out, re.M))
        print('remaining %-28s %d' % (name, left))
    print('size: %d -> %d bytes (removed %d)' % (len(buf), len(out), len(buf) - len(out)))

    # 安全闸：括号必须平衡、CRLF 只能因删除节点而减少（不能因换行转换归零）
    if buf.count(b'{') != buf.count(b'}') or out.count(b'{') != out.count(b'}'):
        print('ERROR: brace imbalance, abort')
        sys.exit(1)
    if out.count(b'\r\n') > buf.count(b'\r\n'):
        print('ERROR: CRLF increased, abort')
        sys.exit(1)
    for name in TARGETS:
        if re.search(rb'\bname\s*=\s*' + name.encode('ascii') + rb'\s*$', out, re.M):
            print('ERROR: target %s still present, abort' % name)
            sys.exit(1)

    # 反向验证：把删掉的字节按原位插回，必须逐字节还原原文件
    restored = out
    for s, e in sorted(ranges):
        restored = restored[:s] + buf[s:e] + restored[s:]
    if restored != buf:
        print('ERROR: reverse-restore mismatch, abort')
        sys.exit(1)
    print('reverse-restore check: OK (all other bytes untouched)')

    if apply:
        bak = path + '.bak_scenarios'
        if not os.path.exists(bak):
            shutil.copy2(path, bak)
            print('backup ->', bak)
        with open(path, 'wb') as f:
            f.write(out)
        print('APPLIED:', path)
    else:
        print('DRY RUN only (add --apply to write)')


if __name__ == '__main__':
    main()
