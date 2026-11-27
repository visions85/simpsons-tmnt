#!/usr/bin/env python3
"""The Simpsons (Konami 1991), stage 1 (Downtown Springfield): its two scrolling tile layers decoded
from the ROM set as full tile maps, with the tile graphics and the palette they use.

How the game does it (simpsons-decomp: src/video/background_maps.c, src/stages/stage_1.c, runtime/src/video.c):

  stage_1_begin sets map_scene = 0x82, map_area = 0, the K053251's colour bases register 10 to 0x2C and
  asks for palette set 0x81 (all 4 of its loads: request 0x0F81).

  layer_maps (07EC9D) -> one 18-byte record a layer (A, B): the layer's place in the tile RAM (A 2800,
  B 3000: the code byte; the attribute byte is 0x2000 below), the RAM addresses of its scroll and the two
  lists of its maps by scene (scenes 00-7F, scenes 80-FF).
  maps list[scene & 0x7F] -> areas of 4 bytes (address, bank, spare); area 0 -> a table of one address a
  strip (a strip is 256 pixels wide: the high byte of the scroll x picks it), each strip 8 rows of 8
  16-bit words, a word's low 10 bits a block number.
  block_scenes_a/b_high[scene & 0x7F] -> area -> the layer's blocks, 18 bytes each: the attribute byte of
  its 16 tiles, its floor pattern, then 4 rows of 4 tile code bytes. A block is 32 x 32 pixels.

  The K052109 (video.c read_tile, simpsons.cpp's tile callback): with the tile banks of layer_modes
  (banks 0,1,2,3) and the registers as stage 1 has them (1C00 = 0, 1E80 = 0)
      tile code   = code byte | (attribute & 0x3F) << 8      (index of a 32-byte tile of the tile ROMs)
      palette row = layer's colour base + (attribute >> 6)   (row r = the palette's colours 16r..16r+15)
      flips       = none (flip x is never set by this board's callback; flip y needs bit 2 of 1E80)
  Pen 0 of a tile is not drawn on either layer.

Run as a program: writes stage1_layer_a.png, stage1_layer_b.png and stage1_both.png beside this file (or
in the folder given with --out) and prints the sizes.  --check DIR F1 F2 ... compares with the headless
original's dumps (DIR/F_tile_ram.bin, DIR/F_work_ram.bin).
"""
import os
import struct
import sys
import zlib

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simpprog as Sp  # noqa: E402  (load_prog, place, r16)

DEFAULT_ROMS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tmnt-port', 'games', 'simpsons-decomp', 'rom', 'x')

# stage_1_begin (src/stages/stage_1.c)
MAP_SCENE = 0x82
MAP_AREA = 0
PALETTE_REQUEST = 0x0F81            # loads (bits 0-3) and set
COLOUR_BASES_A_B = 0x2C             # K053251 register 10 while the stage plays
# each stage's: its map scene and area, its palette request and the colour bases it plays with (its stage_N_begin;
# stage 2's, Krustyland's, in src/stages/stage_2.c)
STAGES = {1: {'map_scene': 0x82, 'map_area': 0, 'palette_request': 0x0F81, 'colour_bases': 0x2C},
          2: {'map_scene': 0x84, 'map_area': 0, 'palette_request': 0x0F83, 'colour_bases': 0x2C},
          # stage 3's first part, the forest (src/stages/stage_3.c, stage_3_forest_begin: map scene 86, whose maps and
          # blocks are scene 85's, palette set 85; it plays with the bases 2C, 36 only while its map is drawn)
          3: {'map_scene': 0x86, 'map_area': 0, 'palette_request': 0x0F85, 'colour_bases': 0x2C},
          # its second part, the cemetery (stage_3_cemetery_begin: map scene 87, palette set 86 and request 0880)
          4: {'map_scene': 0x87, 'map_area': 0, 'palette_request': 0x0F86, 'colour_bases': 0x2C},
          # stage 4, Moe's Tavern (src/stages/stage_4.c, stage_4_begin: map scene 88 on both layers, palette request
          # 0E87; it plays with the bases 2C, 36 only while its map is drawn)
          5: {'map_scene': 0x88, 'map_area': 0, 'palette_request': 0x0E87, 'colour_bases': 0x2C},
          # stage 5, Springfield Butte (src/stages/stage_5.c, stage_5_begin: map scene 89 on both layers, its floor map
          # from layer A, palette request 0F88; it plays with the bases 2C)
          6: {'map_scene': 0x89, 'map_area': 0, 'palette_request': 0x0F88, 'colour_bases': 0x2C},
          7: {'map_scene': 0x8A, 'map_area': 0, 'palette_request': 0x0F8B, 'colour_bases': 0x2C},
          # stage 7, Channel 6 (src/stages/stage_7.c, stage_7_begin: map scene 8C, its floor map from layer B, palette
          # request 0F8D; it plays with the bases 2C)
          8: {'map_scene': 0x8C, 'map_area': 0, 'palette_request': 0x0F8D, 'colour_bases': 0x2C},
          # stage 8, the Springfield Nuclear Power Plant (src/stages/stage_8.c, stage_8_begin: map scene 8D's area 1
          # on both layers, its floor map from layer B, palette request 0F8E, with 0880 and 0892 for its sprites; it
          # plays with the bases 2C)
          9: {'map_scene': 0x8D, 'map_area': 1, 'palette_request': 0x0F8E, 'colour_bases': 0x2C},
          # (its entrance scene, stage_8_start: the plant's yard, its map scene's area 0, layer A the yard and layer B the
          #  helicopter that comes down, in set 91's colours, 0E91)
          'plant_yard': {'map_scene': 0x8D, 'map_area': 0, 'palette_request': 0x0E91, 'colour_bases': 0x2C},
          'plant_end': {'map_scene': 0x8D, 'map_area': 2, 'palette_request': 0x0E8F, 'colour_bases': 0x2C},
          'ending': {'map_scene': 0x8E, 'map_area': 0, 'palette_request': 0x0F90, 'colour_bases': 0x2C},
          # (Springfield Butte's end scene, stage_5_end: its map scene's area 1, with its own tile banks, and set 89's
          #  colours, 0E89, as Krustyland's cliff scene's)
          'butte_end': {'map_scene': 0x89, 'map_area': 1, 'palette_request': 0x0E89, 'colour_bases': 0x2C},
          # (Channel 6's end scene, stage_7_end: its map scene's area 1, layer B alone, the power plant from afar, in
          #  set 8C's colours, 0C8C)
          'channel6_end': {'map_scene': 0x8C, 'map_area': 1, 'palette_request': 0x0C8C, 'colour_bases': 0x2C},
          # the bonus stages' (src/stages/bonus_1.c, bonus_2.c: their map scenes 83 and 8B, palette request 0F82), and
          # the scene after the second (scenes/stage_ends.c, post_bonus_2_scene: 8B's area 2, request 0E8C)
          'bonus_1': {'map_scene': 0x83, 'map_area': 0, 'palette_request': 0x0F82, 'colour_bases': 0x2C},
          'bonus_2': {'map_scene': 0x8B, 'map_area': 0, 'palette_request': 0x0F82, 'colour_bases': 0x2C},
          'bonus_1_contest': {'map_scene': 0x83, 'map_area': 1, 'palette_request': 0x0F82, 'colour_bases': 0x2C},
          'bonus_2_contest': {'map_scene': 0x8B, 'map_area': 1, 'palette_request': 0x0F82, 'colour_bases': 0x2C},
          'bonus_car': {'map_scene': 0x8B, 'map_area': 2, 'palette_request': 0x0E8C, 'colour_bases': 0x2C}}
# src/system/boot.c: the K053251's priorities of the fixed layer, A and B (nothing in stage 1 changes them)
PRIORITY_FIXED, PRIORITY_A, PRIORITY_B = 0x04, 0x28, 0x18

# the fixed program's tables (src/ram.h; a program address 07xxxx is the CPU's xxxx)
LAYER_MAPS = 0x7EC9D
BLOCK_SCENES_A_HIGH = 0x7ED29
BLOCK_SCENES_B_HIGH = 0x7EDBB
LAYER_MODES_HIGH = 0x7EF63
# (... and those of the scenes under 80: the title's, 00)
BLOCK_SCENES_A, BLOCK_SCENES_B, LAYER_MODES = 0x7ECC9, 0x7ECE9, 0x7EF55
PALETTE_SETS = 0x7E9CB
PALETTE_SETS_HIGH = 0x7EAEB
PALETTE_BANK = 0x2D

# RAM (src/ram.h) and the K052109's registers in its RAM (runtime/src/video.c), for the check
RAM_MAP_SCENE, RAM_MAP_AREA = 0x4875, 0x4876
SCROLL_DX = -90                     # k052109.cpp: set_scrolldx of layers A and B
SCREEN_WIDTH, SCREEN_HEIGHT = 320, 224      # the runtime's frame (simpsons.cpp: columns 0-319, lines 16-239)
SCREEN_TOP = 16
DRAW_AHEAD_X = 0x160                # the layers' x offset while the camera goes right (new columns' place)


def _fixed(cpu):
    return 0x70000 + cpu


def _area(prog, scene_list, scene, area):
    """A scene's area record (address, bank) -> its place in the program."""
    record = _fixed(Sp.r16(prog, scene_list + 2 * (scene & 0x7F))) + 4 * area
    return Sp.place(prog[record + 2], Sp.r16(prog, record)), prog[record + 2]


def _layer_record(prog, layer):
    """layer_maps' record of layer 0 (A) or 1 (B), in the ROM's order."""
    at = _fixed(Sp.r16(prog, LAYER_MAPS + 2 * layer))
    names = ('tiles', 'scroll_x', 'scroll_y', 'maps', 'last_scroll_y', 'offset_x', 'offset_y', 'offset_y2', 'maps_high')
    return {name: Sp.r16(prog, at + 2 * index) for index, name in enumerate(names)}


def tile_banks(prog, stage=1):
    """The K052109's four tile ROM banks for a stage's scene (set_area_tile_banks)."""
    settings = STAGES[stage]
    modes = LAYER_MODES_HIGH if settings['map_scene'] & 0x80 else LAYER_MODES
    mode = _fixed(Sp.r16(prog, modes + 2 * (settings['map_scene'] & 0x7F))) + 2 * settings['map_area']
    banks_01, banks_23 = prog[mode], prog[mode + 1]
    return [banks_01 & 15, banks_01 >> 4, banks_23 & 15, banks_23 >> 4]


def colour_bases(stage=1):
    """The palette row each layer's colour 0 is: (A, B)  (video.c draw: register 10's two 3-bit fields x 16)."""
    bases = STAGES[stage]['colour_bases']
    return 16 * (bases & 7), 16 * ((bases >> 3) & 7)


def decode_layer(prog, layer, stage=1, area=None):
    """One layer (0 = A, 1 = B) of a stage as a dict (see decode_stage1); or of another area of its map scene, drawn
    with the stage's own tile banks and colours (as that game's draw_layer_columns draws one over it: Krustyland's
    area 1, its stage broken open after its boss)"""
    settings = STAGES[stage]
    area = settings['map_area'] if area is None else area
    record = _layer_record(prog, layer)
    high = settings['map_scene'] & 0x80
    table, bank = _area(prog, _fixed(record['maps_high' if high else 'maps']), settings['map_scene'], area)
    blocks, _ = _area(prog, ((BLOCK_SCENES_A_HIGH, BLOCK_SCENES_B_HIGH) if high else (BLOCK_SCENES_A, BLOCK_SCENES_B))[layer],
                      settings['map_scene'], area)
    banks = tile_banks(prog, stage)
    base = colour_bases(stage)[layer]

    # the strips' addresses run up to the first strip's own place
    first = Sp.place(bank, Sp.r16(prog, table))
    strips = [Sp.place(bank, Sp.r16(prog, table + 2 * index)) for index in range((first - table) // 2)]
    rows = (strips[1] - strips[0]) // 16 if len(strips) > 1 and strips[1] > strips[0] else 8      # 8: 256 pixels, the
    #                                                                      tile RAM's height (an area's strips may share one)
    width, height = len(strips) * 32, rows * 4

    block = np.zeros((rows, len(strips) * 8), dtype=np.uint16)
    code_byte = np.zeros((height, width), dtype=np.uint8)
    attr = np.zeros((height, width), dtype=np.uint8)
    floor = np.zeros((rows, len(strips) * 8), dtype=np.uint8)
    for strip, at in enumerate(strips):
        for by in range(rows):
            for bx in range(8):
                number = Sp.r16(prog, at + 16 * by + 2 * bx) & 0x3FF
                data = blocks + 18 * number
                block[by, strip * 8 + bx] = number
                floor[by, strip * 8 + bx] = prog[data + 1]
                y, x = by * 4, strip * 32 + bx * 4
                attr[y:y + 4, x:x + 4] = prog[data]
                code_byte[y:y + 4, x:x + 4] = np.frombuffer(prog[data + 2:data + 18], dtype=np.uint8).reshape(4, 4)

    # read_tile: the attribute's bits 2-3 pick a bank register; the bank's low 2 bits take their place
    # (register 1C00 bit 6 clear) and its high 2 bits go above (0 for stage 1's banks 0-3)
    bank_of = np.array(banks, dtype=np.uint16)[(attr >> 2) & 3]
    colour = (attr & 0xF3) | ((bank_of & 3) << 2).astype(np.uint8)
    code = code_byte.astype(np.uint16) | ((colour & 0x3F).astype(np.uint16) << 8) | ((bank_of >> 2) << 14)
    palette_row = (base + (colour >> 6)).astype(np.uint8)
    return {
        'name': 'AB'[layer],
        'width': width, 'height': height,                   # in 8 x 8 cells
        'code': code,                                       # [y][x] index into tile_graphics()
        'palette_row': palette_row,                         # [y][x] row of 16 colours of the palette
        'flip_x': np.zeros((height, width), dtype=bool),    # never
        'flip_y': np.zeros((height, width), dtype=bool),    # never while register 1E80 is 0, as it is
        'attr': attr,                                       # [y][x] the tile RAM's attribute byte
        'code_byte': code_byte,                             # [y][x] the tile RAM's code byte
        'block': block,                                     # [y // 4][x // 4] the map's block number
        'floor_pattern': floor,                             # [y // 4][x // 4] the block's floor pattern (byte 1)
        'colour_base': base,
        'tile_ram': record['tiles'],                        # the code bytes' place; attributes 0x2000 below
        'scroll_x_ram': record['scroll_x'], 'scroll_y_ram': record['scroll_y'],
        'priority': (PRIORITY_A, PRIORITY_B)[layer],        # K053251: the bigger number is further back
    }


def decode_stage1(rom_dir=DEFAULT_ROMS):
    """{'a': layer, 'b': layer}: stage 1's two scrolling layers over the whole map. A layer is a dict:
    width, height (cells of 8 x 8), and numpy arrays indexed [y][x] of shape (height, width): code (uint16,
    a tile of tile_graphics), palette_row (uint8, colours 16 * row .. 16 * row + 15 of the palette),
    flip_x, flip_y (bool, all False), attr and code_byte (the two tile RAM bytes); block and floor_pattern
    are [y // 4][x // 4]; colour_base, tile_ram, scroll_x_ram, scroll_y_ram, priority are numbers."""
    return decode_stage(rom_dir, 1)


def decode_stage(rom_dir=DEFAULT_ROMS, stage=1):
    """{'a': layer, 'b': layer}: a stage's two scrolling layers (STAGES), as decode_stage1's."""
    prog = Sp.load_prog(rom_dir)
    return {'a': decode_layer(prog, 0, stage), 'b': decode_layer(prog, 1, stage)}


def tile_graphics(rom_dir=DEFAULT_ROMS):
    """The tile ROMs as the runtime decodes them: uint8 array (32768, 8, 8) of pens 0-15, [tile][y][x].
    (072-b07.18h and 072-b06.16h a 16-bit word each in turn; a tile is 32 bytes, 4 a row, one a bit plane,
    bit 7 the leftmost pixel, the first byte the pen's bit 0.)"""
    chips = [np.frombuffer(open(os.path.join(rom_dir, name), 'rb').read(), dtype=np.uint8).reshape(-1, 2)
             for name in ('072-b07.18h', '072-b06.16h')]
    rom = np.zeros((len(chips[0]) * 2, 2), dtype=np.uint8)
    rom[0::2], rom[1::2] = chips
    bits = np.unpackbits(rom.reshape(-1, 8, 4), axis=-1).reshape(-1, 8, 4, 8)
    return (bits[:, :, 0] | bits[:, :, 1] << 1 | bits[:, :, 2] << 2 | bits[:, :, 3] << 3).astype(np.uint8)


def rgb(raw):
    """A palette RAM word (xBBBBBGGGGGRRRRR) as the runtime's (r, g, b)."""
    def five(value):
        value &= 31
        return value << 3 | value >> 2
    return five(raw), five(raw >> 5), five(raw >> 10)


def stage_palette(rom_dir=DEFAULT_ROMS, stage=1, request=None):
    """What stage 1's palette request loads: {row: [16 x (r, g, b)]} for every palette row it fills (rows
    64-67 are layer A's, 80-83 layer B's; 32-35 and 9-15 are the other loads of the set); or another request's
    (Krustyland's cliff scene's, 0E89: set 89's loads 1 to 3)"""
    prog = Sp.load_prog(rom_dir)
    request = STAGES[stage]['palette_request'] if request is None else request
    loads, number = request >> 8, request & 0xFF
    table = PALETTE_SETS_HIGH if number & 0x80 else PALETTE_SETS
    load = _fixed(Sp.r16(prog, table + 2 * (number & 0x7F)))
    rows = {}
    for bit in range(4):
        if loads >> bit & 1:
            source, destination, count = Sp.r16(prog, load), Sp.r16(prog, load + 2), prog[load + 4]
            at = Sp.place(PALETTE_BANK, source)
            for index in range(count):
                rows[destination // 32 + index] = [rgb(Sp.r16(prog, at + 32 * index + 2 * pen)) for pen in range(16)]
        load += 5
    return rows


def stage1_graphics(rom_dir=DEFAULT_ROMS):
    """stage_graphics of stage 1."""
    return stage_graphics(rom_dir, 1)


def stage_graphics(rom_dir=DEFAULT_ROMS, stage=1):
    """{'tiles': tile_graphics(), 'palette': uint8 array (2048, 3) of the board's colours as RGB with the
    rows stage 1's request loads filled in (the rest 0), 'rows': stage_palette(), 'layer_rows': {'a': [64,
    65, 66, 67], 'b': [80, 81, 82, 83]}, 'transparent_pen': 0}."""
    rows = stage_palette(rom_dir, stage)
    palette = np.zeros((2048, 3), dtype=np.uint8)
    for row, colours in rows.items():
        palette[16 * row:16 * row + 16] = colours
    bases = colour_bases(stage)
    return {'tiles': tile_graphics(rom_dir), 'palette': palette, 'rows': rows,
            'layer_rows': {'a': list(range(bases[0], bases[0] + 4)), 'b': list(range(bases[1], bases[1] + 4))},
            'transparent_pen': 0}


def layer_pens(layer, tiles):
    """A layer drawn whole: (pens, colours) arrays of (height * 8, width * 8): the pen 0-15 and the palette
    colour 16 * row + pen."""
    cells = tiles[layer['code']]                            # (h, w, 8, 8)
    h, w = layer['height'], layer['width']
    pens = cells.transpose(0, 2, 1, 3).reshape(h * 8, w * 8)
    rows = np.repeat(np.repeat(layer['palette_row'].astype(np.uint16), 8, axis=0), 8, axis=1)
    return pens, rows * 16 + pens


def write_png(path, rgba):
    height, width = rgba.shape[:2]
    raw = np.zeros((height, 1 + width * 4), dtype=np.uint8)
    raw[:, 1:] = rgba.reshape(height, width * 4)

    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)
    with open(path, 'wb') as out:
        out.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0))
                  + chunk(b'IDAT', zlib.compress(raw.tobytes(), 6)) + chunk(b'IEND', b''))


def render(rom_dir, out_dir):
    layers, graphics = decode_stage1(rom_dir), stage1_graphics(rom_dir)
    both = None
    for key in ('a', 'b'):                                  # A is the back layer, B the front one
        layer = layers[key]
        pens, colours = layer_pens(layer, graphics['tiles'])
        rgba = np.zeros(pens.shape + (4,), dtype=np.uint8)
        rgba[..., :3] = graphics['palette'][colours]
        rgba[..., 3] = np.where(pens != 0, 255, 0)
        write_png(os.path.join(out_dir, 'stage1_layer_%s.png' % key), rgba)
        if both is None:
            both = np.zeros_like(rgba)
            both[..., 3] = 255                              # the background colour: black while the stage plays
        both[pens != 0] = rgba[pens != 0]
        print('layer %s: %d x %d cells = %d x %d pixels; palette rows %s; tile RAM %04X; priority %02X; %d tiles used'
              % (layer['name'], layer['width'], layer['height'], layer['width'] * 8, layer['height'] * 8,
                 sorted(set(layer['palette_row'].ravel().tolist())), layer['tile_ram'], layer['priority'],
                 len(set(layer['code'].ravel().tolist()))))
    write_png(os.path.join(out_dir, 'stage1_both.png'), both)
    print('wrote stage1_layer_a.png, stage1_layer_b.png, stage1_both.png in', out_dir)


def check(rom_dir, dump_dir, frames):
    """Compares the original's tile RAM at each dump frame with the decoded maps at the scroll the game's
    RAM holds. Returns the lines it prints."""
    layers = decode_stage1(rom_dir)
    lines = []
    for frame in frames:
        tile_ram = open(os.path.join(dump_dir, '%s_tile_ram.bin' % frame), 'rb').read()
        work = open(os.path.join(dump_dir, '%s_work_ram.bin' % frame), 'rb').read()      # RAM 4000-5FFF

        def ram16(address):
            return work[address - 0x4000] << 8 | work[address - 0x4000 + 1]
        scene, area = work[RAM_MAP_SCENE - 0x4000], work[RAM_MAP_AREA - 0x4000]
        if scene != MAP_SCENE or area != MAP_AREA:
            lines.append('frame %s: map scene %02X area %d, not stage 1\'s: skipped' % (frame, scene, area))
            continue
        for key in ('a', 'b'):
            layer = layers[key]
            sx, sy = ram16(layer['scroll_x_ram']), ram16(layer['scroll_y_ram'])
            place = layer['tile_ram']
            registers = 0x1800 + (place - 0x2800) * 4       # the layer's scroll registers: y at +0x0C, x at +0x200
            reg_x = tile_ram[registers + 0x200] | tile_ram[registers + 0x201] << 8
            reg_y = tile_ram[registers + 0x0C]
            # the frame's pixel (X, Y) shows the map's pixel (X + reg_x - dx, Y + reg_y + 16)
            shown_x, shown_y = (reg_x - SCROLL_DX) & 0x1FF, (reg_y + SCREEN_TOP) & 0xFF
            agree = 'registers agree' if (shown_x == sx & 0x1FF and shown_y == sy & 0xFF) else \
                'REGISTERS SHOW %d,%d (a shake?)' % (shown_x, shown_y)

            def count(x0, x1, y0, y1):
                same = total = 0
                for y in range(y0, y1 + 1):
                    for x in range(x0, x1 + 1):
                        if not (0 <= x < layer['width'] and 0 <= y < layer['height']):
                            continue
                        at = place + (y & 31) * 64 + (x & 63)
                        total += 1
                        same += tile_ram[at] == layer['code_byte'][y][x] and tile_ram[at - 0x2000] == layer['attr'][y][x]
                return same, total
            on_screen = count(sx >> 3, (sx + SCREEN_WIDTH - 1) >> 3, sy >> 3, (sy + SCREEN_HEIGHT - 1) >> 3)
            drawn = count(sx >> 3, (sx + DRAW_AHEAD_X) >> 3, 0, layer['height'] - 1)
            high = sum(1 for at in range(place + 0x2000, place + 0x2800) if tile_ram[at])
            lines.append('frame %s layer %s: scroll %d,%d (%s); on screen %d of %d cells match; all 32 rows of the '
                         'columns drawn (to scroll x + 0x160) %d of %d; third tile byte non-zero in %d cells'
                         % (frame, layer['name'], sx, sy, agree, on_screen[0], on_screen[1], drawn[0], drawn[1], high))
        lines.append('frame %s: registers 1C00 %02X 1C80 %02X 1D80 %02X 1E80 %02X 1F00 %02X (ROM banks %s)'
                     % (frame, tile_ram[0x1C00], tile_ram[0x1C80], tile_ram[0x1D80], tile_ram[0x1E80], tile_ram[0x1F00],
                        tile_banks(Sp.load_prog(rom_dir))))
    for line in lines:
        print(line)
    return lines


def main(arguments):
    rom_dir, out_dir = DEFAULT_ROMS, os.path.dirname(os.path.abspath(__file__))
    if '--roms' in arguments:
        rom_dir = arguments[arguments.index('--roms') + 1]
    if '--out' in arguments:
        out_dir = arguments[arguments.index('--out') + 1]
    if '--check' in arguments:
        at = arguments.index('--check')
        check(rom_dir, arguments[at + 1], arguments[at + 2:])
    else:
        render(rom_dir, out_dir)


if __name__ == '__main__':
    main(sys.argv[1:])
