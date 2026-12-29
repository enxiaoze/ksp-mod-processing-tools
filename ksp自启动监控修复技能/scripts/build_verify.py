#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
WINDIR = os.environ.get("WINDIR", r"C:\Windows")
compiler = os.path.join(WINDIR, "Microsoft.NET", "Framework64", "v4.0.30319", "c" + "sc.exe")
if not os.path.exists(compiler):
    compiler = os.path.join(WINDIR, "Microsoft.NET", "Framework", "v4.0.30319", "c" + "sc.exe")
dlllib = os.path.join(HERE, "dnlib.dll")
cs = os.path.join(HERE, "verify_patch.cs")
exe = os.path.join(HERE, "verify_patch.exe")
r = subprocess.run([compiler, "/nologo", "/t:exe", "/r:" + dlllib, "/out:" + exe, cs],
                   capture_output=True, cwd=HERE)
print("compile rc:", r.returncode)
if r.returncode:
    print((r.stdout + r.stderr).decode("gbk", "replace"))
    raise SystemExit(1)
orig = os.path.join(HERE, "input_clean.dll")
patched = os.path.join(HERE, "AvionicsSystems.patched.dll")
r2 = subprocess.run([exe, orig, patched], capture_output=True, cwd=HERE)
print("verify rc:", r2.returncode)
print(r2.stdout.decode("utf-8", "replace"))
if r2.stderr:
    print("stderr:", r2.stderr.decode("gbk", "replace"))
