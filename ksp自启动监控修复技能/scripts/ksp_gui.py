# -*- coding: utf-8 -*-
"""纯 ctypes + GDI 的 Windows 桌面截图与输入工具（零第三方依赖）。
用于 KSP 自动化的“看/点/按/关窗”闭环。
"""
import ctypes
from ctypes import wintypes
import struct, sys, os, time

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

# ---------- 截图 ----------
def screenshot_bmp(path):
    w = user32.GetSystemMetrics(0); h = user32.GetSystemMetrics(1)
    hdc_screen = user32.GetDC(0)
    hdc_mem = gdi32.CreateCompatibleDC(hdc_screen)
    hbmp = gdi32.CreateCompatibleBitmap(hdc_screen, w, h)
    gdi32.SelectObject(hdc_mem, hbmp)
    gdi32.BitBlt(hdc_mem, 0, 0, w, h, hdc_screen, 0, 0, 0x00CC0020)  # SRCCOPY
    # BITMAPINFOHEADER
    bi = struct.pack('<IiiHHIIiiII', 40, w, h, 1, 24, 0, 0, 0, 0, 0, 0)
    row = ((w * 3 + 3) // 4) * 4
    buf = ctypes.create_string_buffer(row * h)
    gdi32.GetDIBits(hdc_mem, hbmp, 0, h, buf, bi, 0)
    data = buf.raw
    # BMP file header
    fh = struct.pack('<2sIHHI', b'BM', 14 + 40 + len(data), 0, 0, 14 + 40)
    with open(path, 'wb') as f:
        f.write(fh); f.write(bi)
        for y in range(h - 1, -1, -1):  # bottom-up
            f.write(data[y * row:(y + 1) * row])
    gdi32.DeleteObject(hbmp); gdi32.DeleteDC(hdc_mem); user32.ReleaseDC(0, hdc_screen)
    return w, h

# ---------- 窗口 ----------
def find_window(title_substr):
    found = []
    CB = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def cb(hwnd, lparam):
        n = user32.GetWindowTextLengthW(hwnd)
        if n:
            b = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, b, n + 1)
            if title_substr.lower() in b.value.lower():
                found.append((hwnd, b.value))
        return True
    user32.EnumWindows(CB(cb), 0)
    return found

def list_windows():
    CB = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    out = []
    def cb(hwnd, lparam):
        n = user32.GetWindowTextLengthW(hwnd)
        if n and user32.IsWindowVisible(hwnd):
            b = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, b, n + 1)
            out.append((hwnd, b.value))
        return True
    user32.EnumWindows(CB(cb), 0)
    return out

def set_foreground(hwnd):
    user32.ShowWindow(hwnd, 9)  # SW_RESTORE
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.3)

def close_window(hwnd):
    # WM_CLOSE —— 优雅退出，让程序自行保存并退出
    return user32.PostMessageW(hwnd, 0x0010, 0, 0)

# ---------- 输入 ----------
def click(x, y):
    user32.SetCursorPos(int(x), int(y)); time.sleep(0.1)
    user32.mouse_event(0x0002, 0, 0, 0, 0)  # LEFTDOWN
    time.sleep(0.05)
    user32.mouse_event(0x0004, 0, 0, 0, 0)  # LEFTUP

def key(vk):
    user32.keybd_event(vk, 0, 0, 0); time.sleep(0.03)
    user32.keybd_event(vk, 0, 2, 0); time.sleep(0.05)

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'shot'
    if cmd == 'shot':
        p = sys.argv[2] if len(sys.argv) > 2 else 'C:/Users/Administrator/WorkBuddy/2026-08-12-20-07-57/_screen.bmp'
        w, h = screenshot_bmp(p)
        print('shot', w, 'x', h, '->', p)
    elif cmd == 'wins':
        for hwnd, t in list_windows():
            print(hex(hwnd), t)
