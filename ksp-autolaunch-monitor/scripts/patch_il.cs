using System;
using System.IO;
using dnlib.DotNet;
using dnlib.DotNet.Emit;

class P {
    static int Main(string[] a) {
        string inPath = a[0], outPath = a[1];
        ModuleDefMD m = ModuleDefMD.Load(inPath);
        int patched = 0;

        foreach (TypeDef t in m.GetTypes()) {
            if (t.Name != "MASRadar") continue;
            foreach (MethodDef me in t.Methods) {
                if (me.Name != "FixedUpdate" || !me.HasBody) continue;

                var instr = me.Body.Instructions;
                int callIdx = -1;
                for (int i = 0; i < instr.Count - 1; i++) {
                    var c = instr[i];
                    var cv = instr[i + 1];
                    MemberRef mrCall = c.Operand as MemberRef;
                    MemberRef mrCv = cv.Operand as MemberRef;
                    if (c.OpCode == OpCodes.Call && mrCall != null &&
                        mrCall.Name == "get_vessel" &&
                        cv.OpCode == OpCodes.Callvirt && mrCv != null &&
                        mrCv.Name == "get_isActiveVessel") {
                        callIdx = i;
                        break;
                    }
                }
                if (callIdx < 0) {
                    Console.Error.WriteLine("PATTERN NOT FOUND in " + me.FullName);
                    return 2;
                }

                Instruction callvirtTarget = instr[callIdx + 1];

                // Null guard after call get_vessel():
                //   call get_vessel   -> [v]
                //   dup               -> [v, v]
                //   brtrue.s target   -> if v != null: pop one, jump with [v] for callvirt
                //   pop               -> if v == null: [v,v]->[v]
                //   pop               -> [v]->[]
                //   ret               -> void return
                //   target: callvirt  (original)
                int at = callIdx + 1;
                instr.Insert(at++, Instruction.Create(OpCodes.Dup));
                instr.Insert(at++, Instruction.Create(OpCodes.Brtrue_S, callvirtTarget));
                instr.Insert(at++, Instruction.Create(OpCodes.Pop));
                instr.Insert(at++, Instruction.Create(OpCodes.Pop));
                instr.Insert(at++, Instruction.Create(OpCodes.Ret));

                me.Body.MaxStack = 4;
                me.Body.KeepOldMaxStack = true;

                patched++;
                Console.WriteLine("Patched " + me.FullName + " at call idx=" + callIdx);
            }
        }

        if (patched != 1) {
            Console.Error.WriteLine("Expected exactly 1 method patched, got " + patched);
            return 3;
        }

        using (var ms = new MemoryStream()) {
            m.Write(ms);
            File.WriteAllBytes(outPath, ms.ToArray());
        }
        Console.WriteLine("Wrote " + outPath + " (" + new FileInfo(outPath).Length + " bytes)");
        return 0;
    }
}
