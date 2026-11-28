"""The Japanese set's features on the other game's stages as the turtle game plays them (CROSSOVER): japanese.bin.

The turtle game's records of the other game's (data.bin) are copied from the World program by build_simpsons.py.
With a feature on, the turtle game reads in their place what the Japanese program has: the converter runs again for
each feature that has such pieces (JAPANESE_OVERLAYS, mapping.py), on the World program with the Japanese program's
pieces of the same name over the World's (at the World's places, the same lengths), and the bytes of data.bin that
come out other are that feature's patches. JAPANESE_PIECES are pieces of the Japanese program the turtle game's code
reads by name where it has the World's values as its own. runtime/src/mod_japanese.c reads the file:

    "JPF1", the patches' count, the pieces' count (32 bits each, big endian)
    each patch: its features (32 bits), its address in data.bin's space (32), its length (16), its bytes
    each piece: its name's length (8 bits), its name, its length (16), its bytes
    then "JPD1", its data's address and length (32 bits each) and the data: the pictures' blocks (JAPANESE_BLOCKS,
    goon_block's: how many, each one's address, then the blocks)
    then "SPW1" and the Japanese set's stage lists' things the World set's have not (JAPANESE_SPAWN_TYPES): their
    count (16 bits), then each: the stage (8: the mod's 1 to 9), when it is due (16: the camera's x), its place (16
    across, 16 the map's line, signed: some are further back than the World lists' any, 8 up), its type there (8), what
    it holds (8: the mod's food or weapon, FF none), 1 when it is hidden, and with 2 more of it (bits 1 to 3; 8), its
    feature's bit (8)

No data of either game is in this file: it all comes from the player's ROM sets as the converter runs.
"""
import os, struct, subprocess, sys, tempfile, zipfile, zlib
import numpy as np
from mapping import JAPANESE_BITS, JAPANESE_OVERLAYS, JAPANESE_PIECES, GOON_SETUP, MORE_GOONS, FOODS
from mapping import JAPANESE_DATA, JAPANESE_BLOCKS, JAPANESE_ROWS

DATA_BASE = 0x200000
# the Japanese set's four program chips, by their CRC32, in the order of the World set's (16c, 17c, 13c, 15c)
PROGRAM_CRCS = (0x265f7a47, 0x91de5c2d, 0xb326a9ae, 0x584d9d37)
# ... and its sound program's (072-g03.6g, simpsons2p's): its own effects 39 to 3C, their three FM patches (25 bytes
# each) and their priorities (effect_priorities' 38 to 3B), for LIFE BONUS's count's sound on the crossover's board
SOUND_CRC = 0x76c1850c
SOUND_PATCHES = (0x280A, 0x2899, 0x290B)
SOUND_PRIORITIES = 0x1118 + 0x38


def _files(source):
    """{name: bytes} of a folder (and the .zip files in it) or of a .zip"""
    found = {}
    if os.path.isfile(source) and source.lower().endswith('.zip'):
        with zipfile.ZipFile(source) as z:
            for entry in z.infolist():
                if not entry.is_dir():
                    found[entry.filename] = z.read(entry)
        return found
    for name in sorted(os.listdir(source)):
        path = os.path.join(source, name)
        if os.path.isfile(path):
            found.update(_files(path) if name.lower().endswith('.zip') else {name: open(path, 'rb').read()})
        elif os.path.isdir(path):
            found.update({f'{name}/{k}': v for k, v in _files(path).items()})
    return found


def load_sound_program(source):
    """The Japanese set's sound program, found by its CRC32; None where it is not there"""
    for data in _files(source).values():
        if zlib.crc32(data) & 0xffffffff == SOUND_CRC:
            return data
    return None


def load_program(source):
    """The Japanese program (512 KB): its four chips found among a folder's files or a .zip's by their CRC32"""
    by_crc = {}
    for data in _files(source).values():
        by_crc.setdefault(zlib.crc32(data) & 0xffffffff, data)
    missing = [f'{crc:08x}' for crc in PROGRAM_CRCS if crc not in by_crc]
    if missing:
        raise SystemExit(f"{source}: the Japanese set's program chips are not there (CRC32 {', '.join(missing)})")
    return b''.join(by_crc[crc] for crc in PROGRAM_CRCS)


def layout(path):
    """{name: (place, length)} of a decompilation's data/layout.txt"""
    pieces = {}
    for line in open(path):
        parts = line.split()
        if len(parts) >= 3:
            try:
                pieces[parts[0]] = (int(parts[1], 16), int(parts[2]))
            except ValueError:
                pass
    return pieces


def _overlays(feature, world_layout, japanese_layout):
    """[(world place, japanese place, length)] of a feature's pieces"""
    out = []
    for wanted, name, japanese_place in JAPANESE_OVERLAYS:
        if wanted != feature:
            continue
        if name == '*setups points*':   # (each setup's points byte, +5, of the setups' pieces of the same name)
            setups = {GOON_SETUP} | {entry['setup'] for entry in MORE_GOONS if entry.get('setup')}
            for setup in sorted(setups):
                pieces = [(n, p) for n, (p, l) in world_layout.items() if p <= setup < p + l and l <= 8]
                if not pieces or pieces[0][0] not in japanese_layout:
                    print(f"japanese.bin: the setup at {setup:06X} has no piece of the same name there: left out",
                          file=sys.stderr)
                    continue
                name_s, place = pieces[0]
                out.append((setup + 5, japanese_layout[name_s][0] + setup - place + 5, 1))
            continue
        if name not in world_layout:
            print(f"japanese.bin: {name} is not in the World set's layout: left out", file=sys.stderr)
            continue
        world_place, length = world_layout[name]
        if japanese_place is None:
            if name not in japanese_layout:
                print(f"japanese.bin: {name} is not in the Japanese set's layout: left out", file=sys.stderr)
                continue
            japanese_place, japanese_length = japanese_layout[name]
            if japanese_length != length:
                print(f"japanese.bin: {name} is {japanese_length} bytes there, {length} here: left out", file=sys.stderr)
                continue
        out.append((world_place, japanese_place, length))
    return out


def overlaid(world_program, world_assets, japanese, feature):
    """The World program with a feature's pieces of the Japanese program over its own (build_simpsons.py --overlay)"""
    japanese_program = load_program(japanese[0])
    program = bytearray(world_program)
    for world_place, japanese_place, length in _overlays(feature, layout(os.path.join(world_assets, 'data', 'layout.txt')),
                                                         layout(japanese[1])):
        program[world_place:world_place + length] = japanese_program[japanese_place:japanese_place + length]
    return bytes(program)


JAPANESE_SET_TABLES = (0x7E52B, 0x7E555)     # (that program's animation_sets and animation_sets_high)


def blocks(sp, cells, bank, p, goon_block, japanese):
    """The pictures' blocks (JAPANESE_BLOCKS) as japanese.bin keeps them, at JAPANESE_DATA: their cells put in the bank
    after all the others' (build_simpsons.py calls it before it writes sprites.bin); those 'japanese' from that set's
    program, its animation sets' tables in place of the World's while they are made"""
    import simpprog
    japanese_program = load_program(japanese[0])
    bank.gaps = False
    bank.fill_from = None
    blob = bytearray(4 + 4 * len(JAPANESE_BLOCKS))
    struct.pack_into('>I', blob, 0, len(JAPANESE_BLOCKS))
    for number, entry in enumerate(JAPANESE_BLOCKS):
        entry = dict(entry)
        own = entry.pop('japanese', False)
        blob += b'\0' * (len(blob) & 1)
        struct.pack_into('>I', blob, 4 + 4 * number, JAPANESE_DATA + len(blob))
        world_tables = simpprog.SET_TABLES
        if own:
            simpprog.SET_TABLES = JAPANESE_SET_TABLES
        try:
            blob += goon_block(japanese_program if own else sp, cells, bank, JAPANESE_DATA + len(blob), p, **entry)
        finally:
            simpprog.SET_TABLES = world_tables
    return bytes(blob)


def _runs(world, other, gap=4):
    """[(offset, length)] where two byte strings differ, runs less than 'gap' apart joined"""
    a, b = np.frombuffer(world, np.uint8), np.frombuffer(other, np.uint8)
    places = np.nonzero(a != b)[0]
    runs = []
    for place in places.tolist():
        if runs and place - (runs[-1][0] + runs[-1][1]) < gap:
            runs[-1][1] = place - runs[-1][0] + 1
        else:
            runs.append([place, 1])
    return [tuple(run) for run in runs]


# the Japanese stage lists' types of list 1 the World lists have not, by the feature they are of: item boxes and
# stacks, the strongbox, the bombs (that program's own and Smithers')
JAPANESE_SPAWN_TYPES = {0xD9: 'ITEM_BOXES', 0xD5: 'ITEM_BOXES', 0xD7: 'STRONGBOX', 0xDA: 'ATOMIC_BOMBS', 0xE1: 'ATOMIC_BOMBS'}
SPAWN_LIST_PLACES = 0x7EF78     # (that program's: the World's 7EFBC)
SPAWN_LEAD = 336                # (a record is due when the camera is that far before it: simpspawns.py)
STAGE_SCENES = (0, 1, 3, 4, 5, 6, 8, 9, 11)     # (the mod's stages 1 to 9: that game's scenes)


def _spawns(program):
    """The Japanese stage lists' records of JAPANESE_SPAWN_TYPES, as japanese.bin keeps them"""
    def r16(at):
        return program[at] << 8 | program[at + 1]

    def place(bank, cpu):
        return bank * 0x2000 + cpu - 0x6000 if cpu < 0x8000 else 0x78000 + cpu - 0x8000

    out = []
    for stage, scene in enumerate(STAGE_SCENES, 1):
        at = place(0x1B, r16(place(0x1B, r16(SPAWN_LIST_PLACES + 2 * scene))))
        while program[at] != 0xFF:
            x, y, z, flags, param, typ = r16(at), program[at + 2], program[at + 3], program[at + 4], program[at + 5], program[at + 7]
            y = y - 256 if y >= 128 else y
            if (flags >> 2 & 3) == 1 and typ in JAPANESE_SPAWN_TYPES:
                what, hidden = 0xFF, 0
                if typ == 0xD9:         # (a box: what it holds becomes, and whether it is hidden: that set's tables)
                    hidden = 1 if program[0x035F91 + param] else 0
                    becomes, holds = program[0x035F34 + 4 * param + 2], program[0x035F78 + param]
                    if becomes == 0x27 and holds in FOODS:
                        what = FOODS.index(holds)
                    elif becomes == 0xFC and holds < 3:
                        what = 64 + holds
                    elif becomes == 0xDA:
                        what = 0xDA     # (a bomb)
                elif typ == 0xD5:       # (a stack: its packages' food, two of them; Butte's pickup, an obstacle, not here)
                    if param < 2:
                        what, hidden = FOODS.index(0x0C if param == 0 else 0x0A), 1 | (1 << 1)
                    else:
                        what, hidden = 0xFE, 1  # (Butte's: its thing to throw, the pictures' 202)
                elif typ in (0xD7, 0xE1, 0xDA):
                    what = param
                out.append(struct.pack('>BHHhBBBBB', stage, max(0, x - SPAWN_LEAD), x, 8 * y - 24, z, typ,
                                       what, hidden, JAPANESE_BITS[JAPANESE_SPAWN_TYPES[typ]]))
            at += 8
    return out


def write(out, script, tmnt_rom, simp_rom, simp_assets, japanese, pictures=b''):
    """japanese.bin into 'out' (where build_simpsons.py has just written data.bin from the World program)"""
    japanese_program = load_program(japanese[0])
    japanese_layout = layout(japanese[1])
    world = open(os.path.join(out, 'data.bin'), 'rb').read()
    features = sorted({feature for feature, _, _ in JAPANESE_OVERLAYS})
    patches, taken = [], {}
    with tempfile.TemporaryDirectory(prefix='japanese_') as temporary:
        runs = {}
        for feature in features:        # (each feature's run of the converter, all at once)
            folder = os.path.join(temporary, feature)
            os.makedirs(folder)
            runs[feature] = subprocess.Popen([sys.executable, script, tmnt_rom, simp_rom, simp_assets, folder,
                                              '--japanese', japanese[0], japanese[1], '--overlay', feature],
                                             stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        for feature in features:
            _, problems = runs[feature].communicate()
            if runs[feature].returncode != 0:
                raise SystemExit(f"japanese.bin: the converter's run for {feature} failed:\n{problems.decode(errors='replace')}")
            folder = os.path.join(temporary, feature)
            other = open(os.path.join(folder, 'data.bin'), 'rb').read()
            if len(other) != len(world):
                raise SystemExit(f"japanese.bin: {feature}'s pieces change data.bin's length ({len(other)}, not {len(world)})")
            for name in sorted(os.listdir(folder)):     # (what else they change: only data.bin is patched)
                if name != 'data.bin' and open(os.path.join(folder, name), 'rb').read() != open(os.path.join(out, name), 'rb').read():
                    print(f"japanese.bin: {feature}'s pieces change {name} too, which is not patched", file=sys.stderr)
            bit = 1 << JAPANESE_BITS[feature]
            for offset, length in _runs(world, other):
                for at in range(offset, offset + length):
                    if at in taken and taken[at] != feature:
                        raise SystemExit(f"japanese.bin: {feature} and {taken[at]} both change data.bin at {offset:#x}")
                    taken[at] = feature
                patches.append((bit, DATA_BASE + offset, other[offset:offset + length]))
    blob = bytearray(b'JPF1' + struct.pack('>II', len(patches), len(JAPANESE_PIECES)))
    for bit, address, data in patches:
        blob += struct.pack('>IIH', bit, address, len(data)) + data
    for name, place, length in JAPANESE_PIECES:
        if place is None:
            if name not in japanese_layout:
                raise SystemExit(f"japanese.bin: {name} is not in the Japanese set's layout")
            place, own_length = japanese_layout[name]
            length = length or own_length
        piece = japanese_program[place:place + length]
        blob += struct.pack('>B', len(name)) + name.encode() + struct.pack('>H', len(piece)) + piece
    sound = load_sound_program(japanese[0])
    sound_pieces = [('sound_fm_patches', b''.join(sound[at:at + 25] for at in SOUND_PATCHES)),
                    ('sound_effect_priorities', sound[SOUND_PRIORITIES:SOUND_PRIORITIES + 4])] if sound else []
    # (the pictures' rows: page 11's, its row and its 32 bytes each)
    sound_pieces.append(('palette_rows', b''.join(bytes([row]) + japanese_program[place:place + 32]
                                                  for row, place in JAPANESE_ROWS)))
    for name, piece in sound_pieces:
        blob += struct.pack('>B', len(name)) + name.encode() + struct.pack('>H', len(piece)) + piece
    struct.pack_into('>I', blob, 8, len(JAPANESE_PIECES) + len(sound_pieces))
    blob += b'JPD1' + struct.pack('>II', JAPANESE_DATA, len(pictures)) + pictures
    spawns = _spawns(japanese_program)
    blob += b'SPW1' + struct.pack('>H', len(spawns)) + b''.join(spawns)
    open(os.path.join(out, 'japanese.bin'), 'wb').write(blob)
    counts = {feature: sum(1 for bit, _, _ in patches if bit == 1 << JAPANESE_BITS[feature]) for feature in features}
    print(f"japanese.bin {len(blob)} bytes: {len(patches)} patches of data.bin ("
          + ', '.join(f'{feature} {count}' for feature, count in counts.items()) + f"), {len(JAPANESE_PIECES) + len(sound_pieces)} pieces, "
          f"{len(spawns)} things of its stage lists")
