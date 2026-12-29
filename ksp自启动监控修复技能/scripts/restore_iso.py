#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复验后把隔离环境的 GameData 恢复为指向真实目录的符号链接。
保留 GameData_patched 作为备份（改名），不删除。"""
import os, sys, time

ISO = r"D:/yuxi/ksp_iso_test"
LINK = os.path.join(ISO, "GameData")
REAL = r"D:/yuxi/Kerbal Space Program/GameData"
STAGE_SAVE = os.path.join(ISO, "GameData_patched_backup")

def main():
    # 若当前是独立副本目录，改名保存
    if os.path.isdir(LINK) and not os.path.islink(LINK):
        if os.path.exists(STAGE_SAVE):
            print("backup dir already exists, removing old one:", STAGE_SAVE)
            # 保留旧的更安全：改用带时间戳
            STAGE_SAVE2 = STAGE_SAVE + "_" + time.strftime("%Y%m%d_%H%M%S")
            os.rename(LINK, STAGE_SAVE2)
            print("moved patched GameData to", STAGE_SAVE2)
        else:
            os.rename(LINK, STAGE_SAVE)
            print("moved patched GameData to", STAGE_SAVE)
    # 若已是符号链接则不动
    if os.path.islink(LINK):
        print("GameData already a symlink ->", os.readlink(LINK))
        return
    # 重建符号链接
    if not os.path.exists(LINK):
        import ctypes
        k32 = ctypes.windll.kernel32
        # SYMBOLIC_LINK_FLAG_DIRECTORY = 1, allow unprivileged = 2
        ok = k32.CreateSymbolicLinkW(LINK, REAL, 1)
        if not ok:
            # 回退到 mklink 需要管理员，尝试不带 unprivileged 标志
            ok = k32.CreateSymbolicLinkW(LINK, REAL, 1)
        print("created symlink GameData -> REAL, ok=", bool(ok))
        if not ok:
            print("WARNING: could not create symlink; manual fix needed")
    else:
        print("WARNING: GameData path occupied by unknown object")

if __name__ == "__main__":
    main()
