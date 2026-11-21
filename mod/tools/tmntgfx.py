"""TMNT sprite ROM helpers: load, unscramble address lines, to 16x16 tile bitmaps."""
import numpy as np, os
PICK = [
 [3,3,3,3,3,3,3,3],[0,0,5,5,5,5,5,5],[1,1,0,0,0,7,7,7],[2,2,1,1,1,0,0,9],[4,4,2,2,2,1,1,0],
 [5,6,4,4,4,2,2,1],[6,5,6,6,6,4,4,2],[7,7,7,7,8,6,6,4],[8,8,8,8,7,8,8,6],[9,9,9,9,9,9,9,8]]
def load_sprite_region(d):
    r = np.zeros(0x200000, dtype=np.uint8)
    def w(name, off):
        b = np.frombuffer(open(os.path.join(d, name), 'rb').read(), dtype=np.uint8)
        r[off::4][:0x40000] = b[0::2]; r[off+1::4][:0x40000] = b[1::2]
    # ROM_LOAD32_WORD: bytes 0,1 of each long from first rom, 2,3 from second
    a = r.reshape(-1, 4)
    for name, base, col in (('963a17.h4',0,0),('963a15.k4',0,2),('963a18.h6',0x40000,0),('963a16.k6',0x40000,2)):
        b = np.frombuffer(open(os.path.join(d, name), 'rb').read(), dtype=np.uint8).reshape(-1, 2)
        a[base:base+0x40000, col:col+2] = b
    return r
def addr_map(prom):
    A = np.arange(0x80000, dtype=np.int64)
    entry = (np.frombuffer(prom, dtype=np.uint8)[:256][(A & 0x7f800) >> 11] & 7)
    B = A & 0x7fc00
    pick = np.array(PICK)
    for i in range(10):
        src = pick[i][entry]
        B |= ((A >> src) & 1) << i
    return B, entry
def unscramble(region, prom):
    longs = region.reshape(-1, 4)
    B, entry = addr_map(prom)
    return longs[B].copy(), entry   # (0x80000, 4) bytes, logical order
def tiles16(longs):
    """longs: (N,4) bytes logical. Return (N/32, 16,16) pixel array (4bpp chunky).
    Raw rom long is chunky: 8 pixels x 4 bits; pixel p (0=left) bit plane k. """
    v = (longs[:,0].astype(np.uint32)<<0)|(longs[:,1].astype(np.uint32)<<8)|(longs[:,2].astype(np.uint32)<<16)|(longs[:,3].astype(np.uint32)<<24)
    # after chunky_to_planar: planar byte j (bits 7..0) = raw bits (3-j)+4*(7..0)... pixel x uses raw bits 4*(7-x)+{0..3}
    px = np.zeros((len(v), 8), dtype=np.uint8)
    for x in range(8):
        px[:, x] = (v >> (4*(7-x))) & 0xf
    # K051960 16x16 tile: 4 8x8 quads? layout: each 16x16 = 32 longs: rows of 8px; order: 8x8 blocks TL,TR,BL,BR
    t = px.reshape(-1, 4, 8, 8)   # tile, quad, row, x
    out = np.zeros((t.shape[0], 16, 16), dtype=np.uint8)
    out[:, 0:8, 0:8] = t[:,0]; out[:, 0:8, 8:16] = t[:,1]; out[:, 8:16, 0:8] = t[:,2]; out[:, 8:16, 8:16] = t[:,3]
    return out
