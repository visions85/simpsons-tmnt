#!/usr/bin/env python3
"""The other game's first two stages, for the turtle game's runtime to play on that game's own stage engine (the mod's
src/system/mod_simpsons_stage.c) (TMNT_STAGE=1, 2). Writes stage.bin (Springfield) and stage2.bin (Krustyland)
beside the other converted data, from the player's own ROM set:

    build_stage.py SIMPSONS_ROM_FOLDER OUTPUT_FOLDER

A stage's file (big endian): 'STG1'; the layers' width and height in cells of 8 by 8; how many tiles; how many
palette rows; the rows' colours, 16 a row, 3 bytes each (red, green, blue); the tiles, 64 bytes each, a pen a pixel;
then the back layer's cells and the front layer's, a row after another, 16 bits each: the palette row in the top 4
bits, the tile in the other 12; then the stage's list (spawns: how many, 14 bytes each); then blocks, each its tag,
its length (32 bits) and what it holds: 'SHD2' the boss's colours (Springfield's: shade_block), 'FLR1' the floor
with its heights (floor_block), 'CAM1' the camera and its settings (camera_block), 'WAV1' the waves (Krustyland's:
waves_block). The decoding of that game's map is simpstage.py's."""
import os, struct, sys
import numpy as np
import simpstage


# That game's enemies of the stage, from its own list (simpspawns.py decodes it), as the turtle game's enemies of the
# mod's: 14 bytes a record, in the order they are due: the scroll it is due at (16 bits), where it is across the
# stage and how deep (the map's pixel of its feet, 16 bits and 8), how high, the mod's type, its way in (the E_
# numbers of src/objects/mod_goon.c), a number for that way (frames), the least level it needs (the players less one,
# plus the difficulty setting), the least players, flags (1 from the left, 2 with one life, 4 from behind the floor's
# back), frames to wait after it is due, in fours, and the list that game puts it in (0 enemies, 1 objects, 2 child
# objects, 3 the stage event: its lists' slots are 8, 10, 6 and 1). A type of FF is a lock: the scroll holds there
# while more enemies than its number are about; FD the waves (its number is which of the stage's WAV1 lists). The
# count comes first, 16 bits.
PLAIN, RUN, SLANT, FOOT, STEEP = 0, 2, 10, 14, 15
LEFT, WEAK, BEHIND, PLACED = 1, 2, 4, 8         # (... 8: at its place on the map, not at the screen's side)
# A type of FE is a thing that is only seen (mapping.py, STAGE1_PROPS): its 'way in' is which, and its number, times 8,
# the scroll at which it is gone again (0: it stays): a door that opens, the shutter that goes up
PROP = 0xFE
OBSTACLES = {0x04: 43, 0x0A: 46}                # (the set 05's animation lying: the mod's thing to throw)
THROWABLES = {0x01: 47, 0x2D: 48}               # (the list's other things to throw, by their type: a flower pot, a bowling ball)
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
# comes it swings open ('level') and shuts again (the next). (12 is the runtime's own: a leaf off the tree.)
# 13 one of the two men in hats (that game's police car object, type E9 in Springfield and EC in Krustyland, kinds C4
# and C3 as its arrivals give them): he walks in left from the record's place, his speed (256ths of a pixel a frame)
# in the number, times 8, for his frames (the record's players), arrives ('level' that look, the next taunting, the
# one after hurt), taunts 128 frames and walks off to the right; hit once he has arrived, he flinches and walks off.
DOOR, GATE, WALKER, RUNNER, TREE, GIRL, CAR_DOORS, SHOP_DOOR, BYSTANDER, WOMAN, HER_DOOR = 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11
MAN_IN_HAT = 13
# 14 a cloud (looping_scenery, type 25): it comes in from that game's x 1A0 on the screen (whatever its record's place)
# and goes left at its speed (256ths of a pixel a frame: that game's looping_scenery_moves by its param, in the number,
# times 8) as well as with the scroll, and comes round again 512 further right once it is 32 left of the screen's side
# (that game's x 0000 to 01FF); 15 the shutter (rising_scenery, type 16): at its scroll (the number, in eights) it
# rises, two pixels a frame (with its sound 4600, its param 0's) for 64 frames, and is gone
CLOUD, RISING = 14, 15
LOOPING_SCENERY_MOVES = 0x2FA12                 # (x speed, animation, attributes: by the param)
BYSTANDERS, BYSTANDERS_FLEE = 0x2FBCB, 672      # (that game's table of them: kind, place, animations; the scroll the car stops at)
TREE_LEAF = (0x09, 0x0E)                        # (the tree's: shaking_scenery_drop_bit, its bit_1 for kind 0F; its record's players)
RANDOM_POSE_FIGURES = 0x2FFAD                   # (kind, attributes, poses: the posing figure's, all four the same here)
SHOP_DOOR_OPENING = 8                           # (its opening's animation, in frames)
DOINGS = {0x12: (CAR_DOORS, 0x0A), 0x0C: (SHOP_DOOR, 0x0F), 0x1A: (GATE, 0x15), 0x08: (WOMAN, 0x00), 0x2A: (RUNNER, 0x02),
          0x06: (TREE, None), 0x30: (GIRL, None), 0x25: (CLOUD, None), 0x16: (RISING, None)}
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
    current = {'list': 0}

    def add(due, x, map_y, z, kind, way, number=0, level=0, players=1, flags=0, wait=0, lst=None):
        made.append((due, record_bytes(due, x, map_y, z, kind, way, number, level, players, flags, wait,
                                       current['list'] if lst is None else lst)))

    import simpprog as Sp
    prog = Sp.load_prog(rom_dir)
    for record in simpspawns.decode_stage1_spawns(rom_dir):
        current['list'] = record['list']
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
                number = (gone(timing) + 7) // 8 if gone else 0
                if doing == CLOUD:              # (its speed, by its param)
                    number = -Sp_s16(prog, LOOPING_SCENERY_MOVES + 4 * record["param"]) // 8
                add(due, x + moved, map_y, z + (record.get('start_adjust') or {}).get('dz', 0), PROP, STAGE1_PROPS.index(shown),
                    number, STAGE1_PROPS.index((record['kind'], other)) if other is not None else 0,
                    let_out, PLACED | doing << 4)
            if record['type'] == 0x08:          # (the woman in the apron's restaurant door, her child)
                for child in record.get('children', []):
                    add(due, child['x'], child['map_y'], child['z'], PROP, STAGE1_PROPS.index((0x0F, 0x06)), 0,
                        STAGE1_PROPS.index((0x0F, 0x07)), 1, PLACED | HER_DOOR << 4)
        elif record['list'] == 0 and record['type'] == 0xE9:    # the two men in hats: they walk in from there
            add(due, x, map_y, z, PROP, STAGE1_PROPS.index((record['kind'], 0x01)), -timing['x_speed'] // 8,
                STAGE1_PROPS.index((record['kind'], 0x09)), timing['drive_frames'], PLACED | MAN_IN_HAT << 4)
        elif record['list'] == 1 and record['type'] == 0x00 and record.get('animation') in OBSTACLES:   # a thing to throw, lying
            add(due, x, map_y, 0, OBSTACLES[record['animation']], PLAIN, 0, 0, 1, PLACED)
        elif record['list'] == 1 and record['type'] in THROWABLES:
            add(due, x, map_y, 0, THROWABLES[record['type']], PLAIN, 0, 0, 1, PLACED)
        elif record['list'] == 1 and record['type'] == 0x1C:    # the bluebird
            add(due, x, 200, 0, 40, PLAIN, 0, 0, 1, 0)
        if record['list'] == 1 and record['type'] == 0x12:      # the doors that let enemies out: a fat goon, two goons
            for child in record.get('children', []):
                add(max(due, timing['wait_scroll_x']), x + child['dx'], 136, 0, 5 if child['type'] == 0x2C else 0, STEEP, 0, 0,
                    child.get('min_players') or 1, BEHIND, 108, lst=child['list'])
        if record['list'] == 1 and record['type'] == 0x0C:      # a door: goons that strike their pose and step out, let out
            for number, child in enumerate(record.get('children', [])):  # together as its opening's animation ends (8 frames
                opens = 8 * ((timing['opens_at_scroll_x'] + 7) // 8)    # after the scroll the door opens at, as it has it)
                add(max(due, opens), x + 16 * number, 136, 0, 0, FOOT, 0, 0, child.get('min_players') or 1, BEHIND, SHOP_DOOR_OPENING,
                    lst=child['list'])
        if record['list'] == 1 and record['type'] == 0x1A:      # the fence's gates, after the men in hats have come (80 frames)
            for number, child in enumerate(record.get('children', [])):
                add(max(due, 672), x + 16 * number, 136, 0, 0, FOOT, 0, 0, child.get('min_players') or 1, BEHIND,
                    80 + timing['wait_after_car_stops'] + 24 * number, lst=child['list'])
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
# Krustyland's boss, the Krusty balloon, the same way (in stage2.bin): his colours as his life goes by row 1 of
# hurt_effect_rows (krusty_balloon: boss_shade_by_vitality), and the others his program asks for: hit (0D,
# krusty_balloon_hit), and the three as he rises into view (18, 19 and 1A, krusty_balloon_appear)
BALLOON_HURT_ROW = 1
BALLOON_EFFECTS = (0x0D, 0x18, 0x19, 0x1A)                     # (the runtime's MOD_BALLOON_ numbers, in order)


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


def Sp_s16(prog, at):
    value = Sp_r16(prog, at)
    return value - 0x10000 if value & 0x8000 else value


def shade_block(rom_dir, rows, kind=0x94, hurt_row=HURT_ROW, effects=BOSS_EFFECTS, page=None):
    """a boss's colours (by the kind of his sprites, for the extra palette's page they are in; or the page given)"""
    import simpprog as Sp
    from mapping import MORE_GOONS
    prog = Sp.load_prog(rom_dir)
    page = next(entry['page'] for entry in MORE_GOONS if entry.get('kind') == kind) if page is None else page
    row = 0x70000 + Sp_r16(prog, HURT_EFFECT_ROWS + 2 * hurt_row)
    numbers = [Sp_r16(prog, row + 2 * level) for level in range(6)] + list(effects)
    out = bytearray(b'SHD2' + bytes((page, len(numbers))))
    for number in numbers:
        # (an effect given as (its number, its rows): one on other rows than the stage's, a scene's after it)
        if isinstance(number, dict):    # (colours of the converter's own, set once: the backdrop's places and theirs)
            places, loops, steps = number['places'], False, number.get('steps') or [(1, number['colours'])]
        else:
            number, these = number if isinstance(number, tuple) else (number, rows)
            places, loops, steps = palette_effect(prog, number, these)
        out.append(len(places))
        out += b''.join(struct.pack('>H', place) for place in places)
        out += bytes((1 if loops else 0, len(steps)))
        for frames, colours in steps:
            out.append(min(255, frames))
            out += b''.join(struct.pack('>H', colour) for colour in colours)
    return bytes(out)


# ---- stage 2, Krustyland ----
# Its enemies by their type in its list (scene 1), as the mod's types and ways in (the E_ numbers of
# src/objects/mod_goon.c: 0 plain, 1 under a balloon, 2 running in, 6 the shovel's charge, 7 the fat goon under a
# balloon, 11 the fat goon carrying a thing in). That game's handlers: 00 the goon, 01 the one with a hat, 03 the goon
# that grabs close, 09 the clown on a ball, 0C the striker, 0D the one with a shovel, 0E the fat goon, 0F the kind 85
# fighter (the man with a mallet, set up as a fat goon), 12 the fat goon that carries a thing in and throws it, 25 the
# goon that runs in, 26 the goon from the stage's back, 29 the one with a shovel charging in, 2A the one with an
# umbrella running in, 2B the goon down under a balloon, 2D the fat goon from the back, 34 the striker running in,
# 35 the fat goon down from afar under a balloon, 3B the one with bombs, 3F the goon from the side, EB the goon that
# keeps away. (05 is its boss, the Krusty balloon: not yet.)
BALLOON, CHARGE, FAT_BALLOON, CARRY = 1, 6, 7, 11
WAVES = 0xFD
# the teacup ride (that game's teacup_goon_ride, list 1 type 0F: its hub, arms and riders, the mod's), and the police
# car's stop, which it waits for (its police_car_stop_signal): records of these types
RIDE, CAR_STOPS = 0xFC, 0xFB
POLICE_CAR_ARRIVALS = 0x2BF69                   # (x_speed(2) frames kind, by the car's param)
KRUSTYLAND_WAVES = [5]          # (its waves' lists in that game's object_15_spawn_lists, as WAV1 has them)
KRUSTYLAND_ENEMIES = {0x00: (0, PLAIN), 0x01: (1, PLAIN), 0x03: (32, PLAIN), 0x09: (27, PLAIN), 0x0C: (33, PLAIN),
                      0x0D: (3, PLAIN), 0x0E: (5, PLAIN), 0x0F: (29, PLAIN), 0x12: (5, CARRY), 0x25: (0, RUN),
                      0x26: (0, RUN), 0x29: (3, CHARGE), 0x2A: (2, RUN), 0x2B: (0, BALLOON), 0x2D: (5, PLAIN),
                      0x34: (33, RUN), 0x35: (5, FAT_BALLOON), 0x3B: (4, PLAIN), 0x3F: (0, PLAIN), 0xEB: (34, PLAIN)}
KRUSTYLAND_SCENE = 1
# its things to throw, lying, by their animation: the newspaper box (05's 02), a ball (05's 32) and a soda can (04's 04)
KRUSTYLAND_OBSTACLES = {0x02: 42, 0x32: 53}
KRUSTYLAND_THROWABLES = {0x04: 54}
# its things (src/objects/mod_goon.c, Krustyland's things: a record of type THING, its 'way' which, its number that
# game's param), by their type in its list 1: the entrance's props, the orange tree, the ice-cream cart, the caged
# gorilla, the bear's cage (with the bear), the Show Hall's shutters, the drink stall, the man eating, the one who
# carries a thing (Milhouse with the hammer), the girl with her food, and the scripted ones (2 the man crawling at
# the back, 3 the bluebird swooping past)
THING = 0xFA
KRUSTYLAND_THINGS = {0x3D: 0, 0x06: 1, 0x1B: 2, 0x3C: 3, 0x3E: 4, 0xFD: 5, 0xF8: 6, 0xF7: 7, 0xF9: 8, 0x30: 9, 0xE9: 10}
# its stage event of type 01 (enemy_waves: stages/stage_events.c) holds the scroll and puts in waves from a list of
# its own (object_15_spawn_lists, bank 15): 8 bytes each, read here as time (the wave), x, y, z (in eights), players
# (more than that must be in the game), flags, param and type; FF ends it
WAVE_LISTS, WAVE_END_ENEMIES, WAVE_NEXT_ENEMIES = 0x2B9FE, 0x2B9F1, 0x2BA18


def record_bytes(due, x, map_y, z, kind, way, number, level, players, flags, wait, lst):
    return struct.pack('>HHBBBBBBBBBB', due, max(0, min(0xFFFF, x)), max(0, min(255, map_y)), min(255, z), kind, way,
                       min(255, number), level, players, flags, min(255, (wait + 3) // 4), lst)


# Bart in the show's colours in the scenes' pictures too (his shirt red, not that game's light blue), or in that
# game's with OPTIONS > MOD > COLORS ORIGINAL: 'COR1', how many, then each: a row of the file's, a pen of it, its
# colour in the show's colours and in that game's (red, green, blue each), which the runtime puts in by the option
BART_SHIRT = 'f34f29'


def cor_block(entries):
    out = bytearray(struct.pack('>H', len(entries)))
    for row, pen, show, theirs in entries:
        out += bytes((row, pen)) + bytes.fromhex(show) + bytes(int(part) for part in theirs)
    return block(b'COR1', out)


def recolour_part(picture, tiles, pen, new_pen, inside, made):
    """A picture's pixels of a pen where 'inside' (x, y: the picture's pixels) says, to another pen: the cells that
    have any, tiles of their own (new codes past the tile ROM's, their pixels in 'made')"""
    code, fx, fy = picture['code'], picture['flip_x'], picture['flip_y']
    for y in range(picture['height']):
        for x in range(picture['width']):
            tile = tiles[int(code[y][x])] if int(code[y][x]) not in made else made[int(code[y][x])]
            shown = tile[:, ::-1] if fx[y][x] else tile
            shown = shown[::-1, :] if fy[y][x] else shown
            ys, xs = np.nonzero(shown == pen)
            mine = [(a, b) for a, b in zip(ys, xs) if inside(8 * x + b, 8 * y + a)]
            if not mine:
                continue
            new = shown.copy()
            for a, b in mine:
                new[a, b] = new_pen
            new = new[::-1, :] if fy[y][x] else new
            new = new[:, ::-1] if fx[y][x] else new
            number = len(tiles) + len(made)
            made[number] = new
            code[y][x] = number


def block(tag, payload):
    """a block after the list: its tag, its length (32 bits) and what it holds"""
    return tag + struct.pack('>I', len(payload)) + bytes(payload)


def waves_block(rom_dir, lists, enemies, ninjas=()):
    """'WAV1': the stage's waves (that game's enemy_waves event, stages/stage_events.c): how many lists, then each:
    its enemies left for its end, those left for its next wave by the players (1 to 4), how many spawns, and each
    spawn: its wave, its x on the screen (that game's object x, in pixels), its map line, its height, the players
    there must be more than, the mod's type and its way in (a ninja's, of 'ninjas', by its spawn's param: NINJA_WAYS)."""
    import simpprog as Sp
    prog = Sp.load_prog(rom_dir)
    out = bytearray([len(lists)])
    for number in lists:
        at = Sp.place(0x15, Sp.r16(prog, WAVE_LISTS + 2 * number))
        spawns = []
        while prog[at] != 0xFF:
            time, wave_x, wave_y, wave_z, need, _, param, kind = prog[at:at + 8]
            if kind in enemies:
                mod_kind, way = enemies[kind]
                if kind in ninjas:
                    way = NINJA_WAYS[param]
                # (its object's y is 8 * its y and the camera's, as a list record's is 0x190 - 8 * that record's
                #  y and the camera's: the same map line as a record of y 50 - its y)
                spawns.append(struct.pack('>BHBBBBB', time, 8 * wave_x, 8 * (50 - wave_y) - 24, wave_z, need, mod_kind, way))
            at += 8
        out += bytes([prog[WAVE_END_ENEMIES + number]]) + prog[WAVE_NEXT_ENEMIES + 4 * number:WAVE_NEXT_ENEMIES + 4 * number + 4]
        out += bytes([len(spawns)]) + b''.join(spawns)
    return block(b'WAV1', out)


def krustyland_spawns(rom_dir):
    import simpspawns
    import simpprog as Sp
    from mapping import STAGE1_PROPS
    prog = Sp.load_prog(rom_dir)
    made = []
    current = {'list': 0}

    def add(due, x, map_y, z, kind, way, number=0, level=0, players=1, flags=0, wait=0, lst=None):
        made.append((due, record_bytes(due, x, map_y, z, kind, way, number, level, players, flags, wait,
                                       current['list'] if lst is None else lst)))

    for record in simpspawns.decode_spawns(rom_dir, KRUSTYLAND_SCENE):
        current['list'] = record['list']
        left = LEFT if record.get('side') == 'left' else 0
        due, x, map_y, z = record['trigger_value'], record['x'], record.get('map_y') or 0, record.get('z') or 0
        level, players, timing = record.get('min_level') or 0, record.get('min_players') or 1, record.get('timing') or {}
        if record['list'] == 3 and record['type'] == 0x00:          # a lock
            add(due, x, 0, 0, 0xFF, 0, record['param'])
        elif record['list'] == 3 and record['type'] == 0x01:        # its waves, at their scroll (the stage's last): its
            add(due, x, 0, 0, WAVES, 0, KRUSTYLAND_WAVES.index(record['param']))   # number which of WAV1's lists
        elif record['list'] == 1 and record['type'] == 0x0F:        # the teacup ride (its hub: 64 right of its record)
            add(due, x + 64, map_y, 0, RIDE, 0)
        elif record['list'] == 1 and record['type'] == 0xEC:        # the police car: the two men in hats, who walk in
            arrival = POLICE_CAR_ARRIVALS + 4 * record['param']     # as in Springfield, and their stop, which starts
            kind, x_speed = prog[arrival + 3], Sp_s16(prog, arrival)  # the ride, its frames after it is due
            add(due, x, map_y, 0, PROP, STAGE1_PROPS.index((kind, 0x01)), -x_speed // 8, STAGE1_PROPS.index((kind, 0x09)),
                prog[arrival + 2], PLACED | MAN_IN_HAT << 4)
            add(due, x, 0, 0, CAR_STOPS, 0, 0, 0, 1, 0, prog[arrival + 2])
        elif record['list'] == 1 and record['type'] == 0x00 and record.get('animation') in KRUSTYLAND_OBSTACLES:   # a thing
            add(due, x, map_y, 0, KRUSTYLAND_OBSTACLES[record['animation']], PLAIN, 0, 0, 1, PLACED)    # to throw, lying
        elif record['list'] == 1 and record['type'] == 0x01 and record.get('animation') in KRUSTYLAND_THROWABLES:
            add(due, x, map_y, 0, KRUSTYLAND_THROWABLES[record['animation']], PLAIN, 0, 0, 1, PLACED)
        elif record['list'] == 1 and record['type'] == 0x03:        # a running animal (its param: 0 the kind 86, 1 the
            add(due, x, map_y, 0, 37 + record['param'], PLAIN)        # 89, 2 the C5: the mod's types 37 to 39)
        elif record['list'] == 1 and record['type'] == 0x09:        # the rabbit that stands about: where the list has it
            add(due, x, map_y, 0, 41, PLAIN, 0, 0, 1, PLACED)
        elif record['list'] == 1 and record['type'] in KRUSTYLAND_THINGS:
            add(due, x, map_y, z, THING, KRUSTYLAND_THINGS[record['type']], record['param'] or 0, 0, 1, PLACED)
        elif record['list'] == 0 and record['type'] in KRUSTYLAND_ENEMIES:
            kind, way = KRUSTYLAND_ENEMIES[record['type']]
            add(due, x, map_y, z if way in (BALLOON, FAT_BALLOON) else 0, kind, way, timing.get('run_in_frames', 0),
                level, players, left | (WEAK if timing.get('weak') else 0))
    made.sort(key=lambda entry: entry[0])
    return struct.pack('>H', len(made)) + b''.join(data for due, data in made)


# A stage's floor (that game's floor map, from its map's blocks: each block's floor pattern is 4 by 4 cells of 8
# pixels, block_tile_flags 07F67C; a cell's bit 7 is a wall, bits 4 and 5 its drawing's priority, its low 4 bits the
# floor's height in eights: players/motion.c, player_floor_against_height), as 'FLR1': how many columns of 8 pixels
# across the map and how many rows from the map's line FLOOR_TOP down, then a byte a cell, column after column: FF a
# wall, else the floor's height in eights (0 the ground; Springfield's raised strips 10 and 11, Krustyland's train's
# base 4).
BLOCK_TILE_FLAGS, FLOOR_TOP, FLOOR_ROWS = 0x7F67C, 128, 16


def floor_block(rom_dir, layer, raised=None):
    import simpprog as Sp
    prog = Sp.load_prog(rom_dir)
    patterns = layer['floor_pattern']
    columns = patterns.shape[1] * 4
    raised = raised or {}
    out = bytearray(struct.pack('>HB', columns, FLOOR_ROWS))
    for column in range(columns):
        for row in range(FLOOR_ROWS):
            y = FLOOR_TOP // 8 + row
            pattern = int(patterns[y // 4][column // 4])
            cell = prog[BLOCK_TILE_FLAGS + 16 * pattern + 4 * (y % 4) + column % 4]
            out.append(raised.get((column, row), 0xFF if cell & 0x80 else cell & 0x0F))
    return block(b'FLR1', out)


# Springfield's parked police car (that game's platform_scenery, list 1's type 05): as it comes in it writes its shape
# into the floor map (floor_scenery.c, platform_scenery_write_cells), five parts of 4 columns by 3 rows (02DCE1 on:
# the row above it, its own, the one in front), from 7 columns left of the cell under it less 2 to 12 right of that:
# its hood and trunk 3 high (24 pixels), its roof 5 (40), so that a player walks into none of it and stands on it
# only once jumped up there. Here those cells are in the stage's floor from its start, under the car where it is seen
# (its place 47 right of its record's, as the thing only seen is put: a column of the floor is 8 pixels from 26 left
# of the layer's start, the layer 32 right of the scroll, so the column of a place across is (across + 6) // 8; its
# row (y - 2) // 8 less the floor's top's 16).
CAR_SHAPE, CAR_SHAPE_PARTS, CAR_MOVED = 0x2DCE1, 5, 47


# The things that wall off the floor where they stand as they come in (shaking_scenery.c, scenery_block_floor): the
# three columns from two left of the cell under it to that cell, in its row. Springfield's lamp posts (that game's
# solid_scenery, list 1's type 11), and the trees that drop food (shaking_scenery, type 06: Springfield's,
# Krustyland's, Springfield Butte's and Channel 6's), which are first moved 2 toward the front. Here those cells are
# walls in the stage's floor from its start (its column and row as the car's, CAR_MOVED's note), so that no one
# walks through them.
WALLING = {0x11: 0, 0x06: 2}                    # (by the type: how far it is moved toward the front first)
WALLED_COLUMNS = 3


def scenery_walls(rom_dir, scene):
    import simpspawns
    walls = {}
    for record in simpspawns.decode_spawns(rom_dir, scene):
        if record['list'] != 1 or record['type'] not in WALLING:
            continue
        column = (record['x'] + 6) // 8
        row = (record['map_y'] + WALLING[record['type']] - 2) // 8 - FLOOR_TOP // 8
        for across in range(WALLED_COLUMNS):
            walls[(column - 2 + across, row)] = 0xFF
    return walls


def car_floor(rom_dir):
    import simpprog as Sp
    import simpspawns
    prog = Sp.load_prog(rom_dir)
    raised = {}
    for record in simpspawns.decode_stage1_spawns(rom_dir):
        if record['list'] != 1 or record['type'] != 0x05:
            continue
        column = (record['x'] + CAR_MOVED + 6) // 8 - 2 - 7
        row = (record['map_y'] - 2) // 8 - FLOOR_TOP // 8
        for part in range(CAR_SHAPE_PARTS):
            shape = prog[CAR_SHAPE + 12 * part:CAR_SHAPE + 12 * part + 12]
            for across in range(4):
                for down in range(3):
                    raised[(column + 4 * part + across, row - 1 + down)] = shape[4 * down + across]
    return raised


# A stage's camera and its settings, as 'CAM1': where its camera starts (x, y), the players' scroll lines (that game's
# story_scene_settings by scene, copied to 1840: the line a player going down the screen pushes it past, the one
# going up, and the lines the others must be past), its enemy limits by level 0 to 7 (enemy_limits_by_difficulty and
# extra_enemies_by_scene), its tune and its boss's tune (stage_music_lists by scene), and its camera's record
# (stage_slots: entries of an x and 19 bytes of checks, the last's x FFFF; stages/scroll.c, camera_update).
STAGE_SETTINGS = {1: {'scene': 0, 'slot': 0, 'start': (0, 0x10)}, 2: {'scene': 1, 'slot': 1, 'start': (0, 0)},
                  3: {'scene': 3, 'slot': 3, 'start': (0, 0)}, 4: {'scene': 4, 'slot': 4, 'start': (0x10, 0)},
                  5: {'scene': 5, 'slot': 5, 'start': (0, 0)},
                  6: {'scene': 6, 'slot': 6, 'start': (0, 0)},
                  7: {'scene': 8, 'slot': 9, 'start': (0, 0)},
                  8: {'scene': 9, 'slot': 7, 'start': (0, 0)},
                  9: {'scene': 0x0B, 'slot': 8, 'start': (0, 0)}}
STORY_SCENE_SETTINGS = 0x3FEDC


def camera_block(rom_dir, stage):
    import simpspawns as Ss
    p = Ss.load_prog(rom_dir)
    settings = STAGE_SETTINGS[stage]
    scene = settings['scene']
    out = bytearray(struct.pack('>HH', *settings['start']))
    out += p[STORY_SCENE_SETTINGS + 8 * scene:STORY_SCENE_SETTINGS + 8 * scene + 8]
    out += bytes((p[Ss.ENEMY_LIMITS + n] + p[Ss.EXTRA_ENEMIES_BY_SCENE + scene]) & 0xFF for n in range(8))
    music = Ss.place(0, Ss.r16(p, Ss.STAGE_MUSIC_LISTS + 2 * scene))
    out += struct.pack('>HH', Ss.r16(p, music), Ss.r16(p, music + 2))
    record = Ss.place(Ss.STAGE_SLOTS >> 13, Ss.r16(p, Ss.STAGE_SLOTS + 3 * settings['slot']))
    entries = []
    while True:
        x, data = Ss.r16(p, record), Ss.place(Ss.STAGE_SLOTS >> 13, Ss.r16(p, record + 2))
        entries.append(struct.pack('>H', x) + p[data:data + 19])
        record += 4
        if x == 0xFFFF or len(entries) >= 16:
            break
    out += bytes([len(entries)]) + b''.join(entries)
    return block(b'CAM1', out)


def main():
    write(sys.argv[1], sys.argv[2])


def layers_block(layers, graphics, more=(), extra_rows=(), more_after=False):
    """'STG1' and the backdrop: its size, its colours (and those of 'extra_rows', after them: rows of 16 colours of
    other pictures'), its tiles (with those of the layers 'more' names, drawn over it later or in its place: their
    cells' own blocks; with 'more_after', theirs after the layers' own, past the 4096 the layers' cells can name) and
    its two layers' cells"""
    rows = graphics['layer_rows']['a'] + graphics['layer_rows']['b']
    own = set(layers['a']['code'].flatten().tolist()) | set(layers['b']['code'].flatten().tolist())
    others = set(code for layer in more for code in layer['code'].flatten().tolist())
    used = sorted(own) + sorted(others - own) if more_after else sorted(own | others)
    index = {code: number for number, code in enumerate(used)}
    assert (len(own) if more_after else len(used)) < 4096 and len(used) < 0x10000 and len(rows) + len(extra_rows) <= 16
    out = bytearray(b'STG1' + struct.pack('>HHHH', layers['a']['width'], layers['a']['height'], len(used),
                                          len(rows) + len(extra_rows)))
    for colours in [graphics['rows'][row] for row in rows] + list(extra_rows):
        for colour in colours:
            out += bytes(int(part) for part in colour)
    for code in used:
        out += graphics['tiles'][code].astype(np.uint8).tobytes()
    for name in ('a', 'b'):
        layer = layers[name]
        assert layer['width'] == layers['a']['width'] and layer['height'] <= layers['a']['height']
        # (a layer less high than A, the cemetery's B, its elevator: its cells below its own rows are empty, a cell of
        #  its own with nothing drawn)
        empty = next((int(code) for code in layer['code'].flatten() if not graphics['tiles'][int(code)].any()), None)
        for y in range(layers['a']['height']):
            for x in range(layer['width']):
                if y >= layer['height']:
                    out += struct.pack('>H', index[empty])
                    continue
                out += struct.pack('>H', rows.index(int(layer['palette_row'][y][x])) << 12 | index[int(layer['code'][y][x])])
    return out, rows, used


def write(rom_dir, out_dir):
    write_stage1(rom_dir, out_dir)
    write_stage2(rom_dir, out_dir)
    write_stage3(rom_dir, out_dir)
    write_stage4(rom_dir, out_dir)
    write_stage5(rom_dir, out_dir)
    write_stage6(rom_dir, out_dir)
    write_stage7(rom_dir, out_dir)
    write_stage8(rom_dir, out_dir)
    write_stage9(rom_dir, out_dir)
    write_bonus(rom_dir, out_dir, 1)
    write_bonus(rom_dir, out_dir, 2)


# Krustyland's stage broken open after its boss (stage_2_after_boss): layer B's columns of 8 from map x 680 to 85F
# drawn again from its map scene's area 1, a pit with splintered edges where the floor was. As 'PIT1': the first
# column, how many, how many rows, then their cells (as the layers', column after column)
PIT_AREA, PIT_FIRST, PIT_COLUMNS = 1, 0x680 // 8, 0x3C


def pit_block(pit, rows, used):
    index = {code: number for number, code in enumerate(used)}
    out = bytearray(struct.pack('>HHH', PIT_FIRST, PIT_COLUMNS, pit['height']))
    for x in range(PIT_FIRST, PIT_FIRST + PIT_COLUMNS):
        for y in range(pit['height']):
            out += struct.pack('>H', rows.index(int(pit['palette_row'][y][x])) << 12 | index[int(pit['code'][y][x])])
    return block(b'PIT1', out)


# ... and the cliff scene after its closing scene (stage_2_end): its map scene's areas 2 (the cliff's top, the stage on
# its rock) and 3 (the cliff's face), drawn on layer A in the colours of palette set 89's (its request 0E89: layer A's
# rows 64 to 67, here the stage's rows 8 to 11). As 'CLF1': how many pictures, then each: its width and height in
# cells of 8, then its cells as the layers' (a row after another)
CLIFF_AREAS, CLIFF_REQUEST, CLIFF_ROW = (2, 3), 0x0E89, 8


def cliff_block(pictures, used):
    index = {code: number for number, code in enumerate(used)}
    out = bytearray(struct.pack('>H', len(pictures)))
    for picture in pictures:
        out += struct.pack('>HH', picture['width'], picture['height'])
        for y in range(picture['height']):
            for x in range(picture['width']):
                out += struct.pack('>H', (CLIFF_ROW + int(picture['palette_row'][y][x]) - 64) << 12 | index[int(picture['code'][y][x])])
    return block(b'CLF1', out)


def write_stage2(rom_dir, out_dir):
    """stage2.bin: Krustyland's backdrop, its enemies, its boss's colours, its floor, its pit after the boss and its
    cliff scene's pictures"""
    import simpprog as Sp
    prog = Sp.load_prog(rom_dir)
    layers = simpstage.decode_stage(rom_dir, 2)
    pit = simpstage.decode_layer(prog, 1, 2, PIT_AREA)
    pit['code'] = pit['code'][:, :PIT_FIRST + PIT_COLUMNS]
    cliff = [simpstage.decode_layer(prog, 0, 2, area) for area in CLIFF_AREAS]
    cliff_colours = simpstage.stage_palette(rom_dir, 2, CLIFF_REQUEST)
    out, rows, used = layers_block(layers, simpstage.stage_graphics(rom_dir, 2), [pit] + cliff,
                                   [cliff_colours[row] for row in range(64, 68)])
    out += krustyland_spawns(rom_dir)
    out += pit_block(pit, rows, used)
    out += cliff_block(cliff, used)
    out += block(b'SHD2', shade_block(rom_dir, rows, 0x9D, BALLOON_HURT_ROW, BALLOON_EFFECTS)[4:])
    out += floor_block(rom_dir, layers['b'], scenery_walls(rom_dir, KRUSTYLAND_SCENE))
    out += camera_block(rom_dir, 2)
    out += waves_block(rom_dir, KRUSTYLAND_WAVES, KRUSTYLAND_ENEMIES)
    with open(os.path.join(out_dir, 'stage2.bin'), 'wb') as file:
        file.write(out)
    print(f"stage2.bin {len(out)} bytes: {layers['a']['width']} by {layers['a']['height']} cells, {len(used)} tiles, {len(rows)} palette rows")


# Stage 3's first part, the forest (that game's step 6: src/stages/stage_3.c, its scene 3, its camera's slot 3): its
# enemies by their type in its list 0, as the mod's types and ways in: 00 the plain goon, 03 and 0C the goons that
# grab close or never, 08 the one with an umbrella floating down and 0A walking in, 10 the zombie, 11 the ghost on a
# rope, 14 the zombie that takes hold, 25 the goon that runs in, 2A the one with an umbrella running in, 2E the one
# with bombs running in, 34 the striker running in, 3B the one with bombs, E7 the one with a hat that never throws it,
# EB the one that keeps away. The zombies come up out of the ground where the list has them (PLACED). Its events: the
# locks and four waves (its type 01's lists 1, 0, 2 and 10 of object_15_spawn_lists, all zombies), and at its end the
# lightning (type 03, a story actor's script: the mod's closing of the forest)
FOREST_SCENE = 3
FOREST_WAVES = [1, 0, 2, 10]
FOREST_ENEMIES = {0x00: (0, PLAIN), 0x03: (32, PLAIN), 0x08: (2, 5), 0x0A: (2, PLAIN), 0x0C: (33, PLAIN), 0x10: (9, PLAIN),
                  0x11: (30, PLAIN), 0x14: (16, PLAIN), 0x25: (0, RUN), 0x2A: (2, RUN), 0x2E: (4, 3), 0x34: (33, RUN),
                  0x3B: (4, PLAIN), 0xE7: (35, PLAIN), 0xEB: (34, PLAIN)}
FOREST_RISING = (0x10, 0x14)    # (the zombies: they come up out of the ground at their place)
# its things of its list 1 (src/objects/mod_goon.c, the forest's things): a record of type THING each, its 'way' which,
# its number that game's param, its height its z, at its place on the map: 48 one on that game's scripts (E9: 0 the frog
# on the sign, 6 the small frogs hopping over the path, 7 to 9 the birds flying off at its end), 49 a piece of the moon
# (E8, looping_scenery_leaving: by its param, 4 and 7), 50 the slingshot lying (FC: a weapon's number, 64 and its
# param); and its rocks (type 01, the set 04's 06), a thing to throw of its own (the mod's type 114)
FOREST_SCRIPT, FOREST_MOON, FOREST_LAID_ITEM = 48, 49, 50
FOREST_THINGS = {0xE9: FOREST_SCRIPT, 0xE8: FOREST_MOON}
FOREST_THROWABLES = {0x06: 114}


def forest_spawns(rom_dir):
    import simpspawns
    made = []

    def add(due, x, map_y, z, kind, way, number=0, level=0, players=1, flags=0, wait=0, lst=0):
        made.append((due, record_bytes(due, x, map_y, z, kind, way, number, level, players, flags, wait, lst)))

    for record in simpspawns.decode_spawns(rom_dir, FOREST_SCENE):
        left = LEFT if record.get('side') == 'left' else 0
        due, x, map_y, z = record['trigger_value'], record['x'], record.get('map_y') or 0, record.get('z') or 0
        level, players, timing = record.get('min_level') or 0, record.get('min_players') or 1, record.get('timing') or {}
        if record['list'] == 3 and record['type'] == 0x00:          # a lock
            add(due, x, 0, 0, 0xFF, 0, record['param'], lst=3)
        elif record['list'] == 3 and record['type'] == 0x01:        # its waves
            add(due, x, 0, 0, WAVES, 0, FOREST_WAVES.index(record['param']), lst=3)
        elif record['list'] == 1 and record['type'] in FOREST_THINGS:
            add(due, x, map_y, z, THING, FOREST_THINGS[record['type']], record['param'] or 0, 0, players, PLACED, lst=1)
        elif record['list'] == 1 and record['type'] == 0xFC:
            add(due, x, map_y, z, THING, FOREST_LAID_ITEM, 64 + (record['param'] or 0), 0, players, PLACED, lst=1)
        elif record['list'] == 1 and record['type'] == 0x01 and record.get('animation') in FOREST_THROWABLES:
            add(due, x, map_y, z, FOREST_THROWABLES[record['animation']], PLAIN, 0, 0, 1, PLACED, lst=1)
        elif record['list'] == 0 and record['type'] in FOREST_ENEMIES:
            kind, way = FOREST_ENEMIES[record['type']]
            add(due, x, map_y, 0, kind, way, timing.get('run_in_frames', 0), level, players,
                left | (WEAK if timing.get('weak') else 0) | (PLACED if record['type'] in FOREST_RISING else 0))
    made.sort(key=lambda entry: entry[0])
    return struct.pack('>H', len(made)) + b''.join(data for due, data in made)


def write_stage3(rom_dir, out_dir):
    """stage3.bin: the forest's backdrop, its enemies, its floor, its camera and its waves"""
    layers = simpstage.decode_stage(rom_dir, 3)
    out, rows, used = layers_block(layers, simpstage.stage_graphics(rom_dir, 3))
    out += forest_spawns(rom_dir)
    out += floor_block(rom_dir, layers['b'])
    out += camera_block(rom_dir, 3)
    out += waves_block(rom_dir, FOREST_WAVES, FOREST_ENEMIES)
    with open(os.path.join(out_dir, 'stage3.bin'), 'wb') as file:
        file.write(out)
    print(f"stage3.bin {len(out)} bytes: {layers['a']['width']} by {layers['a']['height']} cells, {len(used)} tiles, {len(rows)} palette rows")


# Stage 3's second part, the cemetery (that game's step 7: its scene 4, its camera's slot 4): an elevator (layer B,
# 256 pixels high) going down a shaft (layer A, 2048 high: scroll.c, cemetery_scroll_update) to a corridor at its
# foot, where its boss comes out of a door. Its colours: palette set 86 and request 0880's rows (A's 64 to 67, B's 80
# to 83)
# Its list is due by the ride (how far down the elevator is: that game's cemetery_scroll, spawning.c), not the camera.
# Its enemies come onto the elevator, by their type in its list 0: F3 the goon and EE the striker that run in from a
# side of the shaft's ground going up and leap onto it (their place goon_jump_in_xs by the record's param, bit 7 one
# life), F1 the goon that comes up from under its floor (goon_from_below_xs), EF and F0 the fat goon the same two ways
# (fat_goon_jump_in_xs, fat_goon_from_below_xs), and ED the one with an umbrella floating down. The mod's way in for
# the first five: RISE (src/objects/mod_goon.c, E_RISE), its number 1 for those that run in, 0 for those from under
CEMETERY_SCENE = 4
RISE = 17
JUMP_IN_XS, FROM_BELOW_XS, FAT_JUMP_IN_XS, FAT_FROM_BELOW_XS = 0x29F9B, 0x29FAF, 0x2B9A5, 0x2B9B9
CEMETERY_ENEMIES = {0xF3: (0, RISE, 1, JUMP_IN_XS), 0xEE: (33, RISE, 1, JUMP_IN_XS), 0xF1: (0, RISE, 0, FROM_BELOW_XS),
                    0xEF: (5, RISE, 1, FAT_JUMP_IN_XS), 0xF0: (5, RISE, 0, FAT_FROM_BELOW_XS), 0xED: (2, 5, 0, None)}


def cemetery_spawns(rom_dir):
    import simpspawns
    import simpprog as Sp
    prog = Sp.load_prog(rom_dir)
    made = []
    for record in simpspawns.decode_spawns(rom_dir, CEMETERY_SCENE):
        if record['list'] != 0 or record['type'] not in CEMETERY_ENEMIES:
            continue
        kind, way, number, places = CEMETERY_ENEMIES[record['type']]
        param = record.get('param') or 0
        due = record['x']               # (the ride's: the list's x field, which the decoder took for the screen's)
        x = Sp.r16(prog, places + 2 * (param & 1)) if places else 0x100
        weak = WEAK if param & 0x80 else 0
        made.append((due, record_bytes(due, x, record.get('map_y') or 0, record.get('z') or 0, kind, way, number,
                                       record.get('min_level') or 0, record.get('min_players') or 1,
                                       weak | (PLACED if places else 0), 0, 0)))
    made.sort(key=lambda entry: entry[0])
    return struct.pack('>H', len(made)) + b''.join(data for due, data in made)


def write_stage4(rom_dir, out_dir):
    """stage4.bin: the cemetery's backdrop (its shaft, its elevator), its floor and its camera"""
    import simpprog as Sp
    prog = Sp.load_prog(rom_dir)
    layers = {'a': simpstage.decode_layer(prog, 0, 4), 'b': simpstage.decode_layer(prog, 1, 4)}
    graphics = simpstage.stage_graphics(rom_dir, 4)
    for row, colours in simpstage.stage_palette(rom_dir, 4, 0x0880).items():
        graphics['rows'][row] = colours
    out, rows, used = layers_block(layers, graphics)
    out += cemetery_spawns(rom_dir)
    out += floor_block(rom_dir, layers['b'])
    out += camera_block(rom_dir, 4)
    with open(os.path.join(out_dir, 'stage4.bin'), 'wb') as file:
        file.write(out)
    print(f"stage4.bin {len(out)} bytes: {layers['a']['width']} by {layers['a']['height']} cells, {len(used)} tiles, {len(rows)} palette rows")


# Stage 4, Moe's Tavern (that game's step 8: src/stages/stage_4.c, its scene 5, its camera's slot 5): its enemies by
# their type in its list 0, as the mod's types and ways in. Those Krustyland has too as there (KRUSTYLAND_ENEMIES),
# and its own: 06 the one with a hat waiting for the screen to come to it and stepping in, 17 the goon hidden until
# the screen comes to it and running in, 18 the one with a hat jumping in, 28 the fat goon walking in, 3A the fat goon
# standing at its place until it is seen or hit, FB the fat goon that grabs. (19 is its boss, the football player, and
# 21 and 22 its own figures, the woman bringing a goon in on her back and Barney: not yet.) Its locks (list 3 type
# 00); no waves
MOES_SCENE = 5
# its boss, the football player, the same way: his colours as his life goes by row 2 of hurt_effect_rows (his boss
# gauge's number: stage_boss_set_gauge, boss_shade_by_vitality), and the flash his program asks for when he is hit
# (0E, football_player_check_hit)
FOOTBALL_HURT_ROW = 2
FOOTBALL_EFFECTS = (0x0E,)                      # (the runtime's MOD_FOOTBALL_ numbers, in order)
LEAP = 4
MOES_ENEMIES = {**KRUSTYLAND_ENEMIES, 0x06: (1, PLAIN), 0x17: (0, RUN), 0x18: (1, LEAP), 0x28: (5, PLAIN),
                0x3A: (5, PLAIN), 0xFB: (6, PLAIN)}
MOES_PLACED = (0x3A,)           # (at its place on the map)
# its things (src/objects/mod_goon.c, Moe's Tavern's things): a record of type MOES_THING each, its 'way' which, its
# number that game's param, its height its z, at its place on the map: by their type in its list 1, the toilets'
# doors, the shops' fronts at its end, the man walking past, the belly dancer's watchers, the figure on its script,
# Bleeding Gums Murphy, Moe, the curtain that rises, the booths' scenery that comes down and that rises after the
# boss, the props; and by their type in its list 0, Barney and the woman in green
MOES_THING = 0xF9
# its things to throw, lying (by their animation: list 1 type 00, the obstacles, and type 01) as the mod's types: the
# barrel and the crate on the floor, and the two on its tables; its food (type 27: food 3, a plate, or 1, a hot dog,
# by that game's param) and the slingshot (type FC) lying, as things of its own (way 13 and 14, the number the
# mod's food's, or a weapon's)
MOES_OBSTACLES = {0x06: 44, 0x08: 65}
MOES_THROWABLES = {0x02: 66, 0x16: 67}
MOES_FOODS = {6: 3, 2: 1}
MOES_LAID_FOOD, MOES_LAID_ITEM, MOES_SLINGSHOT = 13, 14, 66
MOES_THINGS = {0x0C: 0, 0x0B: 1, 0x1D: 2, 0x20: 3, 0xE9: 4, 0xEB: 5, 0xDD: 6, 0x16: 7, 0x1F: 8, 0x21: 9, 0x3D: 10}
MOES_PEOPLE = {0x22: 11, 0x21: 12}


def moes_spawns(rom_dir):
    import simpspawns
    made = []

    def add(due, x, map_y, z, kind, way, number=0, level=0, players=1, flags=0, wait=0, lst=0):
        made.append((due, record_bytes(due, x, map_y, z, kind, way, number, level, players, flags, wait, lst)))

    for record in simpspawns.decode_spawns(rom_dir, MOES_SCENE):
        left = LEFT if record.get('side') == 'left' else 0
        due, x, map_y = record['trigger_value'], record['x'], record.get('map_y') or 0
        level, players, timing = record.get('min_level') or 0, record.get('min_players') or 1, record.get('timing') or {}
        if record['list'] == 3 and record['type'] == 0x00:          # a lock
            add(due, x, 0, 0, 0xFF, 0, record['param'], lst=3)
        elif record['list'] == 1 and record['type'] == 0x00 and record.get('animation') in MOES_OBSTACLES:
            add(due, x, map_y, record.get('z') or 0, MOES_OBSTACLES[record['animation']], PLAIN, 0, 0, 1, PLACED, lst=1)
        elif record['list'] == 1 and record['type'] == 0x01 and record.get('animation') in MOES_THROWABLES:
            add(due, x, map_y, record.get('z') or 0, MOES_THROWABLES[record['animation']], PLAIN, 0, 0, 1, PLACED, lst=1)
        elif record['list'] == 1 and record['type'] == 0x27 and record['param'] in MOES_FOODS:
            add(due, x, map_y, record.get('z') or 0, MOES_THING, MOES_LAID_FOOD, MOES_FOODS[record['param']], level,
                players, PLACED, lst=1)
        elif record['list'] == 1 and record['type'] == 0xFC:
            add(due, x, map_y, record.get('z') or 0, MOES_THING, MOES_LAID_ITEM, MOES_SLINGSHOT, 0, players, PLACED,
                lst=1)
        elif record['list'] == 1 and record['type'] in MOES_THINGS:
            add(due, x, map_y, record.get('z') or 0, MOES_THING, MOES_THINGS[record['type']], record['param'] or 0, 0,
                players, PLACED, lst=1)
        elif record['list'] == 0 and record['type'] in MOES_PEOPLE:
            add(due, x, map_y, record.get('z') or 0, MOES_THING, MOES_PEOPLE[record['type']], record['param'] or 0, 0,
                players, PLACED)
        elif record['list'] == 0 and record['type'] in MOES_ENEMIES:
            kind, way = MOES_ENEMIES[record['type']]
            add(due, x, map_y, 0, kind, way, timing.get('run_in_frames', 0), level, players,
                left | (WEAK if timing.get('weak') else 0) | (PLACED if record['type'] in MOES_PLACED else 0))
    made.sort(key=lambda entry: entry[0])
    return struct.pack('>H', len(made)) + b''.join(data for due, data in made)


def write_stage5(rom_dir, out_dir):
    """stage5.bin: Moe's Tavern's backdrop, its enemies, its floor and its camera"""
    layers = simpstage.decode_stage(rom_dir, 5)
    out, rows, used = layers_block(layers, simpstage.stage_graphics(rom_dir, 5))
    out += moes_spawns(rom_dir)
    out += block(b'SHD2', shade_block(rom_dir, rows, 0x92, FOOTBALL_HURT_ROW, FOOTBALL_EFFECTS)[4:])
    out += floor_block(rom_dir, layers['b'])
    out += camera_block(rom_dir, 5)
    with open(os.path.join(out_dir, 'stage5.bin'), 'wb') as file:
        file.write(out)
    print(f"stage5.bin {len(out)} bytes: {layers['a']['width']} by {layers['a']['height']} cells, {len(used)} tiles, {len(rows)} palette rows")


# Stage 5, Springfield Butte (that game's step 9: src/stages/stage_5.c, its scene 6, its camera's slot 6; its floor map
# from layer A): its enemies by their type in its list 0, as the mod's types and ways in: those Krustyland and Moe's
# Tavern have too, as there, and its own: 08 the one with an umbrella floating down, 2F the lumberjack, 31 the gorilla
# walking in, E6 the fat goon that grabs and jumps. (20 is its boss, the bear: not yet.) Each at its record's height,
# as that game puts them (spawn_stage_objects: its z, 80 on the plateau and the strip across the river, 240 dropping
# in). Its locks (list 3 type 00) and its waves (type 01, its list 6 of object_15_spawn_lists)
BUTTE_SCENE = 6
# its colours' effects, as the bosses': the stage's own, which its start asks for (0F: the river's colours, going round)
# and its boss's, the bear's (its colours as its life goes by row 3 of hurt_effect_rows, its gauge's number, and its
# hit's flash, 27), on the extra palette's page of its sprites (2)
BUTTE_HURT_ROW = 3
BUTTE_EFFECTS = (0x27, 0x0F)                    # (the runtime's MOD_BUTTE_ numbers, in order)
# ... and its end scene's falling water's colours going round (10, 11: rows 82's, its pictures' rows there)
BUTTE_WAVES = [6]
# its things to throw, lying, by their animation (as Moe's Tavern's): the rock, the boulder, the tree stump (05's 34, 0E,
# 10), and the stone (04's 2A)
BUTTE_OBSTACLES = {0x34: 69, 0x0E: 70, 0x10: 71}
BUTTE_THROWABLES = {0x2A: 72}
# its things that are Krustyland's (records of type THING, as KRUSTYLAND_THINGS): the tree that drops food (06), the
# one who carries a thing in (F9)
BUTTE_THINGS = {0x06: 1, 0xF9: 8}
# ... and its own (src/objects/mod_goon.c, Springfield Butte's things: their 'which' from 16 on): the gorge rocks
# (2B), the boulder (2C), the prop (3D: its 9, the bear peeking out of the bushes), that game's script 1 (E9: the
# bluebird) and Sideshow Bob (FA)
BUTTE_OWN_THINGS = {0x2B: 16, 0x2C: 17, 0x3D: 18, 0xE9: 19, 0xFA: 20}
WALK = 8
BUTTE_ENEMIES = {**MOES_ENEMIES, 0x08: (2, 5), 0x2F: (10, PLAIN), 0x31: (11, WALK), 0xE6: (8, PLAIN)}


def butte_spawns(rom_dir):
    import simpspawns
    made = []

    def add(due, x, map_y, z, kind, way, number=0, level=0, players=1, flags=0, wait=0, lst=0):
        made.append((due, record_bytes(due, x, map_y, z, kind, way, number, level, players, flags, wait, lst)))

    for record in simpspawns.decode_spawns(rom_dir, BUTTE_SCENE):
        left = LEFT if record.get('side') == 'left' else 0
        due, x, map_y = record['trigger_value'], record['x'], record.get('map_y') or 0
        level, players, timing = record.get('min_level') or 0, record.get('min_players') or 1, record.get('timing') or {}
        if record['list'] == 3 and record['type'] == 0x00:          # a lock
            add(due, x, 0, 0, 0xFF, 0, record['param'], lst=3)
        elif record['list'] == 3 and record['type'] == 0x01 and record['param'] in BUTTE_WAVES:    # its waves
            add(due, x, 0, 0, WAVES, 0, BUTTE_WAVES.index(record['param']), lst=3)
        elif record['list'] == 1 and record['type'] == 0x00 and record.get('animation') in BUTTE_OBSTACLES:
            add(due, x, map_y, record.get('z') or 0, BUTTE_OBSTACLES[record['animation']], PLAIN, 0, 0, 1, PLACED, lst=1)
        elif record['list'] == 1 and record['type'] == 0x01 and record.get('animation') in BUTTE_THROWABLES:
            add(due, x, map_y, record.get('z') or 0, BUTTE_THROWABLES[record['animation']], PLAIN, 0, 0, 1, PLACED, lst=1)
        elif record['list'] == 1 and record['type'] == 0x03:        # a running animal, as Krustyland's (its param 1:
            add(due, x, map_y, record.get('z') or 0, 37 + record['param'], PLAIN)       # the 89, the mod's type 38)
        elif record['list'] == 1 and record['type'] in BUTTE_OWN_THINGS:
            add(due, x, map_y, record.get('z') or 0, THING, BUTTE_OWN_THINGS[record['type']], record['param'] or 0, 0,
                players, PLACED, lst=1)
        elif record['list'] == 1 and record['type'] in BUTTE_THINGS:
            add(due, x, map_y, record.get('z') or 0, THING, BUTTE_THINGS[record['type']], record['param'] or 0, 0,
                players, PLACED, lst=1)
        elif record['list'] == 0 and record['type'] in BUTTE_ENEMIES:
            kind, way = BUTTE_ENEMIES[record['type']]
            add(due, x, map_y, record.get('z') or 0, kind, way, timing.get('run_in_frames', 0), level, players,
                left | (WEAK if timing.get('weak') else 0) | (PLACED if record['type'] in MOES_PLACED else 0))
    made.sort(key=lambda entry: entry[0])
    return struct.pack('>H', len(made)) + b''.join(data for due, data in made)


# ... its end scene after its closing scene (stage_5_end, bank 12): its map scene's areas 1 (the waterfall from above:
# the cliffs on layer A, the falling water and the lake below on B) and 3 (the lake's bank on A, the family afloat
# on B), with the tile banks of its area 1, in the colours of set 89's (0E89: A's rows 64 to 67, B's 82 and 83; here
# the stage's rows 8 to 13) and the sky, the backdrop's colour where neither layer has a pen (the light blue of the
# falling water, B's row 82's third, as there it is seen: here row 14). As 'CLF2': how many pictures, the sky's row, then each: its width and height in cells
# of 8, then its cells (a row after another), 4 bytes each: the tile (16 bits: past the layers' own), its row, 0
# (A's and B's of area 1, then of area 3)
BUTTE_END_AREAS, BUTTE_END_ROWS = (1, 3), (64, 65, 66, 67, 82, 83)


def butte_end_block(pictures, used, first_row, sky_row, end_rows=BUTTE_END_ROWS):
    index = {code: number for number, code in enumerate(used)}
    out = bytearray(struct.pack('>HH', len(pictures), sky_row))
    for picture in pictures:
        out += struct.pack('>HH', picture['width'], picture['height'])
        for y in range(picture['height']):
            for x in range(picture['width']):
                row = first_row + end_rows.index(int(picture['palette_row'][y][x]))
                out += struct.pack('>HBB', index[int(picture['code'][y][x])], row, 0)
    return block(b'CLF2', out)


def write_stage6(rom_dir, out_dir):
    """stage6.bin: Springfield Butte's backdrop, its enemies, its floor (from its layer A), its camera and its waves"""
    import simpprog as Sp
    prog = Sp.load_prog(rom_dir)
    layers = simpstage.decode_stage(rom_dir, 6)
    pictures = [simpstage.decode_layer(prog, layer, 'butte_end', area) for area in BUTTE_END_AREAS for layer in (0, 1)]
    end_colours = simpstage.stage_palette(rom_dir, 'butte_end')
    sky = end_colours[82][2]
    graphics = simpstage.stage_graphics(rom_dir, 6)
    out, rows, used = layers_block(layers, graphics, pictures,
                                   [end_colours[row] for row in BUTTE_END_ROWS] + [[sky] + [(0, 0, 0)] * 15], True)
    out += butte_spawns(rom_dir)
    out += butte_end_block(pictures, used, len(rows), len(rows) + len(BUTTE_END_ROWS))
    end_rows = [None] * len(rows) + list(BUTTE_END_ROWS)
    out += block(b'SHD2', shade_block(rom_dir, rows, 0xA2, BUTTE_HURT_ROW,
                                      BUTTE_EFFECTS + ((0x10, end_rows), (0x11, end_rows), (0x12, end_rows), (0x13, end_rows)))[4:])
    out += floor_block(rom_dir, layers['a'], scenery_walls(rom_dir, BUTTE_SCENE))
    out += cor_block([(len(rows) + BUTTE_END_ROWS.index(83), 7, BART_SHIRT, end_colours[83][7])])   # (Bart's shirt in its
    #                                                                       end picture, the family falling)
    out += camera_block(rom_dir, 6)
    out += waves_block(rom_dir, BUTTE_WAVES, BUTTE_ENEMIES)
    with open(os.path.join(out_dir, 'stage6.bin'), 'wb') as file:
        file.write(out)
    print(f"stage6.bin {len(out)} bytes: {layers['a']['width']} by {layers['a']['height']} cells, {len(used)} tiles, {len(rows)} palette rows")


# Stage 6, Dreamland (that game's step 11: src/stages/stage_6.c, its scene 8, its camera's slot 9; its floor map from
# layer B): its enemies by their type in its list 0, as the mod's types and ways in: F2 the devil on a cloud, FC the
# saxophone, FD the donut (by its param: with bit 7, one of its twelve ways in, kind_b7_entrances: a wait, and its
# flight across first (0 to 3), its drop from high up at the side (4 to 7) or its walk in (8 to 11)), F5 the men in
# yellow suits (by its param:
# with bit 7, one of their sixteen ways in, which also says which of the three, its number 80 and the way; else
# they come as they do on the turtle game's stages), F9 the Marge cloud (the mod's type 77, at its place on the map:
# it waits there unseen for a player), F8 its boss (the mod's type 86, at its place on the map). Its locks (list 3
# type 00). Its things of its list
# 1: the letters that fall in (F2, dreamland_obstacle: by its param, its look, its wait and its x on the screen from
# dreamland_obstacle_drops, 02DF47; the mod's types 78 to 84 by the look, mapping.py's DREAMLAND_LETTERS), at their
# place on the map, 224 up, after their wait; and the flag on its school's pole (3D, the prop 7: the mod's thing 0 of
# its own, src/objects/mod_goon.c's Dreamland's things). (List 2's 2A, that game's script 4, a sign rising behind
# the clouds, is not seen there: left out.)
DREAMLAND_SCENE = 8
MARGE_CLOUD, DROPS, FIRST_LETTER, DREAMLAND_BOSS = 77, 0x2DF47, 78, 86
DROP, FALL = 9, 18
DONUT_WAYS = (DROP, FALL, WALK)
DONUT_WAITS = (0x08, 0x20, 0x38, 0x50)         # (kind_b7_entrances' waits, the same for each way's four)
DREAMLAND_ENEMIES = {0xF2: (19, PLAIN), 0xFC: (20, PLAIN), 0xFD: (17, PLAIN)}
SUITS = (21, 21, 21, 21, 23, 23, 23, 23, 25, 25, 25, 25, 21, 21, 21, 21)     # (their sixteen ways in's kinds)


def dreamland_spawns(rom_dir):
    import simpspawns
    import simpprog
    from mapping import DREAMLAND_LETTERS
    prog = simpprog.load_prog(rom_dir)
    made = []

    def add(due, x, map_y, z, kind, way, number=0, level=0, players=1, flags=0, wait=0, lst=0):
        made.append((due, record_bytes(due, x, map_y, z, kind, way, number, level, players, flags, wait, lst)))

    for record in simpspawns.decode_spawns(rom_dir, DREAMLAND_SCENE):
        left = LEFT if record.get('side') == 'left' else 0
        due, x, map_y = record['trigger_value'], record['x'], record.get('map_y') or 0
        level, players = record.get('min_level') or 0, record.get('min_players') or 1
        if record['list'] == 3 and record['type'] == 0x00:          # a lock
            add(due, x, 0, 0, 0xFF, 0, record['param'], lst=3)
        elif record['list'] == 1 and record['type'] == 0xF2:        # a letter falling in
            look, wait, at = prog[DROPS + 4 * record['param']], prog[DROPS + 4 * record['param'] + 1], \
                struct.unpack('>H', prog[DROPS + 4 * record['param'] + 2:DROPS + 4 * record['param'] + 4])[0]
            add(due, due + at - 0x40, map_y, record.get('z') or 0, FIRST_LETTER + DREAMLAND_LETTERS.index(look & 0x7F),
                PLAIN, 0, 0, 1, PLACED, wait, lst=1)
        elif record['list'] == 1 and record['type'] == 0x3D and record['param'] == 7:      # the school's flag
            add(due, x, map_y, record.get('z') or 0, THING, 0, record['param'], 0, 1, PLACED, lst=1)
        elif record['list'] == 0 and record['type'] == 0xF8:        # its boss
            add(due, x, map_y, 0, DREAMLAND_BOSS, PLAIN, 0, 0, 1, PLACED)
        elif record['list'] == 0 and record['type'] == 0xF9:        # a Marge cloud
            add(due, x, map_y, 0, MARGE_CLOUD, PLAIN, 0, level, players, PLACED)
        elif record['list'] == 0 and record['type'] == 0xF5:        # a man in a yellow suit
            param = record['param']
            kind = SUITS[param & 0x0F] if param & 0x80 else SUITS[0]
            add(due, x, map_y, 0, kind, PLAIN, 0x80 | (param & 0x0F) if param & 0x80 else 0, level, players, left)
        elif record['list'] == 0 and record['type'] in DREAMLAND_ENEMIES:
            kind, way = DREAMLAND_ENEMIES[record['type']]
            wait, param = 0, record['param']
            if record['type'] == 0xFD and param & 0x80 and (param & 0x7F) < 12:
                way, wait = DONUT_WAYS[(param & 0x7F) // 4], DONUT_WAITS[param & 3]
            add(due, x, map_y, 0, kind, way, 0, level, players, left, wait)
    made.sort(key=lambda entry: entry[0])
    return struct.pack('>H', len(made)) + b''.join(data for due, data in made)


# ... its closing scene's second part (stage_6_wake: stage_end_show_players), the family waking on the lake's bank:
# Springfield Butte's map scene's area 3 (A the bank, B the family), in the colours of set 89's (BUTTE_END_ROWS), as
# 'CLF2' (butte_end_block); and its palette effects 12 and 13 (the water's colours going round), as 'SHD2's effects
# 0 and 1 (the runtime's MOD_DREAM_BANK_A and _B; its boss's levels before them, which nothing asks for)
DREAMLAND_WAKE_AREA = 3


def write_stage7(rom_dir, out_dir):
    """stage7.bin: Dreamland's backdrop, its enemies, its floor (from its layer B), its camera and its closing scene's
    pictures"""
    import simpprog as Sp
    prog = Sp.load_prog(rom_dir)
    pictures = [simpstage.decode_layer(prog, layer, 'butte_end', DREAMLAND_WAKE_AREA) for layer in (0, 1)]
    end_colours = simpstage.stage_palette(rom_dir, 'butte_end')
    sky = end_colours[82][2]
    layers = simpstage.decode_stage(rom_dir, 7)
    # (its layer A, the starry sky, is 64 cells wide and wraps around (the K052109's own): here repeated as wide as B)
    stars, width = layers['a'], layers['b']['width']
    for key, value in list(stars.items()):
        if isinstance(value, np.ndarray) and value.shape == (stars['height'], stars['width']):
            stars[key] = np.tile(value, (1, -(-width // stars['width'])))[:, :width]
    stars['width'] = width
    out, rows, used = layers_block(layers, simpstage.stage_graphics(rom_dir, 7), pictures,
                                   [end_colours[row] for row in BUTTE_END_ROWS] + [[sky] + [(0, 0, 0)] * 15], True)
    out += dreamland_spawns(rom_dir)
    out += butte_end_block(pictures, used, len(rows), len(rows) + len(BUTTE_END_ROWS))
    end_rows = [None] * len(rows) + list(BUTTE_END_ROWS)
    out += block(b'SHD2', shade_block(rom_dir, rows, 0xBA, BUTTE_HURT_ROW, ((0x12, end_rows), (0x13, end_rows)))[4:])
    out += floor_block(rom_dir, layers['b'])
    out += cor_block([(len(rows) + BUTTE_END_ROWS.index(83), 7, BART_SHIRT, end_colours[83][7])])   # (Bart's shirt in the
    #                                                                       family falling, as Springfield Butte's)
    out += camera_block(rom_dir, 7)
    with open(os.path.join(out_dir, 'stage7.bin'), 'wb') as file:
        file.write(out)
    print(f"stage7.bin {len(out)} bytes: {layers['a']['width']} by {layers['a']['height']} cells, {len(used)} tiles, {len(rows)} palette rows")


# ---- stage 7, Channel 6 ----
# That game's step 13 (src/stages/stage_7.c: its scene 9, its camera's slot 7; its floor map from layer B). Its
# enemies by their type in its list 0 (spawn_lists_9), as the mod's types and ways in: those of the stages before
# (Krustyland's, Moe's, the Butte's, the forest's brawler with a hat), and its own: the robot (30, the mod's 36),
# the ninjas (32 the plain one, 33 the one that fights hand to hand, 3D the one that throws stars: 14, 13, 15; their
# set A1 in this scene's palette, the extra palette's page 4) and the fat goon that punches (FA: the fat goon's
# striking behaviour, 76B2, the mod's 7). Each at its record's height (many come in on its crates, 96 up, or on its
# boss's platform, 32). Its boss (37) and its closing scene are not yet.
CHANNEL6_SCENE = 9
CHANNEL6_ENEMIES = {**BUTTE_ENEMIES, 0xE7: (35, PLAIN), 0x30: (36, PLAIN), 0x32: (14, PLAIN), 0x33: (13, PLAIN),
                    0x3D: (15, PLAIN), 0xFA: (7, PLAIN)}
# ... its ninjas' ways in, by their record's param (that game's kind_a1_entrance_steps: 0 none, it fights at once from
# the screen's side; 1 it runs in; 5 it runs in along the screen's foot and jumps up onto the floor behind it; 9 it
# dashes in), as a record's 'way': 0 none, else 1 more than the mod's way (src/objects/mod_goon.c's W_ numbers: 2
# running, 5 dashing, 7 the run and jump up)
# In its waves' lists, too: 2 appearing in smoke, 3 rising in front, 4 leaping in, 6 as two, A falling in (the mod's
# 0, 3, 4, 1 and 6)
CHANNEL6_NINJAS = (0x32, 0x33, 0x3D)
NINJA_WAYS = {0: 0, 1: 1 + 2, 2: 1 + 0, 3: 1 + 3, 4: 1 + 4, 5: 1 + 7, 6: 1 + 1, 9: 1 + 5, 0x0A: 1 + 6}
# its waves (list 3's type 01: their lists in that game's object_15_spawn_lists, as WAV1 has them, by their record's
# param): ninjas all, at its Japanese set and its boss's platform
CHANNEL6_WAVES = [7, 8, 0x0C, 0x0B]
# its things (src/objects/mod_goon.c, Channel 6's things: a record of type THING each, its 'way' which, its number that
# game's param, its height its z, at its place on the map), by their type in its list 1: the studio's doors (38:
# door_kind_12), the goons' lift (39), the cherry trees that drop apples (06: shaking_scenery, as Krustyland's orange
# tree, which 1), Kent Brockman at his desk (32) and the big screen's poster (EE: the game puts in its pair, the
# monitors'); its food (27: a plate, a burger, by that game's param) and its weapons (FC: 0 to 2) lying, as Moe's
# Tavern's (a food's number the mod's food's, a weapon's 64 more than its param)
C6_TREE, C6_DOOR, C6_LIFT, C6_KENT, C6_POSTER, C6_LAID_FOOD, C6_LAID_ITEM = 1, 40, 41, 42, 43, 44, 45
CHANNEL6_THINGS = {0x38: C6_DOOR, 0x39: C6_LIFT, 0x06: C6_TREE, 0x32: C6_KENT, 0xEE: C6_POSTER}
# its things to throw, lying, by their animation (list 1's types 01 and 2D, the one that bounces): the soda can
# (04's 04, Krustyland's: the mod's 54), the telephone (1A) and the throwing star (28): the mod's 95 and 96
CHANNEL6_THROWABLES = {0x04: 54, 0x1A: 95, 0x28: 96}
# (its list 3's type 04, at its moon set, cleared_wave: the screen held while anyone is about, a lock of none; what
#  follows it, the stage's tune again and two goons, is the game's: src/objects/mod_goon.c, channel6_frame. Its
#  bouncing props there, list 1's FB, are not yet.)
# its colours' effects (as 'SHD2's after its boss's levels: the runtime's MOD_CHANNEL6_ numbers, in order): the
# studio's lights going round all through the stage (29, its stage_7_begin's palette request: sprite colours of its
# scenery, the extra palette's page 4's row 9) and its boss's flash when hit (28)
CHANNEL6_EFFECTS = (0x29, 0x28)
CHANNEL6_HURT_ROW = 4           # (its boss's colours as his life goes: boss_shade_by_vitality's row)
# ... its end scene after its closing scene (stage_7_end, bank 12): its map scene's area 1, layer B alone (the power
# plant from afar: 36 columns of it shown), in set 8C's colours (0C8C: its row 81), over the backdrop's colour its
# palette request 7A53 sets, as 'CLF2' (butte_end_block): one picture, then the sky's row
CHANNEL6_END_AREA, CHANNEL6_END_ROWS, CHANNEL6_END_SKY = 1, (81,), 0x7A53


def channel6_spawns(rom_dir):
    import simpspawns
    from mapping import FOODS
    made = []

    def add(due, x, map_y, z, kind, way, number=0, level=0, players=1, flags=0, wait=0, lst=0):
        made.append((due, record_bytes(due, x, map_y, z, kind, way, number, level, players, flags, wait, lst)))

    for record in simpspawns.decode_spawns(rom_dir, CHANNEL6_SCENE):
        left = LEFT if record.get('side') == 'left' else 0
        due, x, map_y = record['trigger_value'], record['x'], record.get('map_y') or 0
        level, players, timing = record.get('min_level') or 0, record.get('min_players') or 1, record.get('timing') or {}
        if record['list'] == 3 and record['type'] == 0x00:          # a lock
            add(due, x, 0, 0, 0xFF, 0, record['param'], lst=3)
        elif record['list'] == 3 and record['type'] == 0x01 and record['param'] in CHANNEL6_WAVES:  # its waves
            add(due, x, 0, 0, WAVES, 0, CHANNEL6_WAVES.index(record['param']), lst=3)
        elif record['list'] == 3 and record['type'] == 0x04:        # its moon set's event: a lock while anyone is about
            add(due, x, 0, 0, 0xFF, 0, 0, lst=3)
        elif record['list'] == 1 and record['type'] in (0x01, 0x2D) and record.get('animation') in CHANNEL6_THROWABLES:
            add(due, x, map_y, record.get('z') or 0, CHANNEL6_THROWABLES[record['animation']], PLAIN, 0, 0, 1, PLACED, lst=1)
        elif record['list'] == 1 and record['type'] == 0x27:
            add(due, x, map_y, record.get('z') or 0, THING, C6_LAID_FOOD, FOODS.index(record['param']), level, players,
                PLACED, lst=1)
        elif record['list'] == 1 and record['type'] == 0xFC:
            add(due, x, map_y, record.get('z') or 0, THING, C6_LAID_ITEM, 64 + (record['param'] or 0), 0, players, PLACED,
                lst=1)
        elif record['list'] == 1 and record['type'] in CHANNEL6_THINGS:
            add(due, x, map_y, record.get('z') or 0, THING, CHANNEL6_THINGS[record['type']], record['param'] or 0, 0,
                players, PLACED, lst=1)
        elif record['list'] == 0 and record['type'] in CHANNEL6_NINJAS:
            add(due, x, map_y, record.get('z') or 0, CHANNEL6_ENEMIES[record['type']][0], NINJA_WAYS[record['param'] or 0],
                0, level, players, left)
        elif record['list'] == 0 and record['type'] in CHANNEL6_ENEMIES:
            kind, way = CHANNEL6_ENEMIES[record['type']]
            add(due, x, map_y, record.get('z') or 0, kind, way, timing.get('run_in_frames', 0), level, players,
                left | (WEAK if timing.get('weak') else 0) | (PLACED if record['type'] in MOES_PLACED else 0))
    made.sort(key=lambda entry: entry[0])
    return struct.pack('>H', len(made)) + b''.join(data for due, data in made)


def write_stage8(rom_dir, out_dir):
    """stage8.bin: Channel 6's backdrop, its enemies, its floor (from its layer B), its camera and its colours'
    effects (its boss's levels, row 4 of hurt_effect_rows, and CHANNEL6_EFFECTS), and its end scene's picture"""
    import simpprog as Sp
    prog = Sp.load_prog(rom_dir)
    layers = simpstage.decode_stage(rom_dir, 8)
    pictures = [simpstage.decode_layer(prog, 1, 'channel6_end', CHANNEL6_END_AREA)]
    end_colours = simpstage.stage_palette(rom_dir, 'channel6_end')
    out, rows, used = layers_block(layers, simpstage.stage_graphics(rom_dir, 8), pictures,
                                   [end_colours[row] for row in CHANNEL6_END_ROWS]
                                   + [[simpstage.rgb(CHANNEL6_END_SKY)] + [(0, 0, 0)] * 15], True)
    out += channel6_spawns(rom_dir)
    out += butte_end_block(pictures, used, len(rows), len(rows) + len(CHANNEL6_END_ROWS), CHANNEL6_END_ROWS)
    out += block(b'SHD2', shade_block(rom_dir, rows, 0xA3, CHANNEL6_HURT_ROW, CHANNEL6_EFFECTS)[4:])
    out += floor_block(rom_dir, layers['b'], scenery_walls(rom_dir, CHANNEL6_SCENE))
    out += camera_block(rom_dir, 8)
    out += waves_block(rom_dir, CHANNEL6_WAVES, CHANNEL6_ENEMIES, CHANNEL6_NINJAS)
    with open(os.path.join(out_dir, 'stage8.bin'), 'wb') as file:
        file.write(out)
    print(f"stage8.bin {len(out)} bytes: {layers['a']['width']} by {layers['a']['height']} cells, {len(used)} tiles, {len(rows)} palette rows")


# ---- stage 8, the Springfield Nuclear Power Plant (a first step) ----
# That game's eighth and last stage (its step 15: its scene 0B, its camera's slot 8): the plant's corridor, then Mr.
# Burns' office. Its list has no enemies but its two bosses' records and three of its scenes' objects, which are not
# here yet: its backdrop, its floor (from its layer B) and its camera alone.


# ... and its entrance scene's pictures before it (stage_8_start, bank 12): its map scene's area 0, the plant's yard
# (layer A) and the helicopter (layer B, which comes down over it), in set 91's colours (0E91: A's row 64, B's 80, 81
# and 83), as 'CLF2' (butte_end_block): the two pictures, then a black row where neither has a pen
PLANT_YARD_AREA, PLANT_YARD_ROWS = 0, (64, 80, 81, 83)
# its colours' effects (as 'SHD2's after a boss's levels, which it has no use for: the runtime's MOD_PLANT_ numbers,
# in order): the two its stage_8_begin asks for (3D and 3E: colours of its backdrop going round, the plant's lights)
PLANT_EFFECTS = (0x3D, 0x3E, 0x3F)       # (its lights; the robot's flash when it is hit)
PLANT_END_AREAS, PLANT_END_ROWS = (2, 3), (67, 82, 83)       # (its end scene's pictures, their set 8F's rows)
PLANT_SKY_ROWS = (67, 82)        # (the ending's picture's rows of its set 90)
PLANT_END = 1280                # (its map's columns across to the office's right wall: filler past it)


def write_stage9(rom_dir, out_dir):
    """stage9.bin: the power plant's backdrop, an empty list, its entrance scene's pictures, its floor (from its
    layer B) and its camera"""
    import simpprog as Sp
    prog = Sp.load_prog(rom_dir)
    layers = simpstage.decode_stage(rom_dir, 9)
    # (its pictures: 1 and 2 the yard's two layers, its entrance scene's; 3 to 6 its end scene's, the areas 2 and 3 of
    #  its map, each one's two layers: Mr. Burns and Maggie, and the family together; their rows after the stage's)
    yard = [simpstage.decode_layer(prog, layer, 'plant_yard', PLANT_YARD_AREA) for layer in (0, 1)]
    end = [simpstage.decode_layer(prog, layer, 'plant_end', area) for area in PLANT_END_AREAS for layer in (0, 1)]
    # (... and 7 and 8 the game's ending's, its map scene 8E's two layers: the night sky over the town, and the hill.
    #  The file has no rows left for their two, the set 90's 67 and 82: they are drawn with the yard's first two,
    #  which an effect of the converter's own sets to their colours when the ending begins, PLANT_SKY; with it the
    #  staff roll's text's three colours, that set's fixed layer's, in the last row, the black one)
    sky = [simpstage.decode_layer(prog, layer, 'ending', 0) for layer in (0, 1)]
    sky_colours = simpstage.stage_palette(rom_dir, 'ending')
    pictures = yard + end + sky
    yard_colours = simpstage.stage_palette(rom_dir, 'plant_yard')
    end_colours = simpstage.stage_palette(rom_dir, 'plant_end')
    # (in the family together Bart's shirt is the light blue of Maggie's suit and bow, its row 82's 7: his, below
    #  and right of her, to its 9, which the picture has no use for, his red in the show's colours: tiles of their own)
    graphics = simpstage.stage_graphics(rom_dir, 9)
    made = {}
    recolour_part(end[3], graphics['tiles'], 7, 9, lambda x, y: x >= 172 and y >= 166, made)
    if made:
        graphics = dict(graphics, tiles=np.concatenate([graphics['tiles'], np.array([made[n] for n in sorted(made)])]))
    out, rows, used = layers_block(layers, graphics, pictures,
                                   [yard_colours[row] for row in PLANT_YARD_ROWS] + [end_colours[row] for row in PLANT_END_ROWS]
                                   + [[(0, 0, 0)] * 16], True)
    out += struct.pack('>H', 0)
    index = {code: number for number, code in enumerate(used)}
    block_ = bytearray(struct.pack('>HH', len(pictures), len(rows) + len(PLANT_YARD_ROWS) + len(PLANT_END_ROWS)))
    for picture, first_row, its_rows in ([(p, len(rows), PLANT_YARD_ROWS) for p in yard]
                                         + [(p, len(rows) + len(PLANT_YARD_ROWS), PLANT_END_ROWS) for p in end]
                                         + [(p, len(rows), PLANT_SKY_ROWS) for p in sky]):
        block_ += struct.pack('>HH', picture['width'], picture['height'])
        for y in range(picture['height']):
            for x in range(picture['width']):
                block_ += struct.pack('>HBB', index[int(picture['code'][y][x])],
                                      first_row + its_rows.index(int(picture['palette_row'][y][x])), 0)
    out += block(b'CLF2', block_)
    end_rows = [None] * (len(rows) + len(PLANT_YARD_ROWS)) + list(PLANT_END_ROWS)
    def word(colour):
        return int(colour[0]) >> 3 | (int(colour[1]) >> 3) << 5 | (int(colour[2]) >> 3) << 10
    black = len(rows) + len(PLANT_YARD_ROWS) + len(PLANT_END_ROWS)
    places = [0x8000 | (len(rows) + number) * 16 + pen for number in range(len(PLANT_SKY_ROWS)) for pen in range(16)] \
        + [0x8000 | black * 16 + pen for pen in (1, 2, 8, 9, 12, 14)]     # (... and the logo's three)
    colours = [word(sky_colours[row][pen]) for row in PLANT_SKY_ROWS for pen in range(16)] \
        + [word(sky_colours[32][1]), word(sky_colours[32][2]), word(sky_colours[33][8])] + [word(sky_colours[32][pen]) for pen in (9, 12, 14)]
    sky_rows = [None] * len(rows) + list(PLANT_SKY_ROWS)
    out += block(b'SHD2', shade_block(rom_dir, rows, 0x9C, HURT_ROW, PLANT_EFFECTS + (
        (0x39, end_rows), {'places': places, 'colours': colours}, (0x3A, sky_rows),
        # (... and the logo's flash, that game's palette effect 48 on the text's row: its three colours white on
        #  every other frame, four times)
        {'places': places[-3:], 'steps': [(1, [0x7FFF] * 3 if step & 1 else colours[-3:]) for step in range(9)]}), 12)[4:])
    out += floor_block(rom_dir, layers['b'])
    # (its map's cells past the office's right wall, from PLANT_END on, are one filler tile, which that game's screen,
    #  16 narrower a side than the mod's, never comes to: its camera's last stop, 3CF, is 15 less here, the mod's
    #  screen's right edge then at the wall; WIDE's right side ends there with it)
    filler = int(layers['a']['code'][0][-1])
    assert PLANT_END == 8 * max(x + 1 for x in range(layers['a']['width'])
                                if any(int(code) != filler for code in layers['a']['code'][:, x]))
    out += cor_block([(len(rows) + len(PLANT_YARD_ROWS) + PLANT_END_ROWS.index(82), 9, BART_SHIRT, end_colours[82][7])])
    camera = camera_block(rom_dir, 9)
    stop = struct.pack('>BHBH', 0, 0x3CF, 0, 0x310)
    assert camera.count(stop) == 1
    out += camera.replace(stop, struct.pack('>BHBH', 0, PLANT_END - 320, 0, 0x310))
    with open(os.path.join(out_dir, 'stage9.bin'), 'wb') as file:
        file.write(out)
    print(f"stage9.bin {len(out)} bytes: {layers['a']['width']} by {layers['a']['height']} cells, {len(used)} tiles, {len(rows)} palette rows")


# ---- the bonus stages ----
# bonus1.bin and bonus2.bin: each bonus stage's pictures (that game's src/stages/bonus_1.c, bonus_2.c, src/bonus/):
# 1 its TV title card's screen (layer A of its map scene's area 0: the black screen and the BONUS STAGE board), 2 the
# TV set over it (layer B, area 0), 3 its contest's backdrop (layer A, area 1); bonus 2's then 4 and 5, the scene after
# it, the family in their car (8B's area 2, layers A and B: post_bonus_2_scene). As a stage's file: 'STG1' (no layers
# of its own to scroll: 1 by 1; its colours and its tiles), no list, 'CLF2' (its pictures; no sky) and 'FIX1': that
# game's fixed layer's tiles 3200 to 32FF (the results' boxes and its font: a cell's attribute B2 or F2, its tiles'
# high bits 32) in that layer's colour rows 2 and 3 as the bonus's palette set loads them (its rows 34 and 35): the
# first of the 256 tiles' number among the file's, and the two rows'; then the results' tables (BONUS_RESULTS)
BONUS_PICTURES = {1: (('bonus_1', 0, 0), ('bonus_1', 1, 0), ('bonus_1_contest', 0, 1)),
                  2: (('bonus_2', 0, 0), ('bonus_2', 1, 0), ('bonus_2_contest', 0, 1), ('bonus_car', 0, 2), ('bonus_car', 1, 2))}
BONUS_FIX_TILES, BONUS_FIX_ROWS = 0x3200, (34, 35)
# ... and for WIDE (the console's wider pictures), each picture's sides past that game's 288 columns, as far as 20:9
# shows (16 to the board's 320, then its 88; BONUS_SIDE cells), made: put in its map past its columns shown, round
# its end (the left side's at the map's end: the picture drawn going round, runtime/src/video.c). Each picture's way
# (BONUS_SIDES, in BONUS_PICTURES' order) and its first column shown, in cells: 'keep' as it is (a TV set, which goes
# round itself: a wall of them; the car scene's two, drawn no wider, its family cut at its edges), 'blank' nothing
# (the title card's screen behind its TV), 'mirror' the picture turned over at its edges (bonus 2's grass), and 'road'
# (bonus 1's): turned over above its horizon
# (BONUS_ROAD's row: hills, the river) and below it the road's lines drawn on toward the screen's edges, each pixel the
# edge's on the line from where they meet (BONUS_ROAD's points, the left's and the right's) through it
BONUS_SIDE = 13
# ... and colours of theirs in the show's: Bart's shirt red, not light blue, in the car scene's family (its row 50's
# pen 4, his alone there), as his sprites are (mapping.py's OWN_ROWS)
BONUS_COLOURS = {('bonus_car', 0x50): {4: 'f34f29'}}
BONUS_SIDES = {1: (('blank', 0), ('keep', 0), ('road', 0)),
               2: (('blank', 0), ('keep', 0), ('mirror', 0), ('keep', 0), ('keep', 0))}
BONUS_ROAD = (159, (130, 147), (157, 147))
# ... and after them bonus 2's and the results' tables there (bank 10, 021D28 to 021E29; src/bonus/wake_up.c,
# results.c): bonus 2's (021D28 to 021D9B), then the signs' hop
# (32 bytes: bonus_results_hop_speeds), the texts typed into the boxes (bonus_result_text, the computer's, then
# bonus_result_player_text and bonus_result_absent_text: letters less 30 a tile, '$' and 2 bytes moving the cursor,
# '%' the number, 0 the end) and the boxes' tiles (bonus_result_box_tiles: 8 by 7)
BONUS_RESULTS, BONUS_RESULTS_END = 0x21D28, 0x21E29     # (from bonus 2's tables before them: its gloves' places
#                                                        across by the seat, the shake, the squash, the eyes' jumps,
#                                                        the heads' places, the eyes' by the kind)


def widen_picture(picture, how, first, tiles, made):
    """A bonus stage's picture with its sides made for WIDE (BONUS_SIDES): its cells' codes and rows round its 36
    columns shown from 'first'; a made tile a code past the ROM's (made: its pens by its code)"""
    if how == 'keep':
        return picture
    wide, high = picture['width'], picture['height']
    code = np.array(picture['code'], dtype=np.int64).copy()
    row = np.array(picture['palette_row'], dtype=np.int64).copy()

    def tile(pens):
        key = np.asarray(pens, dtype=np.uint8).tobytes()
        for number, known in made.items():
            if known.tobytes() == key:
                return number
        number = len(tiles) + len(made)
        made[number] = np.asarray(pens, dtype=np.uint8).copy()
        return number

    def pens_of(number):
        return made[number] if number in made else np.asarray(tiles[number], dtype=np.uint8)

    shown = [(first + column) % wide for column in range(36)]
    left = [(first - 1 - k) % wide for k in range(BONUS_SIDE)]          # (the left side's, from the edge out)
    right = [(first + 36 + k) % wide for k in range(BONUS_SIDE)]
    assert not set(left) & set(right) and not set(left + right) & set(shown)
    if how == 'blank':
        empty = tile(np.zeros((8, 8)))
        for y in range(high):
            for x in left + right:
                code[y][x], row[y][x] = empty, 0
        return dict(picture, code=code, palette_row=row)
    # the picture's pens, its 288 columns shown, and its rows, a cell's
    pens = np.zeros((8 * high, 288), dtype=np.uint8)
    for y in range(high):
        for k, x in enumerate(shown):
            pens[8 * y:8 * y + 8, 8 * k:8 * k + 8] = pens_of(int(code[y][x]))
    horizon, (left_x, left_y), (right_x, right_y) = BONUS_ROAD
    for side, columns in ((-1, left), (1, right)):
        for y in range(high):
            edge = shown[0] if side < 0 else shown[-1]
            for k, x in enumerate(columns):
                if how == 'mirror' or (how == 'road' and 8 * y + 7 <= horizon):
                    source = shown[k] if side < 0 else shown[35 - k]
                    out = pens_of(int(code[y][source]))[:, ::-1]
                    row[y][x] = row[y][source]
                    code[y][x] = tile(out)
                    continue
                else:   # ('road', below its horizon: each pixel the edge's on the line from the point the lines meet)
                    out = np.zeros((8, 8), dtype=np.uint8)
                    vx, vy, at = (left_x, left_y, 0) if side < 0 else (right_x, right_y, 287)
                    for dy in range(8):
                        for dx in range(8):
                            px = -8 * (k + 1) + dx if side < 0 else 288 + 8 * k + dx
                            t = (at - vx) / (px - vx)
                            sy = int(round(vy + (8 * y + dy - vy) * t))
                            out[dy][dx] = pens[min(max(sy, horizon + 1), 8 * high - 1)][at]
                row[y][x] = row[y][edge]
                code[y][x] = tile(out)
    return dict(picture, code=code, palette_row=row)


def write_bonus(rom_dir, out_dir, which):
    """bonus1.bin, bonus2.bin: a bonus stage's pictures and its fixed layer's tiles"""
    import simpprog as Sp
    prog = Sp.load_prog(rom_dir)
    tiles = simpstage.tile_graphics(rom_dir)
    made = {}
    pictures = [(name, widen_picture(simpstage.decode_layer(prog, layer, name, area), how, first, tiles, made))
                for (name, layer, area), (how, first) in zip(BONUS_PICTURES[which], BONUS_SIDES[which])]
    colours = {name: simpstage.stage_palette(rom_dir, name) for name in set(name for name, _ in pictures)}
    rows = []                       # (its palette request's name, that game's row)
    for name, picture in pictures:
        for row in sorted(set(picture['palette_row'].flatten().tolist())):
            if (name, row) not in rows:
                rows.append((name, row))
    fix_rows = [('bonus_%d' % which, row) for row in BONUS_FIX_ROWS]
    rows += fix_rows
    assert len(rows) <= 16
    used = sorted(set(int(code) for _, picture in pictures for code in picture['code'].flatten()))
    index = {code: number for number, code in enumerate(used)}
    first_fix = len(used)
    out = bytearray(b'STG1' + struct.pack('>HHHH', 1, 1, len(used) + 256, len(rows)))
    for name, row in rows:
        for pen, colour in enumerate(colours[name][row]):
            new = BONUS_COLOURS.get((name, row), {}).get(pen)
            out += bytes.fromhex(new) if new else bytes(int(part) for part in colour)
    for code in used:
        out += (made[code] if code in made else tiles[code]).astype(np.uint8).tobytes()
    for code in range(BONUS_FIX_TILES, BONUS_FIX_TILES + 256):
        out += tiles[code].astype(np.uint8).tobytes()
    out += struct.pack('>HH', 0, 0)         # (its two layers' one cell each)
    out += struct.pack('>H', 0)             # (its list: none)
    clf = bytearray(struct.pack('>HH', len(pictures), 0xFFFF))
    for name, picture in pictures:
        clf += struct.pack('>HH', picture['width'], picture['height'])
        for y in range(picture['height']):
            for x in range(picture['width']):
                clf += struct.pack('>HBB', index[int(picture['code'][y][x])], rows.index((name, int(picture['palette_row'][y][x]))), 0)
    out += block(b'CLF2', clf)
    out += block(b'FIX1', struct.pack('>HBB', first_fix, rows.index(fix_rows[0]), rows.index(fix_rows[1]))
                 + prog[BONUS_RESULTS:BONUS_RESULTS_END])
    out += cor_block([(rows.index((name, row)), pen, show, colours[name][row][pen])
                      for (name, row), pens in BONUS_COLOURS.items() if (name, row) in rows for pen, show in pens.items()])
    with open(os.path.join(out_dir, 'bonus%d.bin' % which), 'wb') as file:
        file.write(out)
    print(f"bonus{which}.bin {len(out)} bytes: {len(pictures)} pictures, {len(used)} tiles and 256 of its fixed layer, {len(rows)} palette rows")


def write_stage1(rom_dir, out_dir):
    """stage.bin: Springfield's backdrop, its enemies and things, and its boss's colours"""
    layers = simpstage.decode_stage1(rom_dir)
    out, rows, used = layers_block(layers, simpstage.stage1_graphics(rom_dir))
    out += spawns(rom_dir)
    out += block(b'SHD2', shade_block(rom_dir, rows)[4:])
    out += floor_block(rom_dir, layers['b'], {**car_floor(rom_dir), **scenery_walls(rom_dir, 0)})
    out += camera_block(rom_dir, 1)
    with open(os.path.join(out_dir, 'stage.bin'), 'wb') as file:
        file.write(out)
    print(f"stage.bin {len(out)} bytes: {layers['a']['width']} by {layers['a']['height']} cells, {len(used)} tiles, {len(rows)} palette rows")

if __name__ == '__main__':
    main()
