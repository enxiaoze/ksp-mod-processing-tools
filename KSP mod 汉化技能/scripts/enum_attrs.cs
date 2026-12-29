
using System; using System.Collections.Generic; using System.IO; using System.Text;
using dnlib.DotNet;
class E { static string Je(string s){var sb=new StringBuilder();foreach(char c in s){switch(c){case '"':sb.Append("\\\"");break;case '\\':sb.Append("\\\\");break;case '\n':sb.Append("\\n");break;case '\r':sb.Append("\\r");break;case '\t':sb.Append("\\t");break;default:if(c<0x20)sb.Append("\\u"+((int)c).ToString("x4"));else sb.Append(c);break;}}return sb.ToString();}
static void C(CustomAttribute ca,HashSet<string> seen,List<string> list){foreach(var n in ca.NamedArguments){if(n.Value!=null){string v=n.Value.ToString();if(v.Length>0&&seen.Add(v))list.Add(v);}}foreach(var cg in ca.ConstructorArguments){if(cg.Value!=null){string sv=cg.Value.ToString();if(sv.Length>0&&seen.Add(sv))list.Add(sv);}}}
static void Main(string[] a){byte[] b=File.ReadAllBytes(a[0]);ModuleDefMD m=ModuleDefMD.Load(b);var seen=new HashSet<string>();var list=new List<string>();
foreach(TypeDef t in m.GetTypes()){foreach(FieldDef f in t.Fields)foreach(CustomAttribute ca in f.CustomAttributes)C(ca,seen,list);foreach(PropertyDef p in t.Properties)foreach(CustomAttribute ca in p.CustomAttributes)C(ca,seen,list);foreach(MethodDef me in t.Methods)foreach(CustomAttribute ca in me.CustomAttributes)C(ca,seen,list);}
var sb=new StringBuilder();sb.Append("[");for(int i=0;i<list.Count;i++){if(i>0)sb.Append(",");sb.Append("\"").Append(Je(list[i])).Append("\"");}sb.Append("]");
File.WriteAllText(a[1],sb.ToString(),new UTF8Encoding(false));Console.Error.WriteLine("Count="+list.Count);}}
