#!/usr/bin/env python3
"""A TRIAL: the other game's first stage's backdrop for the turtle game's runtime to draw in place of its first
area's (TMNT_STAGE=1). Writes stage.bin beside the other converted data, from the player's own ROM set:

    build_stage.py SIMPSONS_ROM_FOLDER OUTPUT_FOLDER

stage.bin (big endian): 'STG1'; the layers' width and height in cells of 8 by 8; how many tiles; how many palette
rows; the rows' colours, 16 a row, 3 bytes each (red, green, blue); the tiles, 64 bytes each, a pen a pixel; then the
back layer's cells and the front layer's, a row after another, 16 bits each: the palette row in the top 4 bits, the
tile in the other 12. The decoding of that game's map is simpstage.py's."""
import os, struct, sys
import numpy as np
import simpstage


# That game's enemies of the stage, from its own list (simpspawns.py decodes it), as the turtle game's enemies of the
# mod's: 13 bytes a record, in the order they are due: the scroll it is due at (16 bits), where it is across the
# stage and how deep (the map's pixel of its feet, 16 bits and 8), how high, the mod's type, its way in (the E_
# numbers of src/objects/mod_goon.c), a number for that way (frames), the least level it needs (the players less one,
# plus one), the least players, flags (1 from the left, 2 with one life, 4 from behind the floor's back) and frames to
# wait after it is due, in fours. A type of FF is a lock: the scroll holds there while more enemies than its number
# are about. The count comes first, 16 bits.
PLAIN, RUN, SLANT, FOOT, STEEP = 0, 2, 10, 14, 15
LEFT, WEAK, BEHIND, PLACED = 1, 2, 4, 8         # (... 8: at its place on the map, not at the screen's side)
# A type of FE is a thing that is only seen (mapping.py, STAGE1_PROPS): its 'way in' is which, and its number, times 8,
# the scroll at which it is gone again (0: it stays): a door that opens, the shutter that goes up
PROP = 0xFE
OBSTACLES = {0x04: 43, 0x0A: 46}                # (the set 05's animation lying: the mod's thing to throw)
THROWABLES = {0x01: 47, 0x2D: 48}               # (the list's other things to throw, by their type: a flower pot, a bowling ball)
CAR_STAND = 49                                  # (the parked police car's top, to stand on)
CAR_LIFT = 14                                   # (its body's foot off the street: its top, 32 above that, is the roof)
# a thing only seen that does something: its doing in its flags' top four bits, and its other look's number (in
# STAGE1_PROPS) in the 'level': 1 a door that opens at its scroll (its look opening, then the next, open), 2 a gate
# that breaks there and is gone, 3 one who walks in from 64 to the right, 4 one who runs off to the right, 5 the tree
# that drops food when it is hit, 6 one who walks in and drops its food when it is hit
DOOR, GATE, WALKER, RUNNER, TREE, GIRL = 1, 2, 3, 4, 5, 6
DOINGS = {0x12: (DOOR, 0x0A), 0x0C: (DOOR, 0x0F), 0x1A: (GATE, 0x15), 0x08: (WALKER, None), 0x2A: (RUNNER, 0x02),
          0x06: (TREE, None), 0x30: (GIRL, None)}
ENEMIES = {0x00: (0, PLAIN), 0x03: (32, PLAIN), 0x0C: (33, PLAIN), 0xEB: (34, PLAIN), 0x25: (0, RUN), 0x0D: (3, PLAIN)}


# the list's things that are only seen, by their type there: when one is gone (the scroll), and how far it has
# moved from where the list has it by the time it stands
SEEN = {0x11: ('lamp post', None, 0), 0x12: ('doors', lambda timing: timing['wait_scroll_x'], 0),
        0x0C: ('door', lambda timing: timing['opens_at_scroll_x'], 0), 0x1A: ('gate', lambda timing: 680, 0),
        0x05: ('parked car', None, 47), 0x16: ('shutter', lambda timing: 976, 0), 0x06: ('tree', None, 0),
        0x25: ('cloud', None, 0), 0x08: ('woman', None, -48), 0x2A: ('boy', None, 0), 0x29: ('bystander', None, 0),
        0x30: ('girl', None, -64)}


def spawns(rom_dir):
    import simpspawns
    from mapping import STAGE1_PROPS
    made = []

    def add(due, x, map_y, z, kind, way, number=0, level=0, players=1, flags=0, wait=0):
        made.append((due, struct.pack('>HHBBBBBBBBB', due, max(0, min(0xFFFF, x)), max(0, min(255, map_y)), min(255, z), kind, way,
                                      min(255, number), level, players, flags, min(255, (wait + 3) // 4))))

    for record in simpspawns.decode_stage1_spawns(rom_dir):
        left = LEFT if record.get('side') == 'left' else 0
        due, x, map_y, z = record['trigger_value'], record['x'], record.get('map_y') or 0, record.get('z') or 0
        level, players, timing = record.get('min_level') or 0, record.get('min_players') or 1, record.get('timing') or {}
        if record['list'] == 3:                 # a lock
            add(due, x, 0, 0, 0xFF, 0, timing.get('holds_scroll_while_enemies_over', 2))
        elif record['list'] == 0 and record['type'] in ENEMIES:
            kind, way = ENEMIES[record['type']]
            add(due, x, map_y, z, kind, way, timing.get('run_in_frames', 0), level, players, left | (WEAK if timing.get('weak') else 0))
        elif record['list'] == 0 and record['type'] == 0x02:    # the goon with a hose: shown once the scroll is there, behind
            add(max(due, timing['wait_camera_x']), timing['wait_camera_x'] + timing['start_object_x'] - 0x40, 136, 0, 28, SLANT, 0,
                level, players, BEHIND, timing['wait_frames'])
        elif record['list'] == 1 and record['type'] in SEEN:   # a thing that is only seen
            name, gone, moved = SEEN[record['type']]
            shown = (record['kind'], 0x00 if record['kind'] == 0xB5 else (record.get('animation') or 0) & 0x7F)
            doing, other = DOINGS.get(record['type'], (0, None))
            if shown in STAGE1_PROPS:
                add(due, x + moved, map_y, z + (record.get('start_adjust') or {}).get('dz', 0), PROP, STAGE1_PROPS.index(shown),
                    (gone(timing) + 7) // 8 if gone else 0, STAGE1_PROPS.index((record['kind'], other)) if other is not None else 0,
                    1, PLACED | doing << 4)
            if record['type'] == 0x05:          # (the parked car: its top, to stand on)
                add(due, x + moved, map_y, CAR_LIFT, CAR_STAND, PLAIN, 0, 0, 1, PLACED)
        elif record['list'] == 0 and record['type'] == 0xE9:    # the two men in hats: where they stop
            shown = (record['kind'], 0x01)
            add(due, x - (64 if record['kind'] == 0xC4 else 40), map_y, z, PROP, STAGE1_PROPS.index(shown), 0, 0, 1, PLACED)
        elif record['list'] == 1 and record['type'] == 0x00 and record.get('animation') in OBSTACLES:   # a thing to throw, lying
            add(due, x, map_y, 0, OBSTACLES[record['animation']], PLAIN, 0, 0, 1, PLACED)
        elif record['list'] == 1 and record['type'] in THROWABLES:
            add(due, x, map_y, 0, THROWABLES[record['type']], PLAIN, 0, 0, 1, PLACED)
        elif record['list'] == 1 and record['type'] == 0x1C:    # the bluebird
            add(due, x, 200, 0, 40, PLAIN, 0, 0, 1, 0)
        if record['list'] == 1 and record['type'] == 0x12:      # the doors that let enemies out: a fat goon, two goons
            for child in record.get('children', []):
                add(max(due, timing['wait_scroll_x']), x + child['dx'], 136, 0, 5 if child['type'] == 0x2C else 0, STEEP, 0, 0,
                    child.get('min_players') or 1, BEHIND, 108)
        if record['list'] == 1 and record['type'] == 0x0C:      # a door: goons that strike their pose and step out
            for number, child in enumerate(record.get('children', [])):
                add(max(due, timing['opens_at_scroll_x']), x + 16 * number, 136, 0, 0, FOOT, 0, 0, child.get('min_players') or 1,
                    BEHIND, timing['open_wait'] + 16 + 24 * number)
        if record['list'] == 1 and record['type'] == 0x1A:      # the fence's gates, after the men in hats have come (80 frames)
            for number, child in enumerate(record.get('children', [])):
                add(max(due, 672), x + 16 * number, 136, 0, 0, FOOT, 0, 0, child.get('min_players') or 1, BEHIND,
                    80 + timing['wait_after_car_stops'] + 24 * number)
    made.sort(key=lambda entry: entry[0])
    return struct.pack('>H', len(made)) + b''.join(data for due, data in made)


def main():
    write(sys.argv[1], sys.argv[2])


def write(rom_dir, out_dir):
    layers = simpstage.decode_stage1(rom_dir)
    graphics = simpstage.stage1_graphics(rom_dir)
    rows = graphics['layer_rows']['a'] + graphics['layer_rows']['b']
    used = sorted(set(layers['a']['code'].flatten().tolist()) | set(layers['b']['code'].flatten().tolist()))
    index = {code: number for number, code in enumerate(used)}
    assert len(used) < 4096 and len(rows) <= 16
    out = bytearray(b'STG1' + struct.pack('>HHHH', layers['a']['width'], layers['a']['height'], len(used), len(rows)))
    for row in rows:
        for colour in graphics['rows'][row]:
            out += bytes(int(part) for part in colour)
    for code in used:
        out += graphics['tiles'][code].astype(np.uint8).tobytes()
    for name in ('a', 'b'):
        layer = layers[name]
        assert (layer['width'], layer['height']) == (layers['a']['width'], layers['a']['height'])
        for y in range(layer['height']):
            for x in range(layer['width']):
                out += struct.pack('>H', rows.index(int(layer['palette_row'][y][x])) << 12 | index[int(layer['code'][y][x])])
    out += spawns(rom_dir)
    with open(os.path.join(out_dir, 'stage.bin'), 'wb') as file:
        file.write(out)
    print(f"stage.bin {len(out)} bytes: {layers['a']['width']} by {layers['a']['height']} cells, {len(used)} tiles, {len(rows)} palette rows")


if __name__ == '__main__':
    main()
