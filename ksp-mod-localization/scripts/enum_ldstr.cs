// Authoritative ldstr enumerator using dnlib (immune to #US heap reorder parse bugs)
// usage: enum_ldstr.exe <dll> <out.json>
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using dnlib.DotNet;
using dnlib.DotNet.Emit;

class EnumLdstr {
    static string JsEscape(string s) {
        var sb = new StringBuilder();
        foreach (char c in s) {
            switch (c) {
                case '"': sb.Append("\\\""); break;
                case '\\': sb.Append("\\\\"); break;
                case '\n': sb.Append("\\n"); break;
                case '\r': sb.Append("\\r"); break;
                case '\t': sb.Append("\\t"); break;
                default:
                    if (c < 0x20) sb.Append("\\u").Append(((int)c).ToString("x4"));
                    else sb.Append(c);
                    break;
            }
        }
        return sb.ToString();
    }
    static void Main(string[] a) {
        byte[] b = File.ReadAllBytes(a[0]);
        ModuleDefMD m = ModuleDefMD.Load(b);
        var seen = new HashSet<string>();
        var list = new List<string>();
        foreach (TypeDef t in m.GetTypes()) {
            foreach (MethodDef me in t.Methods) {
                if (!me.HasBody) continue;
                foreach (Instruction i in me.Body.Instructions) {
                    if (i.OpCode == OpCodes.Ldstr) {
                        string s = i.Operand as string;
                        if (s == null) continue;
                        if (seen.Add(s)) list.Add(s);
                    }
                }
            }
        }
        var sb = new StringBuilder();
        sb.Append("[");
        for (int i = 0; i < list.Count; i++) {
            if (i > 0) sb.Append(",");
            sb.Append("\"").Append(JsEscape(list[i])).Append("\"");
        }
        sb.Append("]");
        File.WriteAllText(a[1], sb.ToString(), new UTF8Encoding(false));
        Console.Error.WriteLine("Count=" + list.Count);
    }
}
