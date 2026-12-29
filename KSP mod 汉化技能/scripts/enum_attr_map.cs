// Map each FieldDef's custom-attribute guiName (KSPField/KSPEvent) to the field name (reflection key).
// Output JSON: array of {field, type, guiName, isEvent, group, title}
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using dnlib.DotNet;

class EnumAttrMap {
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
    static string GetNamed(CustomAttribute ca, string key) {
        foreach (var na in ca.NamedArguments) {
            if (na.Name == key && na.Value != null) {
                string s = na.Value.ToString();
                return s;
            }
        }
        return null;
    }
    static void Main(string[] a) {
        byte[] b = File.ReadAllBytes(a[0]);
        ModuleDefMD m = ModuleDefMD.Load(b);
        var list = new List<string>();
        foreach (TypeDef t in m.GetTypes()) {
            foreach (FieldDef f in t.Fields) {
                foreach (CustomAttribute ca in f.CustomAttributes) {
                    string cn = ca.AttributeType != null ? (string)ca.AttributeType.Name : "";
                    bool isField = cn == "KSPField";
                    bool isEvent = cn == "KSPEvent";
                    if (!isField && !isEvent) continue;
                    string gui = GetNamed(ca, "guiName");
                    string group = GetNamed(ca, "groupName");
                    string guiFormat = GetNamed(ca, "guiFormat");
                    string guiUnits = GetNamed(ca, "guiUnits");
                    string tn = f.FieldType != null ? (string)f.FieldType.FullName : "?";
                    var o = "{\"type\":\"" + (isEvent ? "event" : "field") + "\",\"field\":\"" + JsEscape(f.Name) + "\",\"typeName\":\"" + JsEscape(tn) + "\"";
                    if (gui != null) o += ",\"guiName\":\"" + JsEscape(gui) + "\"";
                    if (group != null) o += ",\"group\":\"" + JsEscape(group) + "\"";
                    if (guiFormat != null) o += ",\"guiFormat\":\"" + JsEscape(guiFormat) + "\"";
                    if (guiUnits != null) o += ",\"guiUnits\":\"" + JsEscape(guiUnits) + "\"";
                    o += "}";
                    list.Add(o);
                }
            }
        }
        File.WriteAllText(a[1], "[" + string.Join(",", list) + "]", new UTF8Encoding(false));
        Console.Error.WriteLine("Count=" + list.Count);
    }
}
