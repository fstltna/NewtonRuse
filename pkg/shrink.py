"""Makes a package smaller by keeping only one of each group of identical
objects (frame maps, texts, pictures...), as NTK does.   shrink(bytes) -> bytes"""
import struct
U = struct.Struct('>I')
def shrink(b):
    base = U.unpack_from(b, 44)[0]; objs = {}; o = base
    while o + 12 <= len(b):
        n = U.unpack_from(b, o)[0] >> 8
        if n < 12: break
        objs[o] = b[o:o + n]; o += n + 7 & ~7
    def fields(d):                                  # where an object holds references
        if d[3] & 3 == 0: return [8]
        return range(8, len(d) - 3, 4)
    alias = {o: o for o in objs}
    def fix(d, to):
        d = bytearray(d)
        for i in fields(d):
            r = U.unpack_from(d, i)[0]
            if r & 3 == 1 and r - 1 in alias: U.pack_into(d, i, to[alias[r - 1]] + 1)
        return bytes(d)
    same = {o: o for o in objs}
    while True:                                     # until nothing more is alike
        first, changed = {}, False
        for o in objs:
            if alias[o] != o: continue
            k = fix(objs[o], same)
            if k in first: alias[o] = first[k]; changed = True
            else: first[k] = o
        for o in alias:
            while alias[alias[o]] != alias[o]: alias[o] = alias[alias[o]]
        if not changed: break
    to, at = {}, base
    for o in objs:
        if alias[o] == o: to[o] = at; at += len(objs[o]) + 7 & ~7
    out = bytearray(b[:base])
    for o in objs:
        if alias[o] == o: d = fix(objs[o], to); out += d + bytes(-len(d) % 8)
    size = len(out) - base
    U.pack_into(out, 28, len(out)); U.pack_into(out, 56, size); U.pack_into(out, 60, size)
    return bytes(out)
