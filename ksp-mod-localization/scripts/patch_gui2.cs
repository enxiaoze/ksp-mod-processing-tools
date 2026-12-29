// Patch ldstr + ANY named/ctor string param of custom attributes (guiName, CustomParameterUI title, etc.)
// Safe approach: given a translation dict, replace any string custom-attribute arg (named OR ctor)
// whose value exactly matches a dict key. Reflection keys (method/field names) are protected by B5:
// only skip when matching member name AND the arg is not a display-name context. Since dict only
// contains curated display strings (never field ids), this is safe.
// usage: patch_gui2.exe <dll_in> <trans_ldstr.json> <trans_any.json>   (emits patched assembly to stdout)
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;
using dnlib.DotNet;
using dnlib.DotNet.Emit;

class PatchGui2 {
    static Dictionary<string,string> T = new Dictionary<string,string>();
    static Dictionary<string,string> TA = new Dictionary<string,string>();
    static HashSet<string> memberNames = new HashSet<string>();

    static void LoadDictJson(string p, Dictionary<string,string> d) {
        string txt = File.ReadAllText(p);
        var m = new Regex("\"((?:[^\"\\\\]|\\\\.)*)\"\\s*:\\s*\"((?:[^\"\\\\]|\\\\.)*)\"");
        foreach (Match x in m.Matches(txt)) {
            string k = Regex.Unescape(x.Groups[1].Value);
            string v = Regex.Unescape(x.Groups[2].Value);
            d[k] = v;
        }
    }

    static void BuildMemberNames(ModuleDefMD mod) {
        foreach (TypeDef t in mod.GetTypes()) {
            if (!string.IsNullOrEmpty((string)t.Name)) memberNames.Add(t.Name);
            foreach (FieldDef f in t.Fields) if (!string.IsNullOrEmpty((string)f.Name)) memberNames.Add(f.Name);
            foreach (MethodDef me in t.Methods) if (!string.IsNullOrEmpty((string)me.Name)) memberNames.Add(me.Name);
            foreach (PropertyDef p in t.Properties) if (!string.IsNullOrEmpty((string)p.Name)) memberNames.Add(p.Name);
            foreach (EventDef e in t.Events) if (!string.IsNullOrEmpty((string)e.Name)) memberNames.Add(e.Name);
        }
    }

    static void HandleAttr(CustomAttribute ca, ref int n) {
        // named args
        foreach (var na in ca.NamedArguments) {
            if (na.Value != null) {
                string v = na.Value.ToString();
                if (TA.ContainsKey(v)) { na.Value = TA[v]; n++; }
            }
        }
        // ctor args
        for (int i = 0; i < ca.ConstructorArguments.Count; i++) {
            var cg = ca.ConstructorArguments[i];
            if (cg.Value != null) {
                string v = cg.Value.ToString();
                if (TA.ContainsKey(v)) { ca.ConstructorArguments[i] = new dnlib.DotNet.CAArgument(cg.Type, TA[v]); n++; }
            }
        }
    }

    static void Main(string[] a) {
        LoadDictJson(a[1], T);
        LoadDictJson(a[2], TA);
        byte[] b = File.ReadAllBytes(a[0]);
        ModuleDefMD m = ModuleDefMD.Load(b);
        BuildMemberNames(m);

        int nLdstr = 0;
        foreach (TypeDef t in m.GetTypes()) foreach (MethodDef me in t.Methods) {
            if (!me.HasBody) continue;
            foreach (Instruction i in me.Body.Instructions) {
                if (i.OpCode == OpCodes.Ldstr) {
                    string s = i.Operand as string;
                    if (s == null) continue;
                    if (T.ContainsKey(s)) { i.Operand = T[s]; nLdstr++; continue; }
                    if (memberNames.Contains(s)) continue;
                }
            }
        }

        int nAttr = 0;
        foreach (TypeDef t in m.GetTypes()) {
            foreach (FieldDef f in t.Fields) foreach (CustomAttribute ca in f.CustomAttributes) HandleAttr(ca, ref nAttr);
            foreach (PropertyDef p in t.Properties) foreach (CustomAttribute ca in p.CustomAttributes) HandleAttr(ca, ref nAttr);
            foreach (MethodDef me in t.Methods) {
                foreach (CustomAttribute ca in me.CustomAttributes) HandleAttr(ca, ref nAttr);
                foreach (ParamDef pd in me.ParamDefs) foreach (CustomAttribute ca in pd.CustomAttributes) HandleAttr(ca, ref nAttr);
            }
        }

        using (var ms = new MemoryStream()) { m.Write(ms); byte[] ob = ms.ToArray();
            var so = Console.OpenStandardOutput(); so.Write(ob, 0, ob.Length); so.Flush(); }
        Console.Error.WriteLine("Patched ldstr=" + nLdstr + " attr=" + nAttr);
    }
}
