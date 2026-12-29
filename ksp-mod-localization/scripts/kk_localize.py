# -*- coding: utf-8 -*-
"""KSP 静态设施（STATIC 块）汉化工具

用法:
  python kk_localize.py extract <目录>      # 提取 title/buttonText/description 到 4 个 TXT
  python kk_localize.py writeback <目录>    # 从 4 个 TXT 写回 cfg（自动生成 .bak 备份）

说明: 原版工具只解析 PART{} 块，无法处理 KerbalKonstructs 这类用 STATIC{} 的 Mod。
本脚本不限定块类型，直接按行提取字段，并保留原文件缩进与行尾格式。
"""
import os
import sys
import shutil


def extract_file(path):
    res = {"path": path, "title": "", "buttonText": "", "description": ""}
    try:
        with open(path, "r", encoding="utf-8-sig", errors="ignore") as f:
            lines = f.readlines()
    except Exception:
        return res
    desc = []
    indesc = False
    for line in lines:
        s = line.strip()
        if indesc:
            if s == "" or (line.startswith((" ", "\t")) and "=" not in s):
                desc.append(s)
                continue
            indesc = False
        if s.startswith("title ="):
            res["title"] = s.split("=", 1)[1].strip()
        elif s.startswith("buttonText ="):
            res["buttonText"] = s.split("=", 1)[1].strip()
        elif s.startswith("description ="):
            desc.append(s.split("=", 1)[1].strip())
            indesc = True
    res["description"] = " | ".join(desc)
    return res


def split_list(lst, p, ml=40):
    for i, b in enumerate([lst[i:i + ml] for i in range(0, len(lst), ml)]):
        fp = p if i == 0 else "%s(%d)%s" % (os.path.splitext(p)[0], i, os.path.splitext(p)[1])
        with open(fp, "w", encoding="utf-8", newline="") as f:
            f.write("\n".join(b) + "\n")


def merge_files(p):
    res = []
    i = 0
    while True:
        fp = p if i == 0 else "%s(%d)%s" % (os.path.splitext(p)[0], i, os.path.splitext(p)[1])
        if not os.path.exists(fp):
            break
        with open(fp, "r", encoding="utf-8") as f:
            res.extend([line.rstrip("\r\n") for line in f])
        i += 1
    return res


def extract(root):
    parts = []
    for r, _, fs in os.walk(root):
        for f in sorted(fs):
            if f.endswith(".cfg"):
                parts.append(extract_file(os.path.join(r, f)))
    split_list([x["path"] for x in parts], os.path.join(root, "KSP_Path.txt"))
    split_list([x["title"] or "" for x in parts], os.path.join(root, "KSP_Title.txt"))
    split_list([x["buttonText"] or "" for x in parts], os.path.join(root, "KSP_ButtonText.txt"))
    split_list([x["description"] or "" for x in parts], os.path.join(root, "KSP_Description.txt"))
    return len(parts)


def writeback(root):
    paths = merge_files(os.path.join(root, "KSP_Path.txt"))
    titles = merge_files(os.path.join(root, "KSP_Title.txt"))
    buttons = merge_files(os.path.join(root, "KSP_ButtonText.txt"))
    descs = merge_files(os.path.join(root, "KSP_Description.txt"))
    if not (len(paths) == len(titles) == len(buttons) == len(descs)):
        raise SystemExit("行数不一致: Path %d Title %d Button %d Desc %d"
                         % (len(paths), len(titles), len(buttons), len(descs)))
    ok = 0
    for p, t, b, d in zip(paths, titles, buttons, descs):
        if not os.path.exists(p):
            continue
        # 保留原始行尾格式（CRLF/LF）与原始编码（不强制加 BOM）
        with open(p, "r", encoding="utf-8-sig", errors="ignore", newline="") as f:
            lines = f.readlines()
        nl, skip, changed = [], False, False
        for line in lines:
            s = line.strip()
            if skip:
                if s == "" or (line.startswith((" ", "\t")) and "=" not in s):
                    continue
                skip = False
            end = "\r\n" if line.endswith("\r\n") else "\n"
            ind = line[:line.find(s)]
            if s.startswith("title =") and t != "":
                nl.append(ind + "title = " + t + end)
                changed = True
            elif s.startswith("buttonText =") and b != "":
                nl.append(ind + "buttonText = " + b + end)
                changed = True
            elif s.startswith("description =") and d != "":
                nl.append(ind + "description = " + d.replace(" | ", "\n") + end)
                skip = True
                changed = True
            else:
                nl.append(line)
        if not changed:
            continue  # 没有实际替换，跳过（不改动文件）
        bak = p + ".bak"
        if not os.path.exists(bak):
            shutil.copy2(p, bak)
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.writelines(nl)
        ok += 1
    return ok


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "extract"
    root = sys.argv[2] if len(sys.argv) > 2 else os.getcwd()
    if mode == "extract":
        print("提取完成：%d 个 cfg" % extract(root))
    elif mode == "writeback":
        print("写回完成：%d 个文件（已备份 .bak）" % writeback(root))
    else:
        print("未知模式：%s" % mode)
