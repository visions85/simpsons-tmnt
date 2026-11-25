#!/usr/bin/env python3
"""The other game's players' panels at the top of the screen (its HUD), for the turtle game's runtime to draw in a
player's box when that player's character is one of the other game's (runtime/src/mod_hud.c). From the player's
own ROM set; what its program draws there, read from it running:

  A panel is 9 cells of 8 pixels across and 4 down, in the fixed layer, a seat's every 9 cells, as the turtle game's
  boxes are (its fourth from the top of the screen). A cell's tile is its code byte with the attribute's low 6 bits
  as its high bits; its colour is the attribute's top 2 bits, a seat's own colour row of four (the fixed layer's
  colours, the palette's rows 32 to 35 there).
  In play: a portrait of the character (3 by 3, at the left, from the top), the score's digits (the top row, the
  right of it, colour row 0), the life gauge (4 cells across, 2 down, under the score: a cell is 10 of the 40 life,
  in 8 steps; colour row 3), the lives (two big digits at the right, under the score), the panel's foot (its lowest
  row).
  Not in play: the panel's tab (3 cells at the top left), INSERT COIN, PRESS START, CONTINUE (and its count in big
  digits) or GAME OVER across its middle, and its empty foot.
  The pictures, in the program's order: 0 the foot in play, 1 the tab, 2 CONTINUE, 3 INSERT COIN, 4 GAME OVER,
  5 PRESS START, 6 to 9 the portraits of Marge, Homer, Bart and Lisa, 10 the empty foot.

hud.bin (big endian): 'HUD1'; 4 colour rows of 16 colours, 3 bytes each (red, green, blue); how many tiles (16 bits),
then the tiles, 64 bytes each, a pen a pixel; 11 pictures, each: its column and row in the panel, its width and
height, then a tile's number (16 bits) a cell; the gauge's 9 steps, each its upper and lower tile; the 11 big
digits (0 to 9, then the blank one before a single digit), each its upper and lower tile; the small digits 0 to 9;
the gauge's colour's steps: how many, the frames less one each is shown, then each row's, 3 bytes each (it goes
through them and back, the first and the last shown twice as long); then 'FNT1' and the game's font for the
characters 20 to 7F, a tile's number (16 bits) each, FFFF for none: its printer's (src/video/text.c, print_text), the
character less 30 a tile of the fixed layer, so 0 to 9 and A to Z its tiles 00 to 2A, with its blank (10) for a space
and its apostrophe, which it writes A5 (tile 75: its title cards' MOE'S).
"""
import os, struct, sys
import numpy as np
import simpprog as Sp
import simpstage

PICTURES = 0x41316                      # 11 addresses of pictures: places, sizes, colours and codes (bank 0x40000 - 0x6000)
PICTURE_BANK = 0x40000 - 0x6000
GAUGE_STEPS = 0x412FC                   # the gauge's tile for each of its 9 steps, empty to full: upper, lower
BIG_DIGITS = 0x4174E                    # 11 of 4 bytes: the tiles' high bits, the upper tile, the lower, nothing
PALETTE = (0x2D, 0x6F00)                # the fixed layer's 4 colour rows
EFFECTS = 0x5C000                       # the palette's effects: while a stage is played, the gauge's colour (each
GAUGE_EFFECT, GAUGE_STEP = 7, 2         # row's 5th) goes through its seat's effect's steps, 7 to 10, and back; its
#                                         third step is the colour kept in the rows here
FIRST_COLUMN, FIRST_ROW = 14, 2         # the first panel's place in the fixed layer
# the font: each character's tile (its printer's, the character less 30), for those the game's texts have
# (and '@' its copyright sign, the texts' 5B: the console's title, "@ KONAMI 1991")
FONT = {**{chr(c): c - 0x30 for c in range(0x30, 0x5B)}, ' ': 0x10, "'": 0xA5 - 0x30, '@': 0x5B - 0x30,
        '.': 0x0B, '_': 0x0D, '&': 0x0F,       # (... and its staff roll's: its texts' ';', '=' and '?')
        # (... and its maker's logo after it, the tiles 41 to 4D, 50 to 5D, 60 and 61: 'a' to '}')
        **{chr(0x61 + number): tile for number, tile in enumerate(list(range(0x41, 0x4E)) + list(range(0x50, 0x5E)) + [0x60, 0x61])}}
# its big font (print_big_text: four tiles a character, 4 times the character less 30 on, in the fixed layer's tiles
# from 200), for the staff roll's names: 'FNT2', four tiles' numbers a character
BIG_FONT = {**{chr(c): c - 0x30 for c in range(0x30, 0x5B) if chr(c) not in ':;<=>?@'}, ' ': 0x10, '.': 0x0B, '_': 0x0D, '&': 0x0F}


# GAME OVER across the screen (players/gauges.c, game_over_draw): the picture at 0416F4 (its width and height, its
# colour, its tiles) put at the fixed layer's 2394 (column 14, row 0E), and palette effect 0B, which takes its colour
# (the fixed layer's palette 3's 5) through four steps of 5 frames and back
GAME_OVER_PICTURE, GAME_OVER_PLACE = 0x416F4, 0x2394
GAME_OVER_PEN, GAME_OVER_FRAMES, GAME_OVER_PULSE = 5, 5, (0x7FFF, 0x7C1F, 0x5C17, 0x380E)


def game_over(prog):
    width, height, colour = prog[GAME_OVER_PICTURE], prog[GAME_OVER_PICTURE + 1], prog[GAME_OVER_PICTURE + 2]
    codes = [(colour & 0x3F) << 8 | prog[GAME_OVER_PICTURE + 3 + i] for i in range(width * height)]
    return GAME_OVER_PLACE & 63, (GAME_OVER_PLACE & 0x7FF) >> 6, width, height, codes, colour >> 6


def pictures(prog):
    """the 11 pictures, each as one rectangle: a picture's parts (PRESS START is two) put together, the cells between
    them, if any, the fixed layer's blank (0x10)"""
    out = []
    for number in range(11):
        at = PICTURE_BANK + Sp.r16(prog, PICTURES + 2 * number)
        parts = []
        while True:
            place, width, height, colour = Sp.r16(prog, at), prog[at + 2], prog[at + 3], prog[at + 4]
            parts.append(((place & 63) - FIRST_COLUMN, ((place & 0x7FF) >> 6) - FIRST_ROW, width, height,
                          [(colour & 0x3F) << 8 | prog[at + 5 + i] for i in range(width * height)]))
            at += 5 + width * height
            if prog[at]:            # (the end of the picture)
                break
            at += 1
        left, top = min(part[0] for part in parts), min(part[1] for part in parts)
        right, bottom = max(part[0] + part[2] for part in parts), max(part[1] + part[3] for part in parts)
        grid = [0x10] * ((right - left) * (bottom - top))
        for column, row, width, height, codes in parts:
            for i, code in enumerate(codes):
                grid[(row - top + i // width) * (right - left) + column - left + i % width] = code
        out.append((left, top, right - left, bottom - top, grid))
    return out


def gauge_effects(prog):
    """each seat's effect on its gauge's colour: its delay (frames less one a step) and its steps' colours, up to
    its first command (one colour a step: the effects on these rows change one colour)"""
    out = []
    for row in range(4):
        at = EFFECTS - 0x6000 + Sp.r16(prog, EFFECTS + 2 * (GAUGE_EFFECT + row))
        extra, delay, step, colours = prog[at + 2], prog[at + 3], at + 4, []
        while not prog[step] & 0x80 and len(colours) < 16:
            colours.append(Sp.r16(prog, step + 2))
            step += 4 * (extra + 1)
        out.append((delay, colours))
    return out


def palette(prog):
    raw = prog[Sp.place(*PALETTE):Sp.place(*PALETTE) + 128]
    words = [raw[2 * i] << 8 | raw[2 * i + 1] for i in range(64)]
    for row, (delay, colours) in enumerate(gauge_effects(prog)):
        words[16 * row + 5] = colours[GAUGE_STEP]
    return [simpstage.rgb(word) for word in words]


def hud_block(rom_dir):
    prog = Sp.load_prog(rom_dir)
    tiles = simpstage.tile_graphics(rom_dir)
    pics = pictures(prog)
    steps = [(prog[GAUGE_STEPS + 2 * i], prog[GAUGE_STEPS + 2 * i + 1]) for i in range(9)]
    big = [(prog[BIG_DIGITS + 4 * i] << 8 | prog[BIG_DIGITS + 4 * i + 1], prog[BIG_DIGITS + 4 * i] << 8 | prog[BIG_DIGITS + 4 * i + 2])
           for i in range(11)]
    small = list(range(10))
    over = game_over(prog)
    used = sorted({code for pic in pics for code in pic[4]} | {code for pair in steps + big for code in pair} | set(small) | set(over[4])
                  | set(FONT.values()) | {0x200 + 4 * code + part for code in BIG_FONT.values() for part in range(4)})
    index = {code: number for number, code in enumerate(used)}
    out = bytearray(b'HUD1')
    for colour in palette(prog):
        out += bytes(int(part) for part in colour)
    out += struct.pack('>H', len(used))
    for code in used:
        out += tiles[code].astype(np.uint8).tobytes()
    for column, row, width, height, codes in pics:
        out += bytes((column & 0xFF, row & 0xFF, width, height)) + b''.join(struct.pack('>H', index[code]) for code in codes)
    for pair in steps + big:
        out += struct.pack('>HH', index[pair[0]], index[pair[1]])
    out += b''.join(struct.pack('>H', index[code]) for code in small)
    effects = gauge_effects(prog)
    assert len({(delay, len(colours)) for delay, colours in effects}) == 1
    out += bytes((len(effects[0][1]), effects[0][0]))
    for delay, colours in effects:
        out += b''.join(bytes(int(part) for part in simpstage.rgb(colour)) for colour in colours)
    out += b'FNT1' + b''.join(struct.pack('>H', index[FONT[chr(c)]] if chr(c) in FONT else 0xFFFF) for c in range(0x20, 0x80))
    out += b'FNT2' + b''.join(struct.pack('>H', index[0x200 + 4 * BIG_FONT[chr(c)] + part] if chr(c) in BIG_FONT else 0xFFFF)
                              for c in range(0x20, 0x80) for part in range(4))
    # 'GOV1': the game's GAME OVER (game_over_draw's picture: its column and row in the fixed layer, its width and
    # height, its colour row, a tile a cell), and its colour's pulse (palette effect 0B: the row's pen, the frames a
    # step, how many steps, each red, green, blue; through them and back)
    out += b'GOV1' + bytes(over[:4]) + bytes((over[5],)) + b''.join(struct.pack('>H', index[code]) for code in over[4])
    out += bytes((GAME_OVER_PEN, GAME_OVER_FRAMES, len(GAME_OVER_PULSE)))
    for word in GAME_OVER_PULSE:
        out += bytes(int(part) for part in simpstage.rgb(word))
    return bytes(out)


def main():
    rom_dir, out_dir = sys.argv[1], sys.argv[2]
    data = hud_block(rom_dir)
    with open(os.path.join(out_dir, 'hud.bin'), 'wb') as file:
        file.write(data)
    print(f"hud.bin {len(data)} bytes")


if __name__ == '__main__':
    main()
