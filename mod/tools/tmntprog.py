"""TMNT 68000 program: load and walk turtle animation sets (formats per tmntarcade-decomp's data_walk notes)."""
import struct, os
def load_prog(d):
    def il(a, b):
        ea = open(os.path.join(d, a), 'rb').read(); ob = open(os.path.join(d, b), 'rb').read()
        out = bytearray(len(ea) * 2); out[0::2] = ea; out[1::2] = ob; return bytes(out)
    return il('963-x23.j17', '963-x24.k17') + il('963-x21.j15', '963-x22.k15')
def u32(p, a): return struct.unpack_from('>I', p, a)[0]
def s16(p, a): return struct.unpack_from('>h', p, a)[0]
SIZES = {0: (1, 1), 1: (2, 1), 2: (1, 2), 3: (2, 2), 4: (4, 2), 5: (2, 4), 6: (4, 4), 7: (8, 8)}  # w,h in 16px cells
def walk_anim(p, a, seen_frames):
    """Return list of frames: dict(addr,time,nspr,sprites,box,attack)"""
    frames = []; first = True
    while True:
        if a in seen_frames: break
        t = p[a]
        if not first and t == 0:
            break
        n = p[a + 1] + 1; sl = u32(p, a + 2); box = struct.unpack_from('>H', p, a + 6)[0]; atk = s16(p, a + 8)
        ln = 18 if atk >= 0 else 10
        seen_frames.add(a)
        frames.append(dict(addr=a, time=t, n=n, sl=sl, box=box, atk=p[a + 8:a + 18] if atk >= 0 else None))
        if first and t == 0: break
        first = False; a += ln
    return frames
def sprites(p, sl, n):
    out = []
    for i in range(n):
        b = p[sl + 8 * i: sl + 8 * i + 8]
        size = b[0] >> 5; code = ((b[0] & 0x1f) << 8) | b[1]; col = b[2]
        code |= (col & 0x10) << 9
        out.append(dict(size=size, code=code, col=col, flips=b[3], x=s16(b, 4), y=s16(b, 6)))
    return out

def ptr_table(p, a, lo=0x20000, hi=0x30000, limit=None):
    """u32 pointers from a until a non-pointer or until the lowest target reached."""
    out = []; end = limit or hi
    while a < end:
        v = u32(p, a)
        if not (lo <= v < hi): break
        out.append(v)
        if v > a: end = min(end, v)
        a += 4
    return out
def turtle_set(p, s):
    """Return {(routine,state): anim addr} for the set at s."""
    res = {}
    routines = ptr_table(p, s)
    for r, rt in enumerate(routines):
        nxt = min([x for x in routines if x > rt] + [0x30000])
        for st, an in enumerate(ptr_table(p, rt, limit=nxt)):
            res[(r, st)] = an
    return res
