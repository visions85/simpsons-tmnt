"""The other game's title screen (its attract's: src/attract/sequence.c, attract_title_draw, and attract/title.c),
for the console's title, where LEFT and RIGHT switch between the two games: title.bin.

That game draws its title from its map scene 00, area 0: of each layer the map's columns 2 to 39 (304 pixels: its
clouds; draw_layer_columns from its scroll x 10), in a tile RAM of 64 columns that goes round, the rest of it
cleared; layer A over the background colour 7A53, B over A. Its palette request F07 (set 07's four loads) gives the
layers' colours; then its fade (kind 4, request 1640) darkens the layers' and the background's by 8 of 31 steps
(the title's sky and clouds as they stay). Its logo is the set 0E's animation 9F (one frame), in the sprites'
colour row 3, undarkened, its top left at the frame's 33, 9. The frame's column X (0 to 319, as this game's) shows
a layer's pixel X + its scroll (going round in 512), its line Y the layer's row Y + 32; both scrolls start at 10 and
slide a quarter of a pixel a frame, A to the left of its map, B to the right (title_scroll_layers).

title.bin ('TTL1'): the background colour (red, green, blue), the colours' count (16 bits) and the colours (3 bytes
each; colour 0 is no pen), then each layer: its width and height (16 bits each: 512 by 224, from its row 32) and a
colour a pixel; then the logo: its left and top on the frame and its width and height (16 bits each) and a colour a
pixel. No game data is in this file: it comes from the ROM set when the mod is built."""
import os, struct
import numpy as np
import simpstage as ss
import simpgfx as G
import simpprog as Sp

SCENE = {'map_scene': 0x00, 'map_area': 0, 'palette_request': 0x0F07, 'colour_bases': 0x2C}
COLUMNS = range(2, 40)                  # (the map's columns drawn: 0x26 from the scroll x 10)
BACKGROUND = 0x7A53                     # (request_background_colour's word, xBBBBBGGGGGRRRRR)
DARKER = 8                              # (the fade's steps: 31 is full)
FIRST_ROW, HEIGHT = 32, 224
LOGO_KIND, LOGO_ANIMATION, LOGO_ROW, LOGO_AT = 0x0E, 0x1F, 3, (33, 9)


def _darker(colour):
    def five(value):
        value = max((value >> 3) - DARKER, 0)
        return value << 3 | value >> 2
    return tuple(five(int(part)) for part in colour)


def title_block(rom_dir):
    ss.STAGES['title'] = SCENE
    layers = ss.decode_stage(rom_dir, 'title')
    graphics = ss.stage_graphics(rom_dir, 'title')
    colours, index = [(0, 0, 0)], {}

    def colour_of(rgb):
        if rgb not in index:
            index[rgb] = len(colours)
            colours.append(rgb)
        return index[rgb]

    pictures = []
    for name in ('a', 'b'):
        pens, places = ss.layer_pens(layers[name], graphics['tiles'])
        ram = np.zeros((256, 512), dtype=np.uint8)
        for column in COLUMNS:
            for x in range(8 * column, 8 * column + 8):
                for y in range(FIRST_ROW, FIRST_ROW + HEIGHT):
                    if pens[y][x]:
                        ram[y][x] = colour_of(_darker(graphics['palette'][places[y][x]]))
        pictures.append(struct.pack('>HH', 512, HEIGHT) + ram[FIRST_ROW:FIRST_ROW + HEIGHT].tobytes())

    prog = Sp.load_prog(rom_dir)
    cells = G.Cells(rom_dir)
    bank, table = Sp.anim_set(prog, LOGO_KIND)
    frame = next(f for f in Sp.frames(prog, bank, Sp.anim_table(prog, bank, table)[LOGO_ANIMATION]) if not f['end'])
    pens, _, _, _ = G.compose(cells, Sp.sprites(prog, bank, frame['sl'], frame['n']))
    row = ss.stage_palette(rom_dir, 1, request=SCENE['palette_request'])[LOGO_ROW]
    logo = np.zeros(pens.shape, dtype=np.uint8)
    for y, x in zip(*np.nonzero(pens)):
        logo[y][x] = colour_of(tuple(int(part) for part in row[pens[y][x]]))
    pictures.append(struct.pack('>hhHH', LOGO_AT[0], LOGO_AT[1], logo.shape[1], logo.shape[0]) + logo.tobytes())

    assert len(colours) <= 256
    background = _darker(ss.rgb(BACKGROUND))
    return (b'TTL1' + bytes(background) + struct.pack('>H', len(colours)) + b''.join(bytes(c) for c in colours)
            + b''.join(pictures))


def write(rom_dir, out_dir):
    data = title_block(rom_dir)
    with open(os.path.join(out_dir, 'title.bin'), 'wb') as file:
        file.write(data)
    print(f"title.bin {len(data)} bytes")
