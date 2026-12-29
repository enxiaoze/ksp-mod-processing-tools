# -*- coding: utf-8 -*-
"""Patch AA DLLs (reliable dnlib) using aa_trans_map.json, with reliable verify."""
import os, json, subprocess, shutil

BASE = os.path.dirname(os.path.abspath(__file__))
DNLIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "dnlib.dll")
TRANS = os.path.join(BASE, "aa_trans_map.json")
DLLS = [
    r"D:/yuxi/Kerbal Space Program/GameData/AtmosphereAutopilot/AtmosphereAutopilot.dll",
    r"D:/yuxi/Kerbal Space Program/GameData/AtmosphereAutopilot/AtmosphereAutopilot.UI.dll",
]
trans = json.load(open(TRANS, encoding="utf-8"))
print("translations:", len(trans))

csc = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), r"Microsoft.NET\Framework64\v4.0.30319", "csc.exe")
if not os.path.exists(csc):
    csc = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), r"Microsoft.NET\Framework\v4.0.30319", "csc.exe")

# ---- C# patch program: reads dll from args[0], patches ldstr, writes binary to stdout ----
trans_items = ", ".join("{" + json.dumps(k) + "," + json.dumps(v) + "}" for k, v in trans.items())
patch_cs = r"""
using System; using System.Collections.Generic; using System.IO; using dnlib.DotNet; using dnlib.DotNet.Emit;
class P {
  static Dictionary<string,string> T = new Dictionary<string,string>() { __TRANS__ };
  static int Main(string[] a){
    byte[] b = File.ReadAllBytes(a[0]);
    ModuleDefMD m = ModuleDefMD.Load(b);
    int n = 0;
    foreach (var t in m.GetTypes()) { foreach (var me in t.Methods) { if(!me.HasBody) continue;
      foreach (var i in me.Body.Instructions) { if (i.OpCode==OpCodes.Ldstr) { string s=i.Operand as string; if(s!=null && T.ContainsKey(s)){ i.Operand=T[s]; n++; } } } } }
    using (var ms = new MemoryStream()) { m.Write(ms); byte[] outb = ms.ToArray();
      var so = Console.OpenStandardOutput(); so.Write(outb, 0, outb.Length); so.Flush(); }
    Console.Error.WriteLine("Patched "+n); return 0;
  }
}
""".replace("__TRANS__", trans_items)
patch_cs_path = os.path.join(BASE, "_aa_patch.cs")
patch_exe = os.path.join(BASE, "_aa_patch.exe")
open(patch_cs_path, "w", encoding="utf-8").write(patch_cs)
r = subprocess.run([csc, "/nologo", "/t:exe", "/r:" + DNLIB, "/out:" + patch_exe, patch_cs_path], capture_output=True)
if r.returncode != 0 or not os.path.exists(patch_exe):
    print("CSC PATCH FAILED:", r.stdout.decode("gbk","replace"), r.stderr.decode("gbk","replace"))
    raise SystemExit(1)
print("compiled patcher")

# ---- C# extractor: reads dll path, prints JSON array of all ldstr to stdout text ----
ext_cs = r"""
using System; using System.Collections.Generic; using System.IO; using System.Text; using dnlib.DotNet; using dnlib.DotNet.Emit;
class X {
  static List<string> Collect(string path){ var outp=new List<string>();
    byte[] bytes=File.ReadAllBytes(path); ModuleDefMD mod=ModuleDefMD.Load(bytes);
    foreach(var t in mod.GetTypes()){ foreach(var m in t.Methods){ if(!m.HasBody) continue;
      foreach(var i in m.Body.Instructions){ if(i.OpCode==OpCodes.Ldstr){ var s=i.Operand as string; outp.Add(s==null?"":s); }}}}
    mod.Dispose(); return outp; }
  static string Esc(string s){ return "\""+s.Replace("\\","\\\\").Replace("\"","\\\"").Replace("\n","\\n").Replace("\r","\\r")+"\""; }
  static int Main(string[] a){ var lst=Collect(a[0]); var sb=new StringBuilder(); sb.Append("[");
    for(int i=0;i<lst.Count;i++){ if(i>0) sb.Append(","); sb.Append(Esc(lst[i])); } sb.Append("]");
    var so=Console.OpenStandardOutput(); var b=Encoding.UTF8.GetBytes(sb.ToString()); so.Write(b,0,b.Length); so.Flush(); return 0; }
}
"""
ext_cs_path = os.path.join(BASE, "_aa_ext.cs")
ext_exe = os.path.join(BASE, "_aa_ext.exe")
open(ext_cs_path, "w", encoding="utf-8").write(ext_cs)
r = subprocess.run([csc, "/nologo", "/t:exe", "/r:" + DNLIB, "/out:" + ext_exe, ext_cs_path], capture_output=True)
if r.returncode != 0 or not os.path.exists(ext_exe):
    print("CSC EXT FAILED:", r.stdout.decode("gbk","replace"), r.stderr.decode("gbk","replace"))
    raise SystemExit(1)
print("compiled extractor")

def extract(dll):
    rr = subprocess.run([ext_exe, dll], capture_output=True)
    return json.loads(rr.stdout.decode("utf-8"))

def patch_one(dll):
    print("\n=== patching", os.path.basename(dll), "===")
    prepatch = dll + ".prepatch"
    shutil.copy2(dll, prepatch)
    rr = subprocess.run([patch_exe, dll], capture_output=True)
    if rr.returncode != 0:
        print("  PATCH RUN FAIL:", rr.stderr.decode("gbk","replace")); return False
    patched = rr.stdout
    orig = extract(dll)
    tmp = dll + ".tmp_patched"
    with open(tmp, "wb") as f:
        f.write(patched)
    new = extract(tmp)
    os.remove(tmp)
    orig_set = set(orig)
    new_set = set(new)
    # keys that were present originally but still present after patch => failed
    leftover = [k for k in trans if k in orig_set and k in new_set]
    # values that should now appear
    missing_val = [v for v in set(trans.values()) if v not in new_set and v in set(trans.values())]
    # only count missing_val relevant to this dll: those whose key was in orig
    rel_missing = [v for k,v in trans.items() if k in orig_set and v not in new_set]
    print("  orig strings=%d  new strings=%d  zh-now=%d" % (len(orig), len(new), sum(1 for s in new if any(c>='\u4e00' and c<='\u9fff' for c in s))))
    if leftover:
        print("  *** LEFTOVER (failed to patch):", leftover[:10])
        os.remove(prepatch)
        return False
    if rel_missing:
        print("  *** MISSING expected zh (key was in dll but zh not found):", rel_missing[:10])
        os.remove(prepatch)
        return False
    # write back
    with open(dll, "wb") as f:
        f.write(patched)
    os.remove(prepatch)
    print("  OK: wrote patched", os.path.basename(dll))
    return True

ok = True
for dll in DLLS:
    if not patch_one(dll):
        ok = False

# cleanup
for f in (patch_cs_path, patch_exe, ext_cs_path, ext_exe):
    try: os.remove(f)
    except OSError: pass

print("\nDONE" if ok else "\nFAILED")
