#!/usr/bin/env python3
"""Reconstruct AtmosphereAutopilot English->Chinese translations by IL-walk pairing.

The patched DLL and its .bak share identical IL structure (only ldstr operand
string values differ). We walk both modules in lockstep and pair each ldstr
operand (English from .bak, Chinese from patched). Outputs aa_translations.json:
a list of {"en":..., "zh":..., "dll":...} for every ldstr pair.
"""
import json, os, shutil, subprocess, sys, urllib.request, zipfile

BASE = os.path.dirname(os.path.abspath(__file__))
DLLIST = [
    (r"D:/yuxi/Kerbal Space Program/GameData/AtmosphereAutopilot/AtmosphereAutopilot.dll",
     r"D:/yuxi/Kerbal Space Program/GameData/AtmosphereAutopilot/AtmosphereAutopilot.dll.bak"),
    (r"D:/yuxi/Kerbal Space Program/GameData/AtmosphereAutopilot/AtmosphereAutopilot.UI.dll",
     r"D:/yuxi/Kerbal Space Program/GameData/AtmosphereAutopilot/AtmosphereAutopilot.UI.dll.bak"),
]

# 1. ensure dnlib.dll
dnlib_path = os.path.join(BASE, "dnlib.dll")
if not os.path.exists(dnlib_path):
    nupkg = os.path.join(BASE, "dnlib.nupkg")
    print("Downloading dnlib 4.4.0 ...")
    urllib.request.urlretrieve("https://www.nuget.org/api/v2/package/dnlib/4.4.0", nupkg)
    with zipfile.ZipFile(nupkg) as z:
        # prefer net45, fall back to any net4x
        candidates = [n for n in z.namelist() if n.endswith("dnlib.dll") and "net45" in n]
        if not candidates:
            candidates = [n for n in z.namelist() if n.endswith("dnlib.dll")]
        with z.open(candidates[0]) as src, open(dnlib_path, "wb") as dst:
            shutil.copyfileobj(src, dst)
    os.remove(nupkg)
    print("dnlib.dll ready:", candidates[0])

# 2. C# source: IL-walk pair
cs_src = r"""
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using dnlib.DotNet;
using dnlib.DotNet.Emit;

class Reconstruct {
    static List<string> CollectLdstr(string path) {
        byte[] bytes = File.ReadAllBytes(path);
        ModuleDefMD mod = ModuleDefMD.Load(bytes);
        var outp = new List<string>();
        foreach (var t in mod.GetTypes()) {
            foreach (var m in t.Methods) {
                if (!m.HasBody) continue;
                foreach (var instr in m.Body.Instructions) {
                    if (instr.OpCode == OpCodes.Ldstr) {
                        var s = instr.Operand as string;
                        outp.Add(s == null ? "" : s);
                    }
                }
            }
        }
        mod.Dispose();
        return outp;
    }

    static int Main(string[] args) {
        string patPath = args[0];
        string bakPath = args[1];
        string outJson = args[2];
        var pat = CollectLdstr(patPath);
        var bak = CollectLdstr(bakPath);
        int n = Math.Min(pat.Count, bak.Count);
        var sb = new StringBuilder();
        sb.Append("[");
        for (int i = 0; i < n; i++) {
            string en = bak[i].Replace("\\", "\\\\").Replace("\"", "\\\"").Replace("\n", "\\n").Replace("\r", "\\r");
            string zh = pat[i].Replace("\\", "\\\\").Replace("\"", "\\\"").Replace("\n", "\\n").Replace("\r", "\\r");
            if (i > 0) sb.Append(",");
            sb.Append("{\"en\":\"" + en + "\",\"zh\":\"" + zh + "\"}");
        }
        sb.Append("]");
        File.WriteAllText(outJson, sb.ToString(), new UTF8Encoding(false));
        Console.WriteLine("pairs: " + n + " (patLdstr=" + pat.Count + ", bakLdstr=" + bak.Count + ")");
        return 0;
    }
}
"""
cs_path = os.path.join(BASE, "reconstruct_aa_cs.cs")
with open(cs_path, "w", encoding="utf-8") as f:
    f.write(cs_src)

# 3. compile via csc (Python subprocess to bypass shell policy)
import glob
csc = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), r"Microsoft.NET\Framework64\v4.0.30319", "csc.exe")
if not os.path.exists(csc):
    csc = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), r"Microsoft.NET\Framework\v4.0.30319", "csc.exe")
exe_path = os.path.join(BASE, "reconstruct_aa_cs.exe")
compile_args = [csc, "/nologo", "/t:exe", "/r:" + dnlib_path,
                "/out:" + exe_path, cs_path]
r = subprocess.run(compile_args, capture_output=True)
out = r.stdout.decode("gbk", errors="replace") + r.stderr.decode("gbk", errors="replace")
print(out.strip() or "compile OK")
if r.returncode != 0:
    raise SystemExit("compile failed")

# 4. run for each DLL
all_pairs = []
for pat, bak in DLLIST:
    tmp = os.path.join(BASE, "_aa_tmp.json")
    rr = subprocess.run([exe_path, pat, bak, tmp], capture_output=True)
    print(rr.stdout.decode("gbk", errors="replace").strip())
    if rr.returncode != 0:
        print("ERR:", rr.stderr.decode("gbk", errors="replace"))
        continue
    with open(tmp, encoding="utf-8") as f:
        pairs = json.load(f)
    dll_name = os.path.basename(pat)
    for p in pairs:
        p["dll"] = dll_name
    all_pairs.extend(pairs)
    os.remove(tmp)

out_path = os.path.join(BASE, "aa_translations.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(all_pairs, f, ensure_ascii=False, indent=1)
print("Wrote", out_path, "total pairs:", len(all_pairs))

# cleanup compile artifacts
for art in (exe_path, cs_path, dnlib_path):
    try: os.remove(art)
    except OSError: pass
