"""Which Simpsons animation each turtle animation slot shows.

A turtle's animation set is a table by (routine, state); the slots (6, 0-3) are its throw of a held enemy again,
by the enemy's colour. Each slot names the Simpsons player animation (the index in a character's animation table,
which the four share) whose frames replace the turtle's; build_simpsons.plan has the forms a choice takes. A
dict gives a choice by character, '*' for the others.

What the turtle's slots are comes from the frames themselves (mod/tools/sheets.py draws them) and from the
names of the turtle's states in tmntarcade-decomp's src/objects/turtles.c.
"""

# (name, the Simpsons player kind, the turtle whose moves and timing the character takes)
CHARACTERS = (
    ("lisa", 3, 0),     # long reach, as Leonardo
    ("bart", 2, 1),     # as Michelangelo
    ("marge", 0, 2),    # the longest reach, as Donatello
    ("homer", 1, 3),    # bare hands, as Raphael
)

STAND, WALK_FRONT, WALK_BACK = 0, 1, 2
JUMP_UP, JUMP_TOP, JUMP_DOWN = 3, 4, 5
CARRY = 16                      # standing with the arms up
ATTACK, ATTACK_2, SWING, THRUST = 48, 64, 53, 54
AIR_ATTACK = 49
DASH, STOMP = 69, 70             # attacks too: the dash's wide swing, and the one down from the air
# the jump attack marks no strike frame for three of them
JUMP_ATTACK = {'homer': ('strike', 57, 6), 'bart': ('strike', 57, 3), 'lisa': ('strike', 57, 4), '*': 57}
CROUCH = 61
KNOCKED_DOWN, DROPPING = 84, 86  # knocked off its feet (in the air, then lying); falling upright
DIZZY, RECOIL, LYING = 73, 77, 78
HURT, HURT_2, HURT_3 = 80, 81, 82
ROLL, FLATTENED, GET_UP = 83, 84, 85
BURNT, SHOCKED = 88, 89
RISE, RISE_FRONT, CHEER, STARS = 92, 93, 94, 95

MAPPING = {
    # routine 0: standing
    (0, 0): STAND, (0, 1): STAND, (0, 2): STAND, (0, 3): STAND, (0, 4): STAND,
    # routine 1: walking, towards the screen and away from it
    (1, 0): WALK_FRONT, (1, 1): WALK_BACK, (1, 2): WALK_FRONT, (1, 3): WALK_BACK,
    # routine 2: the jump's poses, the somersault and the roll after it
    (2, 0): JUMP_UP, (2, 1): JUMP_UP, (2, 2): JUMP_TOP, (2, 3): JUMP_DOWN,
    (2, 4): ('cycle', ROLL), (2, 5): ('cycle', ROLL),
    # routine 3: attacks. They are each turtle's own, so a character's follow the turtle it plays as:
    #   0-2 the combo's three blows, 3 its last, 4 another on the ground
    #   5   the throw of a held enemy (no attack box): overhead, then thrown in its last two frames (the
    #       animation is 6 frames for Leonardo and Raphael, 7 for the other two)
    #   6   a kick; 7 an upward blow (Leonardo), the kick again (Michelangelo, Donatello), a roll along the
    #       ground that ends in a kick (Raphael)
    #   8   an attack in the air (a kick on the ground for Raphael); 9-11 the jump's attacks
    # A press of the attack button always shows the character's weapon: the swing, the thrust and the dash's wide
    # swing for the three who carry one (the plain attacks 48 and 64 are a poke and a kick); Homer has his fists
    (3, 0): {'homer': ('seq', [(SWING, 1), (SWING, 2), (SWING, 3), (SWING, 3), (SWING, 4)]), '*': SWING},
    (3, 1): {'homer': ATTACK_2, '*': THRUST},
    (3, 2): {'homer': THRUST, '*': SWING},
    (3, 3): {'homer': SWING, '*': DASH},
    (3, 4): {'homer': THRUST, '*': SWING},
    (3, 5): {'lisa': ('seq', [(CARRY, 0)] * 4 + [(ATTACK, -1)] * 2),
             'homer': ('seq', [(CARRY, 0)] * 4 + [(ATTACK, -1)] * 2),
             '*': ('seq', [(CARRY, 0)] * 5 + [(ATTACK, -1)] * 2)},
    (3, 6): {'homer': JUMP_ATTACK['homer'], '*': SWING},
    (3, 7): {'homer': ('seq', [(ROLL, 0), (ROLL, 1), (ROLL, 2), (ROLL, 3), (ROLL, 0), (ROLL, 1), (ROLL, 2), (57, 6)]),
             'marge': SWING, '*': THRUST},
    (3, 8): {'homer': JUMP_ATTACK['homer'], '*': STOMP},
    (3, 9): JUMP_ATTACK, (3, 10): JUMP_ATTACK, (3, 11): JUMP_ATTACK,
    # routine 4: what happens to a turtle
    (4, 0): HURT, (4, 1): HURT_2, (4, 2): HURT_3,               # hit: flinches and recovers
    (4, 3): RECOIL,                                             # hit and staggering back
    (4, 4): ('seq', [(KNOCKED_DOWN, 0), (KNOCKED_DOWN, 0), (KNOCKED_DOWN, 1)]),     # knocked back in the air,
    (4, 5): ('seq', [(KNOCKED_DOWN, 1), (KNOCKED_DOWN, 2), (KNOCKED_DOWN, 3)]),     # then down
    (4, 6): RISE, (4, 9): RISE,                                 # back on its feet
    (4, 7): ('cycle', ROLL), (4, 8): ('cycle', ROLL),           # tumbling along the ground
    (4, 10): ('seq', [(KNOCKED_DOWN, 0), (KNOCKED_DOWN, 0), (KNOCKED_DOWN, 1), (KNOCKED_DOWN, 1), (KNOCKED_DOWN, 2)]),
    (4, 11): DIZZY,                                             # up again, dazed
    (4, 12): FLATTENED, (4, 14): FLATTENED, (4, 19): FLATTENED, # down on the ground
    (4, 13): ('cycle', HURT_2), (4, 15): ('cycle', HURT_2),     # trembling
    (4, 16): DIZZY, (4, 17): ('cycle', STARS),                  # sitting, seeing stars
    (4, 18): RISE,
    (4, 20): STAND, (4, 21): STAND, (4, 22): STAND, (4, 23): STAND,
    (4, 24): GET_UP, (4, 25): RISE, (4, 26): RISE_FRONT,        # getting up, from its back and from its front
    (4, 27): CROUCH,
    (4, 28): ('seq', [(BURNT, 0)]),                             # frozen in a block of ice
    (4, 29): BURNT,
    (4, 30): ('cycle', SHOCKED),
    (4, 31): ('cycle', DIZZY),
    # into an open manhole and out again: falls, sinks into it, is gone a while, then comes up out of it
    (4, 32): ('sink', [(DROPPING, 0, None), (DROPPING, 0, 0.5), (DROPPING, 0, 0.15), (STAND, 0, 0), (STAND, 0, 0),
                       (STAND, 0, 0.1), (STAND, 0, 0.25), (STAND, 0, 0.4), (STAND, 0, 0.6)]),
    (4, 33): ('cycle', HURT),                                   # hopping
    (4, 34): ('cycle', HURT_2), (4, 36): ('cycle', HURT),       # held by an enemy
    (4, 35): ('seq', [(HURT_2, 0), (HURT_2, 1), (HURT_2, 0), (HURT_2, 1), (HURT_2, 0), (SHOCKED, 0)]),
    (4, 37): FLATTENED,
    (4, 38): ('seq', [(HURT_2, 0)]),
    (4, 39): ('cycle', HURT_3),                                 # shaking a Mouser off its hand
    (4, 40): GET_UP,
    (4, 41): ('seq', [(ROLL, 0), (ROLL, 1), (ROLL, 2), (ROLL, 3)] * 2 + [(GET_UP, -1), (STAND, 0)]),
    (4, 42): ('seq', [(FLATTENED, 0), (FLATTENED, 1), (FLATTENED, 2), (FLATTENED, 3), (LYING, 0)]),
    (4, 43): ('seq', [(LYING, 0)]),
    # routine 5: a gun the game never uses
    (5, 0): STAND,
}
# (6, 0-3): the throw again, the enemy in its hands in each of the Foot soldiers' four colours
for colour in range(4):
    MAPPING[(6, colour)] = MAPPING[(3, 5)]

# The slots whose frames show something besides the turtle, in another palette, which the character's frames
# keep: the enemy it holds overhead to throw, the Foot soldier that holds it, the Mouser that bites its hand
KEEP_OTHERS = {(3, 5), (6, 0), (6, 1), (6, 2), (6, 3), (4, 34), (4, 36), (4, 38), (4, 39)}
# How much higher (in pixels) than the turtle's the character's frames hold those things
HELD_RAISE = {}


# ---- The characters' own moves (what the Simpsons program's tables say; the four characters share them) ----
# The attack moves on the ground that play as they do in their own game: the turtle's move number, the animation,
# and its attack box on the frames the animation marks as its hits (how far in front its middle is, and half its
# width: player_attack_boxes, by the move's state). Their frames and how long each shows are the animation's own.
NATIVE_ATTACKS = {
    0: (53, 18, 18),            # the swing (state 09)
    1: (54, 18, 18),            # the second swing (state 0A)
    2: (55, 0, 36),             # the combo's third move, all around (state 0B)
    4: (56, 0, 36),             # the combo's last move (state 0C)
}
ATTACK_DEPTH, ATTACK_HEIGHT_FROM, ATTACK_HEIGHT = 4, 28, 16      # (the turtles' own, for every attack on the ground)
# An extra character's own box there, one for its blows and for the blows on it (objects/collisions.c, boxes_overlap):
# 6 deep (half), 48 high from its feet (its middle 24 up, half of it 24); a blow's box keeps that depth and height, its
# width and place the move's. The jump attacks' box is 4 deep (player_start_jump_attack)
OWN_DEPTH, OWN_HEIGHT_FROM, OWN_HEIGHT, AIR_DEPTH = 6, 24, 24, 4
# The combo while its swings land: the swing, the second swing, the third move, three times over, the last time
# ending on the last move (object_1c_move_steps: 0 1 2 0 1 2 0 1 2 3). As the turtle game keeps a combo: three
# moves each, by the round (the fourth is never taken). There is no attack behind there: with an enemy behind, the
# same (src/objects/mod_moves.c turns the character to it as it strikes, as there)
COMBOS = ([0, 1, 2], [0, 1, 2], [0, 1, 4], [0, 1, 2],
          [0, 1, 2], [0, 1, 2], [0, 1, 4], [0, 1, 2])
# Walking: 2 pixels a frame every way (player_walk_velocities), as the turtle game keeps its speeds (across, across
# on a diagonal, up or down, up or down on a diagonal), in 256ths of a pixel
WALK_SPEEDS = (512, 512, 512, 512)

# The attacks in the air (the turtle's moves 8 to 11): the animation's frames as there, with the box on every frame
# (when it strikes is the runtime's, as there: src/objects/mod_moves.c). The last value is the strike frame where the
# animation marks none (a weapon's: how long until it strikes)
#   8        both buttons: the jump kick (its box from the kick's own code: 16 wide, 8 in front)
#   9, 10    an attack from high in a jump, 11 from low: the plain swing's animation in the air (09's, C5: 69; every
#            third and with left or right held 0A's, C6: 70, which mod_moves.c shows in its place), 8 wide, 8 in
#            front (player_start_jump_attack)
NATIVE_AIR = {
    8: (57, 8, 16, {'homer': 6, 'bart': 3, 'lisa': 4}),
    9: (69, 8, 8, None),
    10: (70, 8, 8, None),
    11: (69, 8, 8, None),
}
AIR_HEIGHT_FROM, AIR_HEIGHT, AIR_HOLD = 12, 16, 120        # (the turtles' own box heights in the air)
# The swung weapons' boxes there (player_attack_boxes, states 6 and 7: player_start_swing): how far in front, half
# the width
WEAPON_BOXES = {6: (18, 22), 7: (32, 24)}

# The extra characters' own animations, as that game shows them (mod/tools/build_simpsons.py, own_moves_block): its
# animation numbers 0 to OWN_ANIMATIONS - 1. Standing and walking (and with a weapon in hand, its standing, walking
# and jumping) in place of the turtle's, for the turtle's slots that show them (OWN_SLOTS); the jump's three, the
# idle one, held, the game over and the blows' reactions for src/objects/mod_moves.c
OWN_ANIMATIONS = 96
OWN_SLOTS = ((0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 0), (1, 1), (1, 2), (1, 3))
OWN_MOVES = (0, 1, 2, 3, 4, 5, 47, 63, 78) + tuple(range(80, 96))
OWN_ARMED = (0, 1, 2, 3, 4, 5)          # (the numbers a weapon's set has its own of: standing, walking, the jump's)

# ---- The attract mode's profiles ----
# The Simpsons program's profile texts (the extractor's profile_texts_N sections) that are each character's pages,
# by its kind there: Marge has one page, the others two
PROFILE_PAGES = {0: (6,), 1: (2, 3), 2: (0, 1), 3: (4, 5)}
# Profiles of characters who are not played, after the players': the name, the animation set its picture is in and
# the animation and frame that is the picture, how many pixels higher than a portrait's foot it stands, and its pages
EXTRA_PROFILES = (
    ("maggie", 0x11, 1, 0, 32, (7,)),
)
PROFILES_MAX = 8                # (the room data.bin's header keeps for profiles)

# BEST 10 PLAYERS: the characters' portraits slide behind the table as the turtles' pictures do there, each in one
# colour (the turtles' are blue, olive, purple and red). A row of the extra palette each, after the greys: the
# first row's colours as shades of the character's colour
BEST_PLAYERS_TINTS = ((0, 105, 110), (150, 78, 0), (0, 112, 48), (138, 40, 92))     # (dark, as the turtles': the table's text is read over them)

# ---- The goon: an enemy of its own, with its own game's behaviour ----
# Its animation set there, and where the Simpsons program keeps what it thinks by: its behaviour record (88 bytes:
# five entries of four moves and their chances, four ranges of attacks), its waits before a strike by the number
# of players, and its life
GOON_KIND = 0x80
GOON_BEHAVIOUR, GOON_BEHAVIOUR_SIZE = 0x7F144, 88
GOON_STRIKE_WAITS, GOON_SETUP = 0x29C7A, 0x7F1A8
# Its jump attack's chance is by the game's rank (32 chances), which the program sums from terms: here the
# difficulty's (the second of its four settings, which its attract mode plays at) and the players' (four); the
# scene's and the time's are left out
GOON_JUMP_CHANCES, GOON_RANK_BASE, GOON_RANK_PLAYERS = 0x29CA3, 0x41782 + 1, 0x41786
# The strikes' attack boxes on the frames from the animation's event on, by the animation: how far in front, half
# its width, from what height and how high (the program's hit box records 7BEE, 7BFE, 7C06, 7C0E and 7C16: their
# x size and x offset are the program's; the heights are read from the records' other bytes)
GOON_STRIKES = {
    0x24: (16, 16, 16, 32), 0x32: (16, 16, 16, 32),     # the swing, and the one the other way
    0x25: (16, 16, 16, 40),                              # the strike at once
    0x23: (32, 8, 16, 24),                               # the other way at once
    0x27: (8, 8, 8, 24),                                 # coming down from a jump
    0x38: (24, 8, 16, 32),                               # at the end of a dash
    0x29: (0, 4, 0, 4),                                  # (its throw of a bomb on its way in strikes nobody: this
    #                                                      marks the frame of the program's event, where it leaves)
}
GOON_BODY_BOX = 4               # (the turtle game's body box for a standing figure: its table's second record)
HELD_SLOT = (4, 34)             # the turtle's animation held by a Foot soldier, who is drawn in its frames

# The other game's weapons to pick up: an item of kind 6 (the mop), 7 (the hammer) or 8 (the slingshot), which a
# player holds as a weapon of that kind. Its standing, walking and jumping animations with one in hand are its own
# (8 times the kind less 3 after the bare-handed ones); the use is animation 50, 51 (a swing) or 52 (the
# slingshot's shot, which hits nothing itself: its pellet does). The program counts 20 uses, but only the
# slingshot's shots; the mop and the hammer last until they are thrown away (jump and attack together: animation
# 49, the weapon flying off as it went by on the ground)
THROW_AWAY = 49
TAKING = 62                     # what a character shows on taking a thing (the program's state 1D)
STUMBLE = 0x17                  # ... and on walking into a gorge rock (its pose blow: state 2A, 32 frames)
STUMBLE_FRAMES = 32
# The players' team-ups (that game's players/states.c, player_team_*; src/system/mod_team.c): of the sets of those
# who lead a pair (Marge 0, Bart 2, Lisa 3; Homer never leads), their team animations E0 to FF by the move the pair
# makes (0 Marge and Homer rolling, 1 Bart and Lisa hand in hand, 2 Marge with a kid she swings and throws, 3 Homer
# with a kid on his shoulders): its ready, start, still, moving, jump and fall (E0, E4, E8, EC, F0, F4 plus the move),
# its blows (F8, FC plus the move) and the thrown kid's and Marge's after the throw (F9). Each with the box of the blow
# it can strike with (TEAM_BOXES; struck only while the pair hits: the 'marked' its marked frames alone), or none
TEAM_ANIMATIONS = {
    0: {0x60: None, 0x64: 'roll', 0x70: 'roll', 0x74: 'roll', 0x79: None},
    2: {0x61: None, 0x65: 'roll', 0x69: 'roll', 0x6D: 'roll', 0x71: 'roll', 0x75: 'roll',
        0x62: None, 0x66: None, 0x6A: None, 0x6E: None, 0x72: None, 0x76: None, 0x7A: 'swing', 0x7E: 'swing',
        0x79: 'thrown',
        0x63: None, 0x67: None, 0x6B: None, 0x6F: None, 0x73: None, 0x77: None, 0x7B: 'marked', 0x7F: 'dive'},
    3: {0x62: None, 0x66: None, 0x6A: None, 0x6E: None, 0x72: None, 0x76: None, 0x7A: 'swing', 0x7E: 'swing',
        0x79: 'thrown',
        0x63: None, 0x67: None, 0x6B: None, 0x6F: None, 0x73: None, 0x77: None, 0x7B: 'marked', 0x7F: 'dive'},
}
# ... the boxes, as an attack's (its depth, across, from, half, high): the pair's own while it rolls or swings (32 a
# side, 8 deep: team_move_box_widths), the thrown kid's, Homer's strike's (18 a side, 16 ahead: player_ground_attack)
# and the dive's (8 a side, 8 ahead, 4 deep: player_start_jump_attack)
TEAM_BOXES = {'roll': (8, 0, ATTACK_HEIGHT_FROM - 24, 0x20, ATTACK_HEIGHT + 24),
              'swing': (8, 0, ATTACK_HEIGHT_FROM - 24, 0x20, ATTACK_HEIGHT + 24),
              'thrown': (8, 0, ATTACK_HEIGHT_FROM - 24, 0x14, ATTACK_HEIGHT + 24),
              'marked': (8, 0x10, ATTACK_HEIGHT_FROM - 24, 0x12, ATTACK_HEIGHT + 24),
              'dive': (4, 8, ATTACK_HEIGHT_FROM - 24, 8, ATTACK_HEIGHT + 24)}
# its sound effects that are a sample (the others are the FM chip's): the mop's swing (its sound command 6A)
EFFECT_SAMPLES = (83,)
# (those the program's sound board makes on its chips are not converted: that board runs in the game, on the
# sound program's ROM and the samples' ROMs, which are copied beside the assets as they are)
SOUND_PROGRAM, SOUND_SAMPLES = '072-e03.6g', ('072-d05.1f', '072-d04.1d')
# Its sprite chip draws a sprite bigger or smaller by a zoom (40 its own size, 20 twice, 80 half), and its program
# puts a zoomed object's sprites as much further from or nearer to the object's place by a table of steps, by the
# zoom: where the program keeps that table's address, and its ROM bank
ZOOM_STEPS_POINTER, ZOOM_STEPS_BANK = 0x3A02A, 0x1D

# What a player's blow is to an enemy there: how much of its life it takes, and its kind (11 and 12 ordinary, 13
# sends it flying, 14 knocks it down), which an enemy of that game here reacts by. The combo's four moves' are in
# the program's table of them (object_1c_moves: a state, an animation, then these two bytes), an attack from high
# and from low in a jump's in its settings for the two (their first two bytes); the others are in its code, and so
# in the runtime's (mod_blow): a weapon's swing 08 13, the jump kick 0C 13, the move after four quick presses 04 14
PLAYER_MOVES, PLAYER_JUMP_ATTACKS = 0x39DF7, (0x39E07, 0x39E11)
# ... and a thing a player carries over its head and throws, the program's kind 4 (an animal that harms nobody,
# here): its standing, walking and jumping animations are the first set after the bare-handed ones, and its use is
# the throw, animation 48 (Homer's own is 96). It is the fourth of the things held, after the three weapons
# ... and its kind 5, a thing of a scene's that is carried and thrown the same way (a newspaper box, a folded sign,
# a barrel): the second set after the bare-handed ones, and the throw the program's animation 49. The fifth held
WEAPONS = (6, 7, 8, 4, 5)
WEAPON_USE = {6: 50, 7: 51, 8: 52, 4: 48, 5: 49}
WEAPON_USE_OWN = {(4, 1): 96}           # (by the thing and the character's kind there)
WEAPON_THROWN = 8
WEAPONS_NO_BLOW = (8, 4, 5)                # (their use is a shot or a throw: the character's own frames strike nobody)
WEAPON_HALF = 16                # half the width of a swing's attack box, which ends where its strike frame does

# The other game's food: an object of kind 9 whose animation is the food (the even ones lying, the next one each
# with its balloon, shown as it is eaten), and what it gives of a life of 40 by its hit kind (FOOD_HIT_KINDS by
# the animation's half, then PICKUP_VITALITY from kind F9 on). FOOD_MOVES has the two that jump out of things
# there (an apple and an orange: their animation, hit kind, gravity and speeds), which here a beaten enemy leaves
FOOD_KIND = 9
FOODS = (0, 2, 4, 6, 8, 10, 12, 18)     # a burger, a hot dog, two plates, a roast, an apple, an orange, a cake
FOOD_HIT_KINDS, PICKUP_VITALITY = 0x2FACE, 0x39EAD
FOOD_MOVES = (0x2FAA4, 0x2FAAC)         # (8 bytes each: animation, hit kind, gravity, x speed, z speed, 16 bits the last three)
# the slingshot's pellet: the weapon's item set's third animation; the height it leaves a character at
PELLET_ANIMATION = 2
THROW_HEIGHTS = 0x3FE7B                 # (a byte a character, by its kind)
WEAPON_USES = 20                        # (the program's own number, a constant in its code; the slingshot's shots)

# The other goons, which the same code runs there: their kind, their behaviour record and their setup record (its
# fifth and sixth bytes are its life and its points), and where their own differ from the goon's: their strikes'
# boxes by the animation (from the program's hit box records 7E8F to 7EC7, as GOON_STRIKES), their waits before
# a strike by the players.
#   84  the goon with a hat throws it from afar: the hat is its set's animation 2A, which strikes for as long as
#       it flies (GOON_FLYING: how far in front, half its width, from what height about its own and how high)
#   82  the goon with an umbrella: a swing (20), a thrust (11), a push with it open (12), and a charge, running
#       (10) with the umbrella's box out all the way. Its table of 40 animations shares some with the goon's
#   83  the goon with a shovel: a swing (20), a close one (12) and a far one (11), each after a wait
#       (and, charging in, its run swinging it, 24, with the box of the program's hit box record 79C6: its set's last)
# The last two are drawn in the sprite palette 6 whatever their sprite lists say (4): their setup sets their
# sprites' attributes so (the program's goon_set_armed_attributes)
# The other game's first stage's things that are only seen (mod/tools/build_stage.py puts them where its list has
# them): the animations of them, a set and a number each, all drawn in that stage's palette. The first is the set
# 0F's 00, the parked police car; then the tree, three kinds of door and the fence's gate, the lamp post, the fire
# station's shutter, four clouds, and those who stand about: a woman in an apron, a boy, a man with a broom, a
# schoolboy, a girl with a burger and two men in hats
STAGE1_PROPS = ((0x0F, 0x00), (0x0F, 0x04), (0x0F, 0x06), (0x0F, 0x09), (0x0F, 0x0E), (0x0F, 0x14), (0x0F, 0x16), (0x0F, 0x17),
                (0x0F, 0x1A), (0x0F, 0x1B), (0x0F, 0x1C), (0x0F, 0x1D), (0x87, 0x01), (0x93, 0x01), (0xA8, 0x03), (0xB5, 0x00),
                (0xA5, 0x00), (0xC4, 0x01), (0xC3, 0x01),
                (0x0F, 0x11),   # (... and the lighting rig the stage's boss comes down under, 19; the Krusty balloon of
                (0x0F, 0x13), (0x0F, 0x12), (0x0F, 0x21),   # the stage's closing scene, 20 to 22: balloon, basket, flame
                #                 (src/objects/mod_goon.c has these four numbers); and what the doors show as they
                (0x0F, 0x0A), (0x0F, 0x0B), (0x0F, 0x0C), (0x0F, 0x0D),     # open and close: the arcade's (opening, open,
                (0x0F, 0x0F), (0x0F, 0x10), (0x0F, 0x15),   # closing, closed), the shop's (opening, closing); the gates' as
                (0x93, 0x02), (0x93, 0x03), (0x93, 0x04),   # they break; the boy running, stopped, dashing; the bystanders:
                (0xA8, 0x05), (0xA8, 0x04), (0xA8, 0x06), (0xB5, 0x01),  # the man waiting, startled, fleeing, the boy
                (0x0F, 0x26),   # fleeing (his waiting is his startled); the figure's pose; the woman in the apron standing,
                (0x87, 0x00), (0x0F, 0x07), (0x0F, 0x08),   # her restaurant's door swinging open and shut; a leaf
                (0x09, 0x0E),   # falling off the tree; and the two men in hats arriving, taunting and hurt, the
                (0xC4, 0x09), (0xC4, 0x00), (0xC4, 0x05),   # first, then the second: build_stage.py's MAN_IN_HAT)
                (0xC3, 0x09), (0xC3, 0x00), (0xC3, 0x05))
# Krustyland's things (that game's list 1 there: its objects/stage_props.c, shaking_scenery.c, floor_scenery.c,
# krustyland_bear.c, items.c, scripted_object.c), their looks: the entrance's two little heads and the train's smoke;
# the orange tree, shaking, and its "all gone" rabbit's four; the ice-cream cart; the caged gorilla peeking (two)
# and swiping; the bear's cage bars, standing and lying; the bear standing, roaring and running; the Show Hall's
# shutter shut, rolling up and rolling down; the drink stall's man done, waiting and handing a drink out; the man
# eating, and done; Milhouse walking with the hammer, standing, putting it down and walking off without it; the girl
# walking with her hot dog, standing, dropping it and walking off without it; the man crawling at the back and
# pausing; the bluebird flying; and the leaf that falls off the tree (the order src/objects/mod_goon.c's KL_ has)
KRUSTYLAND_PROPS = ((0xD7, 0x01), (0xD7, 0x02), (0x11, 0x0A),
                    (0x0F, 0x04), (0x0F, 0x05), (0x0F, 0x27), (0x0F, 0x28), (0x0F, 0x29), (0x0F, 0x2A),
                    (0x0F, 0x20), (0xB2, 0x00), (0xB2, 0x01), (0xB2, 0x05), (0xB2, 0x03), (0xB2, 0x04),
                    (0xA2, 0x00), (0xA2, 0x01), (0xA2, 0x0D), (0x0F, 0x25), (0x0F, 0x23), (0x0F, 0x24),
                    (0xAB, 0x00), (0xAB, 0x01), (0xAB, 0x02), (0xAC, 0x00), (0xAC, 0x02),
                    (0xA7, 0x01), (0xA7, 0x02), (0xA7, 0x04), (0xA7, 0x00), (0xA5, 0x02), (0xA5, 0x03), (0xA5, 0x0A),
                    (0xA5, 0x08), (0xD6, 0x00), (0xD6, 0x01), (0xA0, 0x02), (0x09, 0x0E))
# Springfield Butte's things (src/objects/mod_goon.c, BT_TYPE): first Krustyland's looks in their order (KL_), for its
# tree and its carrier, which are Krustyland's (those it does not show stand in as the leaf, the smallest), then its own
# (BL_, from 38 on)
# (the carrier's four are Nelson's, A6, in Milhouse's place: walking, standing, putting it down, walking off)
BUTTE_KRUSTYLAND_LOOKS = (3, 4, 5, 6, 7, 8, 37)
BUTTE_CARRIER_LOOKS = {26: (0xA6, 0x01), 27: (0xA6, 0x02), 28: (0xA6, 0x04), 29: (0xA6, 0x00)}
# its own: the gorge rock and its break (AF's 02, 01), the boulder (AF's 03), the bear peeking out of the bushes (A2's
# 07), the bluebird coming out of the distance (A0's 04), the beehive (10's 1F), and Sideshow Bob with his cart
# walking, standing, handing the roast over and walking off (A9's 01, 03, 02, 00)
BUTTE_OWN_LOOKS = ((0xAF, 0x02), (0xAF, 0x01), (0xAF, 0x03), (0xA2, 0x07), (0xA0, 0x04), (0x10, 0x1F),
                   (0xA9, 0x01), (0xA9, 0x03), (0xA9, 0x02), (0xA9, 0x00),
                   (0x10, 0x11), (0x05, 0x00))      # (and the bear's: the logs over its cave, a boulder's debris)
BUTTE_LOOKS = tuple(look if n in BUTTE_KRUSTYLAND_LOOKS else BUTTE_CARRIER_LOOKS.get(n, KRUSTYLAND_PROPS[37])
                    for n, look in enumerate(KRUSTYLAND_PROPS)) + BUTTE_OWN_LOOKS
# Springfield Butte's closing scene (that game's story scripts 24 to 2B, src/objects/mod_goon.c's BC_): each of the
# family (Marge, Homer, Bart, Lisa: their sets 0 to 3) walking, standing, cheering, speaking, jumping, swimming and
# tumbling (01, 00, 1F, 27, 03, 06, 16); Maggie on her swim ring and the ring empty (11's 05, 04); the helicopter, and
# with Maggie (A4's 00, 01); the bluebird (A0's 01); a splash (10's 15); and the line "MAGGIE!" (B1's 03)
BUTTE_CLOSING = tuple((who, number) for who in range(4) for number in (0x01, 0x00, 0x1F, 0x27, 0x03, 0x06, 0x16)) + \
    ((0x11, 0x05), (0x11, 0x04), (0xA4, 0x00), (0xA4, 0x01), (0xA0, 0x01), (0x10, 0x15), (0xB1, 0x03))
# The players' characters in the show's colours where that game's are not: a row of their own in the extra palette's
# first page (row 0 there, the one they share, with their colours) and their pens split (build_simpsons.py's
# OWN_PENS), by their kind there: Bart's shirt red, not light blue (7), with its shading red (14: lines of his
# shorts' blue, 8, there), his shorts and shoes the show's blue (8), and his skateboard the show's green (6, its
# side 9: Marge's dress in that row too, in the frames of the two of them, which stay in row 0: OWN_TEAM_UPS) with
# pink wheels and stripe, not red and white (5; his tongue's red, that pen there too, to 14; the stripe's white,
# his eyes' too, to 5). Its row is 14, which the page leaves black
# (its 15 is the black of a picture's silhouette)
OWN_ROWS = {2: (14, {5: 'd060a8', 6: '48a830', 7: 'f34f29', 8: '009edd', 9: '307820', 14: 'd83628'})}
# ... and their team-up animations, which have the family member they team up with in their set too: those
# animations, and the pens only theirs (a sprite of those animations with one of them is theirs, the rest the other
# one's, staying in row 0): Bart's 3A, 3B and 61 to 7F, his shirt (7) and shorts (8)
OWN_TEAM_UPS = {2: ((0x3A, 0x3B) + tuple(range(0x61, 0x80)), (7, 8))}
# ... and in the cliff scene, whose family's row (the page 7's 6) has his shirt's pen his alone: that pen red, and
# his shirt's shading lines (his shorts' pen there too) to a pen nothing in the scene shows (9), red too (its
# 'bart_cliff' split, KRUSTYLAND_CLIFF's set_rows)
ROW_COLOURS = {(7, 6): {7: 'f34f29', 8: '009edd', 9: 'd83628'},
               # Barney in Moe's Tavern (its page 9's row 9): his shirt salmon, not green (his pens 4 and 5 there,
               # which nothing else of the page's shows), and his sandals blue and white, not brown and green (his
               # pens split by his frames, build_simpsons.py's barney_pens, MOES_ROWS)
               (9, 9): {4: 'f89868', 5: 'c87050'},
               # Moe there, in a row of his own (ROW_COPIES): his hair grey, not dark green (5), his shirt light blue,
               # not blue (7, its shading 8), his apron and bow tie dark teal, not pink (4)
               (9, 2): {4: '384850', 5: '828486', 7: 'c0d0f0', 8: '98a8d0'},
               # Skinner, a bystander in Springfield, in a row of his own (ROW_COPIES): his suit teal, not a brown
               # jacket (9) over purple trousers (4, their shading 5), his shirt lavender, not magenta (10), his tie
               # salmon, not cyan (1), his shoes grey, not brown (6), his hair grey, not the brown of his face's lines
               # (12, his pens split by his frames, build_simpsons.py's skinner_pens, STAGE1_ROWS)
               (6, 3): {1: 'e87060', 4: '307890', 5: '185068', 6: '606868', 9: '307890', 10: 'b880c8', 12: '989080'},
               # Nelson, Springfield Butte's carrier (its page 2's row 4, which nothing else of the page's shows):
               # his shirt peach, not cyan (1), his vest light blue, not brown (6), his shorts and shoes blue, not
               # purple (5)
               (2, 4): {1: 'f8a888', 5: '30a0e0', 6: '88bcd4'},
               # Sherri and Terri, the girl with food and her partner (A5: Springfield's girl with a burger, Krustyland's
               # girl with her hot dog), their row 4 in both pages (which nothing else of either shows): their hair
               # dark indigo, not orange (9), their bows, dresses and shoes lavender, not magenta (10)
               (6, 4): {9: '3c2c70', 10: 'b8a0d0'},
               (3, 4): {9: '3c2c70', 10: 'b8a0d0'},
               # Milhouse, Krustyland's carrier, in a row of his own (ROW_COPIES): his shirt lavender, not white (10,
               # its shading 11; his lenses, that white too there, to a white of their own, 4: build_simpsons.py's
               # milhouse_pens, KRUSTYLAND_ROWS), his shorts, shoes and glasses' frames rust, not red (5, their
               # shading 14), his hair the show's lighter blue (12)
               (3, 6): {4: 'f8f8f8', 5: 'c86048', 10: 'd8c0d8', 11: 'b8a0c0', 12: '5088c0', 14: '984030'}}
# ... rows made copies of others first, for a character whose row there others share: Moe's, Moe's Tavern's row 10
# (the woman in green's, Bleeding Gums Murphy's and its scenery's too), to that page's row 2 (one of the rows its
# palette set leaves as the first page's, which nothing of the page's shows)
ROW_COPIES = {(9, 2): (9, 10),
              # Skinner's, Springfield's row 4 (the girl with food's too), to its row 3 (which nothing of the page's
              # shows)
              (6, 3): (6, 4),
              # Milhouse's, Krustyland's row 0 (the one the family shares, and some of its things'), to its row 6
              # (which nothing of the page's shows)
              (3, 6): (3, 0),
              # Bart's bonus looks in his row of the show's colours, as in the game (OWN_ROWS), in the bonus
              # stages' page (its row 9, which its palette set leaves black: BONUS_ROWS)
              (10, 9): (0, OWN_ROWS[2][0])}
# ... and rows of a scene's palette set put in a page's row it leaves black: the helicopter over Channel 6 in the car
# scene after bonus 2 (A4's 08, its sprites' row 11 there: the scene's set 8C's), in the bonus stages' page
SET_ROWS = {(10, 11): (0x8C, 11)}
# ... the bonus stages' family's rows (their sets 0A to 0D), by the set: Bart's (0C) his own, his pens split
BONUS_ROWS = {0x0C: {0: (10, 9, 'bart')}}
# ... Skinner's animations in Springfield (STAGE1_PROPS' A8's) in his row, his pens split for it
STAGE1_ROWS = {(0xA8, number): {4: (6, 3, 'skinner')} for number in (0x03, 0x04, 0x05, 0x06)}
# ... Milhouse's in Krustyland (KRUSTYLAND_PROPS' A7's)
KRUSTYLAND_ROWS = {(0xA7, number): {0: (3, 6, 'milhouse')} for number in (0x01, 0x02, 0x04, 0x00)}
# ... and Barney's in Moe's Tavern
MOES_ROWS = {(0x8C, number): {9: (9, 9, 'barney')} for number in (0x0F, 0x06, 0x10, 0x11, 0x09, 0x01)}
# ... and Moe's (9E's) in his row
MOES_ROWS.update({(0x9E, number): {10: (9, 2)} for number in (0x06, 0x00, 0x01, 0x02, 0x03, 0x04)})

# Smithers in the show's colours, not that game's (his hair brown, not blue; an olive jacket, not white; teal trousers,
# not grey; a white shirt, not pink; a purple bow tie, not red; black shoes, not tan, and white socks), in a row of his own
# (SMITHERS_ROW: a page and its row, the cliff scene's page's last, which its palette set leaves black). That game
# gives one pen to things of his the show colours apart (his jacket's white and his teeth's, his trousers and his
# jacket's lines...), so his sprites' pens are split by what they touch first (build_simpsons.py's smithers_pens).
# Its pens: clear, his jacket, outline, his teeth's lines, Maggie's blue, his tongue, his bow tie, white, his skin's
# lines, his trousers, orange, his cape, his hair, his skin, his mouth and his cape's lining, his shoes
SMITHERS_ROW = (7, 15)
SMITHERS_COLOURS = ('78f088', '5d653d', '505050', '8890a0', '50b8f8', 'd83838', '5c468b', 'f8f8f8',
                    'c09850', '5e8688', 'f08830', '101878', '8c7263', 'f0d010', 'b03030', '202020')
SMITHERS_BOSS_ROW = (12, 9)
# Grampa in the show's colours, not that game's (a pink sweater, not green; lavender trousers, not blue; dark red
# slippers, not tan), in a row of his own (GRAMPA_ROW: Butte's page's last, which its palette set leaves black), from
# Springfield's row 0 (his there). That game gives his shoes' tan to the lines in his face and hands too: his sprites'
# pens are split by what they touch (build_simpsons.py's grampa_pens), his shoes (touching no skin) to pen 5, here
# dark red. Its pens: clear, his skin, the lines in it, outline, blue, his shoes, his sweater, cyan, blue, green,
# white, grey, his trousers, yellow, red, shadow
GRAMPA_ROW = (10, 15)
GRAMPA_COLOURS = ('9060b0', 'f8d810', 'c09850', '505050', '5090e0', '801818', 'e8a8a0', '00c0f8',
                  '0090f0', '80b050', 'f8f8f8', 'c8c8c8', 'a8a8c8', 'c8a810', 'b03030', '000000')
# ... and Patty and Selma (C9's 00, 01 and 02, 03), each in a row of her own in that page (PATTY_ROW, SELMA_ROW), from
# Springfield's row 0 too: their hair lavender grey, not blue (pen 8); Patty's dress and shoes red, not light blue
# (4), her necklace a darker red (5); Selma's dress and shoes light blue, not dark (12), her necklace and earrings
# pink, not red and green (5, 9)
PATTY_ROW, SELMA_ROW = (10, 13), (10, 14)
PATTY_COLOURS = ('9060b0', 'f8d810', 'c09850', '505050', 'e04868', 'b02040', 'a0d878', '00c0f8',
                 'a8a8d8', '80b050', 'f8f8f8', 'c8c8c8', '2060b8', 'c8a810', 'b03030', '000000')
SELMA_COLOURS = ('9060b0', 'f8d810', 'c09850', '505050', '5090e0', 'f088a0', 'a0d878', '00c0f8',
                 'a8a8d8', 'f088a0', 'f8f8f8', 'c8c8c8', '48a8e0', 'c8a810', 'b03030', '000000')
# (the rows of the show's colours made from Springfield's row 0, that game's colours of theirs there: COLORS ORIGINAL)
SHOW_ROWS = {GRAMPA_ROW: GRAMPA_COLOURS, PATTY_ROW: PATTY_COLOURS, SELMA_ROW: SELMA_COLOURS}
TWINS_ROWS = {(0xC9, 0x00): {0: PATTY_ROW}, (0xC9, 0x01): {0: PATTY_ROW}, (0xC9, 0x02): {0: SELMA_ROW},
              (0xC9, 0x03): {0: SELMA_ROW}}     # (... and as the power plant's boss, in its page: see MORE_ROW_COLOURS)
# Krustyland's closing scene (that game's story scripts 2C to 2F, 44 to 4B and 68 to 6A, src/objects/mod_goon.c's KC_):
# Smithers with Maggie leaping and under his umbrella; a puff of dust; the stage's broken planks (seven); and the
# little bits that fly off it: bolts tumbling, three chips, one chip, a scrap, a chunk
KRUSTYLAND_CLOSING = ((0x9C, 0x02), (0x9C, 0x04), (0x90, 0x11), (0xAD, 0x00), (0xAD, 0x01), (0xAD, 0x02), (0xAD, 0x03),
                      (0xAD, 0x04), (0xAD, 0x05), (0xAD, 0x06), (0xCD, 0x07), (0xCE, 0x0F), (0xCE, 0x10), (0xCE, 0x11),
                      (0xCC, 0x10))
# ... and the cliff scene after it (that game's stage_2_end, bank 12): Marge, Homer, Bart and Lisa falling, big and far
# off (the set 10's 0D to 10, 18 to 1B), and Smithers with Maggie under his umbrella, big and far off (9C's 06, 0E)
KRUSTYLAND_CLIFF = ((0x10, 0x0D), (0x10, 0x0E), (0x10, 0x0F), (0x10, 0x10), (0x10, 0x18), (0x10, 0x19), (0x10, 0x1A),
                    (0x10, 0x1B), (0x9C, 0x06), (0x9C, 0x0E),
                    (0x10, 0x1C), (0x10, 0x12))    # (and Springfield Butte's end scene's: a splash in its lake, its spray)
# ... the boxes of those that strike, as there's hit box records (x, half width, from, to, depth): the cart charging
# (02DB00: 16 a side, to 32 up), the gorilla's swipe (02FEDF: 4 to its left, 4 a side, 16 to 48 up, 32 deep), the
# cage bars as they land (02BD64: 32 a side, to 32 up, 32 deep) and the bear running (02FECF: 16 a side, to 64 up)
KRUSTYLAND_PROP_STRIKES = {(0x0F, 0x20): (0, 16, 0, 32, 4), (0xB2, 0x05): (-4, 4, 16, 48, 32),
                           (0xB2, 0x04): (0, 32, 0, 32, 32), (0xA2, 0x0D): (0, 16, 0, 64, 8)}
# The two of those doors that strike as they swing open, as there: the shop's (door_kind_0f_open: strength 08, which
# knocks a player down) and the restaurant's (woman_in_apron_device_strike: every swing, and every other one knocks
# down). Their boxes there (hit_box 036410 and 02DF8B) are 24 across, 8 deep and 32 high; here 24 a side of the
# door's middle, from the ground to 56 up (a player's height), and 8 deep
STAGE1_PROP_STRIKES = {(0x0F, 0x0F): (0, 24, 0, 56, 8), (0x0F, 0x07): (0, 24, 0, 56, 8)}
# The wrestler's body there (wrestler_hit_boxes, 021E99, its first: 32 a side, 8 deep, 48 each way of 48 up: from
# the ground to 96) is twice the plain goon's (16 a side, to 64 up: the turtle game's box 4, 50 high and 12 a side,
# GOON_BODY_BOX): the turtle game's box 192 (a record of its table, 106 high and 32 a side), which its own big ones have
WRESTLER_BODY_BOX = 192
POWER_PLANT_END = ((0x11, 0x01), (0x11, 0x06), (0x11, 0x07), (0x11, 0x08), (0x11, 0x09), (0x13, 0x00), (0x13, 0x01), (0x13, 0x02),
                   (0x13, 0x03), (0x13, 0x04), (0xC9, 0x00), (0xC9, 0x01), (0xC9, 0x02), (0xC9, 0x03), (0xCA, 0x00), (0xCA, 0x01),
                   # (... and the ending's: the family on the hill, 14's 00 to 07 but its 03, in its set 90's row 6: the page's 5)
                   (0x14, 0x00), (0x14, 0x01), (0x14, 0x02), (0x14, 0x04), (0x14, 0x05), (0x14, 0x06), (0x14, 0x07))
ROBOT_MARK = (0, 1, 0, 1, 1)     # (a box that only marks a frame: Mr. Burns' robot's looks, below)
# What a fat goon carries in on its head and throws, on one of its ways in: the set 05's folded sign (its animation
# 04 carried, 05 flying, with the box of the program's hit box record 7AA8, and 00 the burst it ends in), all in
# the palette every scene has. Its throw (27) strikes nobody: its box marks the frame of the program's event, where
# the sign leaves
FAT_CARRIED = ((0x05, 0x04, None), (0x05, 0x05, (0, 8, 8, 8, 8)), (0x05, 0x00, None))
FAT_THROW = {0x27: (0, 4, 0, 4)}
# Moe's Tavern's things (that game's objects/doors.c, stage_4_figures.c, stage_props.c, floor_scenery.c,
# scripted_object.c), their looks (kind, animation): its toilets' door (0F's 0E shut, 0F opening and open, 10 closing),
# the shops' fronts at its end (10's 08 shut; 0F's 15 swinging open), the man walking past (87's 00, 01), the belly
# dancer's watchers (8E's 01, 04), the figure on its script (D6's 00 walking, 01 turning), Bleeding Gums Murphy (CB's
# 00, 01 hit), Moe (9E's 06 at his door, 00 to 04 out), the curtain that rises (10's 07), the booths' scenery that
# comes down and that rises after the boss (10's 00, 01; 02, 03), the props (AA's 00 to 02), Barney (8C's 0F, 06, 10,
# 11 his poses, 09 hit, 01 walking), the woman in green (8A's 01 to 04) and the barrel she brings in (05's 86, 87
# tossed)
MOES_LOOKS = [(0x0F, 0x0E), (0x0F, 0x0F), (0x0F, 0x10), (0x10, 0x08), (0x0F, 0x15), (0x87, 0x00), (0x87, 0x01),
              (0x8E, 0x01), (0x8E, 0x04), (0xD6, 0x00), (0xD6, 0x01), (0xCB, 0x00), (0xCB, 0x01), (0x9E, 0x06),
              (0x9E, 0x00), (0x9E, 0x01), (0x9E, 0x02), (0x9E, 0x03), (0x9E, 0x04), (0x10, 0x07), (0x10, 0x00),
              (0x10, 0x01), (0x10, 0x02), (0x10, 0x03), (0xAA, 0x00), (0xAA, 0x01), (0xAA, 0x02), (0x8C, 0x0F),
              (0x8C, 0x06), (0x8C, 0x10), (0x8C, 0x11), (0x8C, 0x09), (0x8C, 0x01), (0x8A, 0x01), (0x8A, 0x02),
              (0x8A, 0x03), (0x8A, 0x04), (0x05, 0x86 & 0x7F), (0x05, 0x87 & 0x7F), (0x10, 0x0C)]
# (... and the platform its closing scene's family rises on, 10's 0C)
# the doors strike as they swing open (door_kind_0f_open: attack 08, which knocks a player down): a box 24 a side of
# the door's middle, from the ground to 56 up, 8 deep, as Springfield's shop door's
MOES_STRIKES = {(0x0F, 0x0F): (0, 24, 0, 56, 8), (0x0F, 0x15): (0, 24, 0, 56, 8)}
# Channel 6's things (src/objects/mod_goon.c, C6_TYPE): first Krustyland's looks in their order (KL_), for its cherry
# trees, which are Krustyland's orange tree with their own looks (12's 10 standing, 11 shaking, 13 to 16 the rabbit's
# "all gone, beat it!"; the petal, 09's 10, in the leaf's place and standing in for those it does not show), then its
# own (CL_, from 38 on): the studio's door shut, swinging open and closing (12's 09, 0A, 0B), the goons' lift (0C) and
# its gate shut, opening and open (01, 02, 0F), Kent Brockman reading, looking up, startled and with his papers
# knocked over (B3's 00 to 03), the big screen's pictures and the monitors' (AA's 03, 04)
CHANNEL6_TREE_LOOKS = {3: (0x12, 0x10), 4: (0x12, 0x11), 5: (0x12, 0x13), 6: (0x12, 0x14), 7: (0x12, 0x15), 8: (0x12, 0x16)}
CHANNEL6_OWN_LOOKS = ((0x12, 0x09), (0x12, 0x0A), (0x12, 0x0B), (0x12, 0x0C), (0x12, 0x01), (0x12, 0x02), (0x12, 0x0F),
                      (0xB3, 0x00), (0xB3, 0x01), (0xB3, 0x02), (0xB3, 0x03), (0xAA, 0x03), (0xAA, 0x04))
CHANNEL6_LOOKS = tuple(CHANNEL6_TREE_LOOKS.get(n, (0x09, 0x10)) for n in range(len(KRUSTYLAND_PROPS))) + CHANNEL6_OWN_LOOKS
# its doors strike as they swing open, as Moe's Tavern's (door_kind_12_open: attack 08)
CHANNEL6_STRIKES = {(0x12, 0x0A): (0, 24, 0, 56, 8)}
# Channel 6's closing scenes (that game's story scripts 33 to 37 and its stage_7_end; src/objects/mod_goon.c's C7_):
# each of the family (Marge, Homer, Bart, Lisa: their sets 0 to 3) cheering, walking, standing, hopping down,
# startled, running, hanging on and, small, hanging under the far helicopter (1F, 01, 00, 05, 0F, 02, 13, 26); over
# the helicopter in the stage's map, its window with Smithers and Maggie, its tail rotor, its rotor and the Krusty
# Toys face on its side (A4's 03 to 06); the small helicopter (A4's 07); the curtain's upper and lower halves (12's
# 0D, 0E); Smithers running with Maggie (9C's 01); and the line "MAGGIE!" (B1's 03)
# The Springfield Nuclear Power Plant's own looks (its stage_8_start and its opening; src/objects/mod_goon.c's PP_):
# each of the family let go of the helicopter, landed, looking about and turning (17, 54, 5F, 5C); Smithers jumping
# out with Maggie (9C's 03); the door into Mr. Burns' office, its back half shut and open and its front half (13's
# 05, 06, 07) and the piece of the yard's door (13's 08); Mr. Burns behind his office's wall, two looks (CC's 11,
# 13); and the glints on his office's windows (AA's 05, its poster_update)
POWER_PLANT_LOOKS = tuple((who, number) for who in range(4) for number in (0x17, 0x54, 0x5F, 0x5C)) + \
    ((0x9C, 0x03), (0x13, 0x05), (0x13, 0x06), (0x13, 0x07), (0x13, 0x08), (0xCC, 0x11), (0xCC, 0x13), (0xAA, 0x05))
CHANNEL6_CLOSING = tuple((who, number) for who in range(4) for number in (0x1F, 0x01, 0x00, 0x05, 0x0F, 0x02, 0x13, 0x26)) + \
    ((0xA4, 0x03), (0xA4, 0x04), (0xA4, 0x05), (0xA4, 0x06), (0xA4, 0x07), (0x12, 0x0D), (0x12, 0x0E), (0x9C, 0x01), (0xB1, 0x03))
# The bonus stages' turtles, in their own frames held (build_simpsons.turtle_poses_block): a turtle's (routine,
# state) slot and the frame of it: asleep (down on the ground, its last), getting up (from its back, its first four),
# up but dazed, standing; and hanging (its jump's first). After them, each turtle's head, its balloon in bonus stage
# 1 (mod/art/turtle_heads), and the turtles at the pump and the pump (mod/art/turtle_pump)
TURTLE_POSES = (((4, 12), -1), ((4, 24), 0), ((4, 24), 1), ((4, 24), 2), ((4, 24), 3), ((4, 11), 0), ((0, 0), 0),
                ((2, 0), 0))
# Dreamland's letters (the set 05's animations, flying: its star, M, A, G, I, E, !), the mod's types 78 to 84, and its
# things' looks: the flag on its school's pole (the prop 3D's 7: 12's 12, waving)
DREAMLAND_LETTERS = (0x16, 0x1A, 0x1E, 0x22, 0x2A, 0x26, 0x2E)
DREAMLAND_LOOKS = ((0x12, 0x12),)
# ... and its boss's looks past its own set's (BA's) 12: BB's 84 to 8B, D0's 80 to 8A, D1's, 04's 80; and their blows
DREAMLAND_BOSS_LOOKS = tuple((0xBB, n) for n in range(0x04, 0x0C)) + tuple((0xD0, n) for n in range(0x00, 0x0B)) + \
    tuple((0xD1, n) for n in (0x00, 0x01, 0x03, 0x04, 0x05, 0x07, 0x08, 0x09, 0x0B, 0x0D)) + ((0x04, 0x00),)
# (the animations of the other game's that are a shadow, drawn in its shadow pen: here this game's shadows, which
# darken what is under them; Dreamland's boss's, D1's 00)
SHADOW_LOOKS = ((0xD1, 0x00),)
DREAMLAND_SLAM = (0, 0x20, 0, 0x10, 0x10)
DREAMLAND_LINK = (0, 0x10, -0x10, 0x10, 0x10)
DREAMLAND_BOSS_BOXES = {(0xBB, 0x04): DREAMLAND_SLAM, (0xD1, 0x03): (0, 8, -4, 4, 4), (0x04, 0x00): (0, 0x10, 0, 0x20, 0x10),
                        (0xD1, 0x09): DREAMLAND_LINK, (0xD1, 0x0B): DREAMLAND_LINK, (0xD1, 0x0D): DREAMLAND_LINK}
MORE_GOONS = (
    dict(kind=0x84, behaviour=0x29D37, setup=0x29E5D),
    dict(kind=0x82, behaviour=0x29D8F, setup=0x29E6F, table_size=40, rows={4: 6},
         strikes={0x20: (32, 16, 16, 24), 0x11: (40, 8, 16, 24), 0x12: (44, 16, 16, 24)}, charge=(0x10, (8, 8, 16, 24))),
    dict(kind=0x83, behaviour=0x29DE7, setup=0x29E81, rows={4: 6},
         strikes={0x12: (28, 8, 16, 40), 0x20: (32, 8, 16, 24), 0x11: (72, 16, 16, 24)}, waits=0x29EE5, far_waits=0x29EF4,
         charge=(0x24, (32, 4, 8, 4))),
    # B6: the goon that throws bombs (animation 11; the bomb is the goon's set's animation 34, and bursts as the
    # set 9C's animation 0A, with a blow all round it), and slides into a player's legs (39, then 3A as it stops).
    # Its table of 59 animations shares the one with a hat's
    dict(kind=0xB6, behaviour=0x29CDF, setup=0x29E4B, table_size=59, throw=0x11,
         strikes={**GOON_STRIKES, 0x39: (32, 8, 0, 16)},
         extras=((0x80, 0x34, None), (0x9C, 0x0A, (0, 16, -8, 32)))),
    # 81: the fat goon, with half as much life again. It walks up and swings (24), strikes after a wind-up (2B, and
    # further out 23), backs into a player belly out (32), and jumps to come down on one (28: its box is out only
    # as it comes down, so the last frame of that animation is there again with it, as the set's last)
    dict(kind=0x81, behaviour=0x2B5E8, setup=0x2B64C, waits=0x2B974,
         strikes={0x24: (8, 8, 16, 24), 0x2B: (24, 8, 16, 40), 0x23: (24, 8, 16, 32), 0x32: (0, 32, 16, 40), **FAT_THROW},
         charge=(0x28, (8, 16, 0, 16), -1), extras=FAT_CARRIED),
    # ... and the fat goon's three others, the same to look at with a behaviour of their own: one that grabs, one
    # that strikes, one that grabs and jumps
    dict(kind=0x81, behaviour=0x2B65A, setup=0x2B64C, waits=0x2B974,
         strikes={0x24: (8, 8, 16, 24), 0x2B: (24, 8, 16, 40), 0x23: (24, 8, 16, 32), 0x32: (0, 32, 16, 40), **FAT_THROW},
         charge=(0x28, (8, 16, 0, 16), -1), extras=FAT_CARRIED),
    dict(kind=0x81, behaviour=0x2B6B2, setup=0x2B64C, waits=0x2B974,
         strikes={0x24: (8, 8, 16, 24), 0x2B: (24, 8, 16, 40), 0x23: (24, 8, 16, 32), 0x32: (0, 32, 16, 40), **FAT_THROW},
         charge=(0x28, (8, 16, 0, 16), -1), extras=FAT_CARRIED),
    dict(kind=0x81, behaviour=0x2B70A, setup=0x2B64C, waits=0x2B974,
         strikes={0x24: (8, 8, 16, 24), 0x2B: (24, 8, 16, 40), 0x23: (24, 8, 16, 32), 0x32: (0, 32, 16, 40), **FAT_THROW},
         charge=(0x28, (8, 16, 0, 16), -1), extras=FAT_CARRIED),
    # 91: the zombie, run by the same code. It swipes (10) and steps back, and from afar crouches (11)
    # and leaps, its box out as it comes down (the last frame of 11 again with it, as the set's last)
    dict(kind=0x91, behaviour=0x318C0, setup=0x319D4, strikes={0x10: (24, 8, 16, 32)},
         charge=(0x11, (0, 8, 0, 16), -1), page=1),
    # Three enemies with few animations and one way to strike each (10):
    # 8D: the lumberjack swings its log, and stands a while after every other swing (its 'numbers': how many
    #     times round its standing animation, by the players)
    dict(kind=0x8D, behaviour=0x31B36, setup=0x31BF2, strikes={0x10: (32, 32, 8, 24)}, page=2, numbers=0x31C0C),
    # 9F: the gorilla punches, leaps at a player from afar (11, its box out all the way: that animation again with
    #     it, as the set's last; its 'numbers': how fast it goes up, by the difficulty, 16 bits each) and walks off
    dict(kind=0x9F, behaviour=0x31B8E, setup=0x31C1D, strikes={0x10: (16, 16, 8, 24)}, charge=(0x11, (8, 16, 0, 24)),
         page=2, numbers=0x31C5D),
    # 98: the one-eared rabbit strikes, and steps back
    dict(kind=0x98, behaviour=0x2FCE6, setup=0x2FE27, strikes={0x10: (48, 16, 8, 24)}, page=3),
    # A1: the ninjas, three with a behaviour each: one that fights hand to hand, the plain one, and one that throws
    # stars. Their blows: a strike hopping back (19), a slash (11), a low strike after a crouch (24), the dive
    # of a jump (1C, and the same box in the air, 04, when its rush's leap comes back off the screen's side); the
    # star is the set's animation 1F. The first and the last are drawn in the sprite palette
    # 6 whatever their sprite lists say (their setup sets their sprites' attributes so); the plain one in its
    # scene's. Their 'numbers': how long they crouch before the low strike, by the players
    dict(kind=0xA1, behaviour=0x33900, setup=0x33A32, rows={10: 6}, numbers=0x33AB5, flying={0x1F: (0, 8, -8, 24), 0x04: (16, 8, 0, 24)},
         strikes={0x19: (16, 8, 8, 24), 0x11: (16, 8, 8, 24), 0x24: (56, 8, 0, 16), 0x1C: (16, 8, 0, 24)}),
    dict(kind=0xA1, behaviour=0x33958, setup=0x33A32, page=4, numbers=0x33AB5, flying={0x1F: (0, 8, -8, 24), 0x04: (16, 8, 0, 24)},
         strikes={0x19: (16, 8, 8, 24), 0x11: (16, 8, 8, 24), 0x24: (56, 8, 0, 16), 0x1C: (16, 8, 0, 24)}),
    dict(kind=0xA1, behaviour=0x339B0, setup=0x33A32, rows={10: 6}, numbers=0x33AB5, flying={0x1F: (0, 8, -8, 24), 0x04: (16, 8, 0, 24)},
         strikes={0x19: (16, 8, 8, 24), 0x11: (16, 8, 8, 24), 0x24: (56, 8, 0, 16), 0x1C: (16, 8, 0, 24)}),
    # 97: the zombie that takes hold of a player (its one attack), drawn holding each character (animations 12 to
    # 15). It has no blow, and of being hit only a shudder. It comes out of the ground a hand first (10, then 11):
    # its 'numbers' are its ways in there (a wait and a place each), of which the second's wait is taken here
    # (and the last, a mark: how far into its defeat's animation, 08, the frame its sound is on)
    dict(kind=0x97, behaviour=0x31A88, setup=0x31AEC, strikes={}, page=1, numbers=0x31AF8, marks=(0x08,)),
    # B7: the donut rolls at a player (13 its wind-up, 14 the roll, its box out all the way: the program's hit
    # box record 7DA6) and throws a small one (10 the throw, 12 the small one flying: 7DAE)
    dict(kind=0xB7, behaviour=0x33DB6, setup=0x33E1A, strikes={}, flying={0x14: (0, 16, 8, 32), 0x12: (0, 4, 8, 16)},
         page=5),
    # 91 again: the zombie's other, in the scene's next sprite palette (its setup sets its sprites' attributes so)
    # and with a behaviour of its own: it sinks into the ground (13), goes under it toward a player and comes up
    # (12). Its 'marks': those two animations' marked frames, from which no blow reaches it and one does again
    dict(kind=0x91, behaviour=0x31918, setup=0x319D4, strikes={0x10: (24, 8, 16, 32)},
         charge=(0x11, (0, 8, 0, 16), -1), page=1, rows={9: 10}, marks=(0x13, 0x12)),
    # The sixth stage's two that fly, with code of their own there and no behaviour record (the 'behaviour' here is
    # not one, and not read). Each flies about a player by tables of its own, which come whole ('tables': from
    # where to where in the program): the ways and the rates its heading sweeps, its bobbing up and down, its
    # shake when hit, its waits between attacks, its speeds by its heading.
    # C7: the devil on a cloud stops and lets a bolt of lightning down under it (its set's animation 09, its box
    #     out all the time: the program's hit box record 7D7F; its fifth number is its depth)
    dict(kind=0xC7, behaviour=0x31D77, setup=0x31DC2, strikes={}, flying={0x09: (0, 12, 0, 40, 16)}, page=5,
         tables=(0x31D77, 0x31EA0)),
    # B8: the saxophone throws notes as it flies, three one after the other (animations 11 to 14, 18 and 19);
    #     where a note lands it bursts (the set 04's first animation, the set's last here), a blow for two frames
    #     (7E70)
    dict(kind=0xB8, behaviour=0x33E68, setup=0x33EB7, strikes={}, flying={}, extras=((0x04, 0x00, (0, 8, 8, 8)),),
         page=5, tables=(0x33E68, 0x34000)),
    # The sixth stage's men in yellow suits (the program's 'knight'), three, each of two kinds one after the other:
    # in its helmet (BC with tongs, BE with tongs and a glowing rod, C0 bare-handed), and, that one beaten,
    # without it (BD, BF, C1) for one blow more. One behaviour and one blow (10: the program's hit box record
    # 7C77) for all. The helmet flies off: C0's animation 11, and where it lands the set 04's first (the last two
    # of each block here). BF's table shares animations with BD's. The blow's box is the record's as it is (36 in
    # front, 8 wide, 8 high about 40 up). The helmeted ones' 'tables': the program's sixteen ways in for them (a
    # wait, the two kinds, where across) and, after its table of their steps, how each goes (the step it starts
    # at, and for the leap what its speed across loses a frame coming down)
    dict(kind=0xBC, behaviour=0x31C7F, setup=0x31CF1, strikes={0x10: (36, 4, 40, 4)}, flying={}, page=5,
         extras=((0xC0, 0x11, None), (0x04, 0x00, None)), tables=(0x31CF7, 0x31D71)),
    dict(kind=0xBD, behaviour=0x31C7F, setup=0x31CF1, strikes={0x10: (36, 4, 40, 4)}, flying={}, page=5,
         extras=((0xC0, 0x11, None), (0x04, 0x00, None))),
    dict(kind=0xBE, behaviour=0x31C7F, setup=0x31CF1, strikes={0x10: (36, 4, 40, 4)}, flying={}, page=5,
         extras=((0xC0, 0x11, None), (0x04, 0x00, None)), tables=(0x31CF7, 0x31D71)),
    dict(kind=0xBF, behaviour=0x31C7F, setup=0x31CF1, strikes={0x10: (36, 4, 40, 4)}, flying={}, page=5,
         table_size=17, extras=((0xC0, 0x11, None), (0x04, 0x00, None))),
    dict(kind=0xC0, behaviour=0x31C7F, setup=0x31CF1, strikes={0x10: (36, 4, 40, 4)}, flying={}, page=5,
         extras=((0xC0, 0x11, None), (0x04, 0x00, None)), tables=(0x31CF7, 0x31D71)),
    dict(kind=0xC1, behaviour=0x31C7F, setup=0x31CF1, strikes={0x10: (36, 4, 40, 4)}, flying={}, page=5,
         extras=((0xC0, 0x11, None), (0x04, 0x00, None))),
    # 96: the second stage's clown on a ball. One animation (10) for its strike, its jump at a player and its hops
    # away, which goes round from its second frame ('tails'); its box (the program's record 7CC6, 64 wide about
    # it) is out on that animation's marked frames only ('marked'). Its 'numbers': how long it pauses, by the rank
    dict(kind=0x96, behaviour=0x2FD3E, setup=0x2FE65, strikes={}, flying={}, page=3, numbers=0x2FE87,
         marked={0x10: (0, 32, 24, 8)}, tails=(0x10,)),
    # 90: the first stage's goon with a fireman's hose. Its one attack: after a wind-up (10) it lets a puff out 64
    # in front of it, a thing of its own (animation 13) that strikes on its one marked frame (7BE7; its depth 8)
    dict(kind=0x90, behaviour=0x2FBEF, setup=0x2FC53, strikes={}, flying={}, page=6,
         marked={0x13: (0, 16, 32, 16, 8)}),
    # 85: the man with a mallet, set up there as a fat goon (its setup record, its life) with sprites of its own and
    # a behaviour of one attack, the program's strongest strike (23: its hit box record 7934). Its table of 37
    # animations runs on into another's
    dict(kind=0x85, behaviour=0x2B762, setup=0x2B64C, table_size=37, strikes={0x23: (32, 24, 24, 24)}, flying={}),
    # Two with code of their own there and no behaviour record (the 'behaviour' here is not one, and not read):
    # 9A: the third stage's ghost that hangs on a rope above and comes down on a player. Two animations: hanging
    #     (01), and at the foot of its drop (00), its box out all the time (the program's record 78B0). Hit, it
    #     falls, and where it lands in a puff (the set 90's animation 11, the block's last) it is a plain goon
    dict(kind=0x9A, behaviour=0x31A2A, setup=0x31A2A, strikes={}, flying={0x00: (24, 8, 24, 8)}, page=1,
         extras=((0x90, 0x11, None),)),
    # 10: the swarm that buzzes out and chases a player, of a set of many things ('only' its two animations: rising,
    #     1D, and flying, 1E, its box out all the time: 7EE7, its depth 8)
    dict(kind=0x10, behaviour=0x2FF49, setup=0x2FF49, strikes={}, flying={0x1E: (0, 8, 8, 8, 8)}, only=(0x1D, 0x1E)),
    # The goon again with a behaviour record of another of the program's set-ups of it (its sprites, its life and
    # the rest as the plain goon's): one that grabs most of the time close up, one that never grabs, one that grabs
    # close and mostly keeps its distance
    dict(behaviour=0x29808),
    dict(behaviour=0x29860),
    dict(behaviour=0x298B8),
    # ... and the goon with a hat again, in the sprite palette 6 (its set-up sets its sprites' attributes so) and
    # with a behaviour that never throws the hat: it backs off at mid range and walks up to strike from afar
    dict(kind=0x84, behaviour=0x29910, setup=0x29E5D, rows={4: 6}),
    # 8F: the seventh stage's robot. Its blows (10) are two boxes there, in front of it and at it (the program's
    # records 7B40 and 7B48), one box here over both. Its shocks strike by sparks that are not seen, each a box
    # where the lightning of its animation is (the set 04's animation 02 with the program's record 7B30, and that
    # set's first for what its pieces end as: the block's last two). Its 'tables': its eight pieces, its sparks'
    # times, where its sparks are by its shocks' frames, what it does after it is hit, its part's sizes
    dict(kind=0x8F, behaviour=0x33B70, setup=0x33BE2, strikes={0x10: (8, 24, 32, 16)}, flying={}, page=4,
         extras=((0x04, 0x02, (0, 8, 8, 8)), (0x04, 0x00, None)), tables=(0x33B10, 0x33D52)),
    # 86, C5 and 89: the three animals that run through a scene and harm nobody, a cat, a dog and a squirrel (the
    # squirrel in the forest's palette). Each runs (its animation 00) and stands (01); carried and thrown, or knocked
    # away, it is the set 04's animations the program's table names for it (02DEF9), the second with the box of
    # the program's hit box record 7B20
    dict(kind=0x86, table_size=2, strikes={}, flying={}, extras=((0x04, 0x18, None), (0x04, 0x19, (0, 16, 4, 8, 16)))),
    dict(kind=0x89, table_size=2, strikes={}, flying={}, page=2, extras=((0x04, 0x22, None), (0x04, 0x23, (0, 16, 4, 8, 16)))),
    dict(kind=0xC5, table_size=2, strikes={}, flying={}, extras=((0x04, 0x24, None), (0x04, 0x25, (0, 16, 4, 8, 16)))),
    # A0 and 95: two more that harm nobody, the bluebird (it sits, 01, looks round, 03, and flies, 02) and the rabbit
    # that stands about (00; it runs off, 01), both in the palette every scene has
    dict(kind=0xA0, table_size=5, strikes={}, flying={}),
    dict(kind=0x95, table_size=3, strikes={}, flying={}),
    # 05 three times: things of a scene's that a player picks up and throws, a newspaper box (its animation 02
    # lying and carried, 03 flying), a folded sign (04, 05) and a barrel (06, 07), all in the palette every scene
    # has; each ends in the set's burst (00). The set has many more things, in their scenes' palettes
    dict(kind=0x05, table_size=8, strikes={}, flying={}, only=(0x00, 0x02, 0x03)),
    dict(kind=0x05, table_size=8, strikes={}, flying={}, only=(0x00, 0x04, 0x05)),
    dict(kind=0x05, table_size=8, strikes={}, flying={}, only=(0x00, 0x06, 0x07)),
    # the first stage's things that are only seen (STAGE1_PROPS): its set's first animation, then the others
    dict(kind=0x0F, table_size=1, strikes={}, flying={}, page=6, set_rows=STAGE1_ROWS,
         extras=tuple((kind, number, STAGE1_PROP_STRIKES.get((kind, number))) for kind, number in STAGE1_PROPS[1:])),
    # 94: the first stage's boss, the wrestler (its own code there: bosses/wrestler.c), its 16 animations. His blows' boxes
    # are the program's hit box records (021E99): the punch (07) and the guard's blow back (0F) on their marked frames,
    # and as he lands from a jump all round him (05 again, as the set's last, a box on every frame). His own tables,
    # from his beaten health by the players to his speeds by the rank (021E71 to 021EE1), are after the block
    # the stage's other things to throw, on the set 05's burst: a round street sign (05's 0A lying, 0B flying), a
    # flower pot (04's 08, 09), a bowling ball (04's 1A, 1B), in the stage's palette
    dict(kind=0x05, table_size=1, page=6, strikes={}, flying={}, extras=((0x05, 0x0A, None), (0x05, 0x0B, (0, 16, 4, 8, 16)))),
    dict(kind=0x05, table_size=1, page=6, strikes={}, flying={}, extras=((0x04, 0x08, None), (0x04, 0x09, (0, 16, 4, 8, 16)))),
    dict(kind=0x05, table_size=1, page=6, strikes={}, flying={}, extras=((0x04, 0x1A, None), (0x04, 0x1B, (0, 16, 4, 8, 16)))),
    # and the parked police car as a thing to stand on: nothing seen (the car is a thing only seen, STAGE1_PROPS), a body
    # of the turtle game's box 120 (32 high, 56 a side: the car's cabin and the near halves of its hood and trunk), set
    # 14 off the street (build_stage.py) so its top is the car's roof, 46 up
    dict(kind=0x0F, table_size=1, page=6, strikes={}, flying={}, body_box=120),
    dict(kind=0x94, table_size=16, page=6, strikes={}, flying={}, marked={0x07: (32, 32, 16, 40, 8), 0x0F: (0, 64, 0, 40, 8)},
         charge=(0x05, (0, 48, 0, 32, 8)), tables=(0x21E71, 0x21EE1), body_box=WRESTLER_BODY_BOX),
    # 88: Krustyland's teacup goon, a fat goon in a teacup of the stage's ride (its own code there:
    # objects/teacup_goon_ride.c), in the stage's palette: its five animations (00 sitting, 01 its walk, 02 the
    # cup spinning, 03 landed after a knock, 04 knocked), its spin with the box it strikes with as it leaps off the
    # ride and as it charges (the program's hit box record 7CD6: 16 a side, 16 up, 16 high; its damage 12 of a
    # life of 40); beaten, its man tumbles out of the cup (the set 81's 17 or 39 flying, 3B or 3A lying). Its
    # setup record is 02FE01 (its life 8). Its 'tables': the program's from the riders out at once by the players
    # (02FDA2) to the ride's table of cosines (02FE8F, 64), whole
    dict(kind=0x88, setup=0x2FE01, table_size=5, page=3, strikes={}, flying={0x02: (0, 16, 16, 16, 4)},
         extras=((0x81, 0x17, None), (0x81, 0x39, None), (0x81, 0x3B, None), (0x81, 0x3A, None)),
         tables=(0x2FDA2, 0x2FECF)),
    # 9D: Krustyland's boss, Krusty's balloon (its own code there: bosses/krusty_balloon.c), its 11 animations, in
    # the stage's palette, then what its table names of other sets (krusty_balloon_animations, 027CB6: its numbers
    # 10 to 12): what a shot opens into as it falls (9C's 1F), the burst of a shot in the air (04's 00) and of one
    # that has fallen (9C's 0A). Its 'tables': the program's from its beaten health by the players (027CAE) to its
    # shots' states (027D3A), whole: its animations, its hit box records (027CD0), its chances and speeds
    # Its blows: the clap (0A, its hit box records 1 and 4 there: 44 to either side of it, 2C a side of that, so
    # here one box from 70 on its left to 70 on its right), out on its marked frames; dropping onto a player (its
    # chase's animation, 01, again as the set's last: record 5, 38 a side, on every frame); and the shot once it
    # has opened (9C's 1F: record 3, 8 a side and 10 high). Its body is the turtle game's big box (as the
    # wrestler's), its shots' a small one (8 a side, 8 high: the turtle game's box 88)
    dict(kind=0x9D, table_size=11, page=3, strikes={}, flying={},
         extras=((0x9C, 0x1F, (0, 8, 0, 0x10, 6)), (0x04, 0x00, None), (0x9C, 0x0A, None)),
         marked={0x0A: (0, 0x70, 0x10, 0x10, 8)}, charge=(0x01, (0, 0x38, 0x10, 0x10, 8)),
         tables=(0x27CAE, 0x27D3A), body_box=WRESTLER_BODY_BOX,
         bodies={0x06: 88, 0x07: 88, 11: 88, 12: 88, 13: 88}),
    # Krustyland's things to throw, as Springfield's, on the set 05's burst, in the stage's palette: a ball (05's 32
    # lying, 33 flying) and a soda can (04's 04, 05 spinning as it flies)
    dict(kind=0x05, table_size=1, page=3, strikes={}, flying={}, extras=((0x05, 0x32, None), (0x05, 0x33, (0, 16, 4, 8, 16)))),
    dict(kind=0x05, table_size=1, page=3, strikes={}, flying={}, extras=((0x04, 0x04, None), (0x04, 0x05, (0, 16, 4, 8, 16)))),
    # Krustyland's things (src/objects/mod_goon.c, its things' section), in the stage's palette: their looks
    # (KRUSTYLAND_PROPS) after its set's first (look n is its animation n + 1), with the boxes those that strike have
    dict(kind=0xD7, table_size=1, page=3, strikes={}, flying={}, set_rows=KRUSTYLAND_ROWS,
         extras=tuple((kind, number, KRUSTYLAND_PROP_STRIKES.get((kind, number))) for kind, number in KRUSTYLAND_PROPS)),
    # ... and the drink stall's drink, a thing to throw (the set 04's 1E lying, 1F flying), as the soda can
    dict(kind=0x05, table_size=1, page=3, strikes={}, flying={}, extras=((0x04, 0x1E, None), (0x04, 0x1F, (0, 16, 4, 8, 16)))),
    # ... and its closing scene's (KRUSTYLAND_CLOSING), look n its animation n + 1; Smithers and the little bits are
    # drawn there in rows their objects force (row 3 for his lists' 8, row 7 for the bits' C); Smithers' own
    # animations (the set 9C's) in his row of the show's colours (SMITHERS_ROW)
    dict(kind=0x9C, table_size=1, page=3, rows={8: 3, 0xC: 7}, strikes={}, flying={},
         set_rows={0x9C: {8: SMITHERS_ROW + ('smithers',), 0xC: 7}},
         extras=tuple((kind, number, None) for kind, number in KRUSTYLAND_CLOSING)),
    # ... and the cliff scene's after it (KRUSTYLAND_CLIFF), in its palette set's page, Smithers again in his row
    # (his lists' 3 there), and Bart (big and far off) with his pens split for its row's show colours (ROW_COLOURS)
    dict(kind=0x10, table_size=1, page=7, strikes={}, flying={}, set_rows={0x9C: {3: SMITHERS_ROW + ('smithers',)},
                                                                 (0x10, 0x0F): {6: (7, 6, 'bart_cliff')},
                                                                 (0x10, 0x1A): {6: (7, 6, 'bart_cliff')}},
         extras=tuple((kind, number, None) for kind, number in KRUSTYLAND_CLIFF)),
    # The cemetery's boss, two gangsters (their own code there: bosses/stage_3_boss.c), in the cemetery's palette
    # (page 8): C4 the first, who carries the other on his shoulders (12 animations), and C3 the second (11). Their
    # animations: 0 taunting, 1 walking, 2 leaping, 3 striking, 4 the first's far strike, 5 hurt, 6 lying beaten, 7
    # carrying or carried, 8 the carrier's strike, 9 arriving, 0B the carrier's taunt. Their blows' boxes are the
    # program's records (03DF22 on: width, depth, height, in front), out on their marked frames: the second's strike
    # (30 a side, 30 in front, 35 high, 12 deep), the first's (22, 22, 40, 12), his far strike (24 a side, 43 in front,
    # 40 high, 8 deep) and the carrier's (48 a side, 69 in front, 44 high, 12 deep). The carrier's body is the big box
    # (both of them). Their 'tables': the program's from their body boxes (03DF16) to their walking speeds by the
    # rank (03DF62), whole
    dict(kind=0xC4, table_size=12, page=8, strikes={}, flying={},
         marked={0x03: (22, 22, 0, 40, 12), 0x04: (43, 24, 0, 40, 8), 0x08: (69, 48, 0, 44, 12)},
         tables=(0x3DF16, 0x3DF62), bodies={0x07: WRESTLER_BODY_BOX, 0x08: WRESTLER_BODY_BOX, 0x0B: WRESTLER_BODY_BOX}),
    dict(kind=0xC3, table_size=11, page=8, strikes={}, flying={}, marked={0x03: (30, 30, 0, 35, 12)},
         tables=(0x3DF16, 0x3DF62)),
    # ... and the door they come out of (objects/boss_door.c), the set 13's: shut (its animation 05), open (06) and
    # the open door's other half (07), after the set's first
    dict(kind=0x13, table_size=1, page=8, strikes={}, flying={}, extras=((0x13, 0x05, None), (0x13, 0x06, None), (0x13, 0x07, None))),
    # ... the barrels in its corridor (objects/obstacles.c, cemetery_obstacle): the set 05's barrel (06; 00 its burst),
    # in the palette every scene has, with a body of the turtle game's box 20 (10 a side, 16 high: that game's floor
    # raised two steps under it), to stand on and to break
    dict(kind=0x05, table_size=8, strikes={}, flying={}, only=(0x00, 0x06, 0x07), body_box=20),
    # ... and the plaques of the shaft's floors that go by behind the elevator (stage_props.c, cemetery_piece: the
    # set C6's animations 00 to 0A, one a floor), in the cemetery's palette
    dict(kind=0xC6, table_size=12, page=8, strikes={}, flying={}),
    # Moe's Tavern's things (src/objects/mod_goon.c, Moe's Tavern's things), in the stage's palette (page 9): their
    # looks (MOES_LOOKS) after the set's first, look n its animation n + 1, the doors' with the boxes they strike with
    dict(kind=0x0F, table_size=1, page=9, strikes={}, flying={}, set_rows=MOES_ROWS,
         extras=tuple((kind, number, MOES_STRIKES.get((kind, number))) for kind, number in MOES_LOOKS)),
    # ... and its things to throw, as Springfield's, on the set 05's burst, in its palette: the crate that stands on
    # the floor (05's 08 lying, 09 flying), and those on its tables (04's 02, 03; 04's 16, 17)
    dict(kind=0x05, table_size=1, page=9, strikes={}, flying={}, extras=((0x05, 0x08, None), (0x05, 0x09, (0, 16, 4, 8, 16)))),
    dict(kind=0x05, table_size=1, page=9, strikes={}, flying={}, extras=((0x04, 0x02, None), (0x04, 0x03, (0, 16, 4, 8, 16)))),
    dict(kind=0x05, table_size=1, page=9, strikes={}, flying={}, extras=((0x04, 0x16, None), (0x04, 0x17, (0, 16, 4, 8, 16)))),
    # 92: Moe's Tavern's boss, the football player (its own code there: bosses/football_player.c), its 19 animations,
    # in the stage's palette. His blows' boxes are the program's hit box records: the tackle (04, the stance's box
    # 03DDA2 widened, 28 a side and 28 in front, 30 high, 12 deep) and the throw's swing (07, the stance's box), out
    # on their marked frames; and, out on all of theirs, the football he throws (08, 03DDCE: 24 a side, 17 in front,
    # 24 high, 8 deep) and the pieces of his charge's line along the floor (0B, 12: 03DDD2, 29 a side, 3 in front, 25
    # high, 8 deep; 11 only shows). His body the big box
    dict(kind=0x92, table_size=19, page=9, strikes={}, body_box=WRESTLER_BODY_BOX,
         marked={0x04: (0x1C, 0x1C, 0, 0x1E, 12), 0x07: (0, 0x1C, 0, 0x1E, 12)},
         flying={0x08: (0x11, 0x18, 0, 0x18, 8), 0x0B: (3, 0x1D, 0, 0x19, 8), 0x12: (3, 0x1D, 0, 0x19, 8)}),
    # Springfield Butte's things to throw, as Springfield's, on the set 05's burst, in its palette (page 2): the rock
    # (05's 34 lying, 35 flying), the boulder (0E, 0F) and the tree stump (10, 11) on its floor, and the stone (04's
    # 2A, 2B)
    dict(kind=0x05, table_size=1, page=2, strikes={}, flying={}, extras=((0x05, 0x34, None), (0x05, 0x35, (0, 16, 4, 8, 16)))),
    dict(kind=0x05, table_size=1, page=2, strikes={}, flying={}, extras=((0x05, 0x0E, None), (0x05, 0x0F, (0, 16, 4, 8, 16)))),
    dict(kind=0x05, table_size=1, page=2, strikes={}, flying={}, extras=((0x05, 0x10, None), (0x05, 0x11, (0, 16, 4, 8, 16)))),
    dict(kind=0x05, table_size=1, page=2, strikes={}, flying={}, extras=((0x04, 0x2A, None), (0x04, 0x2B, (0, 16, 4, 8, 16)))),
    # ... and its things (BUTTE_LOOKS), in its palette, look n the set's animation n + 1
    dict(kind=0x0F, table_size=1, page=2, strikes={}, flying={}, extras=tuple((kind, number, None) for kind, number in BUTTE_LOOKS)),
    # ... and the beehive that falls off its tree (shaken_object: 10's 1F), a thing to throw once it lies
    dict(kind=0x05, table_size=1, page=2, strikes={}, flying={}, extras=((0x10, 0x1F, None), (0x10, 0x1F, (0, 16, 4, 8, 16)))),
    # A2: Springfield Butte's boss, the bear (its own code there: bosses/bear.c), its 13 animations (00 to 0C), in the
    # stage's palette, then the man in the bear suit it turns into (the fat goon's set 81's 3B) and the puff of the
    # change (90's 11). Its blows: the swipe (01) on its marked frame, the body box widened (28 a side, 16 in front,
    # 36 high, 12 deep), and its charge (0C) on all its frames (03DE90: 32 a side, 5 in front, 24 high, 12 deep). Its
    # body the big box
    dict(kind=0xA2, table_size=13, page=2, strikes={}, body_box=WRESTLER_BODY_BOX,
         marked={0x01: (0x10, 0x1C, 0, 0x24, 12)}, flying={0x0C: (5, 0x20, 0, 0x18, 12)},
         extras=((0x81, 0x3B, None), (0x90, 0x11, None))),
    # Springfield Butte's closing scene (BUTTE_CLOSING), in its palette, the family in their own row (the first page's 0, as
    # the players' characters; Bart in his, OWN_ROWS), the balloon as theirs, and Smithers flying the helicopter (its
    # row 3, his and Maggie's) in his row of the show's colours (SMITHERS_ROW)
    dict(kind=0x10, table_size=1, page=2, strikes={}, flying={},
         set_rows={0: {0: (0, 0)}, 1: {0: (0, 0)}, 2: {0: (0, OWN_ROWS[2][0], 'bart')}, 3: {0: (0, 0)}, 0xB1: {0: (0, 0)},
                   0xA4: {3: SMITHERS_ROW + ('smithers',)}},
         extras=tuple((kind, number, None) for kind, number in BUTTE_CLOSING)),
    # B9: Dreamland's Marge cloud (that game's objects/marge_cloud.c, type F9), its 8 animations (80 to 87: risen as a
    # little cloud, coming up, standing, nagging, its swing, flinching, puffing away, sinking), in the stage's palette
    # (page 5). Its swing (84) strikes on its marked frames with the box its wind-up takes (03DF9E: 20 a side, 39 in
    # front, 16 high, 8 deep)
    dict(kind=0xB9, table_size=8, page=5, strikes={}, flying={}, marked={0x04: (0x27, 0x14, 0, 0x10, 8)}),
    # Dreamland's letters that fall in, spelling MAGGIE!, and the star (dreamland_obstacle, 02DF47: the set 05's 96,
    # 9A, 9E, A2, AA, A6 and AE flying and held, each its next but one lying, its next its landing), things to throw
    # as Springfield's, in its palette
) + tuple(dict(kind=0x05, table_size=1, page=5, strikes={}, flying={},
               extras=((0x05, letter + 2, None), (0x05, letter, (0, 16, 4, 8, 16)), (0x05, letter + 1, None)))
          for letter in DREAMLAND_LETTERS) + (
    # ... and its things (DREAMLAND_LOOKS), in its palette, look n the set's animation n + 1
    dict(kind=0x0F, table_size=1, page=5, strikes={}, flying={}, extras=tuple((kind, number, None) for kind, number in DREAMLAND_LOOKS)),
    # BA: Dreamland's boss (that game's bosses/dreamland_boss.c and its pieces, dreamland_boss_objects.c): its first and
    # last forms' 12 animations (80 to 8B), then its second form's (BB's 84 to 8B), its third's (D0's 80 to 8A), its
    # pieces' (D1's: the shadow, its remains, the ball it spits, the ball's trail, a piece popping, a piece flung, its
    # burst, the chain's three links) and the ball's burst (04's 80), in the stage's palette. Its blows, out while its
    # code strikes: its slams and its charge (035770: 32 a side, 16 deep, 16 high) on its landing, knocked and running
    # animations, and its second form's landing; the ball (035780: 8 a side, 4 deep, 8 high), its burst (035788: 16 a
    # side, 16 deep, 32 high) and the chain's links (035958: 16 a side, 16 deep, 32 high about it). Its body the big
    # box. Its tables: the program's from its levels by the players (035754) to the table of sines its chain's path
    # takes (035FA3), whole, its chain's paths among them
    dict(kind=0xBA, table_size=12, page=5, strikes={}, body_box=WRESTLER_BODY_BOX,
         flying={0x00: DREAMLAND_SLAM, 0x05: DREAMLAND_SLAM, 0x06: DREAMLAND_SLAM},
         extras=tuple((kind, number, DREAMLAND_BOSS_BOXES.get((kind, number))) for kind, number in DREAMLAND_BOSS_LOOKS),
         tables=(0x35754, 0x35FE3)),
    # The bonus stages' (src/objects/mod_goon.c, the bonus stages), in their palette (page 10): 0E, their pieces (its
    # 75 animations: READY and GO, the hose, the gloves, the signs and their marks, the computer's stand-ins and its
    # Krusty-head balloon, the tags, the title balloons, HIT BUTTONS and the buttons...), the mod's type 87; then the
    # family's bonus looks, 0A to 0D (Marge, Homer, Bart, Lisa: at the pump, pumping, hanging, the head balloon, the
    # sleeping head and its eyes, the tags 1P to 4P), 88 to 91; and the computer's flyer falling and lying (80's 8D,
    # 8E) and a balloon's pop (90's 93), 92
    dict(kind=0x0E, page=10, strikes={}, flying={},
         extras=tuple((0x0E, 0x0E, None, {1: (10, 1, 'nth%d' % place)}) for place in range(5, 9))),     # (CB to CE:
    #                                                                     the signs 5TH to 8TH, build_simpsons.nth_pens)
) + tuple(dict(kind=kind, table_size=24, page=10, strikes={}, flying={}, rows=BONUS_ROWS.get(kind),
               extras=((kind, 0x10, None, {1: (10, 1, 'tag%d' % (5 + kind - 0x0A))}),))      # (98: the tag 5P to 8P)
          for kind in (0x0A, 0x0B, 0x0C, 0x0D)) + (
    dict(kind=0x0F, table_size=1, page=10, strikes={}, flying={}, extras=((0x80, 0x0D, None), (0x80, 0x0E, None), (0x90, 0x13, None),
                                                                   (0xA4, 0x08, None))),   # (and the helicopter over
    #                                                                        Channel 6, in its row: SET_ROWS)
    # ... and the turtles' own frames for them (TURTLE_POSES), the mod's type 93
    dict(kind=0xFF, turtle_poses=TURTLE_POSES),
    # Channel 6's things (CHANNEL6_LOOKS), in its palette (page 4), look n the set's animation n + 1: the mod's type
    # 94; and its things to throw, lying and thrown, as Krustyland's soda can: the telephone (04's 1A, 1B) and the
    # throwing star (28, 29), 95 and 96
    dict(kind=0x0F, table_size=1, page=4, strikes={}, flying={},
         extras=tuple((kind, number, CHANNEL6_STRIKES.get((kind, number))) for kind, number in CHANNEL6_LOOKS)),
    dict(kind=0x05, table_size=1, page=4, extras=((4, 0x1A, None), (4, 0x1B, (0, 16, 4, 8, 16)))),
    dict(kind=0x05, table_size=1, page=4, extras=((4, 0x28, None), (4, 0x29, (0, 16, 4, 8, 16)))),
    # A3: Channel 6's boss, the kabuki actor with his spear (its own code there: bosses/stage_7_boss.c), the mod's type
    # 97: his 12 animations (00 to 0B), in the stage's palette, then his four helpers', the sliding doors along the
    # stage's back (stage_7_boss_helper.c: the set 12's 07 and 08 shut, 04 and 05 turning over as a ninja steps out).
    # His blows' boxes are the program's hit box records (stage_7_boss_hit_boxes: its centre in front of him and up,
    # half its width and its height): his spear's swing (01) on its marked frame (48 a side, 48 in front, to 96 up, 8
    # deep) and his charge, spinning it (02), on all its frames (16 a side, 48 in front, to 64 up, 8 deep). His body
    # the big box; his shadow is in his frames ('shadows')
    dict(kind=0xA3, table_size=12, page=4, strikes={}, body_box=WRESTLER_BODY_BOX, shadows=True,
         marked={0x01: (0x30, 0x30, 0, 0x60, 8)}, flying={0x02: (0x30, 0x10, 0, 0x40, 8)},
         extras=((0x12, 0x07, None), (0x12, 0x08, None), (0x12, 0x04, None), (0x12, 0x05, None))),
    # Channel 6's closing scenes (CHANNEL6_CLOSING), the mod's type 98, in the stage's palette (page 4): the family in
    # their own row (the first page's 0, as the players' characters; Bart in his, OWN_ROWS), far off in the cliff
    # scene's family's row (its page 7's 6, which is the end scene's set 8C's too; Bart's pens split as there); the
    # balloon as theirs; Smithers, running and at the helicopter's window, in his row of the show's colours
    # (SMITHERS_ROW); and the small helicopter in its row of the end scene's set (8C's 11: page 7's 11 is the same)
    dict(kind=0x10, table_size=1, page=4, strikes={}, flying={},
         set_rows={0: {0: (0, 0), 6: (7, 6)}, 1: {0: (0, 0), 6: (7, 6)},
                   2: {0: (0, OWN_ROWS[2][0], 'bart'), 6: (7, 6, 'bart_cliff')}, 3: {0: (0, 0), 6: (7, 6)},
                   0xB1: {0: (0, 0)}, 0x9C: {3: SMITHERS_ROW + ('smithers',)},
                   0xA4: {3: SMITHERS_ROW + ('smithers',), 0xB: (7, 11)}},
         extras=tuple((kind, number, None) for kind, number in CHANNEL6_CLOSING)),
    # The Springfield Nuclear Power Plant's looks (POWER_PLANT_LOOKS), the mod's type 99, in its palette (page 12), the
    # family in their own row and Smithers in his, as Channel 6's closing scenes'. From here on the blocks' sprites go
    # in the cells the earlier ones' alignment left free ('gaps': build_simpsons.py's Bank), the bank being full
    dict(kind=0x10, table_size=1, page=12, strikes={}, flying={}, gaps=True,
         set_rows={0: {0: (0, 0)}, 1: {0: (0, 0)}, 2: {0: (0, OWN_ROWS[2][0], 'bart')}, 3: {0: (0, 0)},
                   0x9C: {8: SMITHERS_ROW + ('smithers',)}, (0x13, 0x08): {0xE: (12, 1)}},
         extras=tuple((kind, number, None) for kind, number in POWER_PLANT_LOOKS)),
    # 9C again: the power plant's first boss, Smithers (its own code there: bosses/stage_8_boss.c), the mod's type 100:
    # his set's 37 animations, in his row of the show's colours as everywhere (there his rows 3, 8 and, as its boss, 9
    # of the stage's set, which is his row 3's colours). His kicks (17, 16) strike on their marked frames with the
    # box his wind-up takes (stage_8_boss's: 20 a side, 12 in front, to 64 up, 10 deep). After them his bomb flying
    # and its blast, in that game's own colours (the set's 09 and 0A again, their row 3 as it is; the blast's box 14 a
    # side, to 32 up, 8 deep), and his speech balloon (B0's 04, in the family's row)
    dict(kind=0x9C, page=12, strikes={}, flying={}, gaps=True,
         rows={3: SMITHERS_BOSS_ROW + ('smithers',), 8: SMITHERS_BOSS_ROW + ('smithers',), 9: SMITHERS_BOSS_ROW + ('smithers',)},
         marked={0x17: (0x0C, 0x14, 0, 0x40, 10), 0x16: (0x0C, 0x14, 0, 0x40, 10)},
         extras=((0x9C, 0x09, None, {}), (0x9C, 0x0A, (0, 0x0E, 0, 0x20, 8), {}), (0xB0, 0x04, None, {0: (0, 0)}))),
    # The power plant's second boss, Mr. Burns' robot (its own code there: bosses/burns_robot.c, burns_robot_parts.c),
    # the mod's types 101 to 105, a set each of its five forms (CC walking, CD on its tracks, CE and D2 its tank, D4
    # the tank broken), and 106 Mr. Burns himself (D3), all in the stage's palette (page 12; Maggie, in its hand as it
    # comes, in the family's row), their shadows in their frames. Its swings strike on their marked frames with the
    # program's boxes (burns_robot_hit_boxes: 03 its first form's, 44 in front and a side, to 80 up; 04 its two
    # arms', 80 a side, to 96 up; the others 40 in front and a side, to 48 up; all 9 deep). After each set, its
    # things: CC's its bomb's blast (09 again, the box 0E on all its frames: 48 a side, to 96 up, 16 deep; the code
    # has it strike one frame), the piece of wall it breaks out of (13's 09), its speech balloon (B0's 03) and its
    # shot's burst (90's 13); CD's its shot (04 again, 16 a side, to 16 up, 4 deep); CE's and D2's the part it
    # holds out (CE's 08, the box 10: 104 a side, 56 in front, to 32 up, 9 deep). Its other looks with a marked frame
    # (a bomb let go, a shot fired, the part held out, its pieces shed, Maggie tossed) have a box there too, which
    # strikes nobody (ROBOT_MARK): the game's code finds the frame by it
    dict(kind=0xCC, page=12, strikes={}, flying={}, gaps=True, body_box=WRESTLER_BODY_BOX, shadows=True, rows={0: (0, 0)},
         marked={0x0A: (0x2C, 0x2C, 0, 0x50, 9), 0x0D: (0, 0x50, 0, 0x60, 9), 0x05: ROBOT_MARK, 0x0E: ROBOT_MARK, 0x01: ROBOT_MARK},
         extras=((0xCC, 0x09, (0, 0x30, 0, 0x60, 0x10), {}), (0x13, 0x09, None, {}), (0xB0, 0x03, None, {0: (0, 0)}),
                 (0x90, 0x13, None, {}))),
    dict(kind=0xCD, page=12, strikes={}, flying={}, gaps=True, body_box=WRESTLER_BODY_BOX, shadows=True,
         marked={0x0A: (0x28, 0x28, 0, 0x30, 9), 0x08: ROBOT_MARK, 0x03: ROBOT_MARK, 0x0E: ROBOT_MARK, 0x06: ROBOT_MARK},
         extras=((0xCD, 0x04, (0, 0x10, 0, 0x10, 4), {}),)),
    dict(kind=0xCE, page=12, strikes={}, flying={}, gaps=True, body_box=WRESTLER_BODY_BOX, shadows=True,
         marked={0x07: (0x28, 0x28, 0, 0x30, 9), 0x02: ROBOT_MARK, 0x06: ROBOT_MARK, 0x0E: ROBOT_MARK},
         extras=((0xCE, 0x08, (0x38, 0x68, 0, 0x20, 9), {}),)),
    dict(kind=0xD2, page=12, strikes={}, flying={}, gaps=True, body_box=WRESTLER_BODY_BOX, shadows=True,
         marked={0x06: (0x28, 0x28, 0, 0x30, 9), 0x04: ROBOT_MARK, 0x09: ROBOT_MARK, 0x0C: ROBOT_MARK},
         extras=((0xCE, 0x08, (0x38, 0x68, 0, 0x20, 9), {}),)),
    dict(kind=0xD4, page=12, strikes={}, flying={}, gaps=True, body_box=WRESTLER_BODY_BOX, shadows=True,
         marked={0x07: (0x28, 0x28, 0, 0x30, 9), 0x05: ROBOT_MARK}),
    dict(kind=0xD3, page=12, strikes={}, flying={}, gaps=True, shadows=True),
    # The power plant's closing scenes' looks (POWER_PLANT_END), the mod's type 107: Maggie (11), the end scene's
    # pictures' pieces (13's 00 to 04, in its set 8F's rows, put in the stage's page's 6 and 8: MORE_SET_ROWS), Patty
    # and Selma (C9) and Grampa (CA), in the family's row
    dict(kind=0x10, table_size=1, page=12, strikes={}, flying={}, gaps=True,
         set_rows={0x11: {0: (0, 0)}, **TWINS_ROWS, 0xCA: {0: GRAMPA_ROW + ('grampa',)}, 0x13: {6: (12, 6), 13: (12, 8)}, 0x14: {6: (12, 5)},
                   **{(0x14, number): {6: (12, 5, 'bart_behind')} for number in (0x00, 0x01, 0x02, 0x04)}},
         extras=tuple((kind, number, None) for kind, number in POWER_PLANT_END)),
    # ... and the bomb Smithers leaves lying for the players to throw back at him, a thing to throw as Krustyland's
    # ball (the set 04's 26 lying, 27 flying), the mod's type 108
    dict(kind=0x05, table_size=1, page=12, strikes={}, flying={}, gaps=True, extras=((4, 0x26, None), (4, 0x27, (0, 16, 4, 8, 16)))),
    # ... and Channel 6's moon set's prop (that game's bouncing_prop: the set 05's 12 lying, 13 flying), a thing to
    # throw as well, in Channel 6's palette, the mod's type 109
    dict(kind=0x05, table_size=1, page=4, strikes={}, flying={}, gaps=True, extras=((5, 0x12, None), (5, 0x13, (0, 12, 0, 0x30, 8)))),
    # ... and the team-ups' speech balloons (that game's speech_balloons_2, the set B1: its 00 the hint on its first
    # stage, 10 to 13 the pair's line, Marge's, Homer's, Bart's, Lisa's), in the family's row, the mod's type 110
    dict(kind=0x10, table_size=1, strikes={}, flying={}, gaps=True, set_rows={0xB1: {0: (0, 0)}},
         extras=tuple((0xB1, number, None) for number in (0x00, 0x10, 0x11, 0x12, 0x13))),
    # ... and the HURRY UP that comes for idle players (that game's objects/hurry_up.c: src/objects/mod_goon.c, the
    # HURRY UP), the mod's type 111: the set AE's five animations (80 to 84: the glove and its balloon, its two looks
    # after, flying, its slap, whose box strikes: 24 a side, 16 deep, to 64 up) and the puff it goes in (04's 80)
    dict(kind=0xAE, table_size=1, strikes={}, flying={}, gaps=True,
         extras=((0xAE, 0, None), (0xAE, 1, None), (0xAE, 2, None), (0xAE, 3, None), (0xAE, 4, (0, 0x18, 0, 0x40, 0x10)),
                 (0x04, 0, None))),
    # Springfield's opening (that game's stage_1_events: story script 38 and those it starts, 39 to 3E;
    # src/objects/mod_goon.c's SO_), the mod's type 112, in Springfield's palette (page 6): the family startled (each
    # one's 1E, by its set: Marge, Homer, Bart, Lisa), Homer sitting dazed (68), Smithers standing with Maggie (9C's 07)
    # the men in suits standing and running (80's 00, 01: in the goons' row, the first page's 4) and Patty, Selma and
    # Grampa standing and walking (C9's 00 to 03, CA's 00, 01: each in a row of the show's colours, GRAMPA_ROW,
    # PATTY_ROW, SELMA_ROW); their shadows, that game's shadow pen, drawn as this game's (not black). The scene's other
    # looks are other blocks': Channel 6's closing scenes' (98) and the power plant's (99)
    dict(kind=0x10, table_size=1, page=6, strikes={}, flying={}, gaps=True, extra_shadows=True,
         set_rows={0: {0: (0, 0)}, 1: {0: (0, 0)}, 2: {0: (0, OWN_ROWS[2][0], 'bart')}, 3: {0: (0, 0)},
                   0x9C: {3: SMITHERS_ROW + ('smithers',)}, 0x80: {4: (0, 4)}, 0xCA: {0: GRAMPA_ROW + ('grampa',)},
                   **TWINS_ROWS},
         extras=((0x00, 0x1E, None), (0x01, 0x1E, None), (0x02, 0x1E, None), (0x03, 0x1E, None), (0x01, 0x68, None),
                 (0x9C, 0x07, None), (0x80, 0x00, None), (0x80, 0x01, None), (0xC9, 0x00, None), (0xC9, 0x01, None),
                 (0xC9, 0x02, None), (0xC9, 0x03, None), (0xCA, 0x00, None), (0xCA, 0x01, None))),
    # The forest's things (src/objects/mod_goon.c, the forest's things), the mod's type 113, in the forest's palette
    # (page 1): the frog sitting and hopping (CF's 00 and 02: that game's scripted objects, scripts 0 and 6), a bird
    # flying (A0's 02: its scripts 7 to 9) and the moon's two pieces (0F's 18 and 1B: its looping scenery that leaves,
    # E8's params 4 and 7), look n the set's animation n + 1; the frog in the row its scripts force (their attributes
    # A9: row 9, for its frames' 8) and the moon in its row (AD: 13, for their 7), the bird in its frames' own
    dict(kind=0xCF, table_size=1, page=1, strikes={}, flying={}, gaps=True, set_rows={0xCF: {8: 9}, 0x0F: {7: 13}},
         extras=((0xCF, 0x00, None), (0xCF, 0x02, None), (0xA0, 0x02, None), (0x0F, 0x18, None), (0x0F, 0x1B, None))),
    # ... and its rock, a thing to throw as Krustyland's soda can (the set 04's 06 lying, 07 flying), the mod's type 114
    dict(kind=0x05, table_size=1, page=1, strikes={}, flying={}, gaps=True, extras=((0x04, 0x06, None), (0x04, 0x07, (0, 16, 4, 8, 16)))),
)
GOON_FLYING = {0x2A: (0, 8, -16, 32)}

# The other game's enemies of a scene of its own are drawn with sprite palettes that scene loads past the nine
# every scene has. The extra palette has a page of sixteen rows for each such scene that an enemy here is from
# (a page past its first: its number, and the palette set the scene asks for, with bit 7 for the second table
# of sets): an enemy's 'page' is the one it is drawn with, its sprite lists' palettes as they are.
#   1  set 85, the first half of its third stage: the zombie's (pale, grey-haired, in green)
#   2  set 88, its fifth stage: the lumberjack's and the gorilla's
#   3  set 83: the one-eared rabbit's
#   4  set 8D, its seventh stage: the ninja's
#   5  set 8B, its sixth stage: the donut's
#   6  set 81, its first stage: the goon with a hose's
#   7  set 89: Krustyland's cliff scene's (the family falling)
#   8  set 86: the cemetery's (its boss, the two gangsters, and their door)
#   9  set 87: Moe's Tavern's (its things and its people)
#  10  set 82: the bonus stages' (their pieces, the family's bonus looks)
STAGE_PAGES = {1: 0x85, 2: 0x88, 3: 0x83, 4: 0x8D, 5: 0x8B, 6: 0x81, 7: 0x89, 8: 0x86, 9: 0x87, 10: 0x82}
# ... and those past the turtles' pictures' page (11, build_simpsons.py's PICTURE_PAGE): 12 set 8E, its eighth
# stage, the Springfield Nuclear Power Plant
MORE_PAGES = {12: 0x8E}
# ... and rows of other sets' in rows of those pages that nothing of theirs is drawn with, as SET_ROWS: the power
# plant's yard's door's (set 91's 14: its entrance scene's palette) in its page's row 1
MORE_SET_ROWS = {(12, 1): (0x91, 14), (12, 6): (0x8F, 6), (12, 8): (0x8F, 13), (12, 5): (0x90, 6)}    # (... and its end scene's set 8F's 6 and 13)
# The power plant's first boss, Smithers, in the show's colours as everywhere (SMITHERS_COLOURS), but in a row of the
# stage's own page, which that game's own colours for him have (its set's row 9), with his lighter colours for his
# flash when he is hit in the row after it (that game's palette effect 40 turns his row to such colours and back, three
# times): literal colours for rows of the scenes' pages
SMITHERS_FLASH = ('78f088', '909868', '807070', 'c8c0c8', '90d0f8', 'e08050', '9080b8', 'f0b888',
                  'c0c850', '98b8b8', 'f8b060', '4878b8', 'b8a090', 'f0f878', 'e05830', '605858')
# ... and his angrier colours in his fight's third phase, in the page's row 11: that game's row 10 for him turns his
# skin orange-red, his reds brighter, his whites peach, his cape purple; the show's colours turned the same way
SMITHERS_ANGRY = ('78f088', '8a5a35', '404040', 'd06850', '50b8f8', 'ff0000', '8c3090', 'ffd6b5',
                  '6b4a21', 'a06858', 'f78494', '94189c', '94583a', 'ff6b18', 'ff3131', '202020')
# (... and that game's own flash for him, for COLORS ORIGINAL: its palette effect 40's lighter colours, by the pen)
# ... and the ending's family's row (the set 90's 6, page 12's 5): its 9, which nothing of it uses, Bart's shirt
# (build_simpsons.py's bart_behind_pens)
MORE_ROW_PENS = {(12, 5): {9: 'f34f29'}}
SMITHERS_FLASH_THEIRS = {2: '807070', 5: 'e08050', 6: 'f0b888', 7: 'f0b0b8', 8: 'c0c850', 9: 'c8c0c8', 11: '4878b8',
                         12: '98c0f8', 13: 'f0f878', 14: 'e05830'}
MORE_ROW_COLOURS = {SMITHERS_BOSS_ROW: SMITHERS_COLOURS, (12, 10): SMITHERS_FLASH, (12, 11): SMITHERS_ANGRY}

# ---- the Japanese set's features on the other game's stages (CROSSOVER): simpjapan.py, japanese.bin ----
# (each feature's bit, as runtime/include/game/mod_simpsons_api.h's MOD_SIMPSONS_JAPANESE_*)
JAPANESE_BITS = dict(SCORES=0, LIFE_REFILL=1, LIFE_BONUS=2, BONUS_GAMES=3, LIFE_OVER_FULL=4, FOOD_BY_BUTTON=5,
                     WEAPONS_IN_AIR=6, WEAPON_DAMAGE=7, HAT_THROWERS=8, BOSSES=9, ITEM_BOXES=10, ATOMIC_BOMBS=11,
                     STRONGBOX=12, OBSTACLES=13, SMITHERS_FRUIT=14, CHARACTER_CHOICE=15, ENDING_CAST=16, ENEMIES=17,
                     FOOD_VALUES=18, PLAYER_MOVES=19, GAME_ENDS=20)
# the World program's pieces each feature reads as the Japanese program's of the same name (or at its place there,
# where given), wherever the converter copies them into data.bin: as the World decompilation's own Japanese
# features take them (its src/game/japanese_features.c, k_tables and k_overrides)
JAPANESE_OVERLAYS = [
    # the goons' waits before they strike, by the players, the ninja's (kind A1) delays; the robot's actions and
    # states after a hit; the knights' entrances; the plain goon's behaviour record
    ('ENEMIES', 'goon_strike_waits_by_players', None),
    ('ENEMIES', 'shovel_goon_close_strike_waits_by_players', None),
    ('ENEMIES', 'shovel_goon_far_strike_waits_by_players', None),
    ('ENEMIES', 'fat_goon_strike_waits_by_players', None),
    ('ENEMIES', 'kind_a1_attack_delays_by_players', None),
    ('ENEMIES', 'robot_actions_after_hit', None),
    ('ENEMIES', 'robot_status_after_hit', None),
    ('ENEMIES', 'knight_entrances', None),
    ('ENEMIES', 'goon_behaviour', None),
    # the wrestler's quick attacks and guard by the players, its speeds by the rank; the Krusty balloon's boxes, its
    # hits before it flies off and its throws; stage 3's boss's slow attacks, follow-ups and life where it is beaten;
    # the Dreamland boss's levels where it changes form (that set's piece there has another name)
    ('BOSSES', 'wrestler_quick_attack_chances_by_players', None),
    ('BOSSES', 'wrestler_guard_chances_by_players', None),
    ('BOSSES', 'wrestler_speeds_by_rank', 0x021EDD),
    ('BOSSES', 'krusty_balloon_hit_boxes', None),
    ('BOSSES', 'krusty_balloon_hit_limits_by_players', None),
    ('BOSSES', 'krusty_balloon_throw_z_speeds', None),
    ('BOSSES', 'stage_3_boss_slow_attack_chances_by_players', 0x03DF36),
    ('BOSSES', 'stage_3_boss_follow_up_chances_by_players', None),
    ('BOSSES', 'stage_3_boss_beaten_vitality', None),
    ('BOSSES', 'object_1a_levels', 0x035699),
    # the foods' kinds of hit, the life each kind gives, the foods' moves
    ('FOOD_VALUES', 'food_hit_kinds', None),
    ('FOOD_VALUES', 'pickup_vitality', None),
    ('FOOD_VALUES', 'food_moves', None),
    # the heights the characters throw at (Lisa's lower)
    ('PLAYER_MOVES', 'player_throw_heights', None),
    # each enemy's points: the byte after its life in its setup, the entry of the score table it gives (the
    # Japanese set's longer table: JAPANESE_PIECES' score_additions), in every setup the converter copies
    ('SCORES', '*setups points*', None),
]
# the pictures the Japanese features want that data.bin has not, made as the goons' blocks are (build_simpsons.py,
# goon_block) into japanese.bin's own data, at JAPANESE_DATA, its cells after all the World's (so that none of theirs
# moves): the mod's types 200 on, by their order here (runtime/src/mod_characters.c, mod_goon_block_of).
# 200: the ending's seven more of the reunion (that set's stage_8_end_reunion_table, 025790: the sets A5 to A8, C5 and
# 86, the World set's own), its looks (kt_look's, past the block's own first) each set's run and the animation it stops
# on: A5's 08 and 0A, A6's 00 and 03, A7's 00 and 04, A8's 00 and 05, C5's 00 and 01, 86's 00 and 01, in the power
# plant's page as the reunion's others
JAPANESE_DATA = 0x500000
JAPANESE_CAST = ((0xA5, 0x08, 0x0A), (0xA6, 0x00, 0x03), (0xA7, 0x00, 0x04), (0xA8, 0x00, 0x05), (0xC5, 0x00, 0x01),
                 (0x86, 0x00, 0x01))
JAPANESE_BLOCKS = [
    dict(kind=0xA5, table_size=1, page=12, strikes={}, flying={},
         extras=tuple((kind, number, None) for kind, run, stop in JAPANESE_CAST for number in (run, stop))),
    # 201: that set's item box (its program's own set 12: 17 standing, 18 breaking), the visible one's, in Dreamland's
    # page ('japanese': made from that program); its row 13 the page 11's 8 (JAPANESE_ROWS)
    dict(kind=0x12, table_size=1, page=5, rows={13: (11, 8)}, strikes={}, flying={}, japanese=True,
         extras=((0x12, 0x17, None), (0x12, 0x18, None))),
    # 202: what Butte's stack throws out, a thing to throw (that set's obstacle 0C: its set 05's 0C lying, 0D flying,
    # its 00 the burst), as Butte's stone's block is; its row 14 the page 11's 10
    dict(kind=0x05, table_size=1, page=2, rows={14: (11, 10)}, strikes={}, flying={}, japanese=True,
         extras=((0x05, 0x0C, None), (0x05, 0x0D, (0, 16, 4, 8, 16)))),
    # 203: Butte's strongbox (its set 05's 36 standing, 37 bursting open, 00 the burst); its row 13 the page 11's 9
    dict(kind=0x05, table_size=1, page=2, rows={13: (11, 9)}, strikes={}, flying={}, japanese=True,
         extras=((0x05, 0x36, None), (0x05, 0x37, None), (0x05, 0x00, None))),
    # 204: the food the strongbox leaves, that set's own food 0B (its set 09's 16 lying, 17 eaten: a heap of the
    # apple's and the orange's cells, in their row of the foods' page, as the pickups' own; no body box, as theirs)
    dict(kind=0x09, table_size=1, page=0, strikes={}, flying={}, japanese=True, body_box=0,
         extras=((0x09, 0x16, None), (0x09, 0x17, None))),
]
# ... and the rows those are drawn with as that set has them on the screen with them (its palette RAM then, its
# program's rows), put in the extra palette's page 11's rows 8 to 10 (none of the game's draws with those) at each
# stage's start: Dreamland's box's, the strongbox's, Butte's stack's thing's
JAPANESE_ROWS = ((8, 0x05B9A0), (9, 0x05B8C0), (10, 0x05B8E0))
# pieces of the Japanese program the turtle game's code reads by name (src/objects/mod_goon.c and others), where it
# has the World's values in its own code: (name, place there or None for its layout's, length or None for its own)
JAPANESE_PIECES = [
    ('wrestler_jump_chances_by_players', 0x021ED1, 4),   # (by the players there, where the World's are by the rank)
    ('stage_8_boss_invulnerable_times_by_players', None, None),
    ('stage_8_boss_run_skip_attack_chances_by_players', None, 5),   # (with the next table's first: four players')
    ('football_player_beaten_vitality', None, None),
    ('burns_robot_quick_attack_chances_forms_0_to_3', None, None),
    ('burns_robot_boxes', None, None),
    ('stage_7_boss_hit_boxes', None, 48),                # (with its quick attacks' chances after them)
    ('screen_shake_steps', None, None),
    ('cemetery_obstacle_food', None, None),
    ('robot_object_setup', None, None),                  # (its life at +4)
    ('stage_8_end_reunion_table', 0x025790, 63),         # (the ending's seven more: kind, run, stop, x, y, wait, run)
    ('stage_8_end_reunion_rows', 0x05B280, 64),          # (... and its scene's sprite rows 5 and 6: the dog's, the cat's)
    ('palette_sets_0_0_rest', None, None),               # (its fixed layer's palettes 1 to 3: the gauge's three bars)
    ('palette_sets_0_0_rest_2', None, None),
    ('palette_sets_0_0_rest_3', None, None),
    ('bear_attack_delays_by_players', None, 4),          # (with four players' after it: the next table's first)
    ('football_player_attack_delays_by_players', None, None),
    ('score_additions', None, None),                     # (its eleven entries: 0, 1, 2, 3, 5, 10 ... 200, in BCD)
    ('food_hit_kinds', None, None),                      # (a food's kind of hit by its number: its 0B's, the strongbox's)
    ('pickup_vitality', None, None),                     # (... and what each kind gives of a life of 40)
]
