#!/usr/bin/env python3
"""Parse .NET #US (User String) heap from a DLL and dump all user strings."""
import struct, sys, os

def rva_to_off(rva, sections):
    for va, vs, ro in sections:
        if va <= rva < va + vs:
            return rva - va + ro
    return None

def parse_us_heap(dll_path):
    with open(dll_path, 'rb') as f:
        data = f.read()
    pe_off = struct.unpack_from('<I', data, 0x3C)[0]
    opt_off = pe_off + 24
    magic = struct.unpack_from('<H', data, opt_off)[0]
    if magic == 0x10b:
        dd_off = opt_off + 96
    else:
        dd_off = opt_off + 112
    cli_rva = struct.unpack_from('<I', data, dd_off + 14*8)[0]
    num_sections = struct.unpack_from('<H', data, pe_off + 6)[0]
    sec_off = pe_off + 24 + struct.unpack_from('<H', data, pe_off + 20)[0]
    sections = []
    for i in range(num_sections):
        s = sec_off + i * 40
        v_addr = struct.unpack_from('<I', data, s + 12)[0]
        v_size = struct.unpack_from('<I', data, s + 8)[0]
        raw_off = struct.unpack_from('<I', data, s + 20)[0]
        sections.append((v_addr, v_size, raw_off))
    cli_off = rva_to_off(cli_rva, sections)
    meta_rva = struct.unpack_from('<I', data, cli_off + 8)[0]
    meta_off = rva_to_off(meta_rva, sections)
    # Metadata root: Signature(4) + MajorVer(2) + MinorVer(2) + Reserved(4) + VersionLength(4)
    ver_len = struct.unpack_from('<I', data, meta_off + 12)[0]
    ver_end = meta_off + 16 + ver_len
    ver_end = (ver_end + 3) & ~3
    flags = struct.unpack_from('<H', data, ver_end)[0]
    num_streams = struct.unpack_from('<H', data, ver_end + 2)[0]
    p = ver_end + 4
    streams = {}
    for _ in range(num_streams):
        s_off = struct.unpack_from('<I', data, p)[0]
        s_size = struct.unpack_from('<I', data, p + 4)[0]
        p += 8
        name = b''
        while data[p] != 0:
            name += bytes([data[p]])
            p += 1
        p += 1
        p = (p + 3) & ~3
        streams[name.decode('latin-1')] = (meta_off + s_off, s_size)
    us_key = None
    for k in streams:
        if '#US' in k:
            us_key = k
            break
    if not us_key:
        return [], [k for k in streams]
    us_off, us_size = streams[us_key]
    strings = []
    pos = us_off + 1
    end = us_off + us_size
    while pos < end:
        b0 = data[pos]
        if b0 == 0:
            break
        if b0 < 0x80:
            length = b0
            pos += 1
        elif b0 < 0xC0:
            length = ((b0 & 0x3F) << 8) | data[pos+1]
            pos += 2
        else:
            length = ((b0 & 0x1F) << 24) | (data[pos+1] << 16) | (data[pos+2] << 8) | data[pos+3]
            pos += 4
        if pos + length > end:
            break
        str_bytes = data[pos:pos+length]
        if length > 0:
            try:
                s = str_bytes[:-1].decode('utf-16-le')
                if s.strip():
                    strings.append(s)
            except:
                pass
        pos += length
    return strings, [k for k in streams]

if __name__ == '__main__':
    path = sys.argv[1]
    strs, stream_names = parse_us_heap(path)
    print(f"Streams: {stream_names}")
    print(f"Total #US strings: {len(strs)}")
    print()
    for i, s in enumerate(strs):
        print(f"[{i}] {repr(s)}")
