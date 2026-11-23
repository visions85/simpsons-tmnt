#!/usr/bin/env python3
"""A TRIAL: the other game's first stage's backdrop for the turtle game's runtime to draw in place of its first
area's (TMNT_STAGE=1). Writes stage.bin beside the other converted data, from the player's own ROM set:

    build_stage.py SIMPSONS_ROM_FOLDER OUTPUT_FOLDER

stage.bin (big endian): 'STG1'; the layers' width and height in cells of 8 by 8; how many tiles; how many palette
rows; the rows' colours, 16 a row, 3 bytes each (red, green, blue); the tiles, 64 bytes each, a pen a pixel; then the
back layer's cells and the front layer's, a row after another, 16 bits each: the palette row in the top 4 bits, the
tile in the other 12; then the enemies of the stage (spawns) and the boss's colours by his life (shade_block). The
decoding of that game's map is simpstage.py's."""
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
# 7 the arcade's doors (that game's car_doors, type 12: 44 frames after its scroll they open, 16 frames; they stay
# open, shake, let their enemies out, and 54 frames later close, 16 frames an enemy let out, and shake), 8 the shop's
# door (door_kind_0f, type 0C: it opens at its scroll, its animation runs, and it closes 16 frames an enemy let out
# later, 24 if none). For these two, the record's players (which a thing only seen does not need) is how many enemies
# they let out by the players, two bits each, for one player in the lowest.
# 9 a bystander (bystander, type 29): it waits, and once the police car stops (the scroll at 672: the record's number,
# in eights) it is startled ('level' that look) and flees to the left (its record's players that look); 10 the woman
# in the apron (woman_in_apron, type 08): she walks in, then wanders about her place ('level' her look standing), and
# runs to her restaurant's door when a player hits it; 11 that door (her child, type 26): hit, it calls her, and as she
# comes it swings open ('level') and shuts again (the next).
DOOR, GATE, WALKER, RUNNER, TREE, GIRL, CAR_DOORS, SHOP_DOOR, BYSTANDER, WOMAN, HER_DOOR = 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11
BYSTANDERS, BYSTANDERS_FLEE = 0x2FBCB, 672      # (that game's table of them: kind, place, animations; the scroll the car stops at)
TREE_LEAF = (0x09, 0x0E)                        # (the tree's: shaking_scenery_drop_bit, its bit_1 for kind 0F; its record's players)
RANDOM_POSE_FIGURES = 0x2FFAD                   # (kind, attributes, poses: the posing figure's, all four the same here)
SHOP_DOOR_OPENING = 8                           # (its opening's animation, in frames)
DOINGS = {0x12: (CAR_DOORS, 0x0A), 0x0C: (SHOP_DOOR, 0x0F), 0x1A: (GATE, 0x15), 0x08: (WOMAN, 0x00), 0x2A: (RUNNER, 0x02),
          0x06: (TREE, None), 0x30: (GIRL, None)}
ENEMIES = {0x00: (0, PLAIN), 0x03: (32, PLAIN), 0x0C: (33, PLAIN), 0xEB: (34, PLAIN), 0x25: (0, RUN), 0x0D: (3, PLAIN)}


# the list's things that are only seen, by their type there: when one is gone (the scroll), and how far it has
# moved from where the list has it by the time it stands
SEEN = {0x11: ('lamp post', None, 0), 0x12: ('doors', lambda timing: timing['wait_scroll_x'], 0),
        0x0C: ('door', lambda timing: timing['opens_at_scroll_x'], 0), 0x1A: ('gate', lambda timing: 680, 0),
        0x05: ('parked car', None, 47), 0x16: ('shutter', lambda timing: 976, 0), 0x06: ('tree', None, 0),
        0x25: ('cloud', None, 0), 0x08: ('woman', None, -48), 0x2A: ('boy', lambda timing: timing['wait_scroll_x'], 0),
        0x29: ('bystander', lambda timing: BYSTANDERS_FLEE, 0), 0x30: ('girl', None, -64), 0x15: ('figure', None, 0)}


def spawns(rom_dir):
    import simpspawns
    from mapping import STAGE1_PROPS
    made = []

    def add(due, x, map_y, z, kind, way, number=0, level=0, players=1, flags=0, wait=0):
        made.append((due, struct.pack('>HHBBBBBBBBB', due, max(0, min(0xFFFF, x)), max(0, min(255, map_y)), min(255, z), kind, way,
                                      min(255, number), level, players, flags, min(255, (wait + 3) // 4))))

    import simpprog as Sp
    prog = Sp.load_prog(rom_dir)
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
            shown = (record['kind'], (record.get('animation') or 0) & 0x7F)
            doing, other = DOINGS.get(record['type'], (0, None))
            flee = 1
            if record['type'] == 0x29:          # (a bystander: its looks waiting, startled and fleeing, by its table)
                at = BYSTANDERS + 4 * record['param']
                looks = prog[0x2E000 - 0x6000 + Sp_r16(prog, at + 2):][:3]
                shown, doing, other = (prog[at], looks[0] & 0x7F), BYSTANDER, looks[1] & 0x7F
                flee = STAGE1_PROPS.index((prog[at], looks[2] & 0x7F))
            if record['type'] == 0x15:          # (the posing figure: its kind and first pose, by its table)
                at = RANDOM_POSE_FIGURES + 4 * record['param']
                shown = (prog[at], prog[0x2E000 - 0x6000 + Sp_r16(prog, at + 2)] & 0x7F)
            if shown in STAGE1_PROPS:
                let_out = flee
                if doing == TREE:               # (the leaf that falls off it as a bird lands on it or leaves it)
                    let_out = STAGE1_PROPS.index(TREE_LEAF)
                if doing in (CAR_DOORS, SHOP_DOOR):
                    let_out = sum(min(3, sum(1 for child in record.get('children', []) if (child.get('min_players') or 1) <= players))
                                  << 2 * (players - 1) for players in range(1, 5))
                add(due, x + moved, map_y, z + (record.get('start_adjust') or {}).get('dz', 0), PROP, STAGE1_PROPS.index(shown),
                    (gone(timing) + 7) // 8 if gone else 0, STAGE1_PROPS.index((record['kind'], other)) if other is not None else 0,
                    let_out, PLACED | doing << 4)
            if record['type'] == 0x08:          # (the woman in the apron's restaurant door, her child)
                for child in record.get('children', []):
                    add(due, child['x'], child['map_y'], child['z'], PROP, STAGE1_PROPS.index((0x0F, 0x06)), 0,
                        STAGE1_PROPS.index((0x0F, 0x07)), 1, PLACED | HER_DOOR << 4)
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
        if record['list'] == 1 and record['type'] == 0x0C:      # a door: goons that strike their pose and step out, let out
            for number, child in enumerate(record.get('children', [])):  # together as its opening's animation ends (8 frames
                opens = 8 * ((timing['opens_at_scroll_x'] + 7) // 8)    # after the scroll the door opens at, as it has it)
                add(max(due, opens), x + 16 * number, 136, 0, 0, FOOT, 0, 0, child.get('min_players') or 1, BEHIND, SHOP_DOOR_OPENING)
        if record['list'] == 1 and record['type'] == 0x1A:      # the fence's gates, after the men in hats have come (80 frames)
            for number, child in enumerate(record.get('children', [])):
                add(max(due, 672), x + 16 * number, 136, 0, 0, FOOT, 0, 0, child.get('min_players') or 1, BEHIND,
                    80 + timing['wait_after_car_stops'] + 24 * number)
    made.sort(key=lambda entry: entry[0])
    return struct.pack('>H', len(made)) + b''.join(data for due, data in made)


# The boss's palette effects, followed here as that game's palette jobs run them (07BD01: one step's colours every
# delay + 1 frames; command 80 stops, 82 goes back to a step a number of times, or for ever): his colours as his life
# goes (boss_shade_by_vitality, 0786BF: by the fifths of it left, 0 to 5, an effect of his row of hurt_effect_rows,
# 07E526, the wrestler's row 0), and the others his program asks for (BOSS_EFFECTS): hit (effect 02,
# wrestler_take_hit), posing as he comes in (0C, wrestler_entrance_pose), the arena's lights going down as he drops
# in (16 and 17, wrestler_put_in: the backdrop's two layers), one layer's coming up again as he lands, with the rig's
# (21 and 26, wrestler_entrance_land), and the other's as he is beaten (20, wrestler_beaten_wait). An effect that
# stops leaves its last colours, as there. Written as 'SHD2', the extra
# palette's page of his colours, how many effects, then each: how many colours it changes and their places (16 bits:
# his game's sprite palette's entry, or 8000 and the backdrop's row and entry: stage.bin's rows), 1 if it goes round
# for ever, how many steps and each step's frames and colours (the palette's words).
HURT_EFFECT_ROWS, PALETTE_EFFECTS, HURT_ROW = 0x7E526, 0x5C000, 0
BOSS_EFFECTS = (0x02, 0x0C, 0x16, 0x17, 0x21, 0x26, 0x20)      # (the runtime's MOD_BOSS_ numbers, in order)


def palette_effect(prog, number, rows):
    """an effect's places, whether it goes round, and its steps (frames, colours) for one turn"""
    start = PALETTE_EFFECTS - 0x6000 + Sp_r16(prog, PALETTE_EFFECTS + 2 * number)
    extra, delay = prog[start + 2], prog[start + 3]
    at, counts, steps, places, loops = start + 4, {}, [], None, False
    while len(steps) < 128:
        if prog[at] == 0x80:                            # (stop: its last step stays)
            break
        if prog[at] == 0x82:
            times, back = prog[at + 1], PALETTE_EFFECTS - 0x6000 + Sp_r16(prog, at + 2) + 4
            if times == 0xFF:
                assert back == start + 4, 'an effect that goes round from a step past its first'
                loops = True
                break
            if counts.get(at, 0) != times:
                counts[at] = counts.get(at, 0) + 1
                at = back
            else:
                counts[at] = 0
                at += 4
            continue
        assert prog[at] < 0x80, 'a palette effect command the converter does not follow'
        pairs = [(Sp_r16(prog, at + 4 * i) // 2, Sp_r16(prog, at + 4 * i + 2)) for i in range(extra + 1)]
        here = []
        for word, colour in pairs:
            if word < 256:                              # (a sprite palette's: the extra palette's page)
                here.append(word)
            else:                                       # (a layer's: the backdrop's rows)
                here.append(0x8000 | rows.index(word // 16) * 16 + word % 16)
        assert places is None or places == here
        places = here
        steps.append((delay + 1, [colour for word, colour in pairs]))
        at += 4 * (extra + 1)
    return places, loops, steps


def Sp_r16(prog, at):
    return prog[at] << 8 | prog[at + 1]


def shade_block(rom_dir, rows):
    import simpprog as Sp
    from mapping import MORE_GOONS
    prog = Sp.load_prog(rom_dir)
    page = next(entry['page'] for entry in MORE_GOONS if entry.get('kind') == 0x94)
    row = 0x70000 + Sp_r16(prog, HURT_EFFECT_ROWS + 2 * HURT_ROW)
    numbers = [Sp_r16(prog, row + 2 * level) for level in range(6)] + list(BOSS_EFFECTS)
    out = bytearray(b'SHD2' + bytes((page, len(numbers))))
    for number in numbers:
        places, loops, steps = palette_effect(prog, number, rows)
        out.append(len(places))
        out += b''.join(struct.pack('>H', place) for place in places)
        out += bytes((1 if loops else 0, len(steps)))
        for frames, colours in steps:
            out.append(min(255, frames))
            out += b''.join(struct.pack('>H', colour) for colour in colours)
    return bytes(out)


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
    out += shade_block(rom_dir, rows)
    with open(os.path.join(out_dir, 'stage.bin'), 'wb') as file:
        file.write(out)
    print(f"stage.bin {len(out)} bytes: {layers['a']['width']} by {layers['a']['height']} cells, {len(used)} tiles, {len(rows)} palette rows")


if __name__ == '__main__':
    main()
