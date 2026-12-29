// Enumerate EVERY string custom-attribute arg WITH its owning field/attr context.
// usage: enum_ctx.exe <dll> <out.json>
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using dnlib.DotNet;

class EnumCtx {
    static string Je(string s) {
        var sb = new StringBuilder();
        foreach (char c in s) { switch(c){case '"':sb.Append("\\\"");break;case '\\':sb.Append("\\\\");break;case '\n':sb.Append("\\n");break;case '\r':sb.Append("\\r");break;case '\t':sb.Append("\\t");break;default:if(c<0x20)sb.Append("\\u"+((int)c).ToString("x4"));else sb.Append(c);break;} }
        return sb.ToString();
    }
    static void AddArg(CustomAttribute ca, List<string> outl, string ctxType, string ctxName) {
        string cn = ca.AttributeType != null ? (string)ca.AttributeType.Name : "?";
        foreach (var na in ca.NamedArguments) {
            if (na.Value != null) {
                string v = na.Value.ToString();
                outl.Add("{\"ctx\":\"" + ctxType + ":" + Je(ctxName) + "\",\"attr\":\"" + Je(cn) + "\",\"named\":\"" + Je((string)na.Name) + "\",\"val\":\"" + Je(v) + "\"}");
            }
        }
        foreach (var cg in ca.ConstructorArguments) {
            if (cg.Value != null) {
                string v = cg.Value.ToString();
                outl.Add("{\"ctx\":\"" + ctxType + ":" + Je(ctxName) + "\",\"attr\":\"" + Je(cn) + "\",\"named\":\"(ctor)\",\"val\":\"" + Je(v) + "\"}");
            }
        }
    }
    static void Main(string[] a) {
        byte[] b = File.ReadAllBytes(a[0]);
        ModuleDefMD m = ModuleDefMD.Load(b);
        var outl = new List<string>();
        foreach (TypeDef t in m.GetTypes()) {
            foreach (FieldDef f in t.Fields) foreach (CustomAttribute ca in f.CustomAttributes) AddArg(ca, outl, "field", f.Name);
            foreach (PropertyDef p in t.Properties) foreach (CustomAttribute ca in p.CustomAttributes) AddArg(ca, outl, "prop", p.Name);
            foreach (MethodDef me in t.Methods) {
                foreach (CustomAttribute ca in me.CustomAttributes) AddArg(ca, outl, "method", me.Name);
                foreach (ParamDef pd in me.ParamDefs) foreach (CustomAttribute ca in pd.CustomAttributes) AddArg(ca, outl, "param", pd.Name);
            }
        }
        File.WriteAllText(a[1], "[" + string.Join(",", outl) + "]", new UTF8Encoding(false));
        Console.Error.WriteLine("Count=" + outl.Count);
    }
}
