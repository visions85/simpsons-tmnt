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


def converted(name, slots_wanted, out, cap=8, W=110, H=120):
    """The converted frames of a character's slots as the game draws them, from assets/simpsons: the character's
    cells in their colours, the turtle game's own sprites (an enemy it holds) in the review ramp"""
    import struct
    assets = '../../tmntarcade-decomp/assets/simpsons/'
    blob = open(assets + 'data.bin', 'rb').read(); bank = np.frombuffer(open(assets + 'sprites.bin', 'rb').read(), dtype=np.uint8)
    index = [c[0] for c in CHARACTERS].index(name)
    _, kind, turtle = CHARACTERS[index]
    copy, start, end = struct.unpack_from('>III', blob, 32 * index)      # (a record of data.bin's header is 32 bytes)
    t = Turtle(); p = t.p
    pa = np.array(G.palette_rows(SA), dtype=np.uint8)
    pointers, slots, runs, _ = B.walk_set(p, B.SET_STARTS[turtle], turtle)
    def cell(code):
        raw = bank[(code - 0x4000) * 128:(code - 0x4000) * 128 + 128].reshape(4, 8, 4)
        px = np.zeros((16, 16), dtype=np.uint8)
        for q, (qy, qx) in enumerate(((0, 0), (0, 8), (8, 0), (8, 8))):
            for plane in range(4):
                bits = np.unpackbits(raw[q, :, plane]).reshape(8, 8)
                px[qy:qy + 8, qx:qx + 8] |= (bits << plane).astype(np.uint8)
        return px
    wanted = [k for k in sorted(slots) if slots_wanted(k)]
    sheet = Image.new('RGB', (W * cap, H * len(wanted)), BG); d = ImageDraw.Draw(sheet)
    for r, k in enumerate(wanted):
        if k[0] < 6:        # the animation the copy's own table has for the slot, walked in the copy
            entry = T.u32(p, B.SET_STARTS[turtle] + 4 * k[0]) + 4 * k[1] - start + copy - B.DATA_BASE
            a = struct.unpack_from('>I', blob, entry)[0] - B.DATA_BASE
            frames = []
            while True:
                if frames and blob[a] == 0: break
                frames.append(a)
                if blob[a] == 0: break
                a += 18 if struct.unpack_from('>h', blob, a + 8)[0] >= 0 else 10
        else:
            frames = [f - start + copy - B.DATA_BASE for f in runs[slots[k]]]
        step = max(1, (len(frames) + cap - 1) // cap)
        for col, i in enumerate(range(0, len(frames), step)):
            if col >= cap: break
            at = frames[i]
            count = blob[at + 1] + 1; lst = struct.unpack_from('>I', blob, at + 2)[0]
            cx, cy = col * W + W // 2, r * H + H - 14
            canvas = np.array(sheet.crop((col * W, r * H, col * W + W, r * H + H)))
            for n in reversed(range(count)):
                e = (blob[lst - B.DATA_BASE + 8 * n:lst - B.DATA_BASE + 8 * n + 8] if lst >= B.DATA_BASE else p[lst + 8 * n:lst + 8 * n + 8])
                size = e[0] >> 5; code = ((e[0] & 31) << 8) | e[1] | ((e[2] & 0x10) << 9) | ((e[2] & 0x20) << 9)
                w, h = T.SIZES[size]; x, y = struct.unpack_from('>hh', e, 4)
                for bit, need in ((1, w >= 2), (2, h >= 2), (4, w >= 4), (8, h >= 4), (16, w >= 8), (32, h >= 8)):
                    if need: code &= ~bit
                fx = bool(e[3] & 0x80); fy = bool(e[3] & 0x40)
                for yy in range(h):
                    for xx in range(w):
                        c = code + XO[w - 1 - xx if fx else xx] + YO[h - 1 - yy if fy else yy]
                        px = cell(c) if c >= 0x4000 else t.tiles[c % 16384]
                        if fx: px = px[:, ::-1]
                        if fy: px = px[::-1, :]
                        rgb = pa[min(e[2] & 15, 8)][px] if c >= 0x4000 else RAMP[px]
                        left, top = W // 2 + x + 16 * xx, H - 14 - y + 16 * yy
                        if left < 0 or top < 0 or left + 16 > W or top + 16 > H: continue
                        m = px != 0
                        canvas[top:top + 16, left:left + 16][m] = rgb[m]
            sheet.paste(Image.fromarray(canvas), (col * W, r * H))
            hit = struct.unpack_from('>h', blob, at + 8)[0] >= 0
            d.text((col * W + 2, r * H + 1), '%d.%d f%d t%d%s' % (k[0], k[1], i, blob[at], ' ATK' if hit else ''),
                   fill=(255, 255, 0) if hit else (255, 255, 255))
            if hit:         # the attack box: its middle in front, half its width, from a height, its height
                depth, bx, by, half, high = struct.unpack_from('>hhhhh', blob, at + 8)
                d.rectangle((cx + bx - half, cy - by - high, cx + bx + half, cy - by), outline=(255, 60, 60))
    sheet.save(out)
    return sheet.size
