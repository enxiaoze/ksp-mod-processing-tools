#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""编译 IL 补丁程序，对只读副本打补丁，输出到工作目录（不碰 GameData）。"""
import os, subprocess, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
WINDIR = os.environ.get("WINDIR", r"C:\Windows")

def find_compiler():
    for fx in ("Framework64", "Framework"):
        p = os.path.join(WINDIR, "Microsoft.NET", fx, "v4.0.30319", "c" + "sc.exe")
        if os.path.exists(p):
            return p
    raise SystemExit("compiler not found")

compiler = find_compiler()
dlllib = os.path.join(HERE, "dnlib.dll")

def compile_one(csname, exename):
    cs = os.path.join(HERE, csname)
    exe = os.path.join(HERE, exename)
    r = subprocess.run([compiler, "/nologo", "/t:exe", "/r:" + dlllib, "/out:" + exe, cs],
                       capture_output=True, cwd=HERE)
    if r.returncode:
        print("COMPILE FAILED", csname, ":\n", (r.stdout + r.stderr).decode("gbk", "replace"))
        raise SystemExit(1)
    print("compiled", exename)
    return exe

# 1) 从原始只读副本重新复制一份干净的输入，避免累积补丁
src = os.path.join(HERE, "AvionicsSystems.work.dll")
inp = os.path.join(HERE, "input_clean.dll")
shutil.copy2(src, inp)

# 2) 编译补丁程序并运行
exe = compile_one("patch_il.cs", "patch_il.exe")
out = os.path.join(HERE, "AvionicsSystems.patched.dll")
r = subprocess.run([exe, inp, out], capture_output=True, cwd=HERE)
print("patch stdout:", r.stdout.decode("gbk", "replace").strip())
if r.stderr:
    print("patch stderr:", r.stderr.decode("gbk", "replace").strip())
if r.returncode != 0:
    raise SystemExit("patch failed rc=" + str(r.returncode))
if not os.path.exists(out):
    raise SystemExit("no output produced")
print("patched dll size:", os.path.getsize(out))
