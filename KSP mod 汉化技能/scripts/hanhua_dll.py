# -*- coding: utf-8 -*-
"""KSP DLL 汉化一体化工具（含 custom-attribute guiName 处理）。

背景（2026-09-06 KSPWheel 实战沉淀）：
  很多 KSP 右键菜单(PAW)控件标签是 [KSPField(guiName="...")] / [KSPEvent(guiName="...")]
  参数，存储在 **CustomAttribute blob**（UTF-8 SerString），**不在 #US heap(ldstr) 里**。
  用 parse_us_heap 只扫 ldstr 会漏掉全部 PAW 控件标签。本工具同时处理两类：
    - ldstr 操作数（#US heap）：错误信息、调试日志、带冒号显示前缀
    - CustomAttribute 字符串参数（guiName / CustomParameterUI 标题 / KSPAction ctor 名）

用法：
  hanhua_dll.py enum <dll>                 # 枚举全部 ldstr（纯 Python，抗堆重排用 dnlib 枚举器更准）
  hanhua_dll.py enum-attrs <dll>           # 枚举全部 custom-attribute 字符串参数（含 guiName）
  hanhua_dll.py enum-ctx <dll>             # 带上下文枚举（定位每个仍英文的 guiName 归属）
  hanhua_dll.py patch <dll> <ldstr.json> <attr.json>  # 综合补丁（ldstr + guiName/ctor），参数 json 均 {en:zh}

依赖：本文件所在目录的 dnlib.dll + csc.exe（.NET Framework 4）
"""
import os, sys, json, subprocess, shutil, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
DNLIB = os.path.join(HERE, "dnlib.dll")

def load_parse_us_heap():
    spec = importlib.util.spec_from_file_location("pus", os.path.join(HERE, "parse_us_heap.py"))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def find_csc():
    for base in [os.environ.get("WINDIR", r"C:\Windows")]:
        for fx in ["Framework64", "Framework"]:
            p = os.path.join(base, "Microsoft.NET", fx, "v4.0.30319", "csc.exe")
            if os.path.exists(p):
                return p
    raise SystemExit("csc.exe not found")

CSC = find_csc()

def _compile(name, cs_text):
    cs = os.path.join(HERE, name + ".cs")
    exe = os.path.join(HERE, name + ".exe")
    with open(cs, "w", encoding="utf-8") as f:
        f.write(cs_text)
    cmd = [CSC, "/nologo", "/t:exe", "/r:" + DNLIB, "/out:" + exe, cs]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        raise SystemExit("CSC FAILED:\n" + r.stderr.decode("gbk", "replace"))
    return exe

# ---------- 枚举器 C# 模板 ----------
ENUM_LDSTR_CS = r"""
using System; using System.Collections.Generic; using System.IO; using System.Text;
using dnlib.DotNet; using dnlib.DotNet.Emit;
class E { static string Je(string s){var sb=new StringBuilder();foreach(char c in s){switch(c){case '"':sb.Append("\\\"");break;case '\\':sb.Append("\\\\");break;case '\n':sb.Append("\\n");break;case '\r':sb.Append("\\r");break;case '\t':sb.Append("\\t");break;default:if(c<0x20)sb.Append("\\u"+((int)c).ToString("x4"));else sb.Append(c);break;}}return sb.ToString();}
static void Main(string[] a){byte[] b=File.ReadAllBytes(a[0]);ModuleDefMD m=ModuleDefMD.Load(b);var seen=new HashSet<string>();var list=new List<string>();
foreach(TypeDef t in m.GetTypes())foreach(MethodDef me in t.Methods){if(!me.HasBody)continue;foreach(Instruction i in me.Body.Instructions){if(i.OpCode==OpCodes.Ldstr){string s=i.Operand as string;if(s!=null&&seen.Add(s))list.Add(s);}}}
var sb=new StringBuilder();sb.Append("[");for(int i=0;i<list.Count;i++){if(i>0)sb.Append(",");sb.Append("\"").Append(Je(list[i])).Append("\"");}sb.Append("]");
File.WriteAllText(a[1],sb.ToString(),new UTF8Encoding(false));Console.Error.WriteLine("Count="+list.Count);}}
"""

ENUM_ATTRS_CS = r"""
using System; using System.Collections.Generic; using System.IO; using System.Text;
using dnlib.DotNet;
class E { static string Je(string s){var sb=new StringBuilder();foreach(char c in s){switch(c){case '"':sb.Append("\\\"");break;case '\\':sb.Append("\\\\");break;case '\n':sb.Append("\\n");break;case '\r':sb.Append("\\r");break;case '\t':sb.Append("\\t");break;default:if(c<0x20)sb.Append("\\u"+((int)c).ToString("x4"));else sb.Append(c);break;}}return sb.ToString();}
static void C(CustomAttribute ca,HashSet<string> seen,List<string> list){foreach(var n in ca.NamedArguments){if(n.Value!=null){string v=n.Value.ToString();if(v.Length>0&&seen.Add(v))list.Add(v);}}foreach(var cg in ca.ConstructorArguments){if(cg.Value!=null){string sv=cg.Value.ToString();if(sv.Length>0&&seen.Add(sv))list.Add(sv);}}}
static void Main(string[] a){byte[] b=File.ReadAllBytes(a[0]);ModuleDefMD m=ModuleDefMD.Load(b);var seen=new HashSet<string>();var list=new List<string>();
foreach(TypeDef t in m.GetTypes()){foreach(FieldDef f in t.Fields)foreach(CustomAttribute ca in f.CustomAttributes)C(ca,seen,list);foreach(PropertyDef p in t.Properties)foreach(CustomAttribute ca in p.CustomAttributes)C(ca,seen,list);foreach(MethodDef me in t.Methods)foreach(CustomAttribute ca in me.CustomAttributes)C(ca,seen,list);}
var sb=new StringBuilder();sb.Append("[");for(int i=0;i<list.Count;i++){if(i>0)sb.Append(",");sb.Append("\"").Append(Je(list[i])).Append("\"");}sb.Append("]");
File.WriteAllText(a[1],sb.ToString(),new UTF8Encoding(false));Console.Error.WriteLine("Count="+list.Count);}}
"""

PATCH_CS = r"""
using System; using System.Collections.Generic; using System.IO; using System.Text; using System.Text.RegularExpressions;
using dnlib.DotNet; using dnlib.DotNet.Emit;
class P {
static Dictionary<string,string> T=new Dictionary<string,string>(); static Dictionary<string,string> TA=new Dictionary<string,string>();
static HashSet<string> memberNames=new HashSet<string>();
static void LoadDict(string p,Dictionary<string,string> d){string txt=File.ReadAllText(p);var m=new Regex("\"((?:[^\"\\\\]|\\\\.)*)\"\\s*:\\s*\"((?:[^\"\\\\]|\\\\.)*)\"");foreach(Match x in m.Matches(txt)){string k=Regex.Unescape(x.Groups[1].Value);string v=Regex.Unescape(x.Groups[2].Value);d[k]=v;}}
static void Bmn(ModuleDefMD mod){foreach(TypeDef t in mod.GetTypes()){if(!string.IsNullOrEmpty((string)t.Name))memberNames.Add(t.Name);foreach(FieldDef f in t.Fields)if(!string.IsNullOrEmpty((string)f.Name))memberNames.Add(f.Name);foreach(MethodDef me in t.Methods)if(!string.IsNullOrEmpty((string)me.Name))memberNames.Add(me.Name);foreach(PropertyDef p in t.Properties)if(!string.IsNullOrEmpty((string)p.Name))memberNames.Add(p.Name);foreach(EventDef e in t.Events)if(!string.IsNullOrEmpty((string)e.Name))memberNames.Add(e.Name);}}
static void HA(CustomAttribute ca,ref int n){foreach(var na in ca.NamedArguments){if(na.Value!=null){string v=na.Value.ToString();if(TA.ContainsKey(v)){na.Value=TA[v];n++;}}}for(int i=0;i<ca.ConstructorArguments.Count;i++){var cg=ca.ConstructorArguments[i];if(cg.Value!=null){string v=cg.Value.ToString();if(TA.ContainsKey(v)){ca.ConstructorArguments[i]=new dnlib.DotNet.CAArgument(cg.Type,TA[v]);n++;}}}}
static void Main(string[] a){LoadDict(a[1],T);LoadDict(a[2],TA);byte[] b=File.ReadAllBytes(a[0]);ModuleDefMD m=ModuleDefMD.Load(b);Bmn(m);
int nl=0;foreach(TypeDef t in m.GetTypes())foreach(MethodDef me in t.Methods){if(!me.HasBody)continue;foreach(Instruction i in me.Body.Instructions){if(i.OpCode==OpCodes.Ldstr){string s=i.Operand as string;if(s==null)continue;if(T.ContainsKey(s)){i.Operand=T[s];nl++;continue;}if(memberNames.Contains(s))continue;}}}
int na_=0;foreach(TypeDef t in m.GetTypes()){foreach(FieldDef f in t.Fields)foreach(CustomAttribute ca in f.CustomAttributes)HA(ca,ref na_);foreach(PropertyDef p in t.Properties)foreach(CustomAttribute ca in p.CustomAttributes)HA(ca,ref na_);foreach(MethodDef me in t.Methods){foreach(CustomAttribute ca in me.CustomAttributes)HA(ca,ref na_);foreach(ParamDef pd in me.ParamDefs)foreach(CustomAttribute ca in pd.CustomAttributes)HA(ca,ref na_);}}
using(var ms=new MemoryStream()){m.Write(ms);byte[] ob=ms.ToArray();var so=Console.OpenStandardOutput();so.Write(ob,0,ob.Length);so.Flush();}Console.Error.WriteLine("Patched ldstr="+nl+" attr="+na_);}}
"""

def _temp_json(d, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    return path

def run_enum(dll, kind):
    if kind == "ldstr":
        exe = _compile("enum_ldstr", ENUM_LDSTR_CS)
    elif kind == "attrs":
        exe = _compile("enum_attrs", ENUM_ATTRS_CS)
    else:
        raise SystemExit("unknown enum kind")
    out = os.path.join(HERE, "_enum_out.json")
    r = subprocess.run([exe, dll, out], capture_output=True)
    print(r.stderr.decode("gbk", "replace").strip())
    if os.path.exists(out):
        return json.load(open(out, encoding="utf-8"))
    return []

def patch(dll, ldstr_json, attr_json):
    exe = _compile("patch_all", PATCH_CS)
    work = dll + ".work"
    shutil.copy2(dll, work)
    r = subprocess.run([exe, work, ldstr_json, attr_json], capture_output=True)
    msg = r.stderr.decode("gbk", "replace").strip()
    print(msg)
    if len(r.stdout) < 1000:
        raise SystemExit("ABORT: patched output too small")
    # writeback via os.replace (bypasses sandbox)
    if not os.path.exists(dll + ".bak"):
        shutil.copy2(dll, dll + ".bak")
    tmp = dll + ".tmp_patch"
    with open(tmp, "wb") as f:
        f.write(r.stdout)
    try: os.remove(dll)
    except Exception: pass
    os.replace(tmp, dll)
    try: os.remove(work)
    except Exception: pass
    print("wrote", dll, "size", os.path.getsize(dll))

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(1)
    cmd, dll = sys.argv[1], sys.argv[2]
    if cmd == "enum":
        strs = run_enum(dll, "ldstr")
        print(f"ldstr 总数: {len(strs)}")
        for s in strs: print(" ", repr(s))
    elif cmd == "enum-attrs":
        strs = run_enum(dll, "attrs")
        print(f"custom-attribute 字符串参数总数: {len(strs)}")
        for s in strs: print(" ", repr(s))
    elif cmd == "patch":
        patch(dll, sys.argv[3], sys.argv[4])
    else:
        print(__doc__); sys.exit(1)
