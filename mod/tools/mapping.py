"""Which Simpsons animation each turtle animation slot shows.

A turtle's animation set is a table by (routine, state); the slots (6, 0-3) are its attack as it hits an enemy
thrown at it. Each slot names the Simpsons player animation (the index in a character's animation table,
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
# the jump attack marks no strike frame for three of them
JUMP_ATTACK = {'homer': ('strike', 57, 6), 'bart': ('strike', 57, 3), 'lisa': ('strike', 57, 4), '*': 57}
CROUCH = 61
KNOCKED_BACK, FALLING = 69, 70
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
    (3, 0): {'homer': ('seq', [(SWING, 1), (SWING, 2), (SWING, 3), (SWING, 3), (SWING, 4)]), '*': ATTACK},
    (3, 1): ATTACK_2, (3, 2): THRUST, (3, 3): SWING, (3, 4): THRUST,
    (3, 5): {'lisa': ('seq', [(CARRY, 0)] * 4 + [(ATTACK, -1)] * 2),
             'homer': ('seq', [(CARRY, 0)] * 4 + [(ATTACK, -1)] * 2),
             '*': ('seq', [(CARRY, 0)] * 5 + [(ATTACK, -1)] * 2)},
    (3, 6): {'homer': JUMP_ATTACK['homer'], 'bart': ATTACK, '*': SWING},
    (3, 7): {'homer': ('seq', [(ROLL, 0), (ROLL, 1), (ROLL, 2), (ROLL, 3), (ROLL, 0), (ROLL, 1), (ROLL, 2), (57, 6)]),
             'lisa': ATTACK_2, 'bart': ATTACK, '*': SWING},
    (3, 8): {'homer': JUMP_ATTACK['homer'], '*': AIR_ATTACK},
    (3, 9): JUMP_ATTACK, (3, 10): JUMP_ATTACK, (3, 11): JUMP_ATTACK,
    # routine 4: what happens to a turtle
    (4, 0): HURT, (4, 1): HURT_2, (4, 2): HURT_3,               # hit: flinches and recovers
    (4, 3): RECOIL,                                             # hit and staggering back
    (4, 4): KNOCKED_BACK, (4, 5): FALLING,                      # knocked back in the air, then down
    (4, 6): RISE, (4, 9): RISE,                                 # back on its feet
    (4, 7): ('cycle', ROLL), (4, 8): ('cycle', ROLL),           # tumbling along the ground
    (4, 10): KNOCKED_BACK,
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
    (4, 32): ('seq', [(CHEER, 0), (CHEER, 1), (LYING, 0)]),     # its last health gone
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
    # the turtle's attack as it hits an enemy thrown at it
    (6, 0): ATTACK, (6, 1): ATTACK, (6, 2): ATTACK, (6, 3): ATTACK,
}
