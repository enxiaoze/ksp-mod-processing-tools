#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DPI-aware KSP GUI 点击：声明 Per-Monitor DPI Awareness，使鼠标坐标与截图物理像素一致。
用法: ksp_click_dpi.py <tag> <X> <Y> [wait]
"""
import os, sys, ctypes, subprocess, time

# 必须在任何 GetSystemMetrics/mouse 调用前设置 DPI awareness
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # PER_MONITOR_AWARE
except Exception:
    try: ctypes.windll.user32.SetProcessDPIAwarenessContext(-4)
    except Exception: pass

WORK = r"C:/Users/Administrator/WorkBuddy/2026-08-12-20-07-57"
sys.path.insert(0, WORK)
import ksp_gui as g

tag = sys.argv[1]
x, y = int(sys.argv[2]), int(sys.argv[3])
wait = float(sys.argv[4]) if len(sys.argv) > 4 else 3.0

found = [(h, t) for h, t in g.list_windows() if t.strip() == "Kerbal Space Program"]
if not found:
    print("KSP window not found"); sys.exit(1)
hwnd = found[0][0]
g.set_foreground(hwnd)
time.sleep(0.6)
# 打印确认 DPI 与坐标
dpi = g.user32.GetDpiForWindow(hwnd)
print("DPI:", dpi, "clicking physical", (x, y), flush=True)
g.user32.SetCursorPos(x, y)
time.sleep(0.4)
g.user32.mouse_event(0x0002, 0, 0, 0, 0)
time.sleep(0.15)
g.user32.mouse_event(0x0004, 0, 0, 0, 0)
print("clicked", flush=True)
time.sleep(wait)
bmp = os.path.join(WORK, "dpi_%s.bmp" % tag)
g.screenshot_bmp(bmp)
subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "bmp2png.py"),
                bmp, bmp.replace(".bmp", ".png"), "0.5"], capture_output=True)
print("snap:", bmp.replace(".bmp", ".png"), flush=True)
