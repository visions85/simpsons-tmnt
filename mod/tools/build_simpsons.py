#!/usr/bin/env python3
"""
build_simpsons.py: the four Simpsons players as extra characters for the TMNT decompilation.

Reads the player's own ROM sets (MAME 'tmnt' and 'simpsons', unpacked folders) and the palettes the
simpsons-decomp extractor wrote, and writes into <tmnt assets>/simpsons/:
  sprites.bin   16 x 16 cells in the TMNT runtime's layout, for sprite codes from CELL_BASE on
  palette.bin   9 palette rows of 16 colours (palette RAM words, big endian)
  data.bin      program data for address DATA_BASE: four animation sets in TMNT's format, each a copy of
                a turtle's set whose frames show a Simpsons character's sprite lists instead
No game data is in this file: everything comes from the ROM sets at run time.

Usage: build_simpsons.py TMNT_ROM_DIR SIMPSONS_ROM_DIR SIMPSONS_ASSETS OUT_DIR
"""
import os, struct, sys
import numpy as np
import tmntprog as T
import simpprog as Sp
import simpgfx as G
from mapping import MAPPING, CHARACTERS, KEEP_OTHERS, HELD_RAISE
from mapping import NATIVE_ATTACKS, ATTACK_DEPTH, ATTACK_HEIGHT_FROM, ATTACK_HEIGHT, COMBOS, WALK_SPEEDS
from mapping import NATIVE_AIR, AIR_HEIGHT_FROM, AIR_HEIGHT, AIR_HOLD

DATA_BASE = 0x200000
CELL_BASE = 0x4000
BANK_CELLS = 0x4000
XO = (0, 1, 4, 5, 16, 17, 20, 21)
YO = (0, 2, 8, 10, 32, 34, 40, 42)
SIZE_CODE = {(1, 1): 0, (2, 1): 1, (1, 2): 2, (2, 2): 3, (4, 2): 4, (2, 4): 5, (4, 4): 6, (8, 8): 7}
ALIGN = {(1, 1): 1, (2, 1): 2, (1, 2): 4, (2, 2): 4, (4, 2): 8, (2, 4): 16, (4, 4): 16, (8, 8): 64}
SET_STARTS = (0x208D0, 0x231F8, 0x25CD4, 0x2883E)
PORTRAIT_KIND, PORTRAIT_ANIMATION = 0x0A, 6
ICON_ANIMATION, ICON_EYE_PEN = 5, 10     # the set's small head; the pen of the whites of its eyes
# a character's voices, in the order of the runtime's MOD_VOICE_*: the first of each group's four samples (the
# Simpsons sound program's commands 3F 20, 24, 28, 00, 04 and 0C plus the player's kind: its attack shout, its
# hurt voice, stunned, squashed or flung, stunned again, eating)
VOICE_SAMPLES = (4, 8, 12, 16, 20, 28)
HIT_TABLES = 0x1C08A        # turtle_hit_animation_tables: a table of 4 animations a turtle, in its set


def cell_bytes(px):
    """A 16 x 16 cell's pens in the runtime's layout: four 8 x 8 quarters, a row 4 bytes, a bit plane each"""
    out = bytearray(128)
    for q, (qy, qx) in enumerate(((0, 0), (0, 8), (8, 0), (8, 8))):
        blk = px[qy:qy + 8, qx:qx + 8]
        for row in range(8):
            for plane in range(4):
                v = 0
                for x in range(8):
                    v |= ((int(blk[row, x]) >> plane) & 1) << (7 - x)
                out[q * 32 + row * 4 + plane] = v
    return bytes(out)


class Bank:
    def __init__(self):
        self.data = bytearray(BANK_CELLS * 128)
        self.next = 0
        self.known = {}

    def place(self, im):
        """The code (from 0) of a sprite of im's cells, laid out as the K051960 reads it"""
        h, w = im.shape[0] // 16, im.shape[1] // 16
        key = (w, h, im.tobytes())
        if key in self.known:
            return self.known[key]
        align = ALIGN[(w, h)]
        code = (self.next + align - 1) // align * align
        if code + align > BANK_CELLS:
            raise SystemExit("the sprite bank is full")
        self.next = code + align
        for y in range(h):
            for x in range(w):
                c = code + XO[x] + YO[y]
                self.data[c * 128:c * 128 + 128] = cell_bytes(im[y * 16:y * 16 + 16, x * 16:x * 16 + 16])
        self.known[key] = code
        return code


def split(w, h):
    """Rectangles (x, y, w, h), in cells, of sizes the K051960 has, that tile a w x h sprite"""
    if (w, h) in SIZE_CODE:
        return [(0, 0, w, h)]
    if w > h:
        return split(w // 2, h) + [(x + w // 2, y, a, b) for x, y, a, b in split(w - w // 2, h)]
    return split(w, h // 2) + [(x, y + h // 2, a, b) for x, y, a, b in split(w, h - h // 2)]


def convert_list(cells, bank, sprs):
    """A Simpsons sprite list as TMNT sprite list entries (8 bytes each)"""
    out = []
    for s in sprs:
        size = s['attr'] & 15
        im = cells.sprite(s['code'], size)
        h, w = im.shape[0] // 16, im.shape[1] // 16
        flip_x = bool(s['code'] & 0x8000) ^ bool(s['attr'] & 0x10)
        flip_y = bool(s['attr'] & 0x20)
        left, top = s['x'] - w * 8, -s['y'] - h * 8          # screen offsets from the object's point
        for px, py, pw, ph in split(w, h):
            sub = im[py * 16:(py + ph) * 16, px * 16:(px + pw) * 16]
            if not sub.any():
                continue
            code = CELL_BASE + bank.place(sub)
            sx = left + ((w - px - pw) if flip_x else px) * 16
            sy = top + ((h - py - ph) if flip_y else py) * 16
            colour = (min(s['col'], 8) & 15) | ((code >> 13) & 1) << 4 | ((code >> 14) & 1) << 5
            out.append(struct.pack('>BBBBhh', SIZE_CODE[(pw, ph)] << 5 | (code >> 8) & 0x1F, code & 0xFF, colour,
                                   (0x80 if flip_x else 0) | (0x40 if flip_y else 0), sx, -sy))
    return out


def source_frames(sp, bank, animations, number):
    """A Simpsons animation's frames (the first animation's when the character has no such number)"""
    if number >= len(animations):
        number = 0
    return [f for f in Sp.frames(sp, bank, animations[number]) if not f['end']]


def plan(choice, count, attacks, frames_of):
    """The Simpsons frame each of a turtle animation's 'count' frames shows, by the mapping's choice:
      N                    animation N: its strike frame on the turtle's frames with an attack box, the frames
                           before it spread over the ones before, those after it over the ones after; spread
                           evenly when the turtle's has no attack box or the animation marks no strike
      ('strike', N, S)     the same, with frame S as the strike
      ('cycle', N)         animation N's frames in turn, again and again
      ('seq', [(N, F)...]) frame F of animation N for each turtle frame, the last one repeated (F < 0: from the end)
      ('sink', [(N, F, R)...]) the same, showing only the top of the frame, down to the ground: the character in
                           a hole. R is how much of its height shows (None: all of it; 0: nothing)
    """
    if isinstance(choice, tuple) and choice[0] == 'sink':
        out = []
        for i in range(count):
            number, index, rows = choice[1][min(i, len(choice[1]) - 1)]
            source = frames_of(number)
            out.append(dict(source[max(-len(source), min(index, len(source) - 1))], rows=rows))
        return out
    if isinstance(choice, tuple) and choice[0] == 'seq':
        out = []
        for i in range(count):
            number, index = choice[1][min(i, len(choice[1]) - 1)]
            source = frames_of(number)
            out.append(source[max(-len(source), min(index, len(source) - 1))])
        return out
    if isinstance(choice, tuple) and choice[0] == 'cycle':
        source = frames_of(choice[1])
        return [source[i % len(source)] for i in range(count)]
    strike = None
    if isinstance(choice, tuple) and choice[0] == 'strike':
        choice, strike = choice[1], choice[2]
    source = frames_of(choice)
    last = len(source) - 1
    if strike is None:
        marked = [i for i, f in enumerate(source) if f['flip']]
        strike = marked[0] if marked else None
    if strike is None or not attacks:
        return [source[min(last, i * len(source) // count)] for i in range(count)]
    strike = min(strike, last)
    first, final = attacks[0], attacks[-1]
    out = []
    for i in range(count):
        if i < first:
            j = i * strike // first
        elif i <= final:
            j = strike
        else:
            after, room = last - strike, count - 1 - final
            j = strike + (-(-(i - final) * after // room) if after and room else 0)
        out.append(source[min(j, last)])
    return out


def others(p, frame, own_palette, raise_by):
    """The sprites of a turtle's frame that are not the turtle (another palette's), as they are: those listed
    before the turtle's first sprite (in front of it) and those after, raised by 'raise_by' pixels"""
    at, count = T.u32(p, frame + 2), p[frame + 1] + 1
    entries = [bytearray(p[at + 8 * i:at + 8 * i + 8]) for i in range(count)]
    mine = [i for i, e in enumerate(entries) if e[2] & 0x0F == own_palette]
    first = mine[0] if mine else count
    front, back = bytearray(), bytearray()
    for i, e in enumerate(entries):
        if e[2] & 0x0F == own_palette:
            continue
        struct.pack_into('>h', e, 6, struct.unpack_from('>h', e, 6)[0] + raise_by)
        (front if i < first else back).extend(e)
    return bytes(front), bytes(back)


def convert_sunk(cells, bank, sprs, part):
    """The top of a Simpsons frame ('part' of its height, 0 to 1) as TMNT sprite list entries, the cut on the
    ground: single cells cut from the frame as it shows; nothing shows as one empty cell"""
    out = []
    rows = 0
    if part > 0:
        pens, palettes, ox, oy = G.compose(cells, sprs)
        filled = np.flatnonzero(pens.any(axis=1))
        pens, palettes = pens[filled[0]:], palettes[filled[0]:]         # (from its first row with a pixel)
        rows = max(1, int(round(part * pens.shape[0])))
        pens, palettes = pens[:rows], palettes[:rows]
        for top in range(0, pens.shape[0], 16):
            for left in range(0, pens.shape[1], 16):
                cell = np.zeros((16, 16), dtype=np.uint8)
                part = pens[top:top + 16, left:left + 16]
                cell[:part.shape[0], :part.shape[1]] = part
                if not cell.any():
                    continue
                used = palettes[top:top + 16, left:left + 16][part != 0]
                code = CELL_BASE + bank.place(cell)
                colour = min(int(np.bincount(used).argmax()), 8) | ((code >> 13) & 1) << 4 | ((code >> 14) & 1) << 5
                out.append(struct.pack('>BBBBhh', (code >> 8) & 0x1F, code & 0xFF, colour, 0, left - ox, rows - top))
    if not out:
        code = CELL_BASE + bank.place(np.zeros((16, 16), dtype=np.uint8))
        out.append(struct.pack('>BBBBhh', (code >> 8) & 0x1F, code & 0xFF, ((code >> 13) & 1) << 4 | ((code >> 14) & 1) << 5, 0, 0, 0))
    return out


def walk_set(p, start, turtle):
    """A turtle's animation set: its pointer tables' places, and each slot's frames in the order it plays them.
    Returns (pointers, slots, runs): pointers = places of 32-bit addresses inside the set that point inside it,
    slots = {(routine, state): animation}, runs = {animation: [frame places]}, plus the set's end."""
    pointers, slots, runs = [], {}, {}
    routines = T.ptr_table(p, start)
    for r, table in enumerate(routines):
        pointers.append(start + 4 * r)
        following = min([x for x in routines if x > table] + [0x30000])
        for st, animation in enumerate(T.ptr_table(p, table, limit=following)):
            pointers.append(table + 4 * st)
            slots[(r, st)] = animation
    # the turtle's animations when its attack hits a thrown enemy: slots (6, 0-3), their table outside the set
    hits = T.u32(p, HIT_TABLES + 4 * turtle)
    for st in range(4):
        slots[(6, st)] = T.u32(p, hits + 4 * st)
    work = list(slots.values())
    end = start
    while work:
        a = work.pop()
        if a in runs:
            continue
        frames = []
        at = a
        first = True
        while True:
            time = p[at]
            if not first and time == 0:
                if p[at + 1] != 0:                      # goes on from another frame
                    pointers.append(at + 2)
                    work.append(T.u32(p, at + 2))
                    end = max(end, at + 6)
                else:
                    end = max(end, at + 2)
                break
            frames.append(at)
            length = 18 if T.s16(p, at + 8) >= 0 else 10
            end = max(end, at + length, T.u32(p, at + 2) + 8 * (p[at + 1] + 1))
            if first and time == 0:
                break
            first = False
            at += length
        runs[a] = frames
    return pointers, slots, runs, end


def main():
    tmnt_rom, simp_rom, simp_assets, out = sys.argv[1:5]
    p = T.load_prog(tmnt_rom)
    sp = Sp.load_prog(simp_rom)
    cells = G.Cells(simp_rom)
    bank = Bank()
    # a character's record: its set, the turtle's set's start and end, its portrait's sprite list and count
    # and its icon: the palette row and the code of a sprite of two cells across
    # then its combos and its walking speeds, as the turtle game's code reads a turtle's
    RECORD = 32
    blob = bytearray(RECORD * len(CHARACTERS))
    report = []
    for index, (name, simpsons_kind, turtle) in enumerate(CHARACTERS):
        start = SET_STARTS[turtle]
        pointers, slots, runs, end = walk_set(p, start, turtle)
        limit = SET_STARTS[turtle + 1] if turtle < 3 else end
        end = max(end, limit) if turtle < 3 else end
        base = DATA_BASE + len(blob)
        delta = base - start
        copy = bytearray(p[start:end])
        for place in pointers:
            target = T.u32(p, place)
            if not start <= target < end:
                raise SystemExit(f"{name}: a pointer at {place:06X} leaves the set ({target:06X})")
            struct.pack_into('>I', copy, place - start, target + delta)
        bank_s, table = Sp.anim_set(sp, simpsons_kind)
        animations = Sp.anim_table(sp, bank_s, table)
        # each turtle frame's Simpsons frame: by the slot that plays it, the first one to reach it
        chosen = {}
        order = sorted(slots)
        reach = {}
        for slot in order:
            pending = [slots[slot]]
            while pending:
                a = pending.pop()
                if a in reach:
                    continue
                reach[a] = slot
                frames = runs[a]
                last = frames[-1]
                length = 18 if T.s16(p, last + 8) >= 0 else 10
                marker = last + length
                if not (len(frames) == 1 and p[last] == 0) and p[marker] == 0 and p[marker + 1] != 0:
                    pending.append(T.u32(p, marker + 2))
        lists = {}
        tail = bytearray()
        stand = runs[slots[(0, 0)]][0]
        own_palette = p[T.u32(p, stand + 2) + 2] & 0x0F        # the turtle's own colours: its standing frame's
        for a, frames in sorted(runs.items()):
            slot = reach.get(a)
            choice = MAPPING.get(slot, 0)
            if isinstance(choice, dict):
                choice = choice.get(name, choice.get('*', 0))
            attacks = [i for i, frame in enumerate(frames) if T.s16(p, frame + 8) >= 0]
            picks = plan(choice, len(frames), attacks, lambda n: source_frames(sp, bank_s, animations, n))
            for i, frame in enumerate(frames):
                if a != slots.get(slot) and a in runs and frame in chosen:
                    continue
                f = picks[i]
                # what the turtle's frame shows besides the turtle (an enemy it holds or that holds it), kept
                front, back = others(p, frame, own_palette, HELD_RAISE.get(name, 0)) if slot in KEEP_OTHERS else (b'', b'')
                key = (f['sl'], f['n'], front, back, f.get('rows'))
                if key not in lists:
                    if f.get('rows') is not None:
                        entries = convert_sunk(cells, bank, Sp.sprites(sp, bank_s, f['sl'], f['n']), f['rows'])
                    else:
                        entries = convert_list(cells, bank, Sp.sprites(sp, bank_s, f['sl'], f['n']))
                    entries = [front[i:i + 8] for i in range(0, len(front), 8)] + entries \
                        + [back[i:i + 8] for i in range(0, len(back), 8)]
                    if not entries:              # nothing to show: one empty cell
                        entries = convert_sunk(cells, bank, [], 0)
                    lists[key] = (end - start + len(tail), len(entries))
                    tail += b''.join(entries)
                offset, count = lists[key]
                if count > 256:
                    raise SystemExit(f"{name}: a frame of {count} sprites")
                copy[frame - start + 1] = count - 1
                struct.pack_into('>I', copy, frame - start + 2, base + offset)
                chosen[frame] = True
        # the attacks that play as in the character's own game: every frame of the animation for as long as it
        # shows there, the attack box from its first strike frame on; the set's table of attacks points at them
        attacks_table = T.u32(p, start + 4 * 3)
        body_box = p[runs[slots[(3, 0)]][0] + 6:runs[slots[(3, 0)]][0] + 8]
        moves = [(move, number, box_x, box_half, None, False) for move, (number, box_x, box_half) in NATIVE_ATTACKS.items()]
        moves += [(move, number, box_x, box_half, strikes, True) for move, (number, box_x, box_half, strikes) in NATIVE_AIR.items()]
        for move, number, box_x, box_half, strikes, in_air in sorted(moves):
            source = source_frames(sp, bank_s, animations, number)
            marked = [i for i, f in enumerate(source) if f['flip']]
            strike = marked[0] if marked else len(source) - 1
            if strikes and name in strikes:
                strike = min(strikes[name], len(source) - 1)
            if in_air:                                   # up to its strike, which it holds until it lands
                source = [dict(f) for f in source[:strike + 1]]
                source[-1]['time'] = AIR_HOLD
            records = bytearray()
            for i, f in enumerate(source):
                key = (f['sl'], f['n'], b'', b'', None)
                if key not in lists:
                    entries = convert_list(cells, bank, Sp.sprites(sp, bank_s, f['sl'], f['n'])) or convert_sunk(cells, bank, [], 0)
                    lists[key] = (end - start + len(tail), len(entries))
                    tail += b''.join(entries)
                offset, count = lists[key]
                records += struct.pack('>BBI', max(1, f['time']), count - 1, base + offset) + body_box
                if i >= strike:
                    records += struct.pack('>hhhhh', ATTACK_DEPTH, box_x, AIR_HEIGHT_FROM if in_air else ATTACK_HEIGHT_FROM,
                                           box_half, AIR_HEIGHT if in_air else ATTACK_HEIGHT)
                else:
                    records += struct.pack('>h', -1)
            records += b'\0\0'                           # (the animation ends: the attack is over)
            if len(tail) & 1:
                tail += b'\0'
            struct.pack_into('>I', copy, attacks_table + 4 * move - start, base + (end - start) + len(tail))
            tail += records
        if len(tail) & 1:
            tail += b'\0'
        struct.pack_into('>III', blob, RECORD * index, base, start, end)
        blob += copy + tail
        struct.pack_into('>I', blob, RECORD * index + 24, DATA_BASE + len(blob))
        blob += bytes(step for combo in COMBOS for step in combo)
        struct.pack_into('>I', blob, RECORD * index + 28, DATA_BASE + len(blob))
        blob += struct.pack('>4H', *WALK_SPEEDS)
        # the portrait: the big face of the character's portrait set (PORTRAIT_KIND + its kind), its point
        # at the middle of its bottom edge
        bank_p, table_p = Sp.anim_set(sp, PORTRAIT_KIND + simpsons_kind)
        face = [f for f in Sp.frames(sp, bank_p, Sp.anim_table(sp, bank_p, table_p)[PORTRAIT_ANIMATION]) if not f['end']][0]
        entries = convert_list(cells, bank, Sp.sprites(sp, bank_p, face['sl'], face['n']))
        struct.pack_into('>II', blob, RECORD * index + 12, DATA_BASE + len(blob), len(entries))
        blob += b''.join(entries)
        # the icon for the player's box: 32 by 16 pixels across the eyes of the portrait set's small head
        small = [f for f in Sp.frames(sp, bank_p, Sp.anim_table(sp, bank_p, table_p)[ICON_ANIMATION]) if not f['end']][0]
        pens, rows_used, _, _ = G.compose(cells, Sp.sprites(sp, bank_p, small['sl'], small['n']))
        eyes = np.flatnonzero((pens == ICON_EYE_PEN).any(axis=1))
        middle = int(eyes.mean()) if len(eyes) else pens.shape[0] // 2
        top = max(0, min(pens.shape[0] - 16, middle - 7))
        icon = np.zeros((16, 32), dtype=np.uint8)
        strip = pens[top:top + 16, :32]
        icon[:strip.shape[0], :strip.shape[1]] = strip
        row = int(np.bincount(rows_used[pens != 0]).argmax()) if (pens != 0).any() else 0
        struct.pack_into('>I', blob, RECORD * index + 20, min(row, 8) << 16 | (CELL_BASE + bank.place(icon)))
        if len(blob) & 1:
            blob += b'\0'
        report.append(f"{name}: set {base:06X}, {len(runs)} animations, {len(lists)} sprite lists, "
                      f"cells so far {bank.next}")
    rows = G.palette_rows(simp_assets)
    palette = bytearray()
    for row in rows:
        for r, g, b in row:
            palette += struct.pack('>H', (r >> 3) | (g >> 3) << 5 | (b >> 3) << 10)
    # a row of greys after them, the first row's colours without their hue: a defeated player's icon
    for r, g, b in rows[0]:
        grey = int((0.30 * r + 0.59 * g + 0.11 * b) * 0.8) >> 3
        palette += struct.pack('>H', grey | grey << 5 | grey << 10)
    palette += bytes(16 * 16 * 2 - len(palette))          # the rows left are black: a picture's silhouette
    os.makedirs(out, exist_ok=True)
    # the voices, from the samples the Simpsons extractor wrote: a count, a record a sample (offset, length, rate),
    # then the samples, 8 bits unsigned
    import wave
    voices = []
    for name, simpsons_kind, turtle in CHARACTERS:
        for first in VOICE_SAMPLES:
            with wave.open(os.path.join(simp_assets, 'sounds', 'sample_%03d.wav' % (first + simpsons_kind))) as w:
                if w.getsampwidth() != 1 or w.getnchannels() != 1:
                    raise SystemExit('a voice is not 8 bits mono')
                voices.append((w.getframerate(), w.readframes(w.getnframes())))
    sounds = bytearray(struct.pack('>I', len(voices)))
    offset = 4 + 12 * len(voices)
    for rate, data in voices:
        sounds += struct.pack('>III', offset, len(data), rate)
        offset += len(data)
    for rate, data in voices:
        sounds += data
    open(os.path.join(out, 'sounds.bin'), 'wb').write(sounds)
    open(os.path.join(out, 'sprites.bin'), 'wb').write(bank.data[:bank.next * 128])
    open(os.path.join(out, 'palette.bin'), 'wb').write(palette)
    open(os.path.join(out, 'data.bin'), 'wb').write(blob)
    print('\n'.join(report))
    print(f"data.bin {len(blob)} bytes, sprites.bin {bank.next} cells, palette.bin {len(rows)} rows")


if __name__ == '__main__':
    main()
