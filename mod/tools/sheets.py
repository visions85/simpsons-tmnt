"""Review sheets: a turtle's animation slots frame by frame, and a Simpsons character's animations."""
import sys, numpy as np
from PIL import Image, ImageDraw
import tmntprog as T, tmntgfx as g, simpprog as Sp, simpgfx as G
import build_simpsons as B
from mapping import MAPPING, CHARACTERS

TR = '../../tmntarcade-decomp/rom/x'
SR = '../../simpsons-decomp/rom/x'
SA = '../../simpsons-decomp/assets'
BG = (40, 40, 60)
XO = (0, 1, 4, 5, 16, 17, 20, 21); YO = (0, 2, 8, 10, 32, 34, 40, 42)
RAMP = np.array([BG] + [(int(60 + 195 * ((i * 7) % 15) / 15), int(80 + 175 * ((i * 4) % 15) / 15),
                         int(60 + 190 * ((i * 11) % 15) / 15)) for i in range(1, 16)], dtype=np.uint8)

class Turtle:
    def __init__(self):
        self.p = T.load_prog(TR)
        reg = g.load_sprite_region(TR); prom = open(TR + '/963a30.g7', 'rb').read()
        longs, _ = g.unscramble(reg, prom); self.tiles = g.tiles16(longs)
    def frame(self, f):
        boxes = []
        for s in T.sprites(self.p, f['sl'], f['n']):
            w, h = T.SIZES[s['size']]; code = s['code']
            for bit, need in ((1, w >= 2), (2, h >= 2), (4, w >= 4), (8, h >= 4), (16, w >= 8), (32, h >= 8)):
                if need: code &= ~bit
            im = np.zeros((h * 16, w * 16), dtype=np.uint8)
            fx = bool(s['flips'] & 0x80); fy = bool(s['flips'] & 0x40)
            for y in range(h):
                for x in range(w):
                    c = self.tiles[(code + XO[w - 1 - x if fx else x] + YO[h - 1 - y if fy else y]) % 16384]
                    if fx: c = c[:, ::-1]
                    if fy: c = c[::-1, :]
                    im[y * 16:y * 16 + 16, x * 16:x * 16 + 16] = c
            boxes.append((s['x'], -s['y'], im))
        return paste(boxes, RAMP)

def paste(boxes, colours, pal=None):
    x0 = min(b[0] for b in boxes); y0 = min(b[1] for b in boxes)
    x1 = max(b[0] + b[2].shape[1] for b in boxes); y1 = max(b[1] + b[2].shape[0] for b in boxes)
    pens = np.zeros((y1 - y0, x1 - x0), dtype=np.uint8)
    for bx, by, im in reversed(boxes):
        r = pens[by - y0:by - y0 + im.shape[0], bx - x0:bx - x0 + im.shape[1]]; m = im != 0; r[m] = im[m]
    rgb = colours[pens]
    return Image.fromarray(rgb), -x0, -y0, pens

class Simpson:
    def __init__(self, kind):
        self.p = Sp.load_prog(SR); self.cells = G.Cells(SR)
        self.pa = np.array(G.palette_rows(SA), dtype=np.uint8)
        self.bank, tab = Sp.anim_set(self.p, kind)
        self.an = Sp.anim_table(self.p, self.bank, tab)
    def frames(self, a):
        return [f for f in Sp.frames(self.p, self.bank, self.an[a]) if not f['end']]
    def frame(self, f):
        pens, pl, ox, oy = G.compose(self.cells, Sp.sprites(self.p, self.bank, f['sl'], f['n']))
        rgb = self.pa[np.minimum(pl, 8), pens]; rgb[pens == 0] = BG
        return Image.fromarray(rgb), ox, oy, pens

def put(sheet, item, cx, cy):
    im, ox, oy, _ = item
    sheet.paste(im, (cx - ox, cy - oy)); sheet.putpixel((cx, cy), (255, 0, 0))

def side_by_side(name, slots_wanted, out, cap=9, W=96, H=100):
    """Each wanted slot: the turtle's frames above, the character's chosen frames below"""
    index = [c[0] for c in CHARACTERS].index(name)
    _, kind, turtle = CHARACTERS[index]
    t = Turtle(); p = t.p; s = Simpson(kind)
    pointers, slots, runs, end = B.walk_set(p, B.SET_STARTS[turtle], turtle)
    wanted = [k for k in sorted(slots) if slots_wanted(k)]
    sheet = Image.new('RGB', (W * cap, 2 * H * len(wanted)), BG); d = ImageDraw.Draw(sheet)
    for r, k in enumerate(wanted):
        frames = runs[slots[k]]
        choice = MAPPING.get(k, 0)
        if isinstance(choice, dict):
            choice = choice.get(name, choice.get('*', 0))
        attacks = [i for i, fr in enumerate(frames) if T.s16(p, fr + 8) >= 0]
        picks = B.plan(choice, len(frames), attacks, lambda n: B.source_frames(s.p, s.bank, s.an, n))
        walked = T.walk_anim(p, slots[k], set())
        step = max(1, (len(frames) + cap - 1) // cap)
        for col, i in enumerate(range(0, len(frames), step)):
            if col >= cap: break
            put(sheet, t.frame(walked[i]), col * W + W // 2, 2 * r * H + H - 12)
            put(sheet, s.frame(picks[i]), col * W + W // 2, (2 * r + 1) * H + H - 12)
            hit = i in attacks
            d.text((col * W + 2, 2 * r * H + 1), '%d.%d f%d%s' % (k[0], k[1], i, ' ATK' if hit else ''),
                   fill=(255, 255, 0) if hit else (255, 255, 255))
    sheet.save(out)
    return sheet.size
