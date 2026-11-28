"""The Simpsons program: walk player animation sets (formats per simpsons-decomp's data_walk notes)."""
import os, struct
XOFFSET = (0, 1, 4, 5, 16, 17, 20, 21); YOFFSET = (0, 2, 8, 10, 32, 34, 40, 42)
def load_prog(d):
    return b''.join(open(os.path.join(d, n), 'rb').read() for n in ('072-g02.16c', '072-g01.17c', '072-j13.13c', '072-j12.15c'))
def place(bank, cpu):
    cpu &= 0xffff
    if cpu >= 0x8000: return 0x78000 + cpu - 0x8000
    return bank * 0x2000 + cpu - 0x6000
def r16(p, a): return (p[a] << 8) | p[a + 1]
SET_TABLES = (0x7E591, 0x7E5BB)        # (animation_sets, animation_sets_high: the World program's; simpjapan.py swaps in
#                                          the Japanese program's while it makes its pictures)
def anim_set(p, kind):
    t = SET_TABLES[0] if kind < 0x80 else SET_TABLES[1]
    bank, idx = p[t + 2 * (kind & 0x7f)], p[t + 2 * (kind & 0x7f) + 1]
    return bank, r16(p, place(bank, 0x6000) + idx) if False else r16(p, bank * 0x2000 + idx)
def anim_table(p, bank, cpu, maxn=256):
    out = []; a = place(bank, cpu); lo = 0x8000
    for i in range(maxn):
        if 0x6000 + (a - bank * 0x2000) + 2 * i >= lo: break
        v = r16(p, a + 2 * i)
        if not (0x6000 <= v < 0x8000): break
        out.append(v); lo = min(lo, v)
    return out
def frames(p, bank, cpu):
    out = []; a = place(bank, cpu)
    for i in range(256):
        b = p[a + 4 * i]
        if b & 0x80:
            out.append(dict(end=True, raw=p[a + 4 * i:a + 4 * i + 4])); break
        out.append(dict(end=False, n=(b & 15) + 1, flip=(b >> 4) & 1, time=p[a + 4 * i + 1], sl=r16(p, a + 4 * i + 2)))
    return out
def sprites(p, bank, sl, n):
    a = place(bank, sl); out = []
    for i in range(n):
        b = p[a + 6 * i:a + 6 * i + 6]
        out.append(dict(code=r16(b, 0), col=b[2], attr=b[3], x=struct.unpack('b', b[4:5])[0], y=struct.unpack('b', b[5:6])[0], raw=b))
    return out
def cells(code, size):
    w, h = 1 << (size & 3), 1 << (size >> 2 & 3)
    ac = (code & 1) | (code >> 1 & 2) | (code >> 2 & 4); dn = (code >> 1 & 1) | (code >> 2 & 2) | (code >> 3 & 4)
    blk = code & ~0x3f
    return [(blk + XOFFSET[(x + ac) & 7] + YOFFSET[(y + dn) & 7]) for y in range(h) for x in range(w)], w, h
