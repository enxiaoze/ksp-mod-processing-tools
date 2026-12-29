using System;
using System.Linq;
using dnlib.DotNet;
using dnlib.DotNet.Emit;

class P {
    static int Main(string[] a) {
        ModuleDefMD m = ModuleDefMD.Load(a[0]);
        foreach (TypeDef t in m.GetTypes()) {
            if (t.Name != "MASRadar") continue;
            Console.WriteLine("TYPE: " + t.FullName);
            foreach (MethodDef me in t.Methods) {
                Console.WriteLine("  METHOD: " + me.Name);
                if (me.Name != "FixedUpdate" || !me.HasBody) continue;
                Console.WriteLine("  --- FixedUpdate IL (first 30) ---");
                int i = 0;
                foreach (Instruction ins in me.Body.Instructions) {
                    Console.WriteLine("  IL_{0:0000}: {1} {2}", i++, ins.OpCode.Name, ins.Operand);
                    if (i >= 30) break;
                }
            }
        }
        return 0;
    }
}
