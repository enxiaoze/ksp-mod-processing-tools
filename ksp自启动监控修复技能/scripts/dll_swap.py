#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""临时切换 MAS DLL 为补丁版 / 恢复原版。带哈希校验。
用法:
  python dll_swap.py install   # 备份原版(若未备份)并把补丁版放到真实位置
  python dll_swap.py restore   # 从备份恢复原版
  python dll_swap.py status    # 显示当前状态
"""
import os, sys, shutil, hashlib

REAL = r"D:/yuxi/Kerbal Space Program/GameData/MOARdV/AvionicsSystems/AvionicsSystems.dll"
BAK = r"D:/yuxi/ksp_mod_backups/masradar_fix_20261211/AvionicsSystems.dll.bak"
PATCHED = r"C:/Users/Administrator/WorkBuddy/2026-08-12-20-07-57/masradar_work/AvionicsSystems.patched.dll"
ORIG_SHA = "bfffff3d25a9f7f660181a83bd5bec927d870d1e75eeee2dfaab2d7aa852c09b"

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def status():
    print("real exists :", os.path.exists(REAL), "sha:", sha(REAL) if os.path.exists(REAL) else "-")
    print("backup exists:", os.path.exists(BAK), "sha:", sha(BAK) if os.path.exists(BAK) else "-")
    print("patched exists:", os.path.exists(PATCHED), "sha:", sha(PATCHED) if os.path.exists(PATCHED) else "-")
    cur = sha(REAL) if os.path.exists(REAL) else "-"
    print("state:", "ORIGINAL" if cur == ORIG_SHA else ("PATCHED" if os.path.exists(PATCHED) and cur == sha(PATCHED) else "UNKNOWN"))

def install():
    # 确保备份正确
    if not os.path.exists(BAK):
        raise SystemExit("backup missing! abort")
    if sha(BAK) != ORIG_SHA:
        raise SystemExit("backup hash mismatch! abort")
    # 若当前已是补丁版，跳过
    if sha(REAL) == sha(PATCHED):
        print("already patched"); return
    # 若当前不是原版，先恢复到原版再继续（避免覆盖未知状态）
    if sha(REAL) != ORIG_SHA:
        print("WARNING: real dll is neither orig nor patched; restoring from backup first")
        restore()
    # 原子写：先写临时文件，os.replace
    tmp = REAL + ".swap_tmp"
    shutil.copy2(PATCHED, tmp)
    os.replace(tmp, REAL)
    print("INSTALLED patched dll. real sha:", sha(REAL))

def restore():
    if not os.path.exists(BAK) or sha(BAK) != ORIG_SHA:
        raise SystemExit("backup invalid, cannot restore")
    tmp = REAL + ".swap_tmp"
    shutil.copy2(BAK, tmp)
    os.replace(tmp, REAL)
    print("RESTORED original dll. real sha:", sha(REAL))

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    {"install": install, "restore": restore, "status": status}[cmd]()
