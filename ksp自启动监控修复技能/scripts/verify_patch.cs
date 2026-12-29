using System;
using System.Collections.Generic;
using dnlib.DotNet;
using dnlib.DotNet.Emit;

class P {
    static Dictionary<string, string> Map(ModuleDefMD m) {
        var d = new Dictionary<string, string>();
        foreach (TypeDef t in m.GetTypes())
            foreach (MethodDef me in t.Methods) {
                if (!me.HasBody) continue;
                System.Text.StringBuilder sb = new System.Text.StringBuilder();
                foreach (Instruction ins in me.Body.Instructions) {
                    sb.Append(ins.OpCode.Name);
                    if (ins.Operand != null) sb.Append("(" + ins.Operand + ")");
                    sb.Append(";");
                }
                d[me.FullName] = sb.ToString();
            }
        return d;
    }

    static HashSet<string> Strings(ModuleDefMD m) {
        var set = new HashSet<string>();
        foreach (TypeDef t in m.GetTypes())
            foreach (MethodDef me in t.Methods) {
                if (!me.HasBody) continue;
                foreach (Instruction ins in me.Body.Instructions)
                    if (ins.OpCode == OpCodes.Ldstr && ins.Operand is string) set.Add((string)ins.Operand);
            }
        return set;
    }

    static int Main(string[] a) {
        string orig = a[0], patched = a[1];
        ModuleDefMD mo = ModuleDefMD.Load(orig);
        ModuleDefMD mp = ModuleDefMD.Load(patched);

        Console.WriteLine("=== PATCHED FixedUpdate head (first 12 instr) ===");
        foreach (TypeDef t in mp.GetTypes()) {
            if (t.Name != "MASRadar") continue;
            foreach (MethodDef me in t.Methods) {
                if (me.Name != "FixedUpdate" || !me.HasBody) continue;
                Console.WriteLine("MaxStack=" + me.Body.MaxStack + " KeepOld=" + me.Body.KeepOldMaxStack);
                int n = 0;
                foreach (Instruction ins in me.Body.Instructions) {
                    string op = ins.Operand == null ? "" : ins.Operand.ToString();
                    Console.WriteLine("  {0,-10} {1}", ins.OpCode.Name, op);
                    if (++n >= 12) break;
                }
            }
        }

        var moMap = Map(mo);
        var mpMap = Map(mp);
        Console.WriteLine("\n=== METHOD BODY DIFF ===");
        Console.WriteLine("orig methods=" + moMap.Count + " patched methods=" + mpMap.Count);
        int changed = 0;
        foreach (var kv in mpMap) {
            if (!moMap.ContainsKey(kv.Key)) { Console.WriteLine("ADDED: " + kv.Key); changed++; continue; }
            if (moMap[kv.Key] != kv.Value) { Console.WriteLine("CHANGED: " + kv.Key); changed++; }
        }
        foreach (var kv in moMap)
            if (!mpMap.ContainsKey(kv.Key)) { Console.WriteLine("REMOVED: " + kv.Key); changed++; }
        Console.WriteLine("total changed methods=" + changed);

        var so = Strings(mo);
        var sp = Strings(mp);
        Console.WriteLine("\n=== LDSTR STRING CONSTANTS ===");
        Console.WriteLine("orig=" + so.Count + " patched=" + sp.Count);
        int strDiff = 0;
        foreach (var s in so) if (!sp.Contains(s)) { Console.WriteLine("  LOST: " + s); strDiff++; }
        Console.WriteLine("lost strings=" + strDiff);

        string[] keys = { "#MAS_Radar", "#MAS_Radar_Status", "#MAS_Radar_Info_1", "#MAS_Radar_Switch_On" };
        Console.WriteLine("\n=== LOCALIZATION KEY CHECK ===");
        foreach (var k in keys) Console.WriteLine("  " + k + " : " + (sp.Contains(k) ? "PRESENT" : "MISSING"));

        return (changed == 1 && strDiff == 0) ? 0 : 9;
    }
}
