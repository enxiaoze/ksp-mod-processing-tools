#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""纯 stdlib BMP -> PNG，可选按比例缩小。用法: bmp2png.py in.bmp out.png [scale]"""
import sys, struct, zlib

def main():
    inp, outp = sys.argv[1], sys.argv[2]
    scale = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    data = open(inp, "rb").read()
    if data[:2] != b"BM": raise SystemExit("not BMP")
    off = struct.unpack_from("<I", data, 10)[0]
    w, h = struct.unpack_from("<ii", data, 18)
    bpp = struct.unpack_from("<H", data, 28)[0]
    if bpp != 24: raise SystemExit("only 24bpp, got %d" % bpp)
    row = ((w * 3 + 3) // 4) * 4
    pix = []
    for y in range(h):
        # BMP stores bottom-up; read rows in file order (top row first in file
        # because ksp_gui already wrote it bottom-up into the file).
        base = off + y * row
        pix.append(data[base:base + w * 3])
    # downscale by nearest
    if scale < 1.0:
        nw, nh = int(w * scale), int(h * scale)
        npix = []
        for y in range(nh):
            sy = min(h - 1, int(y / scale))
            src = pix[sy]
            rowb = bytearray()
            for x in range(nw):
                sx = min(w - 1, int(x / scale)) * 3
                rowb += src[sx:sx + 3]
            npix.append(bytes(rowb))
        w, h, pix = nw, nh, npix
    raw = b"".join(b"\x00" + r for r in pix)
    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 6))
    png += chunk(b"IEND", b"")
    open(outp, "wb").write(png)
    print("wrote", outp, w, "x", h)

if __name__ == "__main__":
    main()
