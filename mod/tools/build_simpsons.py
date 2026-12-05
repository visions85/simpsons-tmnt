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

  hud.bin                                 the other game's players' panels (simphud.py)
  title.bin                               its title screen's sky, clouds and logo (simptitle.py)
  stage.bin                               its first stage, Springfield: its backdrop and its list (build_stage.py)
  stage2.bin                              its second, Krustyland: its backdrop, its list and its floor (build_stage.py)
  sound_program.bin, sound_samples.bin   the other game's sound program and its samples as its ROMs have them,
                for its own sound board, which the game runs beside the turtle game's

Usage: build_simpsons.py TMNT_ROM_DIR SIMPSONS_ROM_DIR SIMPSONS_ASSETS OUT_DIR
"""
import os, struct, sys
import numpy as np
import tmntprog as T
import simpprog as Sp
import simpgfx as G
from mapping import MAPPING, CHARACTERS, KEEP_OTHERS, HELD_RAISE, SHADOW_LOOKS
from mapping import NATIVE_ATTACKS, ATTACK_DEPTH, ATTACK_HEIGHT_FROM, ATTACK_HEIGHT, COMBOS, WALK_SPEEDS
from mapping import NATIVE_AIR, AIR_HEIGHT_FROM, AIR_HEIGHT, AIR_HOLD, PROFILE_PAGES, EXTRA_PROFILES, PROFILES_MAX
from mapping import OWN_DEPTH, OWN_HEIGHT_FROM, OWN_HEIGHT, AIR_DEPTH, WEAPON_BOXES
from mapping import OWN_ANIMATIONS, OWN_SLOTS, OWN_MOVES, OWN_ARMED
from mapping import BEST_PLAYERS_TINTS
from mapping import GOON_KIND, GOON_BEHAVIOUR, GOON_BEHAVIOUR_SIZE, GOON_STRIKE_WAITS, GOON_SETUP, GOON_STRIKES, GOON_BODY_BOX
from mapping import HELD_SLOT, GOON_JUMP_CHANCES, GOON_RANK_BASE, GOON_RANK_PLAYERS
from mapping import ZOOM_STEPS_POINTER, ZOOM_STEPS_BANK
from mapping import WEAPON_USE_OWN, WEAPONS_NO_BLOW
from mapping import WEAPON_USE, WEAPON_HALF, WEAPON_THROWN, WEAPONS, WEAPON_USES
from mapping import FOOD_KIND, FOODS, FOOD_HIT_KINDS, PICKUP_VITALITY, FOOD_MOVES, PELLET_ANIMATION, THROW_HEIGHTS
from mapping import TEAM_ANIMATIONS, TEAM_BOXES
from mapping import THROW_AWAY, TAKING, STUMBLE, STUMBLE_FRAMES, EFFECT_SAMPLES, SOUND_PROGRAM, SOUND_SAMPLES, MORE_GOONS, GOON_FLYING, STAGE_PAGES
from mapping import MORE_PAGES, MORE_SET_ROWS, MORE_ROW_COLOURS, SMITHERS_FLASH_THEIRS, SMITHERS_BOSS_ROW, MORE_ROW_PENS
from mapping import SHOW_ROWS
from mapping import PLAYER_MOVES, PLAYER_JUMP_ATTACKS, SMITHERS_ROW, SMITHERS_COLOURS, OWN_ROWS, OWN_TEAM_UPS, ROW_COLOURS, ROW_COPIES, SET_ROWS

DATA_BASE = 0x200000
CELL_BASE = 0x4000
BANK_CELLS = 0xC000         # (the sprite's colour byte has two bits free for the code, past the turtle game's own bit 4
                            # of it: codes up to FFFF, three times the sprite ROM's 4000 cells past it)
BOARD_PAGE = 0xFD           # (a cell's page that draws it with the board's own sprite rows, as the sprite ROM's cells:
                            # a turtle's colours, so that one set of pictures in the pens the four share is each one's;
                            # the runtime's MOD_BOARD_PAGE)
XO = (0, 1, 4, 5, 16, 17, 20, 21)
YO = (0, 2, 8, 10, 32, 34, 40, 42)
SIZE_CODE = {(1, 1): 0, (2, 1): 1, (1, 2): 2, (2, 2): 3, (4, 2): 4, (2, 4): 5, (4, 4): 6, (8, 8): 7}
ALIGN = {(1, 1): 1, (2, 1): 2, (1, 2): 4, (2, 2): 4, (4, 2): 8, (2, 4): 16, (4, 4): 16, (8, 8): 64}
SET_STARTS = (0x208D0, 0x231F8, 0x25CD4, 0x2883E)
PICTURE_ROWS = (0xC2E4, 0xC344, 0xC324, 0xC304)  # (the choice screen's palette rows of the turtles, in turn: TURTLE_HEADS')
PICTURE_PAGE = 11           # (... the extra palette's page they are drawn with: those rows its first four)
RECORD = 40                 # a character's record in data.bin's header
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
    """The extra cells. A sprite's cells are where the K051960 reads them: from a code aligned to its size, its cells
    at XO and YO from it. Each sprite goes after the last one ('next' past it), the cells its alignment leaves between
    its own unused; but once 'fill_from' is set (the team-ups', which come last), a sprite goes at the first place
    from there where its cells are all free, among those after it and between them (a sprite two cells high takes
    the code and the code + 2, of the four its alignment spans), so that they fit in what is left. (The cells left
    between the others' stay blank: something of the game's may show one of them now and then.) And while 'gaps' is
    set (a block of MORE_GOONS with 'gaps': those added once the bank was full), a sprite goes in the first place
    under 'next' where its cells are all free, in what the others' alignment left: none of theirs moves, nor 'next'"""
    def __init__(self):
        self.data = bytearray(BANK_CELLS * 128)
        self.pages = bytearray(BANK_CELLS)      # the page of the extra palette a cell is drawn with
        self.taken = bytearray(BANK_CELLS)
        self.next = 0
        self.known = {}
        self.first = {}                         # (the lowest code each size might still fit at, from 'fill_from')
        self.fill_from = None
        self.gaps = False
        self.gap_first = {}                     # (... and in the gaps)

    def room(self):
        """What is left in the gaps under 'next': the free cells, and how many sprites of two by two cells and of four
        by two still fit there (what 'gaps' places; a sprite four cells high goes there as its two halves)"""
        free = self.next - sum(self.taken[:self.next])
        fits = {}
        for size in ((2, 2), (4, 2)):
            align = ALIGN[size]
            offsets = [XO[x] + YO[y] for y in range(size[1]) for x in range(size[0])]
            fits[size] = sum(1 for c in range(0, self.next - align + 1, align) if not any(self.taken[c + o] for o in offsets))
        return free, fits

    def place(self, im, page=0, tag=None):
        """The code (from 0) of a sprite of im's cells, laid out as the K051960 reads it, drawn with a page of the
        extra palette ('tag': a sprite that is not to be one with another of the same pixels: place_twinned)"""
        h, w = im.shape[0] // 16, im.shape[1] // 16
        key = (w, h, im.tobytes(), page, tag)
        if key in self.known:
            return self.known[key]
        align = ALIGN[(w, h)]
        offsets = [XO[x] + YO[y] for y in range(h) for x in range(w)]
        if self.gaps:
            code = self.gap_first.get((w, h), 0)
            while code + align <= self.next and any(self.taken[code + o] for o in offsets):
                code += align
            self.gap_first[(w, h)] = code
            if code + align > self.next:
                raise SystemExit("the sprite bank's gaps are full")
        elif self.fill_from is None:
            code = (self.next + align - 1) // align * align
        else:
            code = self.first.get((w, h), (self.fill_from + align - 1) // align * align)
            while code + align <= BANK_CELLS and any(self.taken[code + o] for o in offsets):
                code += align
            self.first[(w, h)] = code
        if code + align > BANK_CELLS:
            raise SystemExit("the sprite bank is full")
        for o in offsets:
            self.taken[code + o] = 1
        if not self.gaps:
            self.next = max(self.next, code + align if self.fill_from is None else code + max(offsets) + 1)
        for y in range(h):
            for x in range(w):
                c = code + XO[x] + YO[y]
                self.data[c * 128:c * 128 + 128] = cell_bytes(im[y * 16:y * 16 + 16, x * 16:x * 16 + 16])
                self.pages[c] = page
        self.known[key] = code
        return code


# The characters in the show's colours (OWN_ROWS, the pens' splits, ROW_COLOURS, Smithers' rows) can be drawn in that
# game's own colours instead (OPTIONS > MOD > COLORS ORIGINAL): for each cell whose pixels a split of pens changed,
# the cell as it was, 'twins.bin' (the runtime draws it instead with the option off), and for each row whose colours
# were changed, its colours as they were (OFF_ROWS, made with the palette)
TWINS = {}


def place_twinned(bank, im, plain, page=0):
    """bank.place, for a sprite whose pixels a split of pens may have changed from 'plain', its pixels as that game
    has them: when it did, the sprite is one of its own (no other sprite of the same pixels shares its cells) and its
    cells' twins, plain's, are kept (TWINS)"""
    if plain is None or np.array_equal(im, plain):
        return bank.place(im, page)
    code = bank.place(im, page, tag=('show', plain.tobytes()))
    h, w = im.shape[0] // 16, im.shape[1] // 16
    for y in range(h):
        for x in range(w):
            TWINS[code + XO[x] + YO[y]] = cell_bytes(plain[y * 16:y * 16 + 16, x * 16:x * 16 + 16])
    return code


def split(w, h):
    """Rectangles (x, y, w, h), in cells, of sizes the K051960 has, that tile a w x h sprite"""
    if (w, h) in SIZE_CODE:
        return [(0, 0, w, h)]
    if w > h:
        return split(w // 2, h) + [(x + w // 2, y, a, b) for x, y, a, b in split(w - w // 2, h)]
    return split(w, h // 2) + [(x, y + h // 2, a, b) for x, y, a, b in split(w, h - h // 2)]


def pen_areas(im, pen):
    """The areas of pen 'pen' in a sprite's pens (touching across corners too): each its pixels and the pens of the
    pixels about it"""
    h, w = im.shape
    seen = np.zeros(im.shape, bool)
    for y, x in zip(*np.nonzero(im == pen)):
        if seen[y, x]:
            continue
        seen[y, x] = True
        todo, area, about = [(y, x)], [], set()
        while todo:
            a, b = todo.pop()
            area.append((a, b))
            for c in range(max(0, a - 1), min(h, a + 2)):
                for d in range(max(0, b - 1), min(w, b + 2)):
                    if im[c, d] == pen and not seen[c, d]:
                        seen[c, d] = True
                        todo.append((c, d))
                    elif im[c, d] != pen:
                        about.add(int(im[c, d]))
        yield area, about


def grampa_pens(im):
    """Grampa's sprite's pens for his row of the show's colours (GRAMPA_COLOURS): that game's tan (2) is his shoes'
    and the lines in his face and hands; his shoes (an area of it touching no skin, 1) to a pen of their own (5)"""
    out = im.copy()
    for area, about in pen_areas(im, 2):
        if 1 not in about:
            for a, b in area:
                out[a, b] = 5
    return out


def smithers_pens(im):
    """Smithers' sprite's pens for his row of the show's colours (SMITHERS_COLOURS). That game's palette for him
    gives one pen to things of his the show colours apart, which here have to be pens apart, by what they touch:
    - his jacket's white (1) is the white of his teeth (small, in his face: 13 about them), of Maggie's eyes and of
      what he carries (touching none of his bow tie 5, his shirt 7, his jacket's lines 9 or his shirt's lines 14):
      those to his shirt's white (7), and the grey lines between his teeth (9) to a grey of their own (3)
    - his trousers' grey (9) is his jacket's lines too (lines in the white, most of their pixels beside it): those
      to the outline (2)
    - his bow tie's red (5) is his tongue's too: the bow tie (touching his shirt, 7) to a pen of its own (6), his
      glasses' white (6) to his shirt's (7)
    - his shirt's lines (14, touching his shirt 7) are his mouth's and his cape lining's red too: those to the
      outline (2)
    - his shoes' tan (8) is the lines in his skin and Maggie's too: his shoes (less than half of them beside skin,
      13, as lines in it are) to a pen of their own (15), and the bits of skin above them (small, touching them), his
      socks, to white (7)"""
    out = im.copy()
    out[im == 6] = 7
    for area, about in pen_areas(im, 1):
        if not about & {5, 7, 9, 14} or (13 in about and len(area) <= 12):
            for a, b in area:
                out[a, b] = 7
        if 13 in about and len(area) <= 12:
            for a, b in area:
                near = out[max(0, a - 1):a + 2, max(0, b - 1):b + 2]
                near[im[max(0, a - 1):a + 2, max(0, b - 1):b + 2] == 9] = 3
    for area, about in pen_areas(im, 9):
        beside = sum(1 for a, b in area if (im[max(0, a - 1):a + 2, max(0, b - 1):b + 2] == 1).any())
        if 1 in about and 2 * beside > len(area):
            for a, b in area:
                if out[a, b] == 9:
                    out[a, b] = 2
    for area, about in pen_areas(im, 5):
        if 7 in about:
            for a, b in area:
                out[a, b] = 6
    for area, about in pen_areas(im, 14):
        if 7 in about:
            for a, b in area:
                out[a, b] = 2
    shoes = np.zeros(im.shape, bool)
    for area, about in pen_areas(im, 8):
        skin = sum(1 for a, b in area if (im[max(0, a - 1):a + 2, max(0, b - 1):b + 2] == 13).any())
        if 2 * skin < len(area):
            for a, b in area:
                out[a, b] = 15
                shoes[a, b] = True
    for area, about in pen_areas(im, 13):
        if len(area) <= 16 and any(shoes[max(0, a - 1):a + 2, max(0, b - 1):b + 2].any() for a, b in area):
            for a, b in area:
                out[a, b] = 7
    return out


def bart_pens(im, shading=14, wheels=True):
    """Bart's sprite's pens for his row of the show's colours (OWN_ROWS): that game's palette gives his shirt's
    shading lines the pen of his shorts and shoes (8), which in the show are apart (a red shirt, blue shorts); the
    areas of it (side by side, not across corners) most of whose pixels are beside his shirt (7) go to a red of their
    own ('shading': 14 in his row; in the cliff scene's row, ROW_COLOURS, 9). With 'wheels' (his row, where his
    skateboard's wheels are pink): its red (5) is his skateboard's wheels' where it touches the board (6, 9) or its
    underside (15), and his tongue's and the rest's elsewhere, which go to his row's other red (14); and the white
    (10) that touches the board and not his skin is its stripe, pink as the wheels (5)"""
    out = im.copy()
    h, w = im.shape
    seen = np.zeros(im.shape, bool)
    for y, x in zip(*np.nonzero(im == 8)):
        if seen[y, x]:
            continue
        seen[y, x] = True
        todo, area, beside = [(y, x)], [], 0
        while todo:
            a, b = todo.pop()
            area.append((a, b))
            near = [(c, d) for c, d in ((a - 1, b), (a + 1, b), (a, b - 1), (a, b + 1)) if 0 <= c < h and 0 <= d < w]
            beside += any(im[c, d] == 7 for c, d in near)
            for c, d in near:
                if im[c, d] == 8 and not seen[c, d]:
                    seen[c, d] = True
                    todo.append((c, d))
        if 2 * beside > len(area):
            for a, b in area:
                out[a, b] = shading
    if wheels:
        for area, about in pen_areas(im, 5):
            if not about & {6, 9, 15}:
                for a, b in area:
                    out[a, b] = 14
        for area, about in pen_areas(im, 10):       # (the white stripe along the board: pink, as the wheels)
            if about & {6, 9} and not about & {1, 13}:
                for a, b in area:
                    out[a, b] = 5
    return out


def frame_marks(cells, sprs, eyes=None):
    """Where a frame's shadow (pen 15: its top) and its foot are, on the screen from the object's point, for the
    pens' splits that go by the whole frame (FRAME_SPLITS), and with 'eyes' (a pen and the sprite palette it is
    in) where its eyes are (their top, bottom, left and right)"""
    pens, cols, ox, oy = G.compose(cells, sprs)
    marks = {'foot': int(np.nonzero(pens.any(axis=1))[0].max()) - oy if pens.any() else 0}
    if eyes:
        ys, xs = np.nonzero((pens == eyes[0]) & (cols == eyes[1]))
        if len(ys):
            marks.update(eyes_top=int(ys.min()) - oy, eyes_bottom=int(ys.max()) - oy,
                         eyes_left=int(xs.min()) - ox, eyes_right=int(xs.max()) - ox)
    ys, _ = np.nonzero(pens == 15)
    if len(ys):
        marks['shadow_top'] = int(ys.min()) - oy
    return marks


def barney_pens(im, ys, xs, marks):
    """Barney's sprite's pens for Moe's Tavern's row of the show's colours (ROW_COLOURS): that game draws his sandals
    in the brown of his hair's strokes (3), his shirt's pen (4) and his skin's shading (2). By the frame ('ys' the
    screen's rows of the sprite's, 'marks' the frame's, frame_marks): from a little above the top of his shadow (or
    his frame's last twelve rows, with none) are his sandals, the brown to his jeans' blue (7), the shirt's pen to
    white (10), the shading to his jeans' dark blue (8)"""
    out = im.copy()
    for r, y in enumerate(ys):
        line, was = out[r], im[r]
        if y >= (marks['shadow_top'] - 6 if 'shadow_top' in marks else marks['foot'] - 12):
            line[was == 3] = 7
            line[was == 4] = 10
            line[was == 2] = 8
    return out


def skinner_pens(im, ys, xs, marks):
    """Skinner's sprite's pens for Springfield's row of the show's colours (ROW_COLOURS): that game draws his hair in
    the brown of the lines in his face (3). By the frame (as barney_pens; 'marks' with his eyes, pen 11): that pen
    above his eyes, or behind them down to their foot, is his hair, to a grey of its own (12)"""
    out = im.copy()
    if 'eyes_top' not in marks:
        return out
    for r, y in enumerate(ys):
        hair = (y < marks['eyes_top']) | ((y <= marks['eyes_bottom']) & (xs < marks['eyes_left'] - 1))
        out[r][hair & (im[r] == 3)] = 12
    return out


def milhouse_pens(im):
    """Milhouse's sprite's pens for Krustyland's row of the show's colours (ROW_COLOURS): that game gives his shirt's
    white (10) to his glasses' lenses too; its small areas (to 30 pixels) that touch none of his shirt's shading (11)
    are his lenses, to a white of their own (4)"""
    out = im.copy()
    for area, about in pen_areas(im, 10):
        if len(area) <= 30 and 11 not in about:
            for a, b in area:
                out[a, b] = 4
    return out


OWN_PENS = {2: bart_pens}
def bart_behind_pens(im, ys, xs, marks):
    """Bart's shirt in the ending's family seen from behind (its set 14, the set 90's row 6, POWER_PLANT_END): that
    game's light blue there (7) is Maggie's suit too; his, left of her (left of 20 across from the frame's point), to
    a pen the row has no use for (9: MORE_ROW_PENS, his red)"""
    out = im.copy()
    for r in range(im.shape[0]):
        out[r][(xs < 20) & (im[r] == 7)] = 9
    return out


FRAME_SPLITS = {'barney': (barney_pens, None), 'skinner': (skinner_pens, (11, 4)),      # (how, and the eyes it wants)
                'bart_behind': (bart_behind_pens, None)}
PEN_SPLITS = {'smithers': lambda im: smithers_pens(im), 'grampa': lambda im: grampa_pens(im), 'bart_cliff': lambda im: bart_pens(im, shading=9, wheels=False),
              'bart': lambda im: bart_pens(im), 'milhouse': milhouse_pens}
# The bonus stages' results' signs for places 5 to 8, which that game has not (it has four players): its 4TH sign
# (kind 0E's 8E: '4T' a sprite of 32 by 16, 'H' another) with its '4' (that sprite's left 16 columns) that game's
# digit in its place (0E's B5 to B8, its timer's, which it never shows), its pens the sign's (its fill 1 the sign's
# 4, its edge 8 the same)
g_nth_digits = {}


def nth_pens(im, digit):
    if im.shape != (16, 32) or digit not in g_nth_digits:
        return im
    made = im.copy()
    glyph = g_nth_digits[digit]
    made[:, :16] = np.where(glyph == 1, 4, glyph)
    return made


PEN_SPLITS.update({'nth%d' % digit: (lambda im, digit=digit: nth_pens(im, digit)) for digit in range(5, 9)})


# ... and the tags 5P to 8P over players 5 to 8's places: the family's tags 1P to 4P (their sets' animation 90: the
# number and P a sprite of 32 by 16 in the colour of its own, the number white (1) edged (8)), the number's place
# (its columns 1 to 16, its rows 1 to 14) the tag's colour, the digit in it
def tag_pens(im, digit):
    if im.shape != (16, 32) or digit not in g_nth_digits:
        return im
    made = im.copy()
    pens, counts = np.unique(im[(im != 0) & (im != 1) & (im != 8)], return_counts=True)
    colour = int(pens[np.argmax(counts)]) if len(pens) else 4
    made[1:15, 1:17] = colour
    glyph = g_nth_digits[digit]
    for y in range(1, 15):
        for x in range(16):
            if glyph[y, x]:
                made[y, x + 1] = glyph[y, x]
    return made


PEN_SPLITS.update({'tag%d' % digit: (lambda im, digit=digit: tag_pens(im, digit)) for digit in range(5, 9)})
g_own = None    # (while a character with a row of its own is made: its row, its sprites' codes and its pens' split)


def own_row(sp, cells, simpsons_kind):
    """What a character with a row of its own in the extra palette's first page (OWN_ROWS) needs while its sprites
    are made: that row, the codes of the sprites of its sets (its own and its portrait set) that are drawn in its
    row 0 there, and how its pens are split; None for the others. Its team-up animations (OWN_TEAM_UPS) have the
    family member it teams up with in its set too, in the same row 0: of their sprites only those with its own pens
    (OWN_TEAM_UPS' pens: Bart's shirt and shorts) are its, the rest staying in row 0"""
    if simpsons_kind not in OWN_ROWS:
        return None
    team_ups, its_pens = OWN_TEAM_UPS.get(simpsons_kind, ((), ()))
    codes = set()
    for kind in (simpsons_kind, PORTRAIT_KIND + simpsons_kind):
        bank_s, table = Sp.anim_set(sp, kind)
        for number, animation in enumerate(Sp.anim_table(sp, bank_s, table)):
            team_up = kind == simpsons_kind and number in team_ups
            for f in Sp.frames(sp, bank_s, animation):
                if f['end']:
                    continue
                for s in Sp.sprites(sp, bank_s, f['sl'], f['n']):
                    if s['col'] == 0 and (not team_up or np.isin(cells.sprite(s['code'], s['attr'] & 15), its_pens).any()):
                        codes.add(s['code'] & 0x7FFF)
    return dict(row=OWN_ROWS[simpsons_kind][0], codes=codes, pens=OWN_PENS[simpsons_kind])


def convert_list(cells, bank, sprs, rows=None, page=0, shadow=False):
    """A Simpsons sprite list as TMNT sprite list entries (8 bytes each); 'rows' gives the extra palette's row for a
    sprite palette of the other game's, or a (page, row) of another page's that its cells are drawn with, and a
    third, the name of how their pens are split for that row (PEN_SPLITS); 'page' is a page of the extra palette
    past its first, which has the other game's sixteen sprite palettes of one of its scenes as they are; with 'shadow',
    a sprite all of the other game's shadow pen (15) is one of this game's shadows (its colour's bit 7: what is under
    it darker); with 'any' for it, a sprite with any of that pen casts it, the rest of it drawn as it is"""
    out = []
    marks = None
    for s in sprs:
        size = s['attr'] & 15
        im = cells.sprite(s['code'], size)
        plain = im
        own = g_own if g_own and not page and s['col'] == 0 and (s['code'] & 0x7FFF) in g_own['codes'] else None
        row = own['row'] if own else (rows or {}).get(s['col'], s['col'] if page else min(s['col'], 8))
        cell_page = page
        if isinstance(row, tuple):      # (a row of another page's: its cells are drawn with that page)
            cell_page, row, *splits = row
            for name in splits:
                if name in FRAME_SPLITS:        # (by where its pixels are in the whole frame)
                    how, eyes = FRAME_SPLITS[name]
                    if marks is None:
                        marks = frame_marks(cells, sprs, eyes)
                    tall, wide = im.shape
                    flips_x = bool(s['code'] & 0x8000) ^ bool(s['attr'] & 0x10)
                    ys = -s['y'] - tall // 2 + (np.arange(tall)[::-1] if s['attr'] & 0x20 else np.arange(tall))
                    xs = s['x'] - wide // 2 + (np.arange(wide)[::-1] if flips_x else np.arange(wide))
                    im = how(im, ys, xs, marks)
                else:
                    im = PEN_SPLITS[name](im)
        if own:
            im = own['pens'](im)
        h, w = im.shape[0] // 16, im.shape[1] // 16
        flip_x = bool(s['code'] & 0x8000) ^ bool(s['attr'] & 0x10)
        flip_y = bool(s['attr'] & 0x20)
        left, top = s['x'] - w * 8, -s['y'] - h * 8          # screen offsets from the object's point
        pieces = split(w, h)
        if bank.gaps and len(pieces) == 1 and h == 4:   # (in the bank's gaps: too big for one, its halves, one above
            pieces = [(0, 0, w, 2), (0, 2, w, 2)]       #  the other)
        for px, py, pw, ph in pieces:
            sub = im[py * 16:(py + ph) * 16, px * 16:(px + pw) * 16]
            if not sub.any():
                continue
            # (a sprite that is not one of the turtle game's sizes is two or four of them here, side by side or one
            # above another: which of them this one is, counted the way they are on the screen, in the low bits of
            # its flips, so that zoomed they are placed and drawn as the one sprite they are there. 0 a whole one;
            # else 1 and 2 the two, or 3 to 6 the four, and 8 more when they are one above another)
            part = 0
            if len(pieces) > 1:
                down = pieces[0][0] == pieces[1][0]
                index = py // ph if down else px // pw
                if flip_y if down else flip_x:
                    index = len(pieces) - 1 - index
                part = (8 if down else 0) | (1 + (2 + index if len(pieces) == 4 else index))
            code = CELL_BASE + place_twinned(bank, sub, plain[py * 16:(py + ph) * 16, px * 16:(px + pw) * 16], cell_page)
            sx = left + ((w - px - pw) if flip_x else px) * 16
            sy = top + ((h - py - ph) if flip_y else py) * 16
            colour = (row & 15) | ((code >> 13) & 7) << 4
            if shadow and ((sub == 15).any() if shadow == 'any' else (sub[sub != 0] == 15).all()):
                colour |= 0x80
            out.append(struct.pack('>BBBBhh', SIZE_CODE[(pw, ph)] << 5 | (code >> 8) & 0x1F, code & 0xFF, colour,
                                   (0x80 if flip_x else 0) | (0x40 if flip_y else 0) | part, sx, -sy))
    return out


def ticks(f):
    """How long a frame of the other game's shows there: its time and one tick more (its animate_object sets the
    count as the frame comes and counts it down only from the next tick, the frame going once it is 0), at most 255"""
    return min(255, f['time'] + 1)


def own_ending(sp, bank, animations, number, count):
    """Where an animation of the other game's goes on from once it has shown its last frame, by its end record: the
    frame it goes round to, or None where it ends there (or goes on to another animation, which the code there and
    here starts in its place)"""
    if number >= len(animations):
        number = 0
    raw = Sp.frames(sp, bank, animations[number])
    if not raw or not raw[-1]['end']:
        return None
    head, to = raw[-1]['raw'][0], raw[-1]['raw'][1]
    if head & 1 and to < count:
        return to
    if not head & 1 and to == number:
        return 0
    return None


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
        plain = pens
        if g_own:           # (a character with a row of its own: its pens split, its row 0 its row)
            pens = np.where(palettes == 0, g_own['pens'](pens), pens)
        filled = np.flatnonzero(pens.any(axis=1))
        pens, palettes, plain = pens[filled[0]:], palettes[filled[0]:], plain[filled[0]:]       # (from its first row with a pixel)
        rows = max(1, int(round(part * pens.shape[0])))
        pens, palettes, plain = pens[:rows], palettes[:rows], plain[:rows]
        for top in range(0, pens.shape[0], 16):
            for left in range(0, pens.shape[1], 16):
                cell = np.zeros((16, 16), dtype=np.uint8)
                part = pens[top:top + 16, left:left + 16]
                cell[:part.shape[0], :part.shape[1]] = part
                if not cell.any():
                    continue
                as_was = np.zeros((16, 16), dtype=np.uint8)
                as_was[:part.shape[0], :part.shape[1]] = plain[top:top + 16, left:left + 16]
                used = palettes[top:top + 16, left:left + 16][part != 0]
                code = CELL_BASE + place_twinned(bank, cell, as_was)
                row = min(int(np.bincount(used).argmax()), 8)
                colour = (g_own['row'] if g_own and row == 0 else row) | ((code >> 13) & 7) << 4
                out.append(struct.pack('>BBBBhh', (code >> 8) & 0x1F, code & 0xFF, colour, 0, left - ox, rows - top))
    if not out:
        code = CELL_BASE + bank.place(np.zeros((16, 16), dtype=np.uint8))
        out.append(struct.pack('>BBBBhh', (code >> 8) & 0x1F, code & 0xFF, ((code >> 13) & 7) << 4, 0, 0, 0))
    return out


def profile_pages(simp_assets):
    """The Simpsons program's profile texts as the extractor wrote them: {number: its bytes}"""
    import re
    pages = {}
    text = open(os.path.join(simp_assets, 'data', 'texts.txt'), encoding='latin-1').read()
    for number, body in re.findall(r'\[profile_texts_(\d+)\][^\n]*\n((?:text [^\n]*\n)+)', text):
        data = bytearray()
        for quoted in re.findall(r'text "(.*)"', body):
            at = 0
            while at < len(quoted):
                if quoted[at] == '\\' and quoted[at + 1] == 'x':
                    data.append(int(quoted[at + 2:at + 4], 16))
                    at += 4
                elif quoted[at] == '\\':
                    data.append(ord(quoted[at + 1]))
                    at += 2
                else:
                    data.append(ord(quoted[at]))
                    at += 1
        pages[int(number)] = bytes(data)
    return pages


def profile_lines(pages):
    """A character's profile pages as lines the way the turtle game sets a profile out: a label and what it says
    eight columns on, what runs on under it. A page is a header of two bytes, then FE and a place (two bytes) before
    each line, FF at its end; 9E is its colon, A5 its apostrophe, A8 its comma, '<' its exclamation mark, '@' a space"""
    marks = {0x9E: ':', 0xA5: "'", 0xA8: ',', ord('<'): '!', ord('@'): ' '}
    source = []
    for page in pages:
        at = 2
        while at < len(page) and page[at] != 0xFF:
            if page[at] == 0xFE:
                source.append('')
                at += 3
                continue
            if source:
                source[-1] += marks.get(page[at], chr(page[at]) if 0x20 <= page[at] < 0x7F else ' ')
            at += 1
    lines = []
    for line in source:
        label, colon, value = line.partition(':')
        if colon:
            lines.append((label + ' ' * 8)[:8] + value if value else label)
        elif lines and len(lines[-1]) < 8:
            lines[-1] = (lines[-1] + ' ' * 8)[:8] + line        # (what a label on a line of its own says)
        else:
            lines.append(' ' * 8 + line)
    return lines


def typed_text(lines, column):
    """Lines as a text the turtle game types (type_next_character): a line is its place in the fixed layer, how
    many frames between its characters and its colour's number, then its characters (a tile is a character less
    0x30: '@' a space, '[' an apostrophe, ';' a comma, '=' a full stop, '?' an exclamation mark); '/' starts the
    next line and '!' ends the text"""
    marks = {' ': '@', "'": '[', ',': ';', '.': '=', '!': '?'}
    out = bytearray()
    for number, line in enumerate(lines):
        if number:
            out += b'/'
        out += struct.pack('>IBB', 0x100000 + 2 * ((4 + 2 * number) * 64 + column), max(2, 6 - number), 0)
        out += ''.join(marks.get(c, c if c.isalnum() and c.isascii() else '@') for c in line.upper()).encode('ascii')
    return bytes(out + b'!')


def goon_block(sp, cells, bank, base, p, kind=None, behaviour=None, setup=None, table_size=None, strikes=None,
               charge=None, waits=None, far_waits=None, throw=0x2B, extras=(), rows=None, page=0, numbers=None, flying=None,
               marks=(), tables=None, marked=None, tails=(), only=(), body_box=GOON_BODY_BOX, bodies=None,
               set_rows=None, shadows=False, gaps=False, extra_shadows=False):
    """The goon for the turtle game, at 'base': how many animations, their addresses, then the Simpsons program's
    behaviour record, its strike waits by the players and its life, then the animations themselves as the turtle
    game plays one (a frame: its time, sprites, body box, and an attack box from the animation's event on where
    it strikes; an animation that goes back to a frame of its own goes round, the others stay on their last). Its
    body box is 'body_box', or for the animations 'bodies' names (by their number in the block) the one it gives;
    'set_rows' gives the rows (as 'rows') for the extras of a set it names, by the set's kind, or of one animation of
    it, by its kind and number; with 'shadows', the set's own animations have their shadows in their frames (that
    game's shadow pen, among a sprite's others), drawn as this game's shadows; with 'extra_shadows', the extras'
    too"""
    kind, behaviour, setup = kind or GOON_KIND, behaviour or GOON_BEHAVIOUR, setup or GOON_SETUP
    strikes = GOON_STRIKES if strikes is None else strikes
    waits = GOON_STRIKE_WAITS if waits is None else waits
    bank_s, table = Sp.anim_set(sp, kind)
    animations = Sp.anim_table(sp, bank_s, table)
    if table_size:          # (a table that shares animations with another's, which the walk of it stops at)
        animations = [Sp.r16(sp, Sp.place(bank_s, table) + 2 * i) for i in range(table_size)]
    flying = GOON_FLYING if flying is None else flying      # (the animations that strike all the time they show)
    marked = marked or {}           # (the animations whose box is out on their marked frames only)
    boxes = [strikes.get(number) or flying.get(number) or marked.get(number) for number in range(len(animations))]
    always = [number in flying for number in range(len(animations))]
    sets = [(bank_s, address, 0) for address in animations]
    if only:                # (a set of many things of which the enemy is a few animations: the others are its first)
        sets = [(bank_s, animations[number if number in only else only[0]], 0) for number in range(len(animations))]
    rows_of = [rows] * len(sets)
    for other, number, box, *own_rows in extras:    # (animations of other sets, a box on every frame of one or
        #                                                none; and the rows of its own, when it has them)
        bank_o, table_o = Sp.anim_set(sp, other)
        table_walked = Sp.anim_table(sp, bank_o, table_o)
        # (past the table as its walk finds it, its entry as it is: the family's bonus looks, 24 a set)
        sets.append((bank_o, table_walked[number] if number < len(table_walked) else Sp.r16(sp, Sp.place(bank_o, table_o) + 2 * number), 0))
        rows_of.append(own_rows[0] if own_rows else (set_rows or {}).get((other, number), (set_rows or {}).get(other, rows)))
        boxes.append(box)
        always.append(box is not None)
    if charge:              # (and one more, the last: an animation of the set with a strike's box on every frame,
        #                      its charge; from a frame of it on, when a third number says which)
        sets.append((bank_s, animations[charge[0]], charge[2] if len(charge) > 2 else 0))
        rows_of.append(rows)
        boxes.append(charge[1])
        always.append(True)
    set_animations = animations
    animations = [address for _, address, _ in sets]
    # (the animations that are a shadow there, SHADOW_LOOKS: drawn as this game's shadows)
    shadow_sets = set()
    for other, number in SHADOW_LOOKS:
        bank_o, table_o = Sp.anim_set(sp, other)
        shadow_sets.add((bank_o, Sp.anim_table(sp, bank_o, table_o)[number]))
    # ... and, for the four turtles, the animation each shows held by a Foot soldier, a copy of it without the
    # soldier, which a turtle the goon holds shows, and one of the same times and body boxes with nothing to see,
    # for a character the goon is drawn holding (three addresses a turtle)
    # ... then its jump attack's chances by the rank, and the rank's terms (the difficulty's, the players')
    # ... and its waits before its far strike by the players (the goon with a shovel's), and 8 bytes of the
    # program's that are an enemy's own ('numbers': where they are), or times of its animations ('marks')
    head = 4 + 4 * len(animations) + GOON_BEHAVIOUR_SIZE + 5 + 3 + 4 * 12 + 32 + 1 + 4 + 1 + 5 + 1 + 8
    body = bytearray()
    addresses = []
    lists = {}
    for number, (bank_f, address, first) in enumerate(sets):
        frames = Sp.frames(sp, bank_f, address)
        shown = [f for f in frames if not f['end']][first:]
        end = frames[-1]['raw'] if frames and frames[-1]['end'] else None
        marks_at = [i for i, f in enumerate(shown) if f['flip']]
        strike = marks_at[0] if marks_at and boxes[number] else None
        if always[number]:                  # (a thing that strikes all the time it flies, a charge)
            strike = 0
        if len(body) & 1:
            body += b'\0'
        addresses.append(base + head + len(body))
        places = []
        for i, f in enumerate(shown):
            shadow = (bank_f, address) in shadow_sets or ('any' if (shadows and number < len(set_animations))
                                                          or (extra_shadows and number >= len(set_animations)) else False)
            key = (bank_f, f['sl'], f['n'], tuple(sorted((rows_of[number] or {}).items())), shadow)
            if key not in lists:
                lists[key] = convert_list(cells, bank, Sp.sprites(sp, bank_f, f['sl'], f['n']), rows_of[number], page, shadow) \
                    or convert_sunk(cells, bank, [], 0)
            places.append(len(body))
            body += struct.pack('>BBIH', ticks(f), len(lists[key]) - 1, 0, (bodies or {}).get(number, body_box))
            if strike is not None and i >= strike and (number not in marked or f['flip']):
                x, half, low, high = boxes[number][:4]      # (a fifth: its depth, 4 unless given)
                body += struct.pack('>hhhhh', boxes[number][4] if len(boxes[number]) > 4 else 4, x, low, half, high)
            else:
                body += struct.pack('>h', -1)
        # its end: back to an earlier frame of its own, round and round; else it stays (the program ends an
        # animation that is played once by going back to its own last frame)
        own = end is not None and end[0] & 1 and (end[2] << 8 | end[3]) == address and end[1] < len(shown) - 1
        # (one of 'tails' goes back to a frame of its own past its first, its end naming that frame's place)
        if number in tails and end is not None and end[0] & 1 and (end[2] << 8 | end[3]) == address + 4 * end[1]:
            own = end[1] < len(shown) - 1
        if own and len(shown) > 1:
            body += struct.pack('>BBI', 0, 1, base + head + places[end[1]])
        else:
            body += b'\0\0'
        for i, f in enumerate(shown):
            lists.setdefault(('at', number, i), (places[i], (bank_f, f['sl'], f['n'], tuple(sorted((rows_of[number] or {}).items())),
                                                             (bank_f, address) in shadow_sets
                                                             or ('any' if (shadows and number < len(set_animations))
                                                                 or (extra_shadows and number >= len(set_animations)) else False))))
    if len(body) & 1:
        body += b'\0'
    # the sprite lists after the animations, and each frame pointed at its own
    where = {}
    for key, entries in list(lists.items()):
        if key[0] == 'at':
            continue
        where[key] = base + head + len(body)
        body += b''.join(entries)
    for key, value in lists.items():
        if key[0] == 'at':
            place, list_key = value
            struct.pack_into('>I', body, place + 2, where[list_key])
    held = bytearray()
    for turtle, start in enumerate(SET_STARTS):
        pointers, slots, runs, end = walk_set(p, start, turtle)
        frames = runs[slots[HELD_SLOT]]
        own_palette = p[T.u32(p, runs[slots[(0, 0)]][0] + 2) + 2] & 0x0F
        if len(body) & 1:
            body += b'\0'
        copy_at = base + head + len(body)
        records, kept = bytearray(), []
        for frame in frames:
            at, count = T.u32(p, frame + 2), p[frame + 1] + 1
            mine = [p[at + 8 * i:at + 8 * i + 8] for i in range(count) if p[at + 8 * i + 2] & 0x0F == own_palette]
            mine = mine or [p[at:at + 8]]
            length = 18 if T.s16(p, frame + 8) >= 0 else 10
            kept.append((len(records), mine))
            records += bytes([p[frame], len(mine) - 1]) + b'\0\0\0\0' + p[frame + 6:frame + length]
        marker = frames[-1] + (18 if T.s16(p, frames[-1] + 8) >= 0 else 10)
        round_at, round_to = len(records), None
        if len(frames) > 1 and p[marker] == 0 and p[marker + 1] != 0 and T.u32(p, marker + 2) in frames:
            round_to = kept[frames.index(T.u32(p, marker + 2))][0]
            records += struct.pack('>BBI', 0, 1, copy_at + round_to)    # (it goes round as the turtle's does)
        else:
            records += b'\0\0'
        if len(records) & 1:
            records += b'\0'
        lists_at = copy_at + len(records)
        for place, mine in kept:
            struct.pack_into('>I', records, place + 2, lists_at)
            lists_at += 8 * len(mine)
        body += records + b''.join(b''.join(mine) for place, mine in kept)
        unseen_at = base + head + len(body)
        unseen = bytearray(records)
        for place, mine in kept:
            unseen[place + 1] = 0
            struct.pack_into('>I', unseen, place + 2, unseen_at + len(unseen))      # (the one empty cell, after)
        if round_to is not None:
            struct.pack_into('>I', unseen, round_at + 2, unseen_at + round_to)
        body += unseen + convert_sunk(cells, bank, [], 0)[0]
        held += struct.pack('>III', slots[HELD_SLOT], copy_at, unseen_at)
    out = bytearray(struct.pack('>I', len(animations)))
    out += b''.join(struct.pack('>I', a) for a in addresses)
    out += sp[behaviour:behaviour + GOON_BEHAVIOUR_SIZE] + sp[waits:waits + 5]
    # (the byte after its points: how far into its throw of its hat, animation 2B, the hat leaves: the time before
    # the frame the program's event is on)
    leaves = 0
    if len(set_animations) > throw:
        thrown = [f for f in Sp.frames(sp, bank_s, set_animations[throw]) if not f['end']]
        leaves_at = [i for i, f in enumerate(thrown) if f['flip']]
        leaves = min(255, sum(ticks(f) for f in thrown[:leaves_at[0] if leaves_at else len(thrown) // 2]))
    out += bytes([sp[setup + 4], sp[setup + 5], leaves]) + held
    out += sp[GOON_JUMP_CHANCES:GOON_JUMP_CHANCES + 32] + sp[GOON_RANK_BASE:GOON_RANK_BASE + 1]
    out += sp[GOON_RANK_PLAYERS:GOON_RANK_PLAYERS + 4] + b'\0'
    out += (sp[far_waits:far_waits + 5] if far_waits else bytes(5)) + b'\0'
    # (... or, 'marks': how far into each of the animations named its marked frame is, the time of its frames before)
    def marked_at(number):
        shown = [f for f in Sp.frames(sp, bank_s, set_animations[number]) if not f['end']]
        first = [i for i, f in enumerate(shown) if f['flip']]
        return min(255, sum(ticks(f) for f in shown[:first[0] if first else len(shown)]))
    # (... or, 'tables': a piece of the program with an enemy's own tables, after everything else; where it is
    # and how long)
    if tables:
        body += b'\0' * (len(body) & 1)
        out += struct.pack('>II', base + head + len(body), tables[1] - tables[0])
        body += sp[tables[0]:tables[1]]
    else:
        own_numbers = bytearray(sp[numbers:numbers + 8] if numbers else bytes(8))
        if marks:           # (with numbers of the program's too, the marks are the last of the eight)
            at = 8 - len(marks) if numbers else 0
            own_numbers[at:at + len(marks)] = bytes(marked_at(number) for number in marks)
        out += own_numbers
    assert len(out) == head
    return bytes(out + body)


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


def armed(choice, slot, weapon, use):
    """A slot's choice with a weapon in hand. The program shows its standing, walking and jumping animations
    (0 to 7) 8 times the weapon's kind less 3 further on, the weapon's own set of them; an attack is the weapon's
    swing or throw (the throw of a held enemy stays)"""
    shift = 8 * (weapon - 3)

    def moved(number):
        return number + shift if 0 <= number < 8 else number
    if slot is not None and slot[0] == 3 and slot[1] != 5:
        return use
    if isinstance(choice, int):
        return moved(choice)
    if choice[0] == 'cycle':
        return ('cycle', moved(choice[1]))
    if choice[0] == 'seq':
        return ('seq', [(moved(n), f) for n, f in choice[1]])
    if choice[0] == 'sink':
        return ('sink', [(moved(n), f, r) for n, f, r in choice[1]])
    if choice[0] == 'strike':
        return ('strike', moved(choice[1]), choice[2])
    return choice


def build_set(p, sp, cells, bank, name, simpsons_kind, turtle, base, weapon=None):
    """A character's animation set at 'base': the turtle's set with the character's frames (and, with a weapon,
    the character's with that weapon in hand). The set's bytes, the turtle's set's start and end, how many
    animations and sprite lists, and how long into the weapon's use it strikes or throws"""
    start = SET_STARTS[turtle]
    use = WEAPON_USE_OWN.get((weapon, simpsons_kind), WEAPON_USE.get(weapon))      # (the animation of the thing's use)
    pointers, slots, runs, end = walk_set(p, start, turtle)
    limit = SET_STARTS[turtle + 1] if turtle < 3 else end
    end = max(end, limit) if turtle < 3 else end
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
        if weapon:
            choice = armed(choice, slot, weapon, use)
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
    # how far into the weapon's use it strikes or throws (the attacks as there are the character's own animations:
    # own_moves_block)
    use_delay = 0
    if weapon:
        source = source_frames(sp, bank_s, animations, use)
        marked = [i for i, f in enumerate(source) if f['flip']]
        use_delay = sum(ticks(f) for f in source[:marked[0] if marked else len(source) - 1])
    if len(tail) & 1:
        tail += b'\0'
    return bytes(copy + tail), start, end, len(runs), len(lists), use_delay if weapon else 0


def own_moves_block(p, sp, cells, bank, base):
    """The extra characters' own animations as their game shows them (src/objects/mod_moves.c, runtime/src/
    mod_characters.c): each frame for as long as it shows there (ticks), going round or ending as there (own_ending).
    At 'base': for each character, its set and then its sets with each weapon in hand (WEAPONS), the address of the
    set's table:
      OWN_ANIMATIONS addresses, by the other game's animation number (0 where it has not been made): for the set
        without a weapon OWN_MOVES, for one with a weapon OWN_ARMED, each that number's animation with the weapon in
        hand (armed); these with the turtle's standing body box and no blow's box;
      how many pairs, and the pairs (12 bytes): a slot of the turtle's set (its routine and state, 16 bits, and 16 of
        nothing), the turtle's animation there, and the character's own that shows in its place. The slots of
        OWN_SLOTS (standing and walking: the slot's choice in MAPPING, as build_set takes it), and the attacks
        (routine 3): the moves of NATIVE_ATTACKS on the ground, their box on the frames the animation marks as its
        hits (player_ground_attack), and of NATIVE_AIR in the air, their box on every frame (when it strikes is the
        runtime's, as there); with a weapon in hand every one of them the weapon's use (WEAPON_USE), the swing's box
        there (WEAPON_BOXES), in the air its strike held until it lands.
    Then the records and their sprite lists."""
    global g_own
    sets = 1 + len(WEAPONS)
    out = bytearray(4 * len(CHARACTERS) * sets)
    body = bytearray()
    head = len(out)
    lists = {}
    for index, (name, simpsons_kind, turtle) in enumerate(CHARACTERS):
        g_own = own_row(sp, cells, simpsons_kind)
        _, slots, runs, _ = walk_set(p, SET_STARTS[turtle], turtle)
        stand = runs[slots[(0, 0)]][0]
        body_box = p[stand + 6:stand + 8]
        attack_box = p[runs[slots[(3, 0)]][0] + 6:runs[slots[(3, 0)]][0] + 8]
        bank_s, table = Sp.anim_set(sp, simpsons_kind)
        animations = Sp.anim_table(sp, bank_s, table)

        def list_of(f):
            """the sprite list of a frame (made once), and how many sprites it has"""
            key = (simpsons_kind, f['sl'], f['n'])
            if key not in lists:
                entries = convert_list(cells, bank, Sp.sprites(sp, bank_s, f['sl'], f['n'])) or convert_sunk(cells, bank, [], 0)
                if len(body) & 1:
                    body.append(0)
                lists[key] = (base + head + len(body), len(entries))
                body.extend(b''.join(entries))
            return lists[key]

        def records(frames, ending, boxes, box_of_frames):
            """an animation's records, put in the body: its address"""
            for f in frames:
                list_of(f)
            if len(body) & 1:
                body.append(0)
            at = base + head + len(body)
            made, places = bytearray(), []
            for i, f in enumerate(frames):
                lists_at, count = list_of(f)
                places.append(len(made))
                made += struct.pack('>BBI', ticks(f), count - 1, lists_at) + box_of_frames
                made += struct.pack('>hhhhh', *boxes[i]) if boxes[i] else struct.pack('>h', -1)
            made += struct.pack('>BBI', 0, 1, at + places[ending]) if ending is not None else b'\0\0'
            body.extend(made)
            return at

        made = {}

        def own(number):
            """the address of the character's own animation 'number' (made once), with no blow's box"""
            if number not in made:
                if number >= len(animations):
                    made[number] = 0
                else:
                    frames = source_frames(sp, bank_s, animations, number)
                    made[number] = records(frames, own_ending(sp, bank_s, animations, number, len(frames)),
                                           [None] * len(frames), body_box)
            return made[number]

        def attack(number, box_x, box_half, strikes, in_air, move, weapon):
            """an attack's own animation, its box on the frames it strikes on"""
            frames = source_frames(sp, bank_s, animations, number)
            ending = own_ending(sp, bank_s, animations, number, len(frames))
            marked = [i for i, f in enumerate(frames) if f['flip']]
            strike = marked[0] if marked else len(frames) - 1
            if strikes and name in strikes:
                strike = min(strikes[name], len(frames) - 1)
            depth = AIR_DEPTH if in_air and move != 8 else OWN_DEPTH
            if weapon:
                if weapon in WEAPON_BOXES:              # (the swing's box there)
                    box_x, box_half = WEAPON_BOXES[weapon]
                else:
                    pens, _, ox, _ = G.compose(cells, Sp.sprites(sp, bank_s, frames[strike]['sl'], frames[strike]['n']))
                    box_x = max(WEAPON_HALF, pens.shape[1] - ox - WEAPON_HALF)      # (as far as the frame reaches)
                depth = OWN_DEPTH
                if in_air:                              # (up to its strike, which it holds until it lands)
                    frames = [dict(f) for f in frames[:strike + 1]]
                    frames[-1]['time'] = AIR_HOLD
                    ending = None
            boxes = []
            for i, f in enumerate(frames):
                if weapon in WEAPONS_NO_BLOW:
                    live = False
                elif in_air:
                    live = i >= strike if weapon else True
                else:
                    live = bool(f['flip']) if marked and not weapon else i >= strike
                boxes.append((depth, box_x, OWN_HEIGHT_FROM, box_half, OWN_HEIGHT) if live else None)
            return records(frames, ending, boxes, attack_box)

        for set_number, weapon in enumerate((None,) + tuple(WEAPONS)):
            numbers = OWN_MOVES if weapon is None else OWN_ARMED
            shown = {number: own(number if weapon is None else number + 8 * (weapon - 3)) for number in numbers}
            pairs = []
            for slot in OWN_SLOTS:
                choice = MAPPING.get(slot, 0)
                if isinstance(choice, dict):
                    choice = choice.get(name, choice.get('*', 0))
                if weapon:
                    choice = armed(choice, slot, weapon, None)
                number = choice if isinstance(choice, int) else choice[1] if isinstance(choice[1], int) else None
                if number is not None and slot in slots and own(number):
                    pairs.append((slot, slots[slot], own(number)))
            use = WEAPON_USE_OWN.get((weapon, simpsons_kind), WEAPON_USE.get(weapon))
            moves = [(move, number, box_x, box_half, None, False) for move, (number, box_x, box_half) in NATIVE_ATTACKS.items()]
            moves += [(move, number, box_x, box_half, strikes, True)
                      for move, (number, box_x, box_half, strikes) in NATIVE_AIR.items()]
            for move, number, box_x, box_half, strikes, in_air in sorted(moves):
                if (3, move) in slots:
                    pairs.append(((3, move), slots[(3, move)],
                                  attack(use if weapon else number, None if weapon else box_x,
                                         WEAPON_HALF if weapon else box_half, None if weapon else strikes, in_air, move, weapon)))
            if len(body) & 1:
                body.append(0)
            struct.pack_into('>I', out, 4 * (sets * index + set_number), base + head + len(body))
            table_bytes = bytearray(4 * OWN_ANIMATIONS)
            for number, at in shown.items():
                struct.pack_into('>I', table_bytes, 4 * number, at)
            table_bytes += struct.pack('>I', len(pairs))
            table_bytes += b''.join(struct.pack('>HHII', slot[0] << 8 | slot[1], 0, turtle_animation, at)
                                    for slot, turtle_animation, at in pairs)
            body.extend(table_bytes)
        g_own = None
    return bytes(out + body)


def pickups_block(p, sp, cells, bank, base, weapon_sets):
    """The other game's things to pick up, at 'base' (32 bits each):
      how many foods lie where they are put and how many jump out, the jump's gravity and its speeds across and up;
      the slingshot's pellet's animation; the height a character's shot leaves it at (the four);
      a weapon (the three): its animations lying and taken, its uses, and nothing;
      a character and a weapon (four by three): the character's set with it in hand, how far into its use it
        strikes or shoots, the character's animation of throwing a thing away, and how far into it the thing goes;
      a character (the four): its animation on taking a thing;
      a food: its animations lying and eaten, and what it gives of a life of 40.
    The animations are stills as the turtle game plays one."""
    jumping = [(sp[a], sp[a + 1], struct.unpack_from('>HHH', sp, a + 2)) for a in FOOD_MOVES]
    foods = [(number, sp[PICKUP_VITALITY + ((sp[FOOD_HIT_KINDS + number // 2] + 7) & 0xFF)]) for number in FOODS]
    foods += [(number, sp[PICKUP_VITALITY + ((hit + 7) & 0xFF)]) for number, hit, _ in jumping]
    head = (4 * 5 + 4 + 4 * 4 + 16 * len(WEAPONS) + 16 * len(CHARACTERS) * len(WEAPONS) + 4 * len(CHARACTERS) * 2
            + 12 * len(foods))
    body = bytearray()

    def still(kind, number):
        bank_s, table = Sp.anim_set(sp, kind)
        frame = [f for f in Sp.frames(sp, bank_s, Sp.anim_table(sp, bank_s, table)[number]) if not f['end']][0]
        entries = convert_list(cells, bank, Sp.sprites(sp, bank_s, frame['sl'], frame['n'])) or convert_sunk(cells, bank, [], 0)
        if len(body) & 1:
            body.append(0)
        at = base + head + len(body)
        body.extend(struct.pack('>BBIHh', 0, len(entries) - 1, at + 10, 0, -1) + b''.join(entries))
        return at

    def played(kind, number, body_box, total=None):
        """An animation of a set as the turtle game plays one, once, with no attack box; where it is, and the
        time before its marked frame (with 'total', its last frame held so that it lasts that many frames)"""
        bank_s, table = Sp.anim_set(sp, kind)
        frames = [f for f in Sp.frames(sp, bank_s, Sp.anim_table(sp, bank_s, table)[number]) if not f['end']]
        if total is not None:
            frames[-1] = dict(frames[-1], time=max(0, total - sum(ticks(f) for f in frames[:-1]) - 1))
        lists = [convert_list(cells, bank, Sp.sprites(sp, bank_s, f['sl'], f['n'])) or convert_sunk(cells, bank, [], 0)
                 for f in frames]
        if len(body) & 1:
            body.append(0)
        at = base + head + len(body)
        lists_at = at + 10 * len(frames) + 2
        for f, entries in zip(frames, lists):
            body.extend(struct.pack('>BBI', ticks(f), len(entries) - 1, lists_at) + body_box + struct.pack('>h', -1))
            lists_at += 8 * len(entries)
        body.extend(b'\0\0' + b''.join(b''.join(entries) for entries in lists))
        marked = [i for i, f in enumerate(frames) if f['flip']]
        return at, sum(ticks(f) for f in frames[:marked[0] if marked else len(frames) - 1])

    gravity, x_speed, z_speed = jumping[0][2]
    out = bytearray(struct.pack('>IIIII', len(FOODS), len(jumping), gravity, x_speed, z_speed))
    out += struct.pack('>I', still(WEAPON_THROWN, PELLET_ANIMATION))
    out += b''.join(struct.pack('>I', sp[THROW_HEIGHTS + kind]) for name, kind, turtle in CHARACTERS)
    for weapon in WEAPONS:
        out += struct.pack('>IIII', still(weapon, 0), still(weapon, 1), WEAPON_USES, 0)
    taking, stumbling = [], []
    for index, (name, kind, turtle) in enumerate(CHARACTERS):
        pointers, slots, runs, end = walk_set(p, SET_STARTS[turtle], turtle)
        stand = runs[slots[(0, 0)]][0]
        throw_away = played(kind, THROW_AWAY, p[stand + 6:stand + 8])
        taking.append(played(kind, TAKING, p[stand + 6:stand + 8])[0])
        stumbling.append(played(kind, STUMBLE, p[stand + 6:stand + 8], STUMBLE_FRAMES)[0])
        for weapon in WEAPONS:
            out += struct.pack('>IIII', *weapon_sets[(index, weapon)], *throw_away)
    out += b''.join(struct.pack('>I', at) for at in taking)
    out += b''.join(struct.pack('>I', at) for at in stumbling)
    for number, gives in foods:
        out += struct.pack('>III', still(FOOD_KIND, number), still(FOOD_KIND, number + 1), gives)
    assert len(out) == head
    return bytes(out + body)


# The players' team-ups (mapping.py's TEAM_ANIMATIONS; src/system/mod_team.c): for each of the other game's four
# kinds (0 Marge, 1 Homer, 2 Bart, 3 Lisa), its animations E0 to FF, 8 bytes each: where it is (0: none), its frames
# once through (in the turtle game's frames), and those before its first marked frame; then the animations, as the
# turtle game plays them: round from the frame that game's goes round from, else held on their last frame (one that
# goes on to another, as E2 to E6, is held: the code puts the next). A frame strikes with its animation's box
# (TEAM_BOXES), while the pair hits: every frame, or its marked ones. Each kind's with its own colours, as its set's
# (own_row: Bart's in the show's)
TURTLE_CARRY = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art', 'turtle_carry')
CARRY_POINT = (40, 88)          # (where the object's point is in each 96 by 96 picture of TURTLE_CARRY)


def carry_pictures():
    """The turtles' pictures of carrying a thing overhead, if there (mod/art/turtle_carry: redrawn from the turtle
    game's own with PixelLab; their work files are in mod/build/turtle_carry, not in the repository): standing, the four of walking, the throw. Each is 96 by 96 pens of the
    turtles' sixteen, the same pens for all four (each its own colours: BOARD_PAGE); pen 15 under the feet is the
    shadow, as in the turtles' own. None when they are not there"""
    names = ('0', '1', '2', '3', '4', 'throw')
    paths = [os.path.join(TURTLE_CARRY, f'pens_{n}.npy') for n in names]
    if not all(os.path.exists(path) for path in paths):
        return None
    return [np.load(path).astype(np.uint8) for path in paths]


def carry_list(bank, pens, row, point=CARRY_POINT):
    """A picture of carrying (or of a weapon in hand: 'point' where the turtle's point is in it) as a sprite list
    from its point: two by two cells each (what the bank's gaps have room for), in the turtle's own palette row and
    colours, with the turtle's own sprites' bit 7 (pen 15 its shadow)"""
    ys, xs = np.nonzero(pens)
    top, left = ys.min(), xs.min()
    entries = []
    for y in range(top, ys.max() + 1, 32):
        for x in range(left, xs.max() + 1, 32):
            sub = np.zeros((32, 32), dtype=np.uint8)
            piece = pens[y:y + 32, x:x + 32]
            sub[:piece.shape[0], :piece.shape[1]] = piece
            if not sub.any():
                continue
            code = CELL_BASE + bank.place(sub, BOARD_PAGE)
            colour = 0x80 | (row & 15) | ((code >> 13) & 7) << 4
            entries.append(struct.pack('>BBBBhh', SIZE_CODE[(2, 2)] << 5 | (code >> 8) & 0x1F, code & 0xFF, colour, 0,
                                       x - point[0], point[1] - y))
    return entries


def turtle_set_copy(p, turtle, where):
    """A turtle's own set copied to 'where' (its pointers moved with it): the copy, the set's start and end, its
    slots and animations' frames (walk_set), each animation by the slot that first plays it (its chain too), and the
    turtle's own palette row (its standing frame's)"""
    start = SET_STARTS[turtle]
    pointers, slots, runs, end = walk_set(p, start, turtle)
    limit = SET_STARTS[turtle + 1] if turtle < 3 else end
    end = max(end, limit) if turtle < 3 else end
    delta = where - start
    copy = bytearray(p[start:end])
    for place in pointers:
        target = T.u32(p, place)
        if not start <= target < end:
            raise SystemExit(f"turtle {turtle}: a pointer at {place:06X} leaves the set ({target:06X})")
        struct.pack_into('>I', copy, place - start, target + delta)
    row = p[T.u32(p, runs[slots[(0, 0)]][0] + 2) + 2] & 0x0F
    reach = {}
    for slot in sorted(slots):
        pending = [slots[slot]]
        while pending:
            a = pending.pop()
            if a in reach or a not in runs:
                continue
            reach[a] = slot
            last = runs[a][-1]
            marker = last + (18 if T.s16(p, last + 8) >= 0 else 10)
            if not (len(runs[a]) == 1 and p[last] == 0) and p[marker] == 0 and p[marker + 1] != 0:
                pending.append(T.u32(p, marker + 2))
    return copy, start, end, slots, runs, reach, row


def turtle_carry_block(p, bank, base, pictures):
    """The turtles' sets for carrying a thing overhead (objects/mod_pickups.c), at 'base': for each turtle in turn
    its set's start and end in the program and its copy's address, then the copies. A copy is the turtle's own set
    with its standing (routine 0) shown standing with the thing, its walking (1) walking with it (the four pictures
    in turn across the animation's frames) and its attacks on the ground (3, 0 to 8) its throw; the rest are its own.
    The pictures go in the bank's gaps (Bank), drawn with the turtle's own colours"""
    head = 12 * 4
    out, body = bytearray(head), bytearray()
    bank.gaps = True
    for turtle in range(4):
        where = base + head + len(body)
        copy, start, end, slots, runs, reach, row = turtle_set_copy(p, turtle, where)
        lists = {}
        tail = bytearray()
        for a, frames in sorted(runs.items()):
            slot = reach.get(a)
            if slot is None or slot[0] not in (0, 1, 3) or (slot[0] == 3 and slot[1] > 8):
                continue
            for i, frame in enumerate(frames):
                picture = 0 if slot[0] == 0 else 1 + i * 4 // len(frames) if slot[0] == 1 else 5
                if picture not in lists:
                    entries = carry_list(bank, pictures[picture], row)
                    lists[picture] = (end - start + len(tail), len(entries))
                    tail += b''.join(entries)
                offset, count = lists[picture]
                copy[frame - start + 1] = count - 1
                struct.pack_into('>I', copy, frame - start + 2, where + offset)
        struct.pack_into('>III', out, 12 * turtle, start, end, where)
        body += copy + tail
        if len(body) & 1:
            body += b'\0'
    bank.gaps = False
    return bytes(out + body)


# The turtles' pictures with a weapon in hand (mod/art/turtle_weapons: redrawn from the turtle game's own, as
# TURTLE_CARRY's, with empty fists; their work files in mod/build/turtle_weapons, not in the repository): 128 by 112 pens each, the turtle's point at WEAPON_POINT;
# the weapon itself the other game's own, as Marge holds and uses it there (WEAPON_PIECES), drawn behind the turtle
# (its fists over the handle) where weapons.json there puts it. By the other game's kind of the weapon (6 the mop,
# 8 the slingshot; the hammer has none): standing, the four of walking, then its use's, each a picture of the
# turtle's and a piece of the weapon's with where Marge's point goes in the picture; the use's times and its strike
TURTLE_WEAPONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art', 'turtle_weapons')
WEAPON_POINT = (48, 100)
# the weapon's pieces, by name: the character's kind (0 Marge), animation, frame, the pieces of its sprite list
# (None: all of them), and where the weapon's pixels are when it is drawn into her (None: those pieces are the
# weapon): boxes from her point (x from, x to, y from, y to; y up) each with the pens of it there
WEAPON_PIECES = {
    'mop_held': (0, 24, 0, (1,), None),
    'mop_use_0': (0, 50, 0, (2,), None),
    'mop_use_1': (0, 50, 1, (2,), None),
    'mop_use_2': (0, 50, 2, (0,), None),
    'mop_use_3': (0, 50, 3, (3,), None),
    'sling_held': (0, 40, 0, None, [((0, 10, 28, 44), (3, 6, 7, 9, 12))]),
    'sling_aim': (0, 52, 1, None, [((11, 20, 27, 44), (3, 7, 12)), ((-3, 14, 39, 42), (3, 6, 9))]),
    'sling_release': (0, 52, 2, (1,), [((-40, 40, 0, 99), (3, 6, 7, 9, 12))]),
}


def weapon_piece(sp, cells, name):
    """A weapon's piece (WEAPON_PIECES) as the other game draws it: its pens, their palette rows, and where the
    character's point is in them"""
    kind, number, index, pieces, boxes = WEAPON_PIECES[name]
    bank_s, table = Sp.anim_set(sp, kind)
    frame = [f for f in Sp.frames(sp, bank_s, Sp.anim_table(sp, bank_s, table)[number]) if not f['end']][index]
    sprites = Sp.sprites(sp, bank_s, frame['sl'], frame['n'])
    if pieces is not None:
        sprites = [sprites[i] for i in pieces]
    pens, rows, ox, oy = G.compose(cells, sprites)
    pens = pens.copy()
    if boxes:
        keep = np.zeros(pens.shape, bool)
        xs = np.arange(pens.shape[1])[None, :] - ox
        ys = oy - np.arange(pens.shape[0])[:, None]
        for (x0, x1, y0, y1), wanted in boxes:
            keep |= (xs >= x0) & (xs <= x1) & (ys >= y0) & (ys <= y1) & np.isin(pens, wanted)
        pens[~keep] = 0
    return pens, rows, ox, oy


def piece_list(bank, pens, rows, ox, oy, at):
    """A weapon's piece as a sprite list from the turtle's point, its character's point 'at' (x, y: down) from it:
    two by two cells each (the bank's gaps), in the other game's palette rows as they are"""
    entries = []
    for row in sorted(set(rows[pens > 0].tolist())):
        layer = np.where(rows == row, pens, 0)
        ys, xs = np.nonzero(layer)
        for y in range(ys.min(), ys.max() + 1, 32):
            for x in range(xs.min(), xs.max() + 1, 32):
                sub = np.zeros((32, 32), dtype=np.uint8)
                part = layer[y:y + 32, x:x + 32]
                sub[:part.shape[0], :part.shape[1]] = part
                if not sub.any():
                    continue
                code = CELL_BASE + bank.place(sub, 0)
                entries.append(struct.pack('>BBBBhh', SIZE_CODE[(2, 2)] << 5 | (code >> 8) & 0x1F, code & 0xFF,
                                           (min(row, 8) & 15) | ((code >> 13) & 7) << 4, 0,
                                           x - ox + at[0], oy - y - at[1]))
    return entries


def turtle_weapon_pictures(sp, cells):
    """The turtles' pictures with each weapon, where weapons.json and all of a weapon's pictures were made: {kind:
    (standing and walking, the use's, its times, its strike)}, each picture (the turtle's pens, the weapon's pens,
    rows and point, where that point goes)"""
    import json
    where = os.path.join(TURTLE_WEAPONS, 'weapons.json')
    if not os.path.exists(where):
        return {}
    made = {}
    for kind, how in json.load(open(where)).items():
        frames = how['held'] + how['use']
        paths = [os.path.join(TURTLE_WEAPONS, f'pens_{picture}.npy') for picture, _, _, _ in frames]
        if not all(os.path.exists(path) for path in paths):
            continue
        pictures = [(np.load(path).astype(np.uint8), weapon_piece(sp, cells, piece), (x, y))
                    for path, (_, piece, x, y) in zip(paths, frames)]
        jumps = {tuple(slot): (weapon_piece(sp, cells, piece), (x, y)) for slot, piece, x, y in how.get('jump', ())}
        made[int(kind)] = (pictures[:len(how['held'])], pictures[len(how['held']):], tuple(how['times']), how['strike'],
                           jumps)
    return made


class Unarmed:
    """Leonardo's own frames with his swords taken out (unarm.py), as sprite lists in another turtle's colours (its
    palette row): his sprites that no sword is in as they are, in that row; those a sword is in, drawn again without
    it in cells of the bank's gaps (BOARD_PAGE, each turtle's own colours), two by two cells each; those all sword,
    left out. Another's sprites in his frames (an enemy he holds) as they are. The four turtles' sets with a weapon in
    hand show his, their colours swapped in, as their pictures with it are one set for the four"""

    def __init__(self, p, tmnt_rom, bank):
        import tmntgfx as TG
        from unarm import weapon_of
        longs, _ = TG.unscramble(TG.load_sprite_region(tmnt_rom), open(os.path.join(tmnt_rom, '963a30.g7'), 'rb').read())
        self.tiles = TG.tiles16(longs)
        self.p, self.bank, self.weapon_of = p, bank, weapon_of
        _, self.slots, runs, _ = walk_set(p, SET_STARTS[0], 0)
        self.row = p[T.u32(p, runs[self.slots[(0, 0)]][0] + 2) + 2] & 0x0F
        self.made = {}

    def frames(self, slot):
        """his frames of a slot, as its animation goes (from his set: walk_anim), or none"""
        return T.walk_anim(self.p, self.slots[slot], set()) if slot in self.slots else []

    def sprite(self, s):
        w, h = T.SIZES[s['size']]
        code = s['code']
        for bit, need in ((1, w >= 2), (2, h >= 2), (4, w >= 4), (8, h >= 4), (16, w >= 8), (32, h >= 8)):
            if need:
                code &= ~bit
        im = np.zeros((h * 16, w * 16), dtype=np.uint8)
        fx, fy = bool(s['flips'] & 0x80), bool(s['flips'] & 0x40)
        for y in range(h):
            for x in range(w):
                c = self.tiles[(code + XO[w - 1 - x if fx else x] + YO[h - 1 - y if fy else y]) % len(self.tiles)]
                im[y * 16:y * 16 + 16, x * 16:x * 16 + 16] = c[::-1 if fy else 1, ::-1 if fx else 1]
        return im

    def entries(self, frame, row):
        """his frame (walk_anim's) without his swords, in the colours of the turtle whose palette row is 'row'"""
        key = (frame['addr'], row)
        if key in self.made:
            return self.made[key]
        raw = [bytes(self.p[frame['sl'] + 8 * j:frame['sl'] + 8 * j + 8]) for j in range(frame['n'])]
        sprites = T.sprites(self.p, frame['sl'], frame['n'])
        ims = [self.sprite(s) for s in sprites]
        x0 = min(s['x'] for s in sprites); y0 = min(-s['y'] for s in sprites)
        x1 = max(s['x'] + im.shape[1] for s, im in zip(sprites, ims)); y1 = max(-s['y'] + im.shape[0] for s, im in zip(sprites, ims))
        pens = np.zeros((y1 - y0, x1 - x0), dtype=np.uint8)
        for s, im in reversed(list(zip(sprites, ims))):         # (the first on top)
            part = pens[-s['y'] - y0:-s['y'] - y0 + im.shape[0], s['x'] - x0:s['x'] - x0 + im.shape[1]]
            part[im != 0] = im[im != 0]
        gone = self.weapon_of(pens.astype(int), 0)
        out = []
        for b, s, im in zip(raw, sprites, ims):
            if (s['col'] & 0x0F) != self.row:   # (not his: as it is)
                out.append(b)
                continue
            cut = gone[-s['y'] - y0:-s['y'] - y0 + im.shape[0], s['x'] - x0:s['x'] - x0 + im.shape[1]] & (im != 0)
            if not cut.any():
                out.append(b[:2] + bytes(((b[2] & 0xF0) | (row & 0x0F),)) + b[3:])
                continue
            im = np.where(cut, 0, im)
            for by in range(0, im.shape[0], 32):
                for bx in range(0, im.shape[1], 32):
                    sub = np.zeros((32, 32), dtype=np.uint8)
                    part = im[by:by + 32, bx:bx + 32]
                    sub[:part.shape[0], :part.shape[1]] = part
                    if not sub.any():
                        continue
                    code = CELL_BASE + self.bank.place(sub, BOARD_PAGE)
                    out.append(struct.pack('>BBBBhh', SIZE_CODE[(2, 2)] << 5 | (code >> 8) & 0x1F, code & 0xFF,
                                           0x80 | (row & 15) | ((code >> 13) & 7) << 4, 0, s['x'] + bx, s['y'] - by))
        self.made[key] = out
        return out


def turtle_weapon_block(p, bank, base, pictures, tmnt_rom):
    """The turtles' sets with a weapon in hand (objects/mod_pickups.c), at 'base': for each of the three weapons
    (6 to 8) and each turtle in turn its set's start and end in the program, its copy's address, how long into the
    weapon's use it strikes or shoots, and its attacks' table (20 bytes; all 0 for a weapon without pictures), then
    the copies. A copy is the turtle's own set with its standing (routine 0) and its jumps (2) shown standing with
    the weapon and its walking (1) walking with it. Its attacks' table has each of its attacks (3: the program's
    attack animations, as its set's table has them) but the throw of an enemy it holds (3, 5), 12 of 8 bytes: the
    animation in the program and the weapon's use shown in its place (0, 0 for none), as the other game's
    characters' are (build_set): the mop's strikes from its strike frame on, from just before it as far as the frame reaches; the
    slingshot's strikes nobody (the pellet does). In the air the use runs to its strike and stays on it until the
    turtle lands. The rest are its own"""
    head = 20 * 4 * 3
    out, body = bytearray(head), bytearray()
    bank.gaps = True
    unarmed = Unarmed(p, tmnt_rom, bank)
    for kind in (6, 7, 8):
        if kind not in pictures:
            continue
        held, use, times, strike, jumps = pictures[kind]
        turtle_pens, (pens, _, ox, _), at = use[strike]
        reach = max(int(np.nonzero(turtle_pens)[1].max()) - WEAPON_POINT[0], int(np.nonzero(pens)[1].max()) - ox + at[0])
        # (from just before the turtle as far as the strike reaches: the turtle's own swing's reach is short, the mop's
        #  long, and an enemy at its side is hit as one at the mop's end)
        box_x, box_half = (8 + reach) // 2, max(WEAPON_HALF, (reach - 8) // 2)
        delay = sum(times[:strike])
        for turtle in range(4):
            where = base + head + len(body)
            copy, start, end, slots, runs, reach, row = turtle_set_copy(p, turtle, where)
            lists = {}
            tail = bytearray()

            def listed(picture):
                if picture not in lists:
                    turtle_pens, (pens, rows, ox, oy), at = (held + use)[picture]
                    entries = carry_list(bank, turtle_pens, row, WEAPON_POINT) + piece_list(bank, pens, rows, ox, oy, at)
                    lists[picture] = (end - start + len(tail), len(entries))
                    tail.extend(b''.join(entries))
                return lists[picture]
            def his(frame, slot):
                """Leonardo's frame without his swords in this turtle's colours, and the weapon in his fist in a jump
                where weapons.json places it"""
                key = ('his', frame['addr'], slot in jumps)
                if key not in lists:
                    entries = unarmed.entries(frame, row)
                    if slot in jumps:
                        (pens, rows, ox, oy), at = jumps[slot]
                        entries = entries + piece_list(bank, pens, rows, ox, oy, at)
                    lists[key] = (end - start + len(tail), len(entries))
                    tail.extend(b''.join(entries))
                return lists[key]
            anim_of = {frame: a for a, frames in runs.items() for frame in frames}
            for a, frames in sorted(runs.items()):
                slot = reach.get(a)
                if slot is None or slot[0] not in (0, 1) and not (slot[0] == 2 and not jumps):
                    continue
                for i, frame in enumerate(frames):
                    offset, count = listed(1 + i * 4 // len(frames) if slot[0] == 1 else 0)
                    copy[frame - start + 1] = count - 1
                    struct.pack_into('>I', copy, frame - start + 2, where + offset)
            # (jumping, with the pictures of it: Leonardo's, the weapon in his fist, no weapon in a somersault, as the
            # other game's characters show none in theirs; hurt, knocked down and the rest, and the throw of an enemy
            # held: his, no weapon, as theirs show none. Each of this turtle's frames his of the same slot and place)
            done = set()
            for slot in sorted(slots):
                if not ((slot[0] == 2 and jumps) or slot[0] >= 4 or slot == (3, 5)):
                    continue
                own = T.walk_anim(p, slots[slot], set())
                leos = unarmed.frames(slot)
                for i, f in enumerate(own):
                    frame = f['addr']
                    if frame in done or not leos or reach.get(anim_of.get(frame)) != slot:
                        continue
                    offset, count = his(leos[min(i, len(leos) - 1)], slot)
                    copy[frame - start + 1] = count - 1
                    struct.pack_into('>I', copy, frame - start + 2, where + offset)
                    done.add(frame)
            attacks_table = T.u32(p, start + 4 * 3)
            body_box = p[runs[slots[(3, 0)]][0] + 6:runs[slots[(3, 0)]][0] + 8]
            moves = bytearray(8 * 12)
            for move in range(12):
                if move == 5:
                    continue
                in_air = move >= 8
                frames = list(range(strike + 1 if in_air else len(use)))
                records = bytearray()
                for i in frames:
                    offset, count = listed(len(held) + i)
                    time = AIR_HOLD if in_air and i == strike else times[i]
                    records += struct.pack('>BBI', time, count - 1, where + offset) + body_box
                    if i >= strike and kind not in WEAPONS_NO_BLOW:
                        records += struct.pack('>hhhhh', ATTACK_DEPTH, box_x, AIR_HEIGHT_FROM if in_air else ATTACK_HEIGHT_FROM,
                                               box_half, AIR_HEIGHT if in_air else ATTACK_HEIGHT)
                    else:
                        records += struct.pack('>h', -1)
                records += b'\0\0'
                if len(tail) & 1:
                    tail += b'\0'
                struct.pack_into('>II', moves, 8 * move, T.u32(p, attacks_table + 4 * move), where + (end - start) + len(tail))
                tail += records
            if len(tail) & 1:
                tail += b'\0'
            struct.pack_into('>IIIII', out, 20 * (4 * (kind - 6) + turtle), start, end, where, delay,
                             where + (end - start) + len(tail))
            tail += moves
            body += copy + tail
            if len(body) & 1:
                body += b'\0'
    bank.gaps = False
    return bytes(out + body)


# The turtles' NES look: the NES game TMNT II's pictures of them (mod/tools/nes_turtles.py takes them from that game
# as it plays, into mod/build/nes_turtles; not in the repository), for a player who holds START on a turtle on the
# choice (runtime/src/mod_characters.c, mod_set_player_nes). Their own pixels, as large as there (the NES game's
# turtles a little smaller than these), in the NES game's colours: a row each in the pictures' page (PICTURE_PAGE),
# rows NES_ROW on. A turtle's set is copied (turtle_set_copy) with each slot's frames shown with a NES animation
# (NES_SLOTS: its pictures spread over the slot's frames by how long the NES game shows each); those that show
# another besides the turtle (KEEP_OTHERS: the enemy held overhead, the Foot soldier holding it) keep that one, and
# the manhole's (4, 32), which shows it sinking out of sight, stays the turtle game's
NES_TURTLES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'nes_turtles')
NES_ROW = 4
NES_KEEP = {(4, 32)}


def nes_slot(slot):
    """the NES animation a slot shows, and which of its pictures ((first, last) of the list; None all)"""
    r, s = slot
    if r == 0 or r == 5 or (r == 4 and 20 <= s <= 23):
        return 'stand', None
    if r == 1:
        return 'walk', None
    if r == 2:
        return 'jump', ((0, 1), (0, 1), (1, 4), (4, None), (1, None), (1, None))[s] if s < 6 else None
    if r == 3:
        if s >= 8:
            return 'kick', None
        return ('attack_0', 'attack_1', 'attack_0', 'attack_1', 'attack_0', 'attack_1', 'attack_1', 'attack_1')[s], None
    if r == 6:
        return 'attack_1', None
    if r == 4:
        if s in (4, 10):
            return 'knocked', None
        if s in (5, 12, 14, 19, 37, 42, 43):
            return 'down', (-1, None)
        if s in (6, 9, 18, 24, 25, 26, 40):
            return 'crouch', (-1, None)
        if s in (7, 8, 41):
            return 'jump', (1, None)
        if s == 27:
            return 'crouch', (-1, None)
        return 'hurt', None
    return 'stand', None


def nes_spread(animation, count):
    """'count' frames' pictures of an animation [(picture, frames)]: each frame the picture shown at that point of it"""
    total = sum(frames for _, frames in animation)
    out = []
    for i in range(count):
        at, t = 0, (i + 0.5) * total / count
        for picture, frames in animation:
            at += frames
            if t < at:
                out.append(picture)
                break
        else:
            out.append(animation[-1][0])
    return out


def nes_list(bank, pens, point, pen_of, row):
    """a NES picture as a sprite list from its point: two by two cells each, in its row of the pictures' page"""
    mapped = np.vectorize(lambda v: pen_of.get(int(v), 0), otypes=[np.uint8])(pens)
    ys, xs = np.nonzero(mapped)
    entries = []
    for y in range(ys.min(), ys.max() + 1, 32):
        for x in range(xs.min(), xs.max() + 1, 32):
            sub = np.zeros((32, 32), dtype=np.uint8)
            piece = mapped[y:y + 32, x:x + 32]
            sub[:piece.shape[0], :piece.shape[1]] = piece
            if not sub.any():
                continue
            code = CELL_BASE + bank.place(sub, PICTURE_PAGE)
            colour = 0x80 | (row & 15) | ((code >> 13) & 7) << 4
            entries.append(struct.pack('>BBBBhh', SIZE_CODE[(2, 2)] << 5 | (code >> 8) & 0x1F, code & 0xFF, colour, 0,
                                       x - point[0], point[1] - y))
    return entries


def nes_colours(turtles):
    """each turtle's NES colours (0x40 + the NES's number) in its pens 1 on: {colour: pen}"""
    out = []
    for pictures, _ in turtles:
        colours = sorted({int(v) for pens, _ in pictures for v in np.unique(pens) if v})
        if len(colours) > 15:
            raise SystemExit(f"nes_turtles: {len(colours)} colours for a turtle: more than a row's 15")
        out.append({c: i + 1 for i, c in enumerate(colours)})
    return out


def nes_rows(turtles):
    """the rows of NES_ROW on: each turtle's NES colours, as the palette's 16-bit words"""
    import nes_turtles
    out = bytearray()
    for pen_of in nes_colours(turtles):
        row = [(0, 0, 0)] * 16
        for colour, pen in pen_of.items():
            row[pen] = nes_turtles.PALETTE[colour - 0x40]
        out += b''.join(struct.pack('>H', (r >> 3) | (g >> 3) << 5 | (b >> 3) << 10) for r, g, b in row)
    return bytes(out)


def nes_turtle_block(p, bank, base, turtles):
    """The turtles' NES look (runtime/src/mod_characters.c, mod_animation), at 'base': for each turtle in turn its
    set's start and end in the program and its copy's address, then the copies, each with its pictures' lists"""
    head = 12 * 4
    out, body = bytearray(head), bytearray()
    bank.gaps = True
    for turtle, pen_of in enumerate(nes_colours(turtles)):
        pictures, animations = turtles[turtle]
        where = base + head + len(body)
        copy, start, end, slots, runs, reach, row = turtle_set_copy(p, turtle, where)
        lists, tail = {}, bytearray()
        for a, frames in sorted(runs.items()):
            slot = reach.get(a)
            if slot is None or slot in NES_KEEP:
                continue
            name, part = nes_slot(slot)
            animation = animations[name]
            if part is not None:
                animation = animation[part[0]:part[1]] or animation[-1:]
            chosen = nes_spread(animation, len(frames))
            for i, frame in enumerate(frames):
                front, back = others(p, frame, row, 0) if slot in KEEP_OTHERS else (b'', b'')
                key = (chosen[i], front, back)
                if key not in lists:
                    pens, point = pictures[chosen[i]]
                    entries = nes_list(bank, pens, point, pen_of, NES_ROW + turtle)
                    lists[key] = (end - start + len(tail), len(entries) + (len(front) + len(back)) // 8)
                    tail += front + b''.join(entries) + back
                offset, count = lists[key]
                copy[frame - start + 1] = count - 1
                struct.pack_into('>I', copy, frame - start + 2, where + offset)
        struct.pack_into('>III', out, 12 * turtle, start, end, where)
        body += copy + tail
        if len(body) & 1:
            body += b'\0'
    bank.gaps = False
    return bytes(out + body)


def team_block(p, sp, cells, bank, base):
    global g_own
    bank.fill_from = bank.next          # (packed among themselves after the rest: Bank)
    head = 4 * 32 * 8
    out, body = bytearray(head), bytearray()
    for name, simpsons_kind, turtle in CHARACTERS:
        if simpsons_kind not in TEAM_ANIMATIONS:
            continue
        g_own = own_row(sp, cells, simpsons_kind)
        pointers, slots, runs, end = walk_set(p, SET_STARTS[turtle], turtle)
        stand = runs[slots[(0, 0)]][0]
        body_box = p[stand + 6:stand + 8]
        bank_s, table = Sp.anim_set(sp, simpsons_kind)
        animations = Sp.anim_table(sp, bank_s, table)
        for number, box_name in sorted(TEAM_ANIMATIONS[simpsons_kind].items()):
            entries_all = Sp.frames(sp, bank_s, animations[number])
            frames = [f for f in entries_all if not f['end']]
            ending = [f for f in entries_all if f['end']]
            round_to = ending[0]['raw'][1] if ending and ending[0]['raw'][0] & 1 and ending[0]['raw'][1] < len(frames) else None
            box = TEAM_BOXES.get(box_name) if box_name else None
            lists = [convert_list(cells, bank, Sp.sprites(sp, bank_s, f['sl'], f['n'])) or convert_sunk(cells, bank, [], 0)
                     for f in frames]
            if len(body) & 1:
                body.append(0)
            at = base + head + len(body)
            places, records = [], bytearray()
            for f, entries in zip(frames, lists):
                places.append(len(records))
                records += struct.pack('>BBI', ticks(f), len(entries) - 1, 0) + body_box
                if box and (box_name != 'marked' or f['flip']):
                    records += struct.pack('>hhhhh', box[0], box[1], box[2], box[3], box[4])
                else:
                    records += struct.pack('>h', -1)
            if round_to is not None:
                records += struct.pack('>BBI', 0, 1, at + places[round_to])
            else:
                records += b'\0\0'
            if len(records) & 1:
                records += b'\0'
            lists_at = at + len(records)
            for place, entries in zip(places, lists):
                struct.pack_into('>I', records, place + 2, lists_at)
                lists_at += 8 * len(entries)
            body += records + b''.join(b''.join(entries) for entries in lists)
            marked = [i for i, f in enumerate(frames) if f['flip']]
            times = [ticks(f) for f in frames]
            struct.pack_into('>IHH', out, 8 * (32 * simpsons_kind + number - 0x60), at, sum(times),
                             sum(times[:marked[0]]) if marked else 0)
        g_own = None
    return bytes(out + body)


# Players 5 to 8's markers: the 1UP marker (its sprite, 32 x 32, in the turtle game's sprite ROM) with its number
# made 5 to 8, in the pens its own number is drawn with: B the number, A its shadow; the marker's green under it
MARKER_TABLE = 0x19F24          # the turtle game's table of the four players' markers' animations
MARKER_PAGE = 0xFE              # (its cells' page: the runtime's rows for players 5 to 8's markers, each its own colours)
MARKER_BLANK = 0x2E9A0          # the sprite list of the animation's second frame: nothing shown (it blinks)
MARKER_DIGITS = {
    5: ("bbbbbba.", "bbbbbbba", "bbaaaaaa", "bba.....", "bbbbbba.", "bbbbbbba", "aaaaabba", ".....bba", "bba..bba",
        "bba..bba", "bbbbbbba", "abbbbbaa", ".aaaaaa."),
    6: (".bbbbba.", "bbbbbbba", "bbaaabba", "bba..aaa", "bba.....", "bbbbbba.", "bbbbbbba", "bbaaabba", "bba..bba",
        "bba..bba", "bbbbbbba", "abbbbbaa", ".aaaaaa."),
    7: ("bbbbbba.", "bbbbbbba", "aaaaabba", "....bbba", "....bbaa", "...bbba.", "...bbaa.", "..bbba..", "..bba...",
        "..bba...", "..bba...", "..bba...", "..aaa..."),
    8: (".bbbbba.", "bbbbbbba", "bbaaabba", "bba..bba", "abbbbbaa", "bbbbbbba", "bbaaabba", "bba..bba", "bba..bba",
        "bba..bba", "bbbbbbba", "abbbbbaa", ".aaaaaa."),
}
MARKER_DIGIT_LEFT, MARKER_DIGIT_TOP, MARKER_DIGIT_BOTTOM = 4, 3, 15


def player_markers(p, tmnt_rom, bank, base):
    """Players 5 to 8's markers' animations (at base): the addresses of the four, then each, as the turtle game's
    markers (a frame of the marker, a frame of nothing, and again), the marker drawn with the runtime's rows for
    them (its cells' page MARKER_PAGE: the four's markers' colours, the number in a colour of its own)"""
    import tmntgfx
    region = tmntgfx.load_sprite_region(tmnt_rom)
    longs, _ = tmntgfx.unscramble(region, open(os.path.join(tmnt_rom, '963a30.g7'), 'rb').read())
    tiles = tmntgfx.tiles16(longs)
    r32 = lambda at: struct.unpack_from('>I', p, at)[0]
    first = r32(MARKER_TABLE)
    marker = r32(first + 2)
    code = (p[marker] & 0x1F) << 8 | p[marker + 1]
    image = np.zeros((32, 32), dtype=np.uint8)
    for y in range(2):
        for x in range(2):
            image[16 * y:16 * y + 16, 16 * x:16 * x + 16] = tiles[code + XO[x] + YO[y]]
    # (the number out: its pens the green's under it, as at the top of the number's place)
    for y in range(MARKER_DIGIT_TOP, MARKER_DIGIT_BOTTOM + 1):
        for x in range(MARKER_DIGIT_LEFT, MARKER_DIGIT_LEFT + 8):
            if image[y, x] in (0xA, 0xB):
                image[y, x] = 2 if y == MARKER_DIGIT_TOP else 1
    # (each: its two frames, 10 bytes each, its end (back to its start), then its sprite list's one sprite)
    out = bytearray(16 + 4 * 34)
    for seat in range(4):
        made = image.copy()
        for y, row in enumerate(MARKER_DIGITS[5 + seat]):
            for x, pen in enumerate(row):
                if pen != '.':
                    made[MARKER_DIGIT_TOP + y, MARKER_DIGIT_LEFT + x] = 0xB if pen == 'b' else 0xA
        cell = CELL_BASE + bank.place(made, page=MARKER_PAGE)
        own = r32(r32(MARKER_TABLE + 4 * seat) + 2)     # (its place over the player: that of the marker of its column)
        sx, sy = struct.unpack_from('>hh', p, own + 4)
        at = 16 + 34 * seat
        struct.pack_into('>I', out, 4 * seat, base + at)
        struct.pack_into('>BBIhh', out, at, 8, 0, base + at + 26, 0, -1)
        struct.pack_into('>BBIhh', out, at + 10, 8, 0, MARKER_BLANK, 0, -1)
        struct.pack_into('>HI', out, at + 20, 0x0080, base + at)
        struct.pack_into('>BBBBhh', out, at + 26, SIZE_CODE[(2, 2)] << 5 | (cell >> 8) & 0x1F, cell & 0xFF,
                         seat | ((cell >> 13) & 7) << 4, 0, sx, sy)
    return bytes(out)


# The turtles' heads blown up as balloons, bonus stage 1's (mod/art/turtle_heads: drawn with PixelLab in the 1987
# cartoon's look, each its own face: Leonardo smiling, Michelangelo laughing, Donatello grinning, Raphael winking).
# Each is 128 by 128 pens of the choice screen's rows (PICTURE_ROWS: 1 to 3 the bandana, each turtle's own colour,
# 4 to 6 the mouth's yellows, 7 to 9 greys, 10 black, 11 to 13 greens), its balloon's knot the lowest of it about
# its middle (the picture's point, under it, where the hose meets it)
TURTLE_HEADS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art', 'turtle_heads')


def turtle_pictures(bank):
    """Each turtle's head (TURTLE_HEADS) as a sprite list of the extra palette's (bonus stage 1's balloons): one sprite
    of 128 by 128, the point under the middle of its knot, drawn with the choice screen's colours (PICTURE_ROWS, in
    their page PICTURE_PAGE: a row the turtle's number, the object's colour)"""
    lists = []
    for turtle in range(4):
        im = np.load(os.path.join(TURTLE_HEADS, f'pens_{turtle}.npy')).astype(np.uint8)
        cell = CELL_BASE + bank.place(im, PICTURE_PAGE)
        # (its point under its knot, where the hose meets it: the middle of the lowest pixels about its middle)
        ys, xs = np.nonzero(im[:, 40:88])
        knot = xs[ys == ys.max()] + 40
        lists.append(struct.pack('>BBBBhh', SIZE_CODE[(8, 8)] << 5 | (cell >> 8) & 0x1F, cell & 0xFF,
                                 turtle | ((cell >> 13) & 7) << 4, 0, -((knot.min() + knot.max() + 1) // 2), int(ys.max()) + 1))
    return lists


# The turtles at the pump in bonus stage 1, as the family's (their 'at the pump' and 'pumping' looks): facing out,
# fists on the pump's handle, standing and then a stroke's three frames, each crouching lower (mod/art/turtle_pump:
# drawn with PixelLab, Leonardo's and then the others' with their own weapons; its work files in mod/build/turtle_pump,
# not in the repository). Each turtle's own, pens_TURTLE_FRAME: 80 by 80 pens of the turtles' sixteen (each in its
# own colours, as TURTLE_CARRY's), the pump's foot at PUMP_POINT. In front of each, the other game's pump (the
# family's look 15, alone) with its handle as far down as the fists: PUMP_DROPS pixels for each frame (12 at most:
# its handle all the way in)
TURTLE_PUMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art', 'turtle_pump')
PUMP_POINT = (42, 73)
PUMP_DROPS = (0, 4, 6, 12)
PUMP_HANDLE = 14                # (the rows of the pump's picture above its body: its T-bar and rod)


class PumpCells:
    """The other game's cells with the pump's (the family's look 15's one sprite) handle 'drop' pixels lower: its
    rows above the body moved down, behind the body where they meet it"""
    def __init__(self, cells, code, drop):
        self.cells, self.code, self.drop = cells, code, drop

    def sprite(self, code, size):
        im = self.cells.sprite(code, size)
        if code != self.code or not self.drop:
            return im
        moved = im.copy()
        moved[:PUMP_HANDLE] = 0
        handle = im[:PUMP_HANDLE]
        moved[self.drop:PUMP_HANDLE] = handle[:PUMP_HANDLE - self.drop]
        return moved


def turtle_pump_pictures(p, sp, cells, bank):
    """The turtles at the pump (TURTLE_PUMP) as sprite lists: each turtle's frames in turn, in its own palette row,
    then the pump at each frame's stroke, in the family's palette (page 10)"""
    lists = []
    for turtle, start in enumerate(SET_STARTS):
        _, slots, runs, _ = walk_set(p, start, turtle)
        row = p[T.u32(p, runs[slots[(0, 0)]][0] + 2) + 2] & 0x0F
        for frame in range(len(PUMP_DROPS)):
            pens = np.load(os.path.join(TURTLE_PUMP, f'pens_{turtle}_{frame}.npy')).astype(np.uint8)
            lists.append(b''.join(carry_list(bank, pens, row, PUMP_POINT)))
    bank_f, table_f = Sp.anim_set(sp, 0x0A)
    frame = [f for f in Sp.frames(sp, bank_f, Sp.r16(sp, Sp.place(bank_f, table_f) + 2 * 15)) if not f['end']][0]
    sprites = Sp.sprites(sp, bank_f, frame['sl'], frame['n'])
    pumps = {}
    for drop in PUMP_DROPS:
        if drop not in pumps:
            pumps[drop] = b''.join(convert_list(PumpCells(cells, sprites[0]['code'], drop), bank, sprites, None, 10))
        lists.append(pumps[drop])
    return lists


def turtle_poses_block(p, base, poses, pictures=()):
    """A block of the turtles' own frames held (the bonus stages' turtles: mapping.TURTLE_POSES): how many
    animations, their addresses, then each, one of a turtle's frames as its set has it (its sprite list in the game's
    own ROM) and its end holding it; the first, 0, the same as the next (a block's looks are from 1). For each turtle
    in turn, its poses"""
    records = []
    for turtle, start in enumerate(SET_STARTS):
        _, slots, runs, _ = walk_set(p, start, turtle)
        for slot, index in poses:
            frames = runs[slots[slot]]
            at = frames[min(index, len(frames) - 1) if index >= 0 else len(frames) + index]
            length = 18 if T.s16(p, at + 8) >= 0 else 10
            records.append(bytes([1]) + p[at + 1:at + length] + b'\0\0')
    # then the pictures (bonus stage 1's: each turtle's head, its balloon, turtle_pictures; the turtles at the pump
    # and the pump, turtle_pump_pictures)
    records += [None] * len(pictures)
    count = 1 + len(records)
    out = bytearray(struct.pack('>I', count) + bytes(4 * count))
    places = []
    lists = len(out) + sum(12 if record is None else len(record) + (len(record) & 1) for record in records)
    pending = list(pictures)
    for record in records:
        places.append(base + len(out))
        if record is None:      # (a picture's frame: its list, after the frames)
            picture = pending.pop(0)
            record = struct.pack('>BBIHh', 1, len(picture) // 8 - 1, base + lists, 0, -1) + b'\0\0'
            lists += len(picture)
        out += record
        if len(out) & 1:
            out += b'\0'
    out += b''.join(pictures)
    struct.pack_into('>I', out, 4, places[0])
    for number, place in enumerate(places):
        struct.pack_into('>I', out, 8 + 4 * number, place)
    return bytes(out)


def main():
    # (--japanese FOLDER LAYOUT: the Japanese set's ROMs, a folder or a .zip, and its decompilation's data/layout.txt,
    #  for japanese.bin: simpjapan.py; --overlay FEATURE: one of its runs, the World program with that feature's
    #  pieces of the Japanese program over its own)
    args, japanese, overlay = sys.argv[1:], None, None
    if '--japanese' in args:
        at = args.index('--japanese')
        japanese, args = args[at + 1:at + 3], args[:at] + args[at + 3:]
    if '--overlay' in args:
        at = args.index('--overlay')
        overlay, args = args[at + 1], args[:at] + args[at + 2:]
    tmnt_rom, simp_rom, simp_assets, out = args[:4]
    p = T.load_prog(tmnt_rom)
    sp = Sp.load_prog(simp_rom)
    if overlay:
        import simpjapan
        sp = simpjapan.overlaid(sp, simp_assets, japanese, overlay)
    cells = G.Cells(simp_rom)
    bank_d, table_d = Sp.anim_set(sp, 0x0E)         # (the digits for the places' signs 5 to 8: nth_pens)
    for digit in range(5, 9):
        frame = [f for f in Sp.frames(sp, bank_d, Sp.anim_table(sp, bank_d, table_d)[0x30 + digit]) if not f['end']][0]
        sprite = Sp.sprites(sp, bank_d, frame['sl'], frame['n'])[0]
        g_nth_digits[digit] = cells.sprite(sprite['code'], sprite['attr'] & 15)
    bank = Bank()
    # a character's record: its set, the turtle's set's start and end, its portrait's sprite list and count
    # and its icon: the palette row and the code of a sprite of two cells across
    # then its combos and its walking speeds, as the turtle game's code reads a turtle's, and its small head, a
    # sprite list and its count. After the records, the attract mode's profiles: how many, then a typed text and a
    # still animation each
    # and, after the profiles, the address of the goon's block, that of the things to pick up, and those of the
    # other goons' blocks (MORE_GOONS), and that of the players' blows
    blob = bytearray(RECORD * len(CHARACTERS) + 4 + 8 * PROFILES_MAX + 4 + 4 + 4 * len(MORE_GOONS) + 4 + 4 + 4 + 4 + 4 + 4)
    profiles = []
    report = []
    global g_own
    for index, (name, simpsons_kind, turtle) in enumerate(CHARACTERS):
        g_own = own_row(sp, cells, simpsons_kind)
        base = DATA_BASE + len(blob)
        made, start, end, animations_made, lists_made, _ = build_set(p, sp, cells, bank, name, simpsons_kind, turtle, base)
        struct.pack_into('>III', blob, RECORD * index, base, start, end)
        blob += made
        struct.pack_into('>I', blob, RECORD * index + 24, DATA_BASE + len(blob))
        blob += bytes(step for combo in COMBOS for step in combo)
        struct.pack_into('>I', blob, RECORD * index + 28, DATA_BASE + len(blob))
        blob += struct.pack('>4H', *WALK_SPEEDS)
        profiles.append((index, name, simpsons_kind))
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
        plain = pens
        if g_own:
            pens = np.where(rows_used == 0, g_own['pens'](pens), pens)
        eyes = np.flatnonzero((pens == ICON_EYE_PEN).any(axis=1))
        middle = int(eyes.mean()) if len(eyes) else pens.shape[0] // 2
        top = max(0, min(pens.shape[0] - 16, middle - 7))
        icon = np.zeros((16, 32), dtype=np.uint8)
        strip = pens[top:top + 16, :32]
        icon[:strip.shape[0], :strip.shape[1]] = strip
        icon_was = np.zeros((16, 32), dtype=np.uint8)
        icon_was[:strip.shape[0], :strip.shape[1]] = plain[top:top + 16, :32]
        row = int(np.bincount(rows_used[pens != 0]).argmax()) if (pens != 0).any() else 0
        # and the small head whole, for the title: a sprite list from the middle of its foot
        head = convert_list(cells, bank, Sp.sprites(sp, bank_p, small['sl'], small['n']))
        struct.pack_into('>II', blob, RECORD * index + 32, DATA_BASE + len(blob), len(head))
        blob += b''.join(head)
        row = g_own['row'] if g_own and row == 0 else min(row, 8)
        struct.pack_into('>I', blob, RECORD * index + 20, row << 16 | (CELL_BASE + place_twinned(bank, icon, icon_was)))
        if len(blob) & 1:
            blob += b'\0'
        g_own = None
        report.append(f"{name}: set {base:06X}, {animations_made} animations, {lists_made} sprite lists, "
                      f"cells so far {bank.next}")
    # the profiles: the character's portrait as a still animation, and its pages of the Simpsons program's profile
    # texts typed as the turtle game types a profile (the picture comes in on the left for the first and the last,
    # with the text to its right, and on the right for the two between)
    pages = profile_pages(simp_assets)
    shown = [(name, struct.unpack_from('>II', blob, RECORD * index + 12), PROFILE_PAGES[simpsons_kind])
             for index, name, simpsons_kind in profiles]
    for name, set_kind, animation, frame, raised, its_pages in EXTRA_PROFILES:
        # (a picture of its own: a frame of its animation set, as a sprite list from the middle of its foot)
        bank_x, table_x = Sp.anim_set(sp, set_kind)
        still = [f for f in Sp.frames(sp, bank_x, Sp.anim_table(sp, bank_x, table_x)[animation]) if not f['end']][frame]
        entries = [e[:6] + struct.pack('>h', struct.unpack('>h', e[6:])[0] + raised)
                   for e in convert_list(cells, bank, Sp.sprites(sp, bank_x, still['sl'], still['n']))]
        if len(blob) & 1:
            blob += b'\0'
        shown.append((name, (DATA_BASE + len(blob), len(entries)), its_pages))
        blob += b''.join(entries)
    struct.pack_into('>I', blob, RECORD * len(CHARACTERS), len(shown))
    for number, (name, (picture, count), its_pages) in enumerate(shown[:PROFILES_MAX]):
        if len(blob) & 1:
            blob += b'\0'
        entry = RECORD * len(CHARACTERS) + 4 + 8 * number
        struct.pack_into('>I', blob, entry + 4, DATA_BASE + len(blob))
        blob += struct.pack('>BBIHh', 0, count - 1, picture, 0, -1)
        lines = ['NAME    ' + name.upper()] + profile_lines([pages[n] for n in its_pages])
        struct.pack_into('>I', blob, entry, DATA_BASE + len(blob))
        blob += typed_text(lines, 26 if number & 3 in (0, 3) else 16)
    struct.pack_into('>I', blob, RECORD * len(CHARACTERS) + 4 + 8 * PROFILES_MAX, DATA_BASE + len(blob) + (len(blob) & 1))
    blob += b'\0' * (len(blob) & 1) + goon_block(sp, cells, bank, DATA_BASE + len(blob) + (len(blob) & 1), p)
    # the characters' sets with each weapon in hand, then the block of the things to pick up
    weapon_sets = {}
    for index, (name, simpsons_kind, turtle) in enumerate(CHARACTERS):
        g_own = own_row(sp, cells, simpsons_kind)
        for weapon in WEAPONS:
            if len(blob) & 1:
                blob += b'\0'
            base = DATA_BASE + len(blob)
            made, _, _, _, lists_made, delay = build_set(p, sp, cells, bank, name, simpsons_kind, turtle, base, weapon)
            weapon_sets[(index, weapon)] = (base, delay)
            blob += made
        g_own = None
        report.append(f"{name}: its sets with the weapons, cells so far {bank.next}")
    if len(blob) & 1:
        blob += b'\0'
    struct.pack_into('>I', blob, RECORD * len(CHARACTERS) + 4 + 8 * PROFILES_MAX + 4, DATA_BASE + len(blob))
    blob += pickups_block(p, sp, cells, bank, DATA_BASE + len(blob), weapon_sets)
    for number, goon in enumerate(MORE_GOONS):
        kind = goon.get('kind', GOON_KIND)
        if len(blob) & 1:
            blob += b'\0'
        struct.pack_into('>I', blob, RECORD * len(CHARACTERS) + 4 + 8 * PROFILES_MAX + 8 + 4 * number, DATA_BASE + len(blob))
        if 'turtle_poses' in goon:
            blob += turtle_poses_block(p, DATA_BASE + len(blob), goon['turtle_poses'],
                                          turtle_pictures(bank) + turtle_pump_pictures(p, sp, cells, bank))
        else:
            bank.gaps = bool(goon.get('gaps'))      # (in the others' gaps: Bank)
            blob += goon_block(sp, cells, bank, DATA_BASE + len(blob), p, **goon)
            bank.gaps = False
        report.append(f"goon {kind:02X}: cells so far {bank.next}" + (f", {sum(bank.taken)} taken" if goon.get('gaps') else ''))
    # the players' blows: what each takes and its kind, two bytes each: the combo's four moves', then an attack's
    # from high and from low in a jump
    if len(blob) & 1:
        blob += b'\0'
    struct.pack_into('>I', blob, RECORD * len(CHARACTERS) + 4 + 8 * PROFILES_MAX + 8 + 4 * len(MORE_GOONS), DATA_BASE + len(blob))
    blob += b''.join(sp[PLAYER_MOVES + 4 * move + 2:PLAYER_MOVES + 4 * move + 4] for move in range(4))
    blob += b''.join(sp[at:at + 2] for at in PLAYER_JUMP_ATTACKS)
    # ... and, after them, the program's table of how far from an object's place a zoomed sprite goes, by the zoom
    # (from 10 to FF: 240 numbers of 16 bits, 256 at its own size)
    steps = Sp.place(ZOOM_STEPS_BANK, Sp.r16(sp, ZOOM_STEPS_POINTER))
    blob += sp[steps:steps + 2 * 240]
    # ... and, after them, players 5 to 8's markers (the 5UP to 8UP over a player when it comes in): four
    # animations' addresses, then the animations
    blob += player_markers(p, tmnt_rom, bank, DATA_BASE + len(blob))
    # ... and, its address after the players' blows', the players' team-ups (team_block)
    if len(blob) & 1:
        blob += b'\0'
    struct.pack_into('>I', blob, RECORD * len(CHARACTERS) + 4 + 8 * PROFILES_MAX + 8 + 4 * len(MORE_GOONS) + 4,
                     DATA_BASE + len(blob))
    blob += team_block(p, sp, cells, bank, DATA_BASE + len(blob))
    report.append(f"team-ups: cells so far {bank.next}")
    # ... and, its address after the team-ups', the turtles' sets for carrying a thing (turtle_carry_block); 0
    # without their pictures
    pictures = carry_pictures()
    if pictures:
        if len(blob) & 1:
            blob += b'\0'
        struct.pack_into('>I', blob, RECORD * len(CHARACTERS) + 4 + 8 * PROFILES_MAX + 8 + 4 * len(MORE_GOONS) + 8,
                         DATA_BASE + len(blob))
        blob += turtle_carry_block(p, bank, DATA_BASE + len(blob), pictures)
    report.append("turtles carrying: " + (f"{sum(bank.taken)} cells taken" if pictures else
                                          "no pictures (mod/art/turtle_carry), as they always were"))
    # ... and, its address after that, the turtles' sets with a weapon in hand (turtle_weapon_block); 0 without
    # their pictures
    armed_pictures = turtle_weapon_pictures(sp, cells)
    if armed_pictures:
        if len(blob) & 1:
            blob += b'\0'
        struct.pack_into('>I', blob, RECORD * len(CHARACTERS) + 4 + 8 * PROFILES_MAX + 8 + 4 * len(MORE_GOONS) + 12,
                         DATA_BASE + len(blob))
        blob += turtle_weapon_block(p, bank, DATA_BASE + len(blob), armed_pictures, tmnt_rom)
    report.append("turtles with weapons: " + (', '.join({6: 'mop', 7: 'hammer', 8: 'slingshot'}[k] for k in sorted(armed_pictures))
                                              + f", {sum(bank.taken)} cells taken" if armed_pictures else
                                              "no pictures (mod/art/turtle_weapons): the slingshot alone, unseen"))
    # ... and, its address after that, the turtles' NES look (nes_turtle_block); 0 without their pictures
    import nes_turtles
    nes = nes_turtles.load_turtles(NES_TURTLES)
    if nes:
        if len(blob) & 1:
            blob += b'\0'
        struct.pack_into('>I', blob, RECORD * len(CHARACTERS) + 4 + 8 * PROFILES_MAX + 8 + 4 * len(MORE_GOONS) + 16,
                         DATA_BASE + len(blob))
        before = sum(bank.taken)
        blob += nes_turtle_block(p, bank, DATA_BASE + len(blob), nes)
    report.append("the turtles' NES look: " + (f"{sum(len(pictures) for pictures, _ in nes)} pictures, "
                                                f"{sum(bank.taken) - before} cells" if nes else
                                                "no pictures (mod/build/nes_turtles: mod/tools/nes_turtles.py)"))
    # ... and, its address after that, the extra characters' own animations (own_moves_block), in the bank's gaps (so
    # that nothing made before them moves)
    if len(blob) & 1:
        blob += b'\0'
    struct.pack_into('>I', blob, RECORD * len(CHARACTERS) + 4 + 8 * PROFILES_MAX + 8 + 4 * len(MORE_GOONS) + 20,
                     DATA_BASE + len(blob))
    before = sum(bank.taken)
    bank.gaps = True
    blob += own_moves_block(p, sp, cells, bank, DATA_BASE + len(blob))
    bank.gaps = False
    report.append(f"the extra characters' own animations: {sum(bank.taken) - before} cells more")
    rows = G.palette_rows(simp_assets)
    palette = bytearray()
    for row in rows:
        for r, g, b in row:
            palette += struct.pack('>H', (r >> 3) | (g >> 3) << 5 | (b >> 3) << 10)
    # a row of greys after them, the first row's colours without their hue: a defeated player's icon
    for r, g, b in rows[0]:
        grey = int((0.30 * r + 0.59 * g + 0.11 * b) * 0.8) >> 3
        palette += struct.pack('>H', grey | grey << 5 | grey << 10)
    # then a row a character of shades of one colour, for its portrait behind BEST 10 PLAYERS
    for tint in BEST_PLAYERS_TINTS:
        for r, g, b in rows[0]:
            shade = (0.30 * r + 0.59 * g + 0.11 * b) / 255.0
            palette += struct.pack('>H', int(tint[0] * shade) >> 3 | (int(tint[1] * shade) >> 3) << 5 | (int(tint[2] * shade) >> 3) << 10)
    palette += bytes(16 * 16 * 2 - len(palette))          # the rows left are black: a picture's silhouette
    # ... but for the rows of their own of characters in the show's colours (OWN_ROWS): row 0 with their colours
    off_rows = {}           # ((page, row): its 32 bytes as that game has them, for COLORS ORIGINAL: TWINS)
    for row, colours in OWN_ROWS.values():
        palette[32 * row:32 * row + 32] = palette[0:32]
        off_rows[(0, row)] = bytes(palette[0:32])
        for pen, c in colours.items():
            struct.pack_into('>H', palette, 32 * row + 2 * pen,
                             int(c[0:2], 16) >> 3 | (int(c[2:4], 16) >> 3) << 5 | (int(c[4:6], 16) >> 3) << 10)
    # then a page a scene of the other game's (STAGE_PAGES): its sixteen sprite palettes as its palette set loads
    # them (the set's loads that go to its sprite palettes, at 0000 on in its palette RAM; 32 bytes a row, the
    # words as the turtle game's), for its enemies of that scene
    def rows_of_set(request):
        table = 0x7EAEB if request & 0x80 else 0x7E9CB
        at = Sp.r16(sp, table + 2 * (request & 0x7F))
        at = Sp.place(0x2D, at) if at < 0x8000 else 0x78000 + at - 0x8000
        rows_of_page = bytearray(palette[:9 * 32]) + bytes(7 * 32)
        for load in range(4):
            source, destination, count = Sp.r16(sp, at + 5 * load), Sp.r16(sp, at + 5 * load + 2), sp[at + 5 * load + 4]
            if destination < 16 * 32:
                count = min(count, 16 - destination // 32)
                rows_of_page[destination:destination + 32 * count] = sp[Sp.place(0x2D, source):Sp.place(0x2D, source) + 32 * count]
        return rows_of_page
    for page, request in sorted(STAGE_PAGES.items()):
        palette += bytes(page * 16 * 32 - len(palette)) + rows_of_set(request)
    # ... and rows of other scenes' sets put in a page's rows it leaves black (SET_ROWS)
    for (page, row), (request, from_row) in SET_ROWS.items():
        palette[(16 * page + row) * 32:(16 * page + row + 1) * 32] = rows_of_set(request)[32 * from_row:32 * from_row + 32]
    # ... and rows of those pages made copies of others (ROW_COPIES), then colours of rows changed to the show's
    # (ROW_COLOURS)
    for (page, row), (from_page, from_row) in ROW_COPIES.items():
        at, source = (16 * page + row) * 32, (16 * from_page + from_row) * 32
        palette[at:at + 32] = palette[source:source + 32]
    for (page, row), (from_page, from_row) in ROW_COPIES.items():
        if (from_page, from_row) in off_rows:           # (a copy of a character's own row: that game's is the page's 0)
            off_rows[(page, row)] = bytes(palette[16 * page * 32:16 * page * 32 + 32])
    for (page, row), colours in ROW_COLOURS.items():
        off_rows[(page, row)] = bytes(palette[(16 * page + row) * 32:(16 * page + row + 1) * 32])
        for pen, c in colours.items():
            struct.pack_into('>H', palette, (16 * page + row) * 32 + 2 * pen,
                             int(c[0:2], 16) >> 3 | (int(c[2:4], 16) >> 3) << 5 | (int(c[4:6], 16) >> 3) << 10)
    # ... and the turtles' pictures' page (PICTURE_PAGE): the choice screen's rows for them (PICTURE_ROWS)
    palette += bytes(PICTURE_PAGE * 16 * 32 - len(palette)) + b''.join(p[at:at + 32] for at in PICTURE_ROWS)
    nes_palette = nes_rows(nes) if nes else b''     # (... and the turtles' NES colours, rows NES_ROW on)
    palette += bytes((NES_ROW - len(PICTURE_ROWS)) * 32) + nes_palette + bytes((16 - NES_ROW) * 32 - len(nes_palette))
    # ... and the scenes' pages past it (MORE_PAGES)
    for page, request in sorted(MORE_PAGES.items()):
        palette += bytes(page * 16 * 32 - len(palette)) + rows_of_set(request)
    for (page, row), (request, from_row) in MORE_SET_ROWS.items():
        palette[(16 * page + row) * 32:(16 * page + row + 1) * 32] = rows_of_set(request)[32 * from_row:32 * from_row + 32]
    # (Smithers' rows there, for COLORS ORIGINAL: his row as that game's set has it, his flash its palette effect
    #  40's lighter colours on it, his angrier colours its row 10)
    def word(c):
        return struct.pack('>H', int(c[0:2], 16) >> 3 | (int(c[2:4], 16) >> 3) << 5 | (int(c[4:6], 16) >> 3) << 10)
    for (page, row), pens in MORE_ROW_PENS.items():       # (pens of the scenes' pages' rows to the show's colours)
        off_rows[(page, row)] = bytes(palette[(16 * page + row) * 32:(16 * page + row + 1) * 32])
        for pen, c in pens.items():
            palette[(16 * page + row) * 32 + 2 * pen:(16 * page + row) * 32 + 2 * pen + 2] = word(c)
    his = bytes(palette[(16 * SMITHERS_BOSS_ROW[0] + 9) * 32:(16 * SMITHERS_BOSS_ROW[0] + 10) * 32])
    lighter = bytearray(his)
    for pen, c in SMITHERS_FLASH_THEIRS.items():
        lighter[2 * pen:2 * pen + 2] = word(c)
    off_rows[SMITHERS_BOSS_ROW] = his
    off_rows[(SMITHERS_BOSS_ROW[0], SMITHERS_BOSS_ROW[1] + 1)] = bytes(lighter)
    off_rows[(SMITHERS_BOSS_ROW[0], SMITHERS_BOSS_ROW[1] + 2)] = bytes(palette[(16 * SMITHERS_BOSS_ROW[0] + 10) * 32:(16 * SMITHERS_BOSS_ROW[0] + 11) * 32])
    off_rows[SMITHERS_ROW] = his
    for (page, row), colours in MORE_ROW_COLOURS.items():
        palette[(16 * page + row) * 32:(16 * page + row + 1) * 32] = b''.join(
            struct.pack('>H', int(c[0:2], 16) >> 3 | (int(c[2:4], 16) >> 3) << 5 | (int(c[4:6], 16) >> 3) << 10) for c in colours)
    # ... and Grampa's, Patty's and Selma's rows of the show's colours (SHOW_ROWS), for COLORS ORIGINAL their row in
    # Springfield's page (6's 0)
    for (page, row), colours in SHOW_ROWS.items():
        at = (16 * page + row) * 32
        off_rows[(page, row)] = bytes(palette[(16 * 6 + 0) * 32:(16 * 6 + 1) * 32])
        palette[at:at + 32] = b''.join(word(c) for c in colours)
    # ... and Smithers' row of the show's colours, in its page (SMITHERS_ROW)
    at = (16 * SMITHERS_ROW[0] + SMITHERS_ROW[1]) * 32
    palette[at:at + 32] = b''.join(struct.pack('>H', int(c[0:2], 16) >> 3 | (int(c[2:4], 16) >> 3) << 5 | (int(c[4:6], 16) >> 3) << 10)
                                   for c in SMITHERS_COLOURS)
    os.makedirs(out, exist_ok=True)
    # twins.bin: 'TWN1', how many cells (32 bits), then each: its number in sprites.bin (16 bits) and its 128 bytes as
    # that game has them; 'OFF1', how many rows (16 bits), then each: its page and its row, and its 32 bytes
    twins = bytearray(b'TWN1' + struct.pack('>I', len(TWINS)))
    for cell in sorted(TWINS):
        twins += struct.pack('>H', cell) + TWINS[cell]
    twins += b'OFF1' + struct.pack('>H', len(off_rows))
    for (page, row), data in sorted(off_rows.items()):
        twins += bytes((page, row)) + data
    open(os.path.join(out, 'twins.bin'), 'wb').write(twins)
    report.append(f"twins.bin: {len(TWINS)} cells in that game's colours, {len(off_rows)} rows")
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
    # ... and after the voices the other game's sound effects that are a sample (EFFECT_SAMPLES)
    for number in EFFECT_SAMPLES:
        with wave.open(os.path.join(simp_assets, 'sounds', 'sample_%03d.wav' % number)) as w:
            if w.getsampwidth() != 1 or w.getnchannels() != 1:
                raise SystemExit('a sound effect is not 8 bits mono')
            voices.append((w.getframerate(), w.readframes(w.getnframes())))
    # ... and after them the turtles' NES look's sounds, if made (mod/tools/nes_turtles.py: the swing, a blow landing,
    # an enemy beaten, hurt, knocked down; runtime MOD_NES_SWING on, right after the one effect sample)
    nes_sounds = nes_turtles.load_sounds(NES_TURTLES)
    if nes_sounds:
        if len(voices) != 4 * len(VOICE_SAMPLES) + 1:
            raise SystemExit("the NES look's sounds go after the voices and the one effect sample (MOD_NES_SWING)")
        voices += nes_sounds
    report.append("the NES look's sounds: " + (f"{len(nes_sounds)}" if nes_sounds else "none"))
    sounds = bytearray(struct.pack('>I', len(voices)))
    offset = 4 + 12 * len(voices)
    for rate, data in voices:
        sounds += struct.pack('>III', offset, len(data), rate)
        offset += len(data)
    for rate, data in voices:
        sounds += data
    open(os.path.join(out, 'sounds.bin'), 'wb').write(sounds)
    # the other game's sound board's ROMs, for it to run on in the game (runtime/src/mod_simpsons_board.c)
    open(os.path.join(out, 'sound_program.bin'), 'wb').write(open(os.path.join(simp_rom, SOUND_PROGRAM), 'rb').read())
    open(os.path.join(out, 'sound_samples.bin'), 'wb').write(
        b''.join(open(os.path.join(simp_rom, name), 'rb').read() for name in SOUND_SAMPLES))
    # (the Japanese features' pictures, with the Japanese set: their cells after all the others', simpjapan.py)
    japanese_data = b''
    if japanese:
        import simpjapan
        japanese_data = simpjapan.blocks(sp, cells, bank, p, goon_block, japanese)
    open(os.path.join(out, 'sprites.bin'), 'wb').write(bank.data[:bank.next * 128])
    open(os.path.join(out, 'palette.bin'), 'wb').write(palette)
    open(os.path.join(out, 'pages.bin'), 'wb').write(bank.pages[:bank.next])
    open(os.path.join(out, 'data.bin'), 'wb').write(blob)
    print('\n'.join(report))
    print(f"data.bin {len(blob)} bytes, sprites.bin {bank.next} cells, palette.bin {len(palette) // 32} rows")
    free, fits = bank.room()
    print(f"room in the bank's gaps: {free} cells free, {fits[(2, 2)]} places for 2x2 cells, {fits[(4, 2)]} for 4x2")
    # the players' panels of the other game's (simphud.py), and its first stage, Springfield (build_stage.py)
    import simphud, build_stage
    hud = simphud.hud_block(simp_rom)
    open(os.path.join(out, 'hud.bin'), 'wb').write(hud)
    print(f"hud.bin {len(hud)} bytes")
    build_stage.write(simp_rom, out)
    import simptitle                    # (its title screen, for the console's title: simptitle.py)
    simptitle.write(simp_rom, out)
    # (and its Japanese set's features on its stages, from that set's program: japanese.bin, simpjapan.py)
    if japanese and not overlay:
        import simpjapan
        simpjapan.write(out, os.path.abspath(sys.argv[0]), tmnt_rom, simp_rom, simp_assets, japanese, japanese_data)
    elif not japanese and os.path.exists(os.path.join(out, 'japanese.bin')):
        os.remove(os.path.join(out, 'japanese.bin'))    # (one from a build with that set, no longer this data.bin's)


if __name__ == '__main__':
    main()
