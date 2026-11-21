"""The Simpsons sprite ROM (K053247 cells) as pixels, and frames composed from sprite lists.
Layout facts from simpsons-decomp's tools/simpsons_graphics.py and src/video/sprites.c."""
import os, numpy as np
import simpprog as Sp
SPRITE_ROW = ((1, 4), (1, 0), (0, 4), (0, 0), (3, 4), (3, 0), (2, 4), (2, 0),
              (5, 4), (5, 0), (4, 4), (4, 0), (7, 4), (7, 0), (6, 4), (6, 0))
def load_sprites(d):
    f = [np.frombuffer(open(os.path.join(d, n), 'rb').read(), dtype=np.uint8).reshape(-1, 2)
         for n in ('072-b08.3n', '072-b09.8n', '072-b10.12n', '072-b11.16l')]
    out = np.zeros((len(f[0]) * 4, 2), dtype=np.uint8)
    for i in range(4): out[i::4] = f[i]
    return out.reshape(-1)
class Cells:
    def __init__(self, d):
        self.rom = load_sprites(d); self.n = len(self.rom) // 128
    def cell(self, code):
        b = self.rom[(code % self.n) * 128:(code % self.n) * 128 + 128].reshape(16, 8)
        px = np.zeros((16, 16), dtype=np.uint8)
        for x, (byte, shift) in enumerate(SPRITE_ROW):
            px[:, x] = (b[:, byte] >> shift) & 15
        return px
    def sprite(self, code, size):
        """(h*16, w*16) pens of the sprite 'code' (15 bits) with size nibble"""
        cs, w, h = Sp.cells(code & 0x7fff, size)
        im = np.zeros((h * 16, w * 16), dtype=np.uint8)
        for i, c in enumerate(cs):
            im[(i // w) * 16:(i // w) * 16 + 16, (i % w) * 16:(i % w) * 16 + 16] = self.cell(c)
        return im
def compose(cells, sprs, colours=None):
    """Frame facing its own way. Returns (pens, pal, ox, oy): arrays with origin (object point) at (ox, oy).
    pens 0 = transparent; pal = the list's colour byte per pixel."""
    boxes = []
    for s in sprs:
        im = cells.sprite(s['code'], s['attr'] & 15)
        if s['code'] & 0x8000: im = im[:, ::-1]
        if s['attr'] & 0x20: im = im[::-1, :]
        if s['attr'] & 0x10: im = im[:, ::-1]
        h, w = im.shape
        boxes.append((s['x'] - w // 2, -s['y'] - h // 2, im, s['col']))
    x0 = min(b[0] for b in boxes); y0 = min(b[1] for b in boxes)
    x1 = max(b[0] + b[2].shape[1] for b in boxes); y1 = max(b[1] + b[2].shape[0] for b in boxes)
    pens = np.zeros((y1 - y0, x1 - x0), dtype=np.uint8); pal = np.zeros_like(pens)
    for bx, by, im, col in reversed(boxes):          # first in the list on top
        reg = pens[by - y0:by - y0 + im.shape[0], bx - x0:bx - x0 + im.shape[1]]
        pr = pal[by - y0:by - y0 + im.shape[0], bx - x0:bx - x0 + im.shape[1]]
        m = im != 0; reg[m] = im[m]; pr[m] = col
    return pens, pal, -x0, -y0

def palette_rows(assets):
    """Sprite palette rows 0-8 (16 RGB tuples each) from the extracted Simpsons assets: palette_sets_0_3 and its rests."""
    import re
    text = open(os.path.join(assets, 'data', 'palettes.txt')).read()
    rows = []
    for name in ['palette_sets_0_3'] + ['palette_sets_0_3_rest' + ('' if i == 1 else '_%d' % i) for i in range(1, 9)]:
        m = re.search(r'\[' + name + r'\][^\n]*\ncolours ([^\n]*)', text)
        rows.append([tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in m.group(1).split()])
    return rows
