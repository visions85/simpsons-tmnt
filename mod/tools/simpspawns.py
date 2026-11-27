#!/usr/bin/env python3
"""The Simpsons (Konami 1991), stage 1 (Downtown Springfield): what the stage puts in, where and when,
and how its scroll is held, decoded from the program ROMs.

    decode_stage1_spawns(rom_dir)  -> the list of records, in the order the game uses them
    decode_stage1_scroll(rom_dir)  -> the camera's record, the enemy limits, the scroll locks, the boss part
    flatten(records)               -> the records and their children (what doors, cars... let out) in one list
    check(rom_dir, dump_dir)       -> the list against RAM dumps of the original running (lines of text)

    python3 simp_spawns.py [--roms DIR]                 the table
    python3 simp_spawns.py --check DUMP_DIR [--roms DIR]  the check against <frame>_work_ram.bin / _tile_ram.bin

HOW THE GAME USES THE LIST (objects/spawning.c, spawn_stage_objects, run once at the stage's start and then
at each frame of play):
  * the list is walked once, front to back, through a pointer (RAM 4873); it is sorted by x;
  * each frame, first of all: if the enemies present (list 0 objects in play) are MORE than the limit of
    the level (enemy_limit), the camera's x is held and NOTHING is put in that frame;
  * else every record with x <= camera_x + 0x150 is taken, in order: skipped for good when its min_level is
    above the level, or when its object list has no free slot; else an object is made in its list with
    type = the record's type, parameter (object +0x30) = the record's param, state 0, and
        object x = x - camera_x + 0x40       (- 0x160 more when side is 'left')
        object y = 0x190 - 8 * y + camera_y
        object z = floor z = z
  * level = (players in the game - 1) + the difficulty setting (0-3; 1 in the attract mode), set each frame
    of play (stages/rank.c set_spawn_level, RAM 486B). The stage's reset does not clear it and the list's first
    walk runs before the first frame of play, so the records due at scroll 0 are judged with the level LEFT
    OVER from whatever played last (0 after power-on, as in the test runs: then those with a min_level above 0
    do not come in; the attract's demo or an earlier game leave another value). They are marked
    'stale_level'.

COORDINATES. An object's x is a screen position: the frame's pixel X = object x - 0x40 (the K053247's
window at 0x15 and the board's -43), and frame pixel X shows map pixel X + scroll_x. So a record's x IS the
map's x (the pixel of the stage's 1792-wide layers): 'x_space' is 'map' for every record of the list. A
record comes in when the scroll reaches x - 336: 48 pixels right of a 288-wide frame ('right'), or 16 pixels
left of it ('left'; the map x it shows at is then x - 352). The object's y grows up the screen: the sprite's
origin (feet) is at frame pixel Y = 376 - object y - object z, so map_y = 8 * y - 24 is the map line the
object stands on (the scroll's y is 0-31, 16 at the start) and z lifts it. After that the object lives in
screen space: the game moves it by the camera's move each frame.

Children (doors, cars and so on let more objects out) are placed at an offset from their parent:
object x = parent x + dx, object y = parent y + dy (so map_y = parent map_y - dy), z = parent z + dz; they
are let out only when MORE than min_players_over players are in the game ('min_players' = that + 1).
"""
import os
import sys

DEFAULT_ROMS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tmnt-port', 'games', 'simpsons-decomp', 'rom', 'x')
PROGRAM_ROMS = ('072-g02.16c', '072-g01.17c', '072-j13.13c', '072-j12.15c')

# ---- places in the program (flat ROM addresses as in the decomp's ram.h comments) ---------------------------
SCENE = 0                                  # step_scenes[step 2]
STEP_SCENES = 0x7E88D
GAME_STEP = 2
SPAWN_LIST_PLACES = 0x7EFBC                # words by scene: the address (bank 1B) of the word holding the list
SPAWN_BANK = 0x1B
OBJECT_LIST_SIZES = 0x7EFF4                # 4 bytes
OBJECT_LISTS = 0x7EFF8                     # 4 words (RAM)
ENEMY_LIMITS = 0x7F000                     # by level 0-7
EXTRA_ENEMIES_BY_SCENE = 0x7F008
STAGE_SLOTS = 0x2600C                      # bank 13: 3 bytes a stage (the camera record's address, a filler)
STAGE_MUSIC_LISTS = 0x7E89D                # words by scene -> a word a stage part
KIND_0F_DOOR_OPENINGS = 0x3654D            # x(2) wait list, by the door's param
DOOR_KIND_0F_ENEMY_LISTS = 0x3655D         # words -> (players, child)... 7F
DOOR_SPAWN_LISTS = 0x36454                 # the car's: words -> (players, child)... 7F
POLICE_CAR_ARRIVALS = 0x2BF69              # x_speed(2) frames kind, by the car's param
POLICE_CAR_DOORS = 0x2DC2E                 # players trigger_x wait list, by the door's param
POLICE_CAR_DOOR_LISTS = 0x2DC3E
FIREMAN_GOON_STARTS = 0x2FC59              # x(2) wait throws
DELAYED_GOON_STARTS = 0x29AD2              # wait floor_wait direction speed
DELAYED_FAT_GOON_STARTS = 0x2B8C0
GOON_ENTRANCES = 0x29B16                   # wait attributes
LOOPING_SCENERY_MOVES = 0x2FA12            # x_speed(2) animation attributes
RISING_SCENERY_CAMERA_XS = 0x2DFA1         # words
SHAKING_SCENERY_CHILDREN = (0x2DE75, 0x2DE7D, 0x2DE85)
SHAKING_SCENERY_BITS = (0x2DEC1, 0x2DEC9)
SHAKING_SCENERY_FOOD = 0x2DED5
OBJECT_16_KINDS = 0x2DE3F                  # pattern(2) kind animation, by variant
WOMAN_IN_APRON_CHILD = 0x2DFD1
GIRL_WITH_FOOD_PARTNERS = 0x2FB00          # words -> child
GIRL_WITH_FOOD_FOOD_DROPS = 0x2FB28        # words -> child
BYSTANDERS = 0x2FBCB                       # kind place animations(2)
RANDOM_POSE_FIGURES = 0x2FFAD              # kind attributes poses(2)
OBSTACLE_HEIGHTS = 0x2DDB1
WRESTLER_BEATEN_HEALTH = 0x21E71           # by players - 1
SETUPS = {                                 # object setups: kind animation box(2) life points
    'goon': 0x7F1A8, 'shovel_goon': 0x29E81, 'fat_goon': 0x2B64C, 'fireman_goon': 0x2FC53,
    'police_car': 0x2BF63, 'police_car_door': 0x2DC28, 'door_kind_0f': 0x36547, 'car_doors': 0x3644E,
    'kid_in_sunglasses': 0x36430, 'throwable': 0x2DCB9, 'bouncing_throwable': 0x2DF25,
    'heavy_obstacle': 0x2DDCD, 'solid_scenery': 0x2DDDF, 'platform_scenery': 0x2DCDB,
    'shaking_scenery': 0x2DEAD, 'rising_scenery': 0x2DFA5, 'looping_scenery': 0x2FA0C,
    'woman_in_apron': 0x2DFD9, 'woman_in_apron_device': 0x2DFBB, 'girl_with_food': 0x2FAFA,
    'bystander': 0x2FBD9, 'bluebird': 0x2FF65, 'random_pose_figure': 0x2FFA7,
}

# ---- numbers that are in the program's code, not in its tables (read in the decomp) --------------------------
SPAWN_LEAD = 0x150                         # a record is due when x <= camera_x + 0x150
OBJECT_X_ORIGIN = 0x40                     # object x = map x - camera_x + 0x40
LEFT_SHIFT = 0x160                         # a 'left' record comes in 0x160 further left
OBJECT_Y_BASE = 0x190                      # object y = 0x190 - 8 * y + camera_y
SPRITE_Y_BASE = 376                        # frame pixel Y of the sprite origin = 376 - object y - object z
CAR_CAMERA_X = 0x120                       # car_doors_wait_for_scroll, kid_in_sunglasses_wait_for_scroll
FIREMAN_CAMERA_X = 0x3D0                   # fireman_goon_wait_camera
BOSS_ENTRY = {'object_x': 0xE0, 'object_y': 0x82, 'z': '0x100 - camera_y', 'z_speed': -0x100, 'health': 0xC0,
              'kind': 0x94, 'partner': {'list': 2, 'type': 0x00, 'kind': 0x0F, 'animation': 0x91,
                                        'object_x': 0xE0, 'object_y': 0x80, 'z': '0x158 - camera_y'}}
BOSS_ARENA_MAP_X = (0x57F - 0x40 + 1, 0x69F - 0x40 - 1)   # wrestler_keep_in_area: object x + camera x in 57F..69F
BOSS_KIND = 0x94                           # seen in RAM (the wrestler's animations are set by its own table)

# ---- RAM (for the check) --------------------------------------------------------------------------------
RAM_GAME_STEP, RAM_STEP_PHASE = 0x4803, 0x4804
RAM_PLAYER_COUNT, RAM_LEVEL, RAM_SPAWN_NEXT = 0x4857, 0x486B, 0x4873
RAM_STAGE_PART, RAM_CAMERA_ENTRY, RAM_CAMERA_X_HELD = 0x4880, 0x48A4, 0x48A7
RAM_CAMERA_X, RAM_CAMERA_Y = 0x48AC, 0x48B2
TILE_RAM_ENEMIES_PRESENT, TILE_RAM_ENEMIES_ALLOWED = 0x1876, 0x1885   # (variables kept in the K052109's RAM)
PLAY_PHASE = 4                             # step_phase while stage 1 plays

LIST_NAMES = {0: 'enemies', 1: 'objects', 2: 'child objects', 3: 'stage event'}

# what each type of each list is: handler in the decomp, what it is, the decomp's own comment on its way in
TYPES = {
    (0, 0x00): ('enemy_goon_run', 'goon, plain', 'goon',
                "The plain goon's handler (enemy type 0): ... A goon's first frame: sets it up (with 1 life "
                "when its spawn gave it a starting state) and starts it thinking."),
    (0, 0x02): ('fireman_goon_update', 'kind 90 enemy that throws things', 'fireman_goon',
                "Runs the kind 90 enemy of stage 1 that throws things: its entrance, then the enemies' shared "
                "fight. / Waits for the camera to reach 03D0, then shows the enemy in play ... After its wait, "
                "walks out diagonally (direction E0, speed 40)."),
    (0, 0x03): ('goon_close_grabber', 'goon, grabs at close range', 'goon',
                "A goon whose behaviour (029808) grabs at close range most of the time (type 03; stages 1-3 "
                "and 5)."),
    (0, 0x0C): ('goon_striker', 'goon, never grabs', 'goon',
                "A goon whose behaviour (029860) never grabs: strikes close, jumps or walks up to strike from "
                "afar (type 0C; most stages, and bank 15's timed lists)."),
    (0, 0x0D): ('shovel_goon', 'goon with a shovel', 'shovel_goon',
                "A goon with a shovel (type 0D): set up, then the enemies' states."),
    (0, 0x16): ('goon_step_out', 'goon stepping out of a door', 'goon',
                "A goon that strikes its entrance pose (getting out of the police car when its spawn's bit 7 "
                "is set) and walks up onto the floor (type 16)."),
    (0, 0x1D): ('goon_delayed', 'goon out of the car, after a wait', 'goon',
                "A goon hidden for a while that then comes in by a direction and a speed onto the floor "
                "(type 1D)."),
    (0, 0x1F): ('wrestler_update', "stage 1's boss, the wrestler", None,
                "Runs stage 1's boss, the wrestler ... The wrestler's entrance: once the camera's flag from "
                "the stage record clears, drops it in from above with its partner object, sets its health and "
                "says a boss is in."),
    (0, 0x25): ('goon_rush_in', 'goon that runs in', 'goon',
                "A goon that runs in toward its target for the frames its spawn gives (type 25), then fights."),
    (0, 0x2C): ('fat_goon_delayed_update', 'fat goon out of the car, after a wait', 'fat_goon',
                "Runs the fat goon that shows after a wait and moves onto the floor, then fights."),
    (0, 0xE9): ('police_car_update', 'the police car (two objects: kinds C3 and C4)', 'police_car',
                "Runs the police car by its step: drives in, stops, then reacts to the players' hits. / "
                "Drives in (holding the scroll in stage 1), then stops and tells the doors and bystanders."),
    (0, 0xEB): ('goon_keeps_away', 'goon, keeps its distance', 'goon',
                "A goon whose behaviour (0298B8) grabs close but mostly keeps its distance further off "
                "(type EB; most stages)."),
    (1, 0x00): ('obstacle_update', 'obstacle (pick up, throw, break)', 'heavy_obstacle',
                "Runs an obstacle that raises the floor under it and can be picked up, thrown and broken."),
    (1, 0x01): ('throwable_update', 'small throwable object', 'throwable',
                "Runs a small object lying in the stage that a player can pick up and throw at the enemies."),
    (1, 0x05): ('platform_scenery_update', 'kind 0F scenery with its own floor', 'platform_scenery',
                "Runs the kind 0F scenery of stage 1 that sets its shape in the floor as it scrolls in."),
    (1, 0x06): ('shaking_scenery_update', 'scenery that drops food when hit', 'shaking_scenery',
                "Runs the scenery that shakes when a player hits it, dropping food five times."),
    (1, 0x08): ('woman_in_apron_update', 'kind 87 character and her device', 'woman_in_apron',
                "Runs the kind 87 character that wanders near its device and runs to it when the device is "
                "hit."),
    (1, 0x0C): ('door_kind_0f_run', 'door that lets goons out', 'door_kind_0f',
                "The kind-0F door (5280 type 0C, stage 1 and stage 4) ... Waits until the door's x on the "
                "screen comes below the place it opens at. ... Lets out its list of enemies."),
    (1, 0x11): ('solid_scenery_update', 'solid scenery (no one walks into it)', 'solid_scenery',
                "Runs a piece of stage 1's scenery that no one can walk into, gone once off screen."),
    (1, 0x12): ('car_doors_run', 'car whose doors let enemies out', 'car_doors',
                "The car whose doors open and let enemies out (5280 type 12, kind 0F police_car_and_doors, "
                "stage 1) ... Waits until the stage has scrolled to 120, then 44 frames more."),
    (1, 0x15): ('random_pose_figure_update', 'figure striking random poses', 'random_pose_figure',
                "Runs a figure of stage 1 that strikes a pose picked at random."),
    (1, 0x16): ('rising_scenery_update', 'scenery that rises at a scroll', 'rising_scenery',
                "Runs the scenery that rises out of the stage once the camera reaches it."),
    (1, 0x1A): ('police_car_door_update', 'door that opens when the police car stops', 'police_car_door',
                "Runs a door of the police car, which lets goons out once the car has stopped."),
    (1, 0x1C): ('bluebird_update', 'small kind A0 creature (bird)', 'bluebird',
                "Runs the small kind A0 creature that comes in or is launched from the shaking scenery and "
                "runs off."),
    (1, 0x23): ('shaken_bit_update', 'bit falling off the shaking scenery', None, ''),
    (1, 0x25): ('looping_scenery_update', 'scenery moving across and round again', 'looping_scenery',
                "Runs stage 1's scenery that moves across the screen and comes round again."),
    (1, 0x26): ('woman_in_apron_device_update', "the kind 87 character's device", 'woman_in_apron_device', ''),
    (1, 0x29): ('bystander_update', 'bystander who flees the police car', 'bystander',
                "Runs a bystander of stage 1 who flees when the police car stops."),
    (1, 0x2A): ('kid_in_sunglasses_run', 'kind 93 passer-by', 'kid_in_sunglasses',
                "The kind-93 passer-by of stage 1 (5280 type 2A) ... Waits until the stage has scrolled to "
                "120. / Runs right (x speed 0200, animation 82) for 44 frames."),
    (1, 0x2D): ('bouncing_throwable_update', 'throwable that bounces once', 'bouncing_throwable',
                "Runs a throwable that bounces once when it lands."),
    (1, 0x30): ('girl_with_food_update', 'kind A5 character who drops food', 'girl_with_food',
                "Runs the kind A5 character that walks in, maybe with a partner, and drops food."),
    (2, 0x0E): ('food_jump_out_update', 'food jumping out of the scenery', None, ''),
    (2, 0x12): ('dropped_food_update', 'food dropped by the kind A5 character', None, ''),
    (3, 0x00): ('scroll_lock_update', 'SCROLL LOCK: holds the scroll while enemies > param', None,
                "Runs the stage event that holds the scroll while there are more enemies than its count."),
}


def load_prog(rom_dir):
    return b''.join(open(os.path.join(rom_dir, name), 'rb').read() for name in PROGRAM_ROMS)


def place(bank, cpu):
    """The flat ROM address of a CPU address: 8000-FFFF the fixed program, 6000-7FFF the bank's window."""
    cpu &= 0xFFFF
    return 0x78000 + cpu - 0x8000 if cpu >= 0x8000 else bank * 0x2000 + cpu - 0x6000


def r16(p, a):
    return p[a] << 8 | p[a + 1]


def _s8(v):
    return v - 256 if v > 127 else v


def _s16(v):
    return v - 65536 if v > 32767 else v


def _near(p, table, word):
    """A word read in a banked table is an address in that table's own bank."""
    return place(table >> 13, word)


def _setup(p, name):
    a = SETUPS[name]
    return {'kind': p[a], 'animation': p[a + 1], 'box': r16(p, a + 2), 'life': p[a + 4], 'points': p[a + 5]}


def _child(p, a):
    """A child object record: dx(2) dy(2) dz list param type."""
    return {'rom': a, 'dx': _s16(r16(p, a)), 'dy': _s16(r16(p, a + 2)), 'dz': p[a + 4], 'list': p[a + 5],
            'param': p[a + 6], 'type': p[a + 7]}


def _child_list(p, a):
    """(players, child) records up to a 7F byte: let out when MORE than 'players' players are in the game."""
    out = []
    while p[a] != 0x7F:
        c = _child(p, a + 1)
        c['min_players_over'] = p[a]
        c['min_players'] = p[a] + 1
        out.append(c)
        a += 9
    return out


def _describe(rec, p):
    """Fills in name, what, entry, kind (the animation set) of a record from its list and type."""
    key = (rec['list'], rec['type'])
    name, what, setup, entry = TYPES.get(key, ('?', '?', None, ''))
    rec['list_name'] = LIST_NAMES[rec['list']]
    rec['name'], rec['what'], rec['entry'] = name, what, entry
    rec['kind'] = rec['animation'] = rec['life'] = None
    if setup:
        s = _setup(p, setup)
        rec['kind'], rec['animation'], rec['life'] = s['kind'], s['animation'], s['life']
    if key == (0, 0x1F):
        rec['kind'] = BOSS_KIND


def _goon_timing(p, rec):
    """What the param of an enemy means (timing and strength)."""
    t, param = rec['type'], rec['param']
    timing = {}
    if rec['list'] != 0:
        return timing
    if t in (0x00, 0x03, 0x0C, 0x0D, 0xEB):
        timing['weak'] = param != 0                       # 1 health instead of the setup's life
        if param:
            rec['life'] = 1
    elif t in (0x25, 0x29, 0x2A, 0x34):                 # (the goon's, the one with a shovel's, with an umbrella's,
        timing['run_in_frames'] = param                   #  the striker's: goons.c, goon_rush_in_start)
        timing['run_in_speed'] = 0x200                    # runs at x speed 0x200 (2 pixels a frame) toward its target
    elif t == 0x02:
        a = FIREMAN_GOON_STARTS + 4 * param
        timing.update({'wait_camera_x': FIREMAN_CAMERA_X, 'start_object_x': r16(p, a), 'wait_frames': p[a + 2],
                       'throws': p[a + 3], 'walk_out': {'direction': 0xE0, 'speed': 0x40}})
    elif t == 0xE9:
        a = POLICE_CAR_ARRIVALS + 4 * param
        timing.update({'x_speed': _s16(r16(p, a)), 'drive_frames': p[a + 2], 'holds_scroll_while_driving': True})
        rec['kind'] = p[a + 3]
    elif t == 0x16:
        a = GOON_ENTRANCES + 2 * (param & 0x7F)
        timing.update({'pose_first': bool(param & 0x80), 'wait_frames': p[a], 'attributes': p[a + 1],
                       'then': 'walks down the screen (y speed -0x100) onto the floor'})
    elif t in (0x1D, 0x2C):
        a = (DELAYED_GOON_STARTS if t == 0x1D else DELAYED_FAT_GOON_STARTS) + 4 * param
        timing.update({'hidden_frames': p[a], 'floor_wait': p[a + 1], 'direction': p[a + 2], 'speed': p[a + 3]})
    elif t == 0x1F:
        timing.update({'waits_for': 'the camera at its end (scroll x 1359: the stage record\'s second entry)',
                       'entry': BOSS_ENTRY,
                       'beaten_at_health_by_players': list(p[WRESTLER_BEATEN_HEALTH:WRESTLER_BEATEN_HEALTH + 4]),
                       'arena_map_x': BOSS_ARENA_MAP_X})
    return timing


def _make_child(p, parent, c, trigger, note=''):
    rec = {'index': None, 'rom': c['rom'], 'trigger': 'parent', 'trigger_value': trigger, 'parent': parent['index'],
           'list': c['list'], 'type': c['type'], 'param': c['param'],
           'dx': c['dx'], 'dy': c['dy'], 'dz': c['dz'],
           'x': parent['x'] + c['dx'] + parent.get('child_x_shift', 0), 'x_space': 'map', 'side': 'parent',
           'y': None, 'map_y': parent['map_y'] - c['dy'] - parent.get('start_adjust', {}).get('dy', 0),
           'z': parent['z'] + c['dz'] + parent.get('start_adjust', {}).get('dz', 0),
           'min_level': 0, 'min_players': c.get('min_players', 1), 'flags': None, 'children': [], 'note': note}
    _describe(rec, p)
    rec['timing'] = _goon_timing(p, rec)
    return rec


def _object_details(p, rec):
    """Timing, start adjustments and children of a list 1 (objects) or list 3 record."""
    t, param = rec['type'], rec['param']
    timing, adjust, children = {}, {}, []
    if rec['list'] == 3:
        timing['holds_scroll_while_enemies_over'] = param
        return timing, adjust, children
    if rec['list'] != 1:
        return timing, adjust, children
    if t == 0x0C:                                        # the door
        a = KIND_0F_DOOR_OPENINGS + 4 * param
        open_x, wait, which = r16(p, a), p[a + 2], p[a + 3]
        timing.update({'opens_when_object_x_below': open_x, 'opens_at_scroll_x': rec['x'] + OBJECT_X_ORIGIN - open_x + 1,
                       'open_wait': wait, 'after': '16 frames a goon let out (24 if none), then it closes'})
        lst = _near(p, DOOR_KIND_0F_ENEMY_LISTS, r16(p, DOOR_KIND_0F_ENEMY_LISTS + 2 * which))
        children = [_make_child(p, rec, c, 'the door opens (its object x < 0x%X: scroll x >= %d), after its '
                                'animation' % (open_x, timing['opens_at_scroll_x'])) for c in _child_list(p, lst)]
    elif t == 0x12:                                      # the car
        timing.update({'wait_scroll_x': CAR_CAMERA_X, 'then_frames': 44,
                       'then': 'doors open (16 frames), hold, 32 frames, an 8-frame shake, then its enemies '
                               '(about 108 frames after the scroll reaches 288, seen in RAM)'})
        lst = _near(p, DOOR_SPAWN_LISTS, r16(p, DOOR_SPAWN_LISTS + 2 * param))
        children = [_make_child(p, rec, c, 'about 108 frames after scroll x >= %d' % CAR_CAMERA_X)
                    for c in _child_list(p, lst)]
    elif t == 0x1A:                                      # a door the police car opens
        a = POLICE_CAR_DOORS + 4 * param
        need, trigger_x, wait, which = p[a], p[a + 1], p[a + 2], p[a + 3]
        rec['min_players'] = max(1, need)
        timing.update({'needs_players': need, 'wait_after_car_stops': wait, 'trigger_x_field': trigger_x << 4})
        lst = _near(p, POLICE_CAR_DOOR_LISTS, r16(p, POLICE_CAR_DOOR_LISTS + 2 * which))
        children = [_make_child(p, rec, c, '%d frames after the police car stops' % wait) for c in _child_list(p, lst)]
        if need:
            for c in children:
                c['min_players'] = max(c['min_players'], need)
    elif t == 0x08:                                      # the kind 87 character
        adjust = {'object_x': 0x18E, 'dy': -6}
        timing.update({'walks_in': {'x_speed': -0x100, 'frames': 0x40}, 'home_map_x': rec['x'] - 0x30})
        children = [_make_child(p, rec, _child(p, WOMAN_IN_APRON_CHILD), 'with its parent')]
    elif t == 0x06:                                      # the shaking scenery (the tree)
        adjust = {'dy': -2}
        variant = param & 0x7F
        if param & 0x80 and variant == 1:
            children = [_make_child(p, rec, _child(p, a), 'with its parent',
                                    'launched when the scenery\'s object x < 0x160')
                        for a in SHAKING_SCENERY_CHILDREN]
        k = OBJECT_16_KINDS + 4 * (0 if param & 0x80 else param)
        rec['kind'], rec['animation'] = p[k + 2], p[k + 3]
        pattern = _near(p, OBJECT_16_KINDS, r16(p, k))
        timing.update({'food_drops': 5, 'food_params_last_to_first': list(p[pattern:pattern + 5]),
                       'food_param_rule': 'the food\'s param is the pattern byte, or 0 when the players in the '
                                          'game are <= byte >> 2'})
        food = _make_child(p, rec, _child(p, SHAKING_SCENERY_FOOD), 'each time a player hits it (5 times)')
        bit = _make_child(p, rec, _child(p, SHAKING_SCENERY_BITS[0]), 'when hit from above')
        children += [food, bit]
    elif t == 0x30:                                      # the kind A5 character
        timing.update({'walks_in': {'x_speed': -0x100, 'frames': 0x40}})
        if not param & 0x80:
            partner = _near(p, GIRL_WITH_FOOD_PARTNERS, r16(p, GIRL_WITH_FOOD_PARTNERS + 2 * (param & 3)))
            c = _make_child(p, rec, _child(p, partner), 'with its parent')
            c['min_players'] = 3
            children.append(c)
        drop = _near(p, GIRL_WITH_FOOD_FOOD_DROPS, r16(p, GIRL_WITH_FOOD_FOOD_DROPS + 2 * (param & 0x7F)))
        children.append(_make_child(p, rec, _child(p, drop), 'when it stops (if a player made it drop its food)'))
    elif t == 0x25:
        a = LOOPING_SCENERY_MOVES + 4 * param
        adjust = {'object_x': 0x1A0}
        timing.update({'x_speed': _s16(r16(p, a)), 'attributes': p[a + 3]})
        rec['animation'] = p[a + 2]
    elif t == 0x16:
        timing.update({'rises_at_scroll_x': r16(p, RISING_SCENERY_CAMERA_XS + 2 * param), 'z_speed': 0x200,
                       'frames': 0x40, 'holds_scroll_while_rising': True})
    elif t == 0x11:
        adjust = {'dz': 0x4C}
    elif t == 0x05:
        adjust = {'object_x': 0x1BF, 'dy': -2}
    elif t == 0x00:
        adjust = {'dy': -2}
        rec['animation'] = param
        timing.update({'floor_height_steps': p[OBSTACLE_HEIGHTS + (param >> 1)]})
    elif t == 0x01:
        rec['animation'] = param
    elif t == 0x2A:
        timing.update({'wait_scroll_x': CAR_CAMERA_X, 'then': 'runs right at x speed 0x200 for 44 frames, turns '
                       'away, walks down, stops 64 frames, dashes left and leaves'})
    elif t == 0x29:
        a = BYSTANDERS + 4 * param
        rec['kind'] = p[a]
        timing.update({'flees_when': 'the police car stops', 'place': (p[a + 1] & 0x7F) << 4,
                       'faces_left': bool(p[a + 1] & 0x80)})
    elif t == 0x15:
        a = RANDOM_POSE_FIGURES + 4 * param
        rec['kind'] = p[a]
    elif t == 0x1C:
        if param & 0x80 and not param & 0x7F:
            timing['sits'] = True                         # animation 83, where its record puts it
    return timing, adjust, children


def spawn_list_address(p, scene=SCENE):
    """The flat ROM address of the scene's spawn list."""
    return place(SPAWN_BANK, r16(p, place(SPAWN_BANK, r16(p, SPAWN_LIST_PLACES + 2 * scene))))


def decode_stage1_spawns(rom_dir=DEFAULT_ROMS):
    """Stage 1's spawn list (decode_spawns of its scene)."""
    return decode_spawns(rom_dir, SCENE)


def decode_spawns(rom_dir=DEFAULT_ROMS, scene=SCENE):
    """A scene's spawn list (scene 0 stage 1's, 1 stage 2's) as records (dicts), in the order the game uses them.
    Of the children and the timings, those of stage 1's types are worked out. A record:
      index          its number in the list (the game takes them strictly in this order)
      rom            the flat ROM address of its 8 bytes: x(2) y z flags param min_level type
      trigger        'scroll' (children: 'parent')
      trigger_value  the scroll x (0-1359) from which it is due: max(0, x - 336)   (children: a text)
      at_start       True when it is due at the stage's start (scroll 0)
      list           0 enemies, 1 objects, 2 child objects, 3 the stage event; list_name
      type           the object type number (object +1), within its list
      name, what, entry   the decomp's handler, what it is, the decomp's comment on its way in
      kind, animation, life   its animation set, first animation and health where the program's tables say
      x, x_space     its x as the program has it; x_space is 'map' (see the module's text)
      side           'right' (comes in 48 px right of the frame) or 'left' (16 px left of it)
      enter_frame_x  the frame pixel X it is made at when taken on time: 336 or -16
      y              the list's y byte; object_y = 0x190 - 8*y (+ camera y); map_y = 8*y - 24 (its floor line)
      z              its height above the floor (object z and floor z)
      param          the byte the program puts in object +0x30 (its 'state' byte in the decomp's struct)
      flags          the list's flags byte: bits 2-3 the list, bit 7 left; bits 0-1 are not read by the program
      min_level      the level it needs: (players - 1) + difficulty setting must be >= this
      stale_level    True for the records due at the start with a min_level above 0: judged with the level left
                     over from before the stage (0 after power-on: they do not come in then)
      timing         what the type does with its param: waits, frames, speeds (by type)
      start_adjust   what its first frame changes: 'object_x' (a screen x that replaces its x), 'dy', 'dz'
      children       the records of what it lets out (same fields; dx dy dz offsets, min_players)"""
    p = load_prog(rom_dir)
    a = spawn_list_address(p, scene)
    records = []
    while p[a] != 0xFF:
        x, y, z, flags, param, level, typ = r16(p, a), _s8(p[a + 2]), p[a + 3], p[a + 4], p[a + 5], p[a + 6], p[a + 7]
        left = bool(flags & 0x80)
        rec = {'index': len(records), 'rom': a, 'trigger': 'scroll', 'trigger_value': max(0, x - SPAWN_LEAD),
               'at_start': x <= SPAWN_LEAD, 'list': flags >> 2 & 3, 'type': typ, 'param': param,
               'x': x, 'x_space': 'map', 'side': 'left' if left else 'right',
               'enter_frame_x': SPAWN_LEAD - (LEFT_SHIFT if left else 0),
               'y': y, 'object_y': OBJECT_Y_BASE - 8 * y, 'map_y': 8 * y - (OBJECT_Y_BASE - SPRITE_Y_BASE),
               'z': z, 'flags': flags, 'min_level': level, 'min_players': 1,
               'stale_level': x <= SPAWN_LEAD and level > 0}
        _describe(rec, p)
        rec['timing'] = _goon_timing(p, rec)
        timing, adjust, children = _object_details(p, rec)
        rec['timing'].update(timing)
        rec['start_adjust'] = adjust
        if rec['type'] == 0x02 and rec['list'] == 0:
            rec['start_adjust'] = {'dy': 2}
        rec['children'] = children
        for n, c in enumerate(children):
            c['index'] = '%d.%d' % (rec['index'], n)
        records.append(rec)
        a += 8
    return records


def flatten(records):
    """The records with their children after them."""
    out = []
    for rec in records:
        out.append(rec)
        out.extend(rec['children'])
    return out


def level_of(players, difficulty_setting=1):
    """The level the min_level of a record is compared with."""
    return ((players - 1) & 3) + difficulty_setting


def decode_stage1_scroll(rom_dir=DEFAULT_ROMS):
    """How stage 1's scroll runs and is held:
      camera        the stage record's entries: the first lets the camera go right only, up to 'x'; the second
                    (the boss part) keeps it between left_stop and right_stop
      enemy_limit   by level 0-7: with MORE enemies than this in play the scroll x is held and no record comes in
      locks         the list's scroll locks (list 3 type 00): from scroll x 'trigger_value' on the scroll is
                    held while more than 'enemies_over' enemies are in play; then the lock is gone
      boss          where the boss part starts and what it does
      music         the sound command of each stage part (0 the stage, 1 from the boss's entry)"""
    p = load_prog(rom_dir)
    record = place(STAGE_SLOTS >> 13, r16(p, STAGE_SLOTS + 3 * 0))
    entries = []
    a = record
    for n in range(2):
        x, data = r16(p, a), r16(p, a + 2)
        d = place(STAGE_SLOTS >> 13, data)
        entries.append({'rom': a, 'x': x, 'data_rom': d,
                        'right_check': (p[d], r16(p, d + 1)), 'left_check': (p[d + 3], r16(p, d + 4)),
                        'down_check': (p[d + 6], r16(p, d + 7)), 'up_check': (p[d + 9], r16(p, d + 10)),
                        'main_layer': p[d + 12], 'other_layer_ratio': p[d + 13],
                        'stage_scrolls_on': p[d + 18]})
        a += 4
    first, second = entries
    camera = {
        'start': {'x': 0, 'y': 0x10},
        'entries': entries,
        'part_1': {'right_to': first['x'], 'left': 'never (the players\' push left is dropped)',
                   'y_range': (first['up_check'][1], first['down_check'][1])},
        'part_2': {'from_scroll_x': first['x'], 'left_stop': second['left_check'][1],
                   'right_stop': second['right_check'][1]},
    }
    limits = [p[ENEMY_LIMITS + n] + p[EXTRA_ENEMIES_BY_SCENE + SCENE] for n in range(8)]
    records = decode_stage1_spawns(rom_dir)
    locks = [{'index': r['index'], 'x': r['x'], 'trigger_value': r['trigger_value'], 'enemies_over': r['param']}
             for r in records if r['list'] == 3 and r['type'] == 0]
    boss = next(r for r in records if (r['list'], r['type']) == (0, 0x1F))
    music = place(0, r16(p, STAGE_MUSIC_LISTS + 2 * SCENE))
    return {
        'camera': camera, 'enemy_limit': limits, 'locks': locks,
        'other_holds': ['the police car while it drives in (list 0 type E9, records %s: 64 and 80 frames)'
                        % [r['index'] for r in records if (r['list'], r['type']) == (0, 0xE9)],
                        'the rising scenery while it rises (list 1 type 16, record %s: 64 frames from scroll x %d)'
                        % ([r['index'] for r in records if (r['list'], r['type']) == (1, 0x16)][0],
                           r16(p, RISING_SCENERY_CAMERA_XS))],
        'boss': {'record': boss['index'], 'made_at_scroll_x': boss['trigger_value'],
                 'enters_at_scroll_x': first['x'], 'entry': BOSS_ENTRY, 'arena_map_x': BOSS_ARENA_MAP_X,
                 'beaten_at_health_by_players': list(p[WRESTLER_BEATEN_HEALTH:WRESTLER_BEATEN_HEALTH + 4]),
                 'on_entry': 'boss_arrived: the stage part goes to 1 and its music plays',
                 'on_defeat': 'boss_beaten, the step\'s next phase (the enemies cleared, the players leave)'},
        'music': {'part_0_stage': r16(p, music), 'part_1_boss': r16(p, music + 2)},
        'object_lists': [{'list': n, 'name': LIST_NAMES[n], 'ram': r16(p, OBJECT_LISTS + 2 * n),
                          'slots': p[OBJECT_LIST_SIZES + n]} for n in range(4)],
    }


# ---- the table ------------------------------------------------------------------------------------------
def _timing_text(rec):
    t = rec['timing']
    bits = []
    for key in ('weak', 'run_in_frames', 'wait_camera_x', 'start_object_x', 'wait_frames', 'throws', 'x_speed',
                'drive_frames', 'pose_first', 'hidden_frames', 'direction', 'speed', 'holds_scroll_while_enemies_over',
                'opens_at_scroll_x', 'open_wait', 'wait_scroll_x', 'then_frames', 'needs_players',
                'wait_after_car_stops', 'rises_at_scroll_x', 'food_drops', 'food_params_last_to_first',
                'floor_height_steps', 'sits', 'home_map_x', 'place'):
        if key in t and t[key] not in (False, None):
            bits.append('%s=%s' % (key, t[key]))
    if rec.get('start_adjust'):
        bits.append('start:%s' % ','.join('%s%+d' % (k, v) if k != 'object_x' else 'screen_x=%d' % v
                                           for k, v in rec['start_adjust'].items()))
    return ' '.join(bits)


def table_lines(rom_dir=DEFAULT_ROMS):
    records = decode_stage1_spawns(rom_dir)
    scroll = decode_stage1_scroll(rom_dir)
    lines = ['The Simpsons, stage 1: spawn list at ROM %06X, %d records (+ %d children)'
             % (records[0]['rom'], len(records), sum(len(r['children']) for r in records)),
             '%-5s %-6s %-4s %-2s %-4s %-5s %-5s %-5s %-4s %-3s %-3s %-3s %-4s %s'
             % ('#', 'scroll', 'list', 'ty', 'kind', 'x', 'side', 'map_y', 'z', 'par', 'lvl', 'pl', 'what', 'timing')]
    for rec in flatten(records):
        child = rec['trigger'] == 'parent'
        kind = '%02X' % rec['kind'] if rec['kind'] is not None else '--'
        lines.append('%-5s %-6s %-4d %02X %-4s %-5s %-5s %-5d %-4d %02X  %-3s %-3s %s%s%s'
                     % (('  ' if child else '') + str(rec['index']),
                        'child' if child else rec['trigger_value'], rec['list'], rec['type'], kind,
                        rec['x'] if rec['x'] is not None else 'par', rec['side'], rec['map_y'], rec['z'], rec['param'],
                        rec['min_level'], rec['min_players'], rec['what'],
                        ' (STALE LEVEL: due at the start, judged with the level left from before)' if rec.get('stale_level') else '',
                        ('  [' + _timing_text(rec) + ']') if _timing_text(rec) else ''))
        if child:
            lines.append('        when: %s' % rec['trigger_value'])
    lines.append('')
    c = scroll['camera']
    lines.append('scroll: starts at x %d y %d; right only up to x %d; scroll y %d-%d; then the boss part: x kept in '
                 '%d-%d' % (c['start']['x'], c['start']['y'], c['part_1']['right_to'], c['part_1']['y_range'][0],
                            c['part_1']['y_range'][1], c['part_2']['left_stop'], c['part_2']['right_stop']))
    lines.append('enemy limit by level 0-7 (held, and no spawns, while MORE enemies than this): %s'
                 % scroll['enemy_limit'])
    lines.append('level = players - 1 + difficulty setting (0-3)')
    for lock in scroll['locks']:
        lines.append('scroll lock (record %d): from scroll x %d, held while more than %d enemies'
                     % (lock['index'], lock['trigger_value'], lock['enemies_over']))
    lines.append('other holds: %s' % '; '.join(scroll['other_holds']))
    b = scroll['boss']
    lines.append('boss: record %d made at scroll x %d, enters when the scroll reaches %d (object x %d y %d, falling '
                 'from z = 256 - scroll y); arena map x %d-%d; beaten at health <= %s of %d by players'
                 % (b['record'], b['made_at_scroll_x'], b['enters_at_scroll_x'], b['entry']['object_x'],
                    b['entry']['object_y'], b['arena_map_x'][0], b['arena_map_x'][1],
                    b['beaten_at_health_by_players'], b['entry']['health']))
    lines.append('music: sound command %04X at the stage\'s start, %04X when the boss comes in'
                 % (scroll['music']['part_0_stage'], scroll['music']['part_1_boss']))
    lines.append('object lists: %s' % ', '.join('%d %s at %04X x %d' % (o['list'], o['name'], o['ram'], o['slots'])
                                                 for o in scroll['object_lists']))
    counts = {}
    for rec in flatten(records):
        key = (rec['list'], rec['type'])
        counts.setdefault(key, [0, 0, rec])
        counts[key][1 if rec['trigger'] == 'parent' else 0] += 1
    lines.append('')
    lines.append('types: list type kind  in-list children  what')
    for key in sorted(counts):
        n, m, rec = counts[key]
        lines.append('  %d %02X %-4s %3d %3d  %s (%s)' % (key[0], key[1], '%02X' % rec['kind'] if rec['kind'] is not None
                                                        else '--', n, m, rec['what'], rec['name']))
    return lines


# ---- the check against the original running --------------------------------------------------------------
def _dump_frames(dump_dir):
    frames = []
    for name in os.listdir(dump_dir):
        if name.endswith('_work_ram.bin'):
            frames.append(int(name.split('_')[0]))
    return sorted(frames)


def _objects(work, lists):
    out = []
    for number, (ram, slots) in lists.items():
        for slot in range(slots):
            o = ram + slot * 0x60 - 0x4000
            if work[o] > 1:
                out.append({'list': number, 'slot': slot, 'flags': work[o], 'type': work[o + 1], 'state': work[o + 2],
                            'kind': work[o + 4], 'x': _s16(work[o + 0x0C] << 8 | work[o + 0x0D]),
                            'y': _s16(work[o + 0x11] << 8 | work[o + 0x12]), 'z': _s16(work[o + 0x16] << 8 | work[o + 0x17]),
                            'param': work[o + 0x30], 'x_speed': work[o + 0x0F] << 8 | work[o + 0x10]})
    return out


# types an object of a record may show later (a goon that came in by its own way goes on as a plain one, ...)
LATER_TYPES = {(0, 0x25): {0x00}, (0, 0x16): {0x00}, (0, 0x1D): {0x00}}
STILL_TYPES = {(1, 0x11), (1, 0x0C), (1, 0x12), (1, 0x1A), (1, 0x06), (1, 0x16), (1, 0x15), (1, 0x2D), (1, 0x01),
               (1, 0x00), (1, 0x29)}                      # objects that stay where the list puts them


def check(rom_dir=DEFAULT_ROMS, dump_dir='.', frames=None, verbose=False):
    """Compares the list with RAM dumps of the original (<frame>_work_ram.bin: RAM 4000-5FFF, and
    <frame>_tile_ram.bin for the enemies' count). Returns the lines of its report. Three checks:
      pointer   the game's spawn pointer against the number of records the list says are due at that scroll;
      present   every object in the enemies', objects' and event lists against the records taken so far
                (its type, and for the objects that stay put its map x, y and z);
      births    with dumps of consecutive frames: each record the pointer passed against the new object;
      arrivals  with dumps at most 8 frames apart from the stage's start: the objects seen coming in, by type,
                against the list's count for the level and the players (this is what checks min_level and
                the children's min_players).
    Also: the game's enemy limit against the table's, and every frame the scroll is held against the causes
    the decoder names."""
    p = load_prog(rom_dir)
    records = decode_stage1_spawns(rom_dir)
    scroll = decode_stage1_scroll(rom_dir)
    lists = {o['list']: (o['ram'], o['slots']) for o in scroll['object_lists']}
    list_cpu = r16(p, place(SPAWN_BANK, r16(p, SPAWN_LIST_PLACES + 2 * SCENE)))
    limits = scroll['enemy_limit']
    all_frames = _dump_frames(dump_dir)
    frames = [f for f in (frames or all_frames) if f in set(all_frames)]
    lines = []
    stat = {'frames': 0, 'ptr_one_frame': 0, 'lock_at_once': 0, 'ptr_equal': 0, 'ptr_behind_held': 0, 'ptr_bad': 0, 'present': 0, 'explained': 0,
            'still': 0, 'still_x': 0, 'still_y': 0, 'still_z': 0, 'births_expected': 0, 'births_found': 0,
            'births_x': 0, 'births_y': 0, 'births_z': 0, 'skipped_level': 0, 'skipped_level_ok': 0, 'full': 0,
            'limit_frames': 0, 'limit_ok': 0, 'held_frames': 0, 'held_explained': 0}
    unexplained, bad_births, levels_seen, cam_y_seen = {}, [], set(), set()
    previous = None
    arrivals, slots_before, last_frame, last_taken, players_seen, dense, first_taken = {}, None, None, 0, set(), True, None
    for frame in frames:
        work = open(os.path.join(dump_dir, '%d_work_ram.bin' % frame), 'rb').read()
        tile_path = os.path.join(dump_dir, '%d_tile_ram.bin' % frame)
        tile = open(tile_path, 'rb').read() if os.path.exists(tile_path) else None

        def ram8(a):
            return work[a - 0x4000]

        def ram16(a):
            return work[a - 0x4000] << 8 | work[a - 0x4000 + 1]
        if ram8(RAM_GAME_STEP) != GAME_STEP or ram8(RAM_STEP_PHASE) != PLAY_PHASE:
            previous = None
            continue
        stat['frames'] += 1
        cam, cam_y, level = ram16(RAM_CAMERA_X), ram16(RAM_CAMERA_Y), ram8(RAM_LEVEL)
        levels_seen.add(level)
        cam_y_seen.add(cam_y)
        taken = (ram16(RAM_SPAWN_NEXT) - list_cpu) // 8
        due = sum(1 for r in records if r['x'] <= cam + SPAWN_LEAD)
        enemies = tile[TILE_RAM_ENEMIES_PRESENT] if tile else None
        allowed = tile[TILE_RAM_ENEMIES_ALLOWED] if tile else None
        held = ram8(RAM_CAMERA_X_HELD) != 0
        objects = _objects(work, lists)
        # --- arrivals: an object in a slot that was free, or held another type, in the dump before
        players_seen.add(ram8(RAM_PLAYER_COUNT))
        now = {(o['list'], o['slot']): o['type'] for o in objects}
        if last_frame is not None and frame - last_frame > 8:
            dense = False
        for slot_key, typ in now.items():
            if slots_before is None or slots_before.get(slot_key) != typ:
                arrivals[(slot_key[0], typ)] = arrivals.get((slot_key[0], typ), 0) + 1
        slots_before, last_frame, last_taken = now, frame, taken
        first_taken = taken if first_taken is None else first_taken
        # --- the enemy limit and the hold
        if tile:
            stat['limit_frames'] += 1
            stat['limit_ok'] += allowed == limits[min(level, 7)]
            if held:
                stat['held_frames'] += 1
                lock = next((o for o in objects if o['list'] == 3 and o['type'] == 0), None)
                car = any(o['list'] == 0 and o['type'] == 0xE9 and o['state'] == 1 for o in objects)
                rising = any(o['list'] == 1 and o['type'] == 0x16 and o['state'] == 2 for o in objects)
                counts = [enemies] + ([previous['enemies']] if previous and previous['enemies'] is not None else [])
                stat['held_explained'] += bool(car or rising or any(
                    n > allowed or (lock and n > lock['param']) for n in counts))
        # --- the pointer
        due_last_frame = sum(1 for r in records if r['x'] <= (previous['cam'] if previous and
                             frame - previous['frame'] == 1 else cam - 4) + SPAWN_LEAD)
        if taken == due:
            stat['ptr_equal'] += 1
        elif due_last_frame <= taken < due:
            stat['ptr_one_frame'] += 1                     # (the spawns run before the frame's scroll)
        elif taken < due and (held or (tile and enemies > allowed)):
            stat['ptr_behind_held'] += 1
        elif taken < due and previous and previous['held']:
            stat['ptr_behind_held'] += 1                   # (the frame the hold ends: the spawns come next frame)
        else:
            stat['ptr_bad'] += 1
            if verbose:
                lines.append('frame %d: pointer at record %d, the scroll %d says %d' % (frame, taken, cam, due))
        # --- the objects present
        for o in objects:
            if o['list'] == 2:
                continue
            stat['present'] += 1
            key = (o['list'], o['type'])
            candidates = []
            for rec in flatten(records[:taken]):
                rkey = (rec['list'], rec['type'])
                if rkey == key or o['type'] in LATER_TYPES.get(rkey, ()) and rec['list'] == o['list']:
                    candidates.append(rec)
            if not candidates:
                unexplained[key] = unexplained.get(key, 0) + 1
                continue
            stat['explained'] += 1
            if key in STILL_TYPES and not o['x_speed']:
                map_x = o['x'] + cam - OBJECT_X_ORIGIN
                best = min((c for c in candidates if c['trigger'] == 'scroll'), key=lambda c: abs(c['x'] - map_x),
                           default=None)
                if best is None:
                    continue
                adjust = best.get('start_adjust', {})
                stat['still'] += 1
                stat['still_x'] += map_x == best['x']
                stat['still_y'] += o['y'] - cam_y in (best['object_y'], best['object_y'] + adjust.get('dy', 0))
                stat['still_z'] += o['z'] in (best['z'], best['z'] + adjust.get('dz', 0))
                if verbose and map_x != best['x']:
                    lines.append('frame %d: list %d type %02X at map x %d, record %d has %d'
                                 % (frame, o['list'], o['type'], map_x, best['index'], best['x']))
        # --- the births
        if previous and frame - previous['frame'] == 1 and taken > previous['taken']:
            old = {(o['list'], o['slot']): o for o in previous['objects']}
            new = [o for o in objects if (o['list'], o['slot']) not in old
                   or old[(o['list'], o['slot'])]['type'] != o['type']]
            for rec in records[previous['taken']:taken]:
                if rec['min_level'] > previous['level']:
                    stat['skipped_level'] += 1
                    others = [r for r in records[previous['taken']:taken] if r is not rec and
                              (r['list'], r['type']) == (rec['list'], rec['type']) and r['min_level'] <= previous['level']]
                    made = sum(1 for o in new if (o['list'], o['type']) == (rec['list'], rec['type']))
                    stat['skipped_level_ok'] += made <= len(others)
                    continue
                stat['births_expected'] += 1
                match = next((o for o in new if (o['list'], o['type']) == (rec['list'], rec['type'])), None)
                if match is None:
                    free = lists[rec['list']][1] - sum(1 for o in previous['objects'] if o['list'] == rec['list'])
                    if rec['list'] == 3 and free > 0 and previous['enemies'] is not None \
                            and enemies <= rec['param']:
                        stat['lock_at_once'] += 1          # (a lock with few enough enemies goes away at once)
                        stat['births_expected'] -= 1
                    elif free <= 0:
                        stat['full'] += 1
                    else:
                        bad_births.append('frame %d: record %d (list %d type %02X) not found'
                                          % (frame, rec['index'], rec['list'], rec['type']))
                    continue
                new.remove(match)
                stat['births_found'] += 1
                adjust = rec.get('start_adjust', {})
                speed = _s16(match['x_speed'])
                want_x = rec['x'] - (LEFT_SHIFT if rec['side'] == 'left' else 0)
                got_x = match['x'] + cam - OBJECT_X_ORIGIN
                ok_x = abs(match['x'] - adjust['object_x']) <= 8 \
                    if 'object_x' in adjust else abs(got_x - want_x) <= max(1, abs(speed) >> 8) + 1
                ok_y = abs(match['y'] - cam_y - rec['object_y'] - adjust.get('dy', 0)) <= 2 \
                    or abs(match['y'] - cam_y - rec['object_y']) <= 2
                ok_z = match['z'] in (rec['z'], rec['z'] + adjust.get('dz', 0))
                stat['births_x'] += ok_x
                stat['births_y'] += ok_y
                stat['births_z'] += ok_z
                if not (ok_x and ok_y and ok_z):
                    bad_births.append('frame %d: record %d (list %d type %02X): object x %d (map %d, list %d) y %d '
                                      '(list %d) z %d (list %d)' % (frame, rec['index'], rec['list'], rec['type'],
                                                                    match['x'], got_x, want_x, match['y'] - cam_y,
                                                                    rec['object_y'], match['z'], rec['z']))
        previous = {'frame': frame, 'taken': taken, 'objects': objects, 'level': level, 'held': held, 'cam': cam,
                    'enemies': enemies}

    def pct(a, b):
        return '%d of %d (%.1f%%)' % (a, b, 100.0 * a / b) if b else 'none'
    lines.append('dumps: %d frames of stage 1\'s play in %s; levels seen %s; scroll y seen %d-%d'
                 % (stat['frames'], dump_dir, sorted(levels_seen), min(cam_y_seen or [0]), max(cam_y_seen or [0])))
    lines.append('pointer: equal to the records due by the scroll in %s; one frame behind (the scroll just got there) '
                 'in %d; behind while the scroll is held in %d; unexplained in %d'
                 % (pct(stat['ptr_equal'], stat['frames']), stat['ptr_one_frame'], stat['ptr_behind_held'],
                    stat['ptr_bad']))
    lines.append('enemy limit: the game\'s limit equals the table\'s for the level in %s'
                 % pct(stat['limit_ok'], stat['limit_frames']))
    lines.append('holds: frames with the scroll held %d, explained (enemies over the limit, a lock, the police car, '
                 'the rising scenery) %s'
                 % (stat['held_frames'], pct(stat['held_explained'], stat['held_frames'])))
    lines.append('present: objects in lists 0, 1 and 3 whose type a taken record (or its children) accounts for: %s'
                 % pct(stat['explained'], stat['present']))
    if unexplained:
        lines.append('  not accounted for: %s' % ', '.join('list %d type %02X x%d' % (k[0], k[1], v)
                                                           for k, v in sorted(unexplained.items())))
    lines.append('still objects (scenery, doors, throwables at rest): map x exact %s; y %s; z %s'
                 % (pct(stat['still_x'], stat['still']), pct(stat['still_y'], stat['still']),
                    pct(stat['still_z'], stat['still'])))
    if dense and first_taken is not None and first_taken <= 6 and len(levels_seen - {0}) == 1 \
            and len(players_seen) == 1:
        level, players = max(levels_seen), max(players_seen)
        expected = {}
        for rec in records[:last_taken]:
            if rec['min_level'] > (0 if rec['at_start'] else level):
                continue
            expected[(rec['list'], rec['type'])] = expected.get((rec['list'], rec['type']), 0) + 1
            for c in rec['children']:
                if c['min_players'] <= players and rec.get('min_players', 1) <= players and c['list'] != 2 \
                        and c['type'] not in (0x23,):
                    expected[(c['list'], c['type'])] = expected.get((c['list'], c['type']), 0) + 1
        # (not compared: the scroll locks, gone at once when the enemies are few; the bits knocked off the scenery)
        keys = sorted(k for k in set(expected) | set(arrivals) if k[0] != 2 and k not in ((3, 0x00), (1, 0x23)))
        same = sum(1 for k in keys if expected.get(k, 0) == arrivals.get(k, 0))
        lines.append('arrivals by type at level %d with %d players (objects seen coming in / the list\'s count for '
                     'that level and those players; the pointer got to record %d): %d of %d types equal, %d of %d '
                     'objects: %s; scroll locks seen %d of %d'
                     % (level, players, last_taken, same, len(keys), sum(arrivals.get(k, 0) for k in keys),
                        sum(expected.get(k, 0) for k in keys),
                        ' '.join('%d:%02X=%d/%d' % (k[0], k[1], arrivals.get(k, 0), expected.get(k, 0)) for k in keys),
                        arrivals.get((3, 0), 0), expected.get((3, 0), 0)))
    if stat['births_expected'] or stat['skipped_level']:
        lines.append('births (consecutive frames): records passed with the level reached %d: object made %s '
                     '(%d more found their list full, %d scroll locks went away at once); x %s; y %s; z %s'
                     % (stat['births_expected'], pct(stat['births_found'], stat['births_expected'] - stat['full']),
                        stat['full'], stat['lock_at_once'], pct(stat['births_x'], stat['births_found']),
                        pct(stat['births_y'], stat['births_found']), pct(stat['births_z'], stat['births_found'])))
        lines.append('records passed with the level too low: %d, none made in %s'
                     % (stat['skipped_level'], pct(stat['skipped_level_ok'], stat['skipped_level'])))
        lines.extend('  ' + b for b in bad_births)
    return lines


def main(arguments):
    rom_dir = DEFAULT_ROMS
    if '--roms' in arguments:
        rom_dir = arguments[arguments.index('--roms') + 1]
    if '--check' in arguments:
        dump_dir = arguments[arguments.index('--check') + 1]
        print('\n'.join(check(rom_dir, dump_dir, verbose='--verbose' in arguments)))
        return
    print('\n'.join(table_lines(rom_dir)))


if __name__ == '__main__':
    main(sys.argv[1:])
