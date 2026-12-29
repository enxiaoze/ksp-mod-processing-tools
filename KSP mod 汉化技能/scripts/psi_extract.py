import re, json, os, glob

MOD = r"D:/yuxi/Kerbal Space Program/GameData/PsiWedge"
LOC = os.path.join(MOD, "Localization.cfg")

text = open(LOC, encoding="utf-8").read()

# Find the en-us block: Localization { ... en-us { ... } ... }
# Strategy: locate "en-us" then the next braces block.
# We'll parse by brace depth starting at en-us.

idx = text.find("en-us")
# find the opening brace after en-us
bo = text.find("{", idx)
depth = 0
entries = []
i = bo
n = len(text)
while i < n:
    c = text[i]
    if c == "{":
        depth += 1
        i += 1
        continue
    if c == "}":
        depth -= 1
        i += 1
        if depth == 0:
            break
        continue
    # collect line
    line_end = text.find("\n", i)
    if line_end == -1:
        line_end = n
    line = text[i:line_end]
    i = line_end + 1
    # skip comments
    stripped = line.strip()
    if stripped.startswith("//"):
        continue
    m = re.match(r"#([A-Za-z0-9_]+)\s*=\s*(.*)$", stripped)
    if m:
        key = m.group(1)
        val = m.group(2).strip()
        entries.append((key, val))

print("en-us entries extracted:", len(entries))
for k, v in entries[:5]:
    print(repr(k), "->", repr(v))

# Cross-check: collect all #KEY references used anywhere in mod part cfgs
refs = set()
for f in glob.glob(os.path.join(MOD, "**", "*.cfg"), recursive=True):
    t = open(f, encoding="utf-8", errors="replace").read()
    for m in re.finditer(r"#([A-Za-z0-9_]+)", t):
        refs.add(m.group(1))

defined = {k for k, v in entries}
missing = sorted(refs - defined - {"LOC"})  # LOC is the prefix marker
print("\nTotal distinct #KEY refs in mod:", len(refs))
print("Referenced but NOT defined in en-us (excluding 'LOC'):", len(missing))
for k in missing:
    print("  MISSING:", k)
