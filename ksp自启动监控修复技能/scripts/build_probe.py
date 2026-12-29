#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""编译并运行 IL 只读探针（复用项目既有的 dnlib + Framework 编译器模式）。"""
import os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
WINDIR = os.environ.get("WINDIR", r"C:\Windows")

def find_compiler():
    for fx in ("Framework64", "Framework"):
        p = os.path.join(WINDIR, "Microsoft.NET", fx, "v4.0.30319", "csc" + ".exe")
        if os.path.exists(p):
            return p
    raise SystemExit("compiler not found")

compiler = find_compiler()
cs = os.path.join(HERE, "inspect_il.cs")
exe = os.path.join(HERE, "inspect_il.exe")
dlllib = os.path.join(HERE, "dnlib.dll")

r = subprocess.run([compiler, "/nologo", "/t:exe", "/r:" + dlllib, "/out:" + exe, cs],
                   capture_output=True, cwd=HERE)
print("compile rc:", r.returncode)
if r.returncode:
    print((r.stdout + r.stderr).decode("gbk", "replace"))
    raise SystemExit(1)

dll = os.path.join(HERE, "AvionicsSystems.work.dll")
r2 = subprocess.run([exe, dll], capture_output=True, cwd=HERE)
print("=== FixedUpdate IL ===")
print(r2.stdout.decode("utf-8", "replace"))
if r2.stderr:
    print("stderr:", r2.stderr.decode("gbk", "replace"))
