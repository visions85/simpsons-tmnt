"""The NES game TMNT II's turtles (Teenage Mutant Ninja Turtles II: The Arcade Game, Konami/Ultra 1990), for their NES
look in this game: a player who holds START on a turtle on TMNT's choice plays it with the NES game's pictures
(mod/tools/build_simpsons.py, nes_turtle_block).

There is no disassembly of that game, so its pictures are taken from it as it plays: FCEUX runs it with no display
(fceux_run: Qt's offscreen platform, SDL's dummy drivers, the same on Linux and macOS) with nes_moves.lua, which plays each turtle to its first stage, keeps a save state there, and from it plays each
move alone (MOVES), logging each frame's sprite table, sprite palettes, RAM and the MMC3's bank switches. Each frame's
sprites are rebuilt from the ROM's CHR as the NES draws them (the banks in effect on their lines); the turtle's are
those in its palette (0, player 1's) and its weapon's (palette 2) about them, less its shadow (tile 3B's pair at its
feet). Its place: RAM 047E across, 046C where it is drawn (04A2 its ground; the two differ in the air).

  python3 nes_turtles.py capture NES_ROM OUT      the four turtles' moves, logged under OUT/turtle<n>
  python3 nes_turtles.py extract NES_ROM OUT      each turtle's pictures and animations: OUT/turtle<n>.npz
  python3 nes_turtles.py sheet NES_ROM OUT PNG    the animations drawn, for a look

Their sounds (SOUNDS: the swing, a blow landing, an enemy beaten, hurt, knocked down; the four turtles' the same) are
taken from the NES game's sound chip, as a sample each (OUT/sounds.npz, nes_apu.py). Its music plays all along, so
each is found by its difference: from the save state the turtle stands among the Foot soldiers, who hit it every
54 frames (the sound engine's request 3B, hurt, at its entry 803B); in a run of each sound the first of those
requests is changed to that sound, and the same run with the turtle invincible (no request) has the music alone.
The channels whose writes differ, and only while they do, are the sound's, played back by nes_apu.py.

mod/build.sh runs the first two when the ROM is there (rom/tmnt2_nes.nes beside tmnt-port's tmnt.zip, or NES_ROM).
Nothing of the NES game goes into the repository: OUT is mod/build/nes_turtles.

Each turtle's animations (ANIMATIONS), as lists of (picture, frames), the frames each shows there:
  stand, walk (one round of the walk), attack_0 to attack_2 (the combo's three: a press each), jump_up (on the
  ground before leaving it), jump (in the air: rising, the somersault, falling), kick (the jump's attack), hurt (a
  blow taken), knocked (knocked off its feet, in the air), down (on the ground after it), crouch (any other pose of
  the idle run's, low)
"""
import json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
AT = 1640                       # (the first stage under way, no enemy near yet: the save state's frame)
MOVES = """stand 70
walk_right 60
0 60 right
attack 50
0 2 B
combo 90
0 2 B
10 12 B
20 22 B
30 32 B
40 42 B
50 52 B
jump 70
0 3 A
jump_kick 70
0 3 A
22 24 B
idle 900
"""
X, Y, GROUND = 0x47E, 0x46C, 0x4A2
SHADOW_TILE = 0x3B
LINE0, PER_LINE = 2387, 113.667     # (the first visible line's cycle from the frame's start, and a line's cycles)
RECORD = 4 + 16 + 256 + 0x800
# the 2C02's colours (FCEUX's own palette)
PALETTE = [
    (0x74,0x74,0x74),(0x24,0x18,0x8C),(0x00,0x00,0xA8),(0x44,0x00,0x9C),(0x8C,0x00,0x74),(0xA8,0x00,0x10),(0xA4,0x00,0x00),(0x7C,0x08,0x00),
    (0x40,0x2C,0x00),(0x00,0x44,0x00),(0x00,0x50,0x00),(0x00,0x3C,0x14),(0x18,0x3C,0x5C),(0x00,0x00,0x00),(0x00,0x00,0x00),(0x00,0x00,0x00),
    (0xBC,0xBC,0xBC),(0x00,0x70,0xEC),(0x20,0x38,0xEC),(0x80,0x00,0xF0),(0xBC,0x00,0xBC),(0xE4,0x00,0x58),(0xD8,0x28,0x00),(0xC8,0x4C,0x0C),
    (0x88,0x70,0x00),(0x00,0x94,0x00),(0x00,0xA8,0x00),(0x00,0x90,0x38),(0x00,0x80,0x88),(0x00,0x00,0x00),(0x00,0x00,0x00),(0x00,0x00,0x00),
    (0xFC,0xFC,0xFC),(0x3C,0xBC,0xFC),(0x5C,0x94,0xFC),(0xCC,0x88,0xFC),(0xF4,0x78,0xFC),(0xFC,0x74,0xB4),(0xFC,0x74,0x60),(0xFC,0x98,0x38),
    (0xF0,0xBC,0x3C),(0x80,0xD0,0x10),(0x4C,0xDC,0x48),(0x58,0xF8,0x98),(0x00,0xE8,0xD8),(0x78,0x78,0x78),(0x00,0x00,0x00),(0x00,0x00,0x00),
    (0xFC,0xFC,0xFC),(0xA8,0xE4,0xFC),(0xC4,0xD4,0xFC),(0xD4,0xC8,0xFC),(0xFC,0xC4,0xFC),(0xFC,0xC4,0xD8),(0xFC,0xBC,0xB0),(0xFC,0xD8,0xA8),
    (0xFC,0xE4,0xA0),(0xE0,0xFC,0xA0),(0xA8,0xF0,0xBC),(0xB0,0xFC,0xCC),(0x9C,0xFC,0xF0),(0xC4,0xC4,0xC4),(0x00,0x00,0x00),(0x00,0x00,0x00)]
SOUNDS = (('swing', 0x03), ('hit', 0x2B), ('defeat', 0x2A), ('hurt', 0x3B), ('knocked', 0x3E))
SOUND_RUN = 180                 # (frames of a sound's run: the first hurt request at 107, the next at 161)
SOUND_RATE = 22050
ANIMATIONS = ('stand', 'walk', 'attack_0', 'attack_1', 'attack_2', 'jump_up', 'jump', 'kick', 'hurt', 'knocked', 'down',
              'crouch')


# ---- capture ----

ROM_CRC = 0xA9217EA2            # (the USA cartridge's, its iNES header left out: the one these addresses and times are of)


def check_rom(rom):
    import zlib
    data = open(rom, 'rb').read()
    if data[:4] != b'NES\x1a' or zlib.crc32(data[16:]) & 0xFFFFFFFF != ROM_CRC:
        raise SystemExit(f'nes_turtles: {rom} is not TMNT II: The Arcade Game (USA) (CRC {ROM_CRC:08X} without its header)')


def fceux():
    """FCEUX's program: on the PATH, or Homebrew's on a Mac (brew install fceux) where the PATH has not its folder"""
    import shutil
    found = shutil.which('fceux')
    for candidate in ('/opt/homebrew/bin/fceux', '/usr/local/bin/fceux'):
        if not found and os.path.exists(candidate):
            found = candidate
    if not found:
        raise SystemExit('nes_turtles: FCEUX is not installed (Arch: pacman -S fceux; macOS: brew install fceux)')
    return found


def fceux_run(rom, home, env):
    """FCEUX with nes_moves.lua on the ROM, with no display: Qt's offscreen platform and SDL's dummy drivers, and
    settings of its own in 'home' (FCEUX_HOME: the player's own untouched), its picture drawn by Qt (SDL.VideoDriver 2;
    the offscreen platform has no OpenGL, FCEUX's default). The emulation is the same as in a window: the pictures
    taken are those an Xvfb run took (moves logged byte for byte but for the bank writes' cycles late in the idle run,
    the pictures the same)"""
    os.makedirs(os.path.join(home, '.fceux'), exist_ok=True)
    open(os.path.join(home, '.fceux', 'fceux.cfg'), 'w').write('SDL.VideoDriver = 2\n')
    env = dict(os.environ, FCEUX_HOME=home, QT_QPA_PLATFORM='offscreen', SDL_VIDEODRIVER='dummy',
               SDL_AUDIODRIVER='dummy', **env)
    return subprocess.Popen([fceux(), '--sound', '0', '--loadlua', os.path.join(HERE, 'nes_moves.lua'), rom], env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


STALL = 150         # (seconds a run may go without writing a log before it is started again: a log is due ~30 s in)
TRIES = 3


def capture(rom, out):
    """the four turtles' moves, in FCEUX with no display, at once. A run that writes nothing for STALL seconds is
    stopped and started again, up to TRIES times: FCEUX 2.8 (macOS) now and then locks up as it starts, its emulation
    thread waiting for a lock nothing gives up"""
    import time
    check_rom(rom)
    moves = os.path.join(out, 'moves.txt')
    os.makedirs(out, exist_ok=True)
    open(moves, 'w').write(MOVES)
    jobs = []           # (name, its folder, its last log, its FCEUX home, its environment)
    for turtle in range(4):
        folder = os.path.join(out, f'turtle{turtle}')
        jobs.append((f'turtle{turtle}', folder, 'moves_idle.bin', os.path.join(out, 'fceux', f'turtle{turtle}'),
                     dict(NES_OUT=folder, NES_TURTLE=str(turtle), NES_AT=str(AT), NES_MOVES=moves)))
    # (the sounds: Leonardo's runs, the sound in place of the first hurt, and the music alone)
    folder = os.path.join(out, 'sounds')
    plan = os.path.join(folder, 'moves.txt')
    jobs.append(('sounds', folder, 'apu_safe.txt', os.path.join(out, 'fceux', 'sounds'),
                 dict(NES_OUT=folder, NES_TURTLE='0', NES_AT=str(AT), NES_MOVES=plan, NES_SOUNDS='1',
                      **{f'NES_SWAP_sound_{n:02x}': f'{n:02x}' for _, n in SOUNDS})))
    os.makedirs(folder, exist_ok=True)
    open(plan, 'w').write(''.join(f'sound_{n:02x} {SOUND_RUN}\n' for _, n in SOUNDS) + f'safe {SOUND_RUN}\n')

    def logs(folder):
        return [name for name in os.listdir(folder) if name != 'moves.txt']

    def start(job):
        name, folder, last, home, env = job
        os.makedirs(folder, exist_ok=True)
        for name_ in logs(folder):
            os.remove(os.path.join(folder, name_))
        return [fceux_run(rom, home, env), time.monotonic()]

    running = {job[0]: start(job) for job in jobs}
    tries = {job[0]: 1 for job in jobs}
    failed = []
    while running:
        time.sleep(1)
        for job in jobs:
            name, folder, last = job[:3]
            if name not in running:
                continue
            run, since = running[name]
            finished = run.poll() is not None
            stalled = not finished and not logs(folder) and time.monotonic() - since > STALL
            late = not finished and time.monotonic() - since > 900
            if finished and os.path.exists(os.path.join(folder, last)):
                del running[name]
                continue
            if not (finished or stalled or late):
                continue
            if not finished:
                run.kill()
                run.wait()
            if tries[name] < TRIES:
                tries[name] += 1
                print(f'nes_turtles: {name}: FCEUX ' + ('wrote nothing' if stalled else 'stopped short' if finished else 'took too long')
                      + f'; started again (try {tries[name]} of {TRIES})', file=sys.stderr)
                running[name] = start(job)
            else:
                failed.append(name)
                del running[name]
    if failed:
        raise SystemExit(f'nes_turtles: the capture of {failed} did not finish in {TRIES} tries (fceux?)')


# ---- the logs read ----

def rom_chr(rom):
    data = open(rom, 'rb').read()
    prg = data[4] * 16384
    return np.frombuffer(data[16 + prg:16 + prg + data[5] * 8192], dtype=np.uint8)


def load(path):
    data = open(path, 'rb').read()
    out, at = [], 0
    while at + RECORD < len(data):
        r = data[at:at + RECORD]
        count = data[at + RECORD]
        w = data[at + RECORD + 1:at + RECORD + 1 + 4 * count]
        out.append(dict(frame=r[0] << 8 | r[1], pal=np.frombuffer(r[4:20], dtype=np.uint8), oam=r[20:276],
                        ram=r[276:RECORD], writes=[(w[4 * i] << 8 | w[4 * i + 1], w[4 * i + 2], w[4 * i + 3])
                                                   for i in range(count)]))
        at += RECORD + 1 + 4 * count
    return out


class Banks:
    """the MMC3's registers through a frame's writes"""
    def __init__(self, other=None):
        self.sel, self.r = (other.sel, list(other.r)) if other else (0, [0, 2, 4, 5, 6, 7, 0, 1])

    def apply(self, writes, upto=1 << 30):
        for cycle, odd, value in writes:
            if cycle > upto:
                break
            if odd:
                self.r[self.sel & 7] = value
            else:
                self.sel = value

    def kb(self, address):
        if self.sel & 0x80:
            address ^= 0x1000
        if address < 0x800:
            return (self.r[0] & 0xFE) + (address >= 0x400)
        if address < 0x1000:
            return (self.r[1] & 0xFE) + (address >= 0xC00)
        return self.r[2 + (address - 0x1000) // 0x400]


def frame_sprites(f, nxt, chr_, banks):
    """frame f's sprites as the next frame draws them: (x, y, 16 by 8 pens (NES colour + 0x40, 0 clear), palette,
    tile)"""
    out = []
    for i in range(64):
        y, t, a, x = f['oam'][4 * i:4 * i + 4]
        if y >= 0xEF:
            continue
        b = Banks(banks)
        b.apply(nxt['writes'], LINE0 + (y + 1) * PER_LINE)
        rows = []
        for half in (0, 1):
            address = (t & 1) * 0x1000 + ((t & 0xFE) + half) * 16
            bank = b.kb(address)
            tile = chr_[bank * 1024 + (address & 0x3FF):bank * 1024 + (address & 0x3FF) + 16]
            rows.append(np.unpackbits(tile[:8]).reshape(8, 8) | np.unpackbits(tile[8:]).reshape(8, 8) << 1)
        pix = np.vstack(rows)
        if a & 0x40:
            pix = pix[:, ::-1]
        if a & 0x80:
            pix = pix[::-1, :]
        pal = nxt['pal'][4 * (a & 3):4 * (a & 3) + 4]
        out.append((x, y + 1, np.where(pix == 0, 0, 0x40 + pal[pix] % 64).astype(np.uint8), a & 3, t))
    return out


def turtle_picture(sprites, ram):
    """the turtle's picture in a frame: (pens, its point in them: across, down), or None"""
    body = [s for s in sprites if s[3] == 0 and not (s[4] == SHADOW_TILE)]
    if not body:
        return None
    x0, x1 = min(s[0] for s in body) - 12, max(s[0] for s in body) + 20
    y0, y1 = min(s[1] for s in body) - 12, max(s[1] for s in body) + 28
    mine = body + [s for s in sprites if s[3] == 2 and x0 <= s[0] + 4 <= x1 and y0 <= s[1] + 8 <= y1]
    left, top = min(s[0] for s in mine), min(s[1] for s in mine)
    canvas = np.zeros((max(s[1] for s in mine) + 16 - top, max(s[0] for s in mine) + 8 - left), dtype=np.uint8)
    for x, y, pens, _, _ in reversed(mine):         # (the first in the table drawn over the others)
        part = canvas[y - top:y - top + 16, x - left:x - left + 8]
        part[pens > 0] = pens[pens > 0]
    ys, xs = np.nonzero(canvas)
    if not len(ys):
        return None
    canvas = canvas[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return canvas, (ram[X] + 3 - left - xs.min(), ram[Y] - top - ys.min())


def move_pictures(chr_, path):
    """a move's frames: (picture key or None, in the air)"""
    frames = load(path)
    banks = Banks()
    out = []
    for f, nxt in zip(frames, frames[1:]):
        picture = turtle_picture(frame_sprites(f, nxt, chr_, banks), f['ram'])
        banks.apply(nxt['writes'])
        out.append((picture, f['ram'][Y] < f['ram'][GROUND]))
    return out


# ---- the animations ----

class Pictures:
    def __init__(self):
        self.list, self.keys = [], {}

    def add(self, picture):
        if picture is None:
            return None
        key = (picture[0].tobytes(), picture[0].shape, picture[1])
        if key not in self.keys:
            self.keys[key] = len(self.list)
            self.list.append(picture)
        return self.keys[key]


def runs(numbers):
    """consecutive frames of the same picture as (picture, frames)"""
    out = []
    for n in numbers:
        if out and out[-1][0] == n:
            out[-1][1] += 1
        else:
            out.append([n, 1])
    return [tuple(r) for r in out if r[0] is not None]


def segments(numbers, stand):
    """the stretches of a move's frames away from standing"""
    out, current = [], []
    for n in numbers:
        if n == stand or n is None:
            if current:
                out.append(current)
            current = []
        else:
            current.append(n)
    if current:
        out.append(current)
    return out


def turtle_animations(chr_, folder):
    pictures = Pictures()
    moves = {}
    for name in ('stand', 'walk_right', 'attack', 'combo', 'jump', 'jump_kick', 'idle'):
        moves[name] = [(pictures.add(p), air) for p, air in move_pictures(chr_, os.path.join(folder, f'moves_{name}.bin'))]
    numbers = {name: [n for n, _ in frames] for name, frames in moves.items()}
    stand = numbers['stand'][30]
    anim = {'stand': [(stand, 1)]}
    # (the walk: its frames from when it is under way, one round of its pictures)
    walk = runs(numbers['walk_right'][12:])
    seq = [n for n, _ in walk]
    period = next((p for p in range(2, len(seq) // 2 + 1) if seq[p:2 * p] == seq[:p]), len(seq))
    anim['walk'] = walk[:period]
    # (the combo's three different attacks, a press each)
    attacks = []
    for seg in segments(numbers['combo'], stand):
        r = runs(seg)
        if r not in attacks:
            attacks.append(r)
    for i in range(3):
        anim[f'attack_{i}'] = attacks[i % len(attacks)]
    # (the jump: on the ground before leaving it, then in the air)
    jump = [(n, air) for n, air in moves['jump'] if n != stand or air]
    first_air = next(i for i, (_, air) in enumerate(jump) if air)
    anim['jump_up'] = runs([n for n, _ in jump[:first_air]]) or [(stand, 1)]
    anim['jump'] = runs([n for n, air in jump if air])
    in_jump = {n for n, air in jump if air}
    anim['kick'] = runs([n for n, air in moves['jump_kick'][22:] if air and n not in in_jump]) or anim['jump']
    # (the idle run: blows taken; those off its feet into the air, the others a flinch)
    hurt, knocked, down, crouch = [], [], [], []
    stretch = []
    for n, air in moves['idle'] + [(stand, False)]:
        if n != stand and n is not None:
            stretch.append((n, air))
            continue
        if stretch:
            if any(air for _, air in stretch):
                if not knocked:
                    last_air = max(i for i, (_, air) in enumerate(stretch) if air)
                    knocked = runs([m for m, _ in stretch[:last_air + 1]])
                    down = runs([m for m, _ in stretch[last_air + 1:]])
            elif len(stretch) <= 24 and not hurt:
                hurt = runs([m for m, _ in stretch])
            elif not crouch and len(stretch) > 24:
                crouch = runs([m for m, _ in stretch])
        stretch = []
    anim['hurt'] = hurt or anim['attack_0'][:1]
    anim['knocked'] = knocked or anim['hurt']
    anim['down'] = down or anim['knocked'][-1:]
    anim['crouch'] = crouch or anim['jump_up']
    return pictures.list, anim


def extract(rom, out):
    chr_ = rom_chr(rom)
    for turtle in range(4):
        pictures, anim = turtle_animations(chr_, os.path.join(out, f'turtle{turtle}'))
        arrays = {f'p{i}': p for i, (p, _) in enumerate(pictures)}
        points = [list(map(int, point)) for _, point in pictures]
        np.savez_compressed(os.path.join(out, f'turtle{turtle}.npz'), **arrays,
                            meta=np.frombuffer(json.dumps(dict(points=points, animations=anim)).encode(), dtype=np.uint8))
        print(f'nes_turtles: turtle {turtle}: {len(pictures)} pictures, ' +
              ', '.join(f'{k} {len(v)}' for k, v in anim.items()))


# ---- the sounds ----

CHANNELS = (('square1', 0), ('square2', 4), ('triangle', 8), ('noise', 12))


def apu_log(path):
    """a run's sound log: its writes [(frame, cycle in the run, register, value)] and requests [(frame, number)]"""
    writes, requests = [], []
    for line in open(path):
        p = line.split()
        if len(p) == 3 and p[1] == 'request':
            requests.append((int(p[0]), int(p[2], 16)))
        elif len(p) == 4:
            writes.append((int(p[0]), int(p[0]) * 29780 + int(p[1]), int(p[2], 16), int(p[3], 16)))
    return writes, requests


def by_frame(writes, base):
    out = {}
    for f, _, r, v in writes:
        if base <= r < base + 4:
            out.setdefault(f, []).append((r, v))
    return out


def sound(folder, number):
    """a sound's samples (floats), from its run and the music's"""
    import nes_apu
    writes, requests = apu_log(os.path.join(folder, f'apu_sound_{number:02x}.txt'))
    music, _ = apu_log(os.path.join(folder, 'apu_safe.txt'))
    first = next(f for f, n in requests if n == number) + 1
    last = first + 52
    mixed = None
    for kind, base in CHANNELS:
        a, b = by_frame(writes, base), by_frame(music, base)
        frames = [f for f in range(first, last) if a.get(f) != b.get(f)]
        if not frames:
            continue
        mine = [(c, r - base if r != 0x15 else 0x15, v) for f, c, r, v in writes
                if first - 1 <= f <= frames[-1] and (base <= r < base + 4 or r == 0x15)]
        s = nes_apu.render(kind, mine, (first - 1) * 29780, (frames[-1] + 1) * 29780 + 0.05 * nes_apu.CPU, SOUND_RATE)
        if mixed is None:
            mixed = s
        else:
            n = max(len(s), len(mixed))
            mixed = np.pad(mixed, (0, n - len(mixed))) + np.pad(s, (0, n - len(s)))
    out = nes_apu.high_pass(mixed, SOUND_RATE)
    loud = np.nonzero(np.abs(out) > 1e-3)[0]
    return out[loud[0]:loud[-1] + 1] if len(loud) else out


def extract_sounds(out):
    import nes_apu
    folder = os.path.join(out, 'sounds')
    samples = {name: nes_apu.to_unsigned(sound(folder, number)) for name, number in SOUNDS}
    np.savez_compressed(os.path.join(out, 'sounds.npz'), rate=np.array([SOUND_RATE]), **samples)
    print('nes_turtles: sounds ' + ', '.join(f'{name} {len(s) / SOUND_RATE:.2f} s' for name, s in samples.items()))


def load_sounds(out):
    """the sounds in SOUNDS' order as (rate, 8-bit unsigned bytes), or None when they were not made"""
    path = os.path.join(out, 'sounds.npz')
    if not os.path.exists(path):
        return None
    z = np.load(path)
    return [(int(z['rate'][0]), z[name].tobytes()) for name, _ in SOUNDS]


def load_turtles(out):
    """each turtle's (pictures [(pens, point)], animations), or None when they were not made"""
    turtles = []
    for turtle in range(4):
        path = os.path.join(out, f'turtle{turtle}.npz')
        if not os.path.exists(path):
            return None
        z = np.load(path)
        meta = json.loads(bytes(z['meta']).decode())
        pictures = [(z[f'p{i}'], tuple(meta['points'][i])) for i in range(len(meta['points']))]
        turtles.append((pictures, {k: [tuple(r) for r in v] for k, v in meta['animations'].items()}))
    return turtles


def sheet(out, png):
    from PIL import Image, ImageDraw
    turtles = load_turtles(out)
    W, H = 64, 72
    rows = [(t, name) for t in range(4) for name in ANIMATIONS]
    im = Image.new('RGB', (110 + W * 14, H * len(rows)), (40, 40, 40))
    d = ImageDraw.Draw(im)
    for r, (t, name) in enumerate(rows):
        pictures, anim = turtles[t]
        d.text((2, r * H + 30), f'{t} {name}', fill=(255, 255, 255))
        for c, (n, frames) in enumerate(anim[name][:14]):
            pens, (px, py) = pictures[n]
            cx, cy = 110 + c * W + W // 2, r * H + H - 8
            for y, x in zip(*np.nonzero(pens)):
                if 0 <= cy - py + y < im.height and 0 <= cx - px + x < im.width:
                    im.putpixel((cx - px + x, cy - py + y), PALETTE[pens[y, x] - 0x40])
            im.putpixel((cx, cy), (255, 0, 0))
            d.text((110 + c * W + 1, r * H), str(frames), fill=(255, 255, 0))
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(png)


if __name__ == '__main__':
    command, rom, out = sys.argv[1:4]
    if command == 'capture':
        capture(rom, out)
    elif command == 'extract':
        extract(rom, out)
        extract_sounds(out)
    elif command == 'sheet':
        sheet(out, sys.argv[4])
