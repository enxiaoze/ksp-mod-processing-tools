using System;
using System.Collections.Generic;
using System.Text;
using dnlib.DotNet;

class P {
    static string Fingerprint(ModuleDefMD m) {
        var sb = new StringBuilder();
        foreach (TypeDef t in m.GetTypes()) {
            sb.Append("T:" + t.FullName + "\n");
            Cattrs(sb, t.CustomAttributes);
            foreach (FieldDef f in t.Fields) { sb.Append("F:" + f.Name + "=" + (f.FieldType == null ? "?" : f.FieldType.FullName) + "\n"); Cattrs(sb, f.CustomAttributes); }
            foreach (PropertyDef pd in t.Properties) { sb.Append("P:" + pd.Name + "\n"); Cattrs(sb, pd.CustomAttributes); }
            foreach (MethodDef me in t.Methods) { sb.Append("M:" + me.Name + "\n"); Cattrs(sb, me.CustomAttributes); }
        }
        return sb.ToString();
    }
    static void Cattrs(StringBuilder sb, IList<CustomAttribute> cas) {
        foreach (var ca in cas) {
            sb.Append("  CA:" + (ca.AttributeType == null ? "?" : ca.AttributeType.FullName));
            foreach (var arg in ca.ConstructorArguments)
                sb.Append("[" + (arg.Value == null ? "null" : arg.Value.ToString()) + "]");
            sb.Append("\n");
        }
    }
    static int Main(string[] a) {
        var fo = Fingerprint(ModuleDefMD.Load(a[0]));
        var fp = Fingerprint(ModuleDefMD.Load(a[1]));
        Console.WriteLine("orig fingerprint chars=" + fo.Length + " patched=" + fp.Length);
        Console.WriteLine("identical=" + (fo == fp));
        // check localization keys specifically in fingerprint
        string[] keys = { "#MAS_Radar", "#MAS_Radar_Status", "#MAS_Radar_Info_1", "#MAS_Radar_Switch_On" };
        foreach (var k in keys) Console.WriteLine("  " + k + " : " + (fp.Contains(k) ? "PRESENT" : "MISSING"));
        if (fo != fp) {
            int i = 0; while (i < fo.Length && i < fp.Length && fo[i] == fp[i]) i++;
            Console.WriteLine("first mismatch at char " + i);
            Console.WriteLine("orig:  " + fo.Substring(Math.Max(0,i-60), Math.Min(140, fo.Length-Math.Max(0,i-60))).Replace("\n","|"));
            Console.WriteLine("patch: " + fp.Substring(Math.Max(0,i-60), Math.Min(140, fp.Length-Math.Max(0,i-60))).Replace("\n","|"));
        }
        return fo == fp ? 0 : 9;
    }
}
