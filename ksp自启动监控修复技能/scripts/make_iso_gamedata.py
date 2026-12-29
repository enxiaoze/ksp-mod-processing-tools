#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""为隔离环境准备独立 GameData 副本：复制真实 GameData 到隔离目录，
然后把 MAS DLL 换成补丁版。真实 GameData 全程只读。"""
import os, shutil, sys, time

SRC = r"D:/yuxi/Kerbal Space Program/GameData"
ISO = r"D:/yuxi/ksp_iso_test"
LINK = os.path.join(ISO, "GameData")
STAGE = os.path.join(ISO, "GameData_patched")
MAS_REL = os.path.join("MOARdV", "AvionicsSystems", "AvionicsSystems.dll")
PATCHED = r"C:/Users/Administrator/WorkBuddy/2026-08-12-20-07-57/masradar_work/AvionicsSystems.patched.dll"

def log(*a):
    print("[%s]" % time.strftime("%H:%M:%S"), *a, flush=True)

def main():
    # 1) 若隔离 GameData 是符号链接，先删除链接（不删除真实目录内容）
    if os.path.islink(LINK):
        log("removing symlink:", LINK, "->", os.readlink(LINK))
        os.unlink(LINK)
    elif os.path.exists(LINK):
        log("ERROR: GameData exists and is NOT a symlink; refusing to overwrite")
        sys.exit(1)

    # 2) 复制真实 GameData 到 stage
    if not os.path.exists(STAGE):
        log("copying GameData ->", STAGE, "(this may take a few minutes)")
        t0 = time.time()
        shutil.copytree(SRC, STAGE, dirs_exist_ok=True)
        log("copy done in %.1fs" % (time.time() - t0))
    else:
        log("stage already exists, reusing:", STAGE)

    # 3) 替换 MAS DLL 为补丁版
    dst = os.path.join(STAGE, MAS_REL)
    if not os.path.exists(dst):
        raise SystemExit("MAS DLL not found in stage: " + dst)
    bak = dst + ".orig"
    if not os.path.exists(bak):
        shutil.copy2(dst, bak)
        log("staged dll backup ->", bak)
    tmp = dst + ".swap"
    shutil.copy2(PATCHED, tmp)
    os.replace(tmp, dst)
    log("staged MAS DLL replaced with PATCHED")

    # 4) 把 stage 改名为 GameData（隔离环境使用）
    #   先确认 LINK 已不存在
    if os.path.exists(LINK):
        raise SystemExit("GameData path occupied unexpectedly")
    os.rename(STAGE, LINK)
    log("isolated GameData ready at", LINK)

if __name__ == "__main__":
    main()
