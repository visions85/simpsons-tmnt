# Eight characters for TMNT: the details

A mod of [tmnt-port](https://github.com/cheviman/tmnt-port), the native port of Konami's 1989 *Teenage Mutant Ninja
Turtles* arcade game built on its C decompilation: the four players of Konami's 1991 *The Simpsons* arcade game join
the four turtles as characters to choose from, eight can play at once, and that game's first two stages,
Springfield and Krustyland, come before the turtles' own.

The port builds two games, and the mod is in both:

- **TMNT**, the home version: a menu under the title (ARCADE, SPLINTER WAY, MULTIPLAYER, OPTIONS), its own choice of
  characters, WIDE (16:9, 20:9, 16:10), and settings kept in `tmnt.ini`. The mod's own settings are in its OPTIONS,
  on a page of their own: **MOD**. This is the one the mod is made for from now on.
- **TMNT Arcade**, the cabinet's game as it was, coins and all.

**This repository holds no game data.** Sprites, palettes, portraits, stages and voices are converted on your machine
from your own ROM sets (MAME's `tmnt` and `simpsons`), with the port's and the Simpsons decompilation's own
extraction tools and the converter here.

## Setting up (macOS or Linux)

1. Put your `tmnt.zip` and `simpsons.zip` in a `roms/` folder beside `setup.sh`. For the turtles' NES look (below),
   also your dump of the NES game *Teenage Mutant Ninja Turtles II: The Arcade Game* (USA) there as `tmnt2.nes`, and
   install FCEUX (Arch: `pacman -S fceux`; macOS: `brew install fceux`); without them the turtles have only their own
   look.
2. Install the tools:
   - macOS: `xcode-select --install`, then `brew install cmake ninja sdl3 numpy`
   - Arch: `pacman -S cmake ninja sdl3 python-numpy`
3. Run `./setup.sh`. It clones the engine (`visions85/tmnt-port`: tmnt-port with this mod's changes as its
   commits) at the commit this mod pins, with its submodules, the Simpsons decompilations among them
   (`tmnt-port/games/simpsons-decomp` and `games/simpsonsj-decomp`), extracts both games' assets, converts the extra
   characters and the stages, and builds both games. For The Simpsons' **Japanese set** too (MAME's `simpsons2pj`,
   below), have a merged `simpsons.zip` (or `simpsons2pj.zip` beside a split one): `setup.sh` extracts that set's
   assets with its decompilation's tools, and the game is built with it.
4. Play: `cd tmnt-port && build/bin/TMNT` (or `"build/bin/TMNT Arcade"` for the cabinet's game); on a Mac, the apps
   below.

After changing the mod, `mod/build.sh` converts the assets and builds again.

**On a Mac**, step by step (tested on Apple silicon, macOS 27.2: `./setup.sh` took a minute):
1. Apple's command line tools, `xcode-select --install`, and [Homebrew](https://brew.sh), then
   `brew install cmake ninja sdl3 numpy`.
2. Nothing to set up on GitHub: this repository, the engine and both Simpsons decompilations are public.
3. `git clone https://github.com/visions85/simpsons-tmnt.git ~/code/simpsons-tmnt`, `cd ~/code/simpsons-tmnt`,
   `mkdir roms`, and your `tmnt.zip` and `simpsons.zip` into `roms/` (a merged `simpsons.zip` carries the Japanese set
   too).
4. `./setup.sh`.
5. `mod/package_mac.sh`: `dist/TMNT.app` and `dist/TMNT Arcade.app`, each with all it needs inside it (the Simpsons'
   libraries and SDL 3 in `Contents/Frameworks`, the assets in `Contents/Resources/assets`), signed ad hoc, and the two
   zipped in `dist/TMNT-macOS.zip`.
6. Drag them into Applications and open them. Made on that Mac they open at once; copied to another (the zip, an Apple
   silicon Mac too), macOS holds them back the first time: right-click, Open (or `xattr -dr com.apple.quarantine
   /Applications/TMNT.app`). Settings (`tmnt.ini`), controls and The Simpsons' EEPROMs are kept in
   `~/Library/Application Support/TMNT`.

The turtles' NES look is made on a Mac too: `brew install fceux` and your `tmnt2.nes` in `roms/` before `./setup.sh`
(FCEUX runs with no window; its pictures and sounds are byte for byte a Linux machine's). After changing
the mod there, `mod/build.sh`, then `mod/package_mac.sh` again. (The `.app`s in `tmnt-port/build/bin` find their
assets in the folder they are started from: `cd tmnt-port && build/bin/TMNT.app/Contents/MacOS/TMNT`.)

**Changing the engine.** The port's code is the engine's repository, `tmnt-port/`: a public copy of cheviman's
[tmnt-port](https://github.com/cheviman/tmnt-port) with this mod's changes as its commits, on its branch `mod`; his
repository is its remote `upstream`. Commit there with git and push, then `mod/pin.sh` pins that commit in
`setup.sh`; commit that here. His updates come in with `git fetch upstream && git merge upstream/main` in
`tmnt-port/`. The Simpsons' own code is cheviman's [simpsons-decomp](https://github.com/cheviman/simpsons-decomp),
in a copy of its own, the public [visions85/simpsons-decomp-mod](https://github.com/visions85/simpsons-decomp-mod), the engine's submodule `games/simpsons-decomp` on
its branch `mod`: his code with the JAPANESE FEATURES beside it, each line of theirs under its switch. It is built into
libraries of its own
beside the turtle game's (its sound board and the game itself); his updates come in there as the engine's do (in
`games/simpsons-decomp`, once `git remote add upstream https://github.com/cheviman/simpsons-decomp.git`, then `git
fetch upstream && git merge upstream/main`, pushed, the submodule's new commit committed in the engine). The Japanese set's is its own decompilation, the public `visions85/simpsonsj-decomp`'s branch `japan` (his, carried over to
`simpsons2pj`'s programs), the engine's submodule `games/simpsonsj-decomp`, built the same way into a library of its
own (CMakeLists.txt's `mod_simpsonsj_game`; `-DMOD_SIMPSONSJ_DECOMP=` builds another clone of it). Until 2026-11-26 the changes were kept here as one
patch, `mod/tmnt-port.patch`, over his tmnt-port, with his simpsons-decomp cloned beside it; the engine's history has
each version of the patch as a commit, which names the commit here it comes from (`simpsons-tmnt: ...`; the last is
tagged `patch-history-end`). The checks take `TMNT_PORT=` to test another checkout of the engine, such as a worktree
of it (its `assets/` and `rom/` linked to the main one's).

## Playing TMNT

**ARCADE** (or SPLINTER WAY) opens the choice: **CHOOSE YOUR FIGHTER**, the eight characters in a row, half their size,
their short names under them (LEO, MIKE, DON, RAPH, LISA, BART, MARGE, HOMER). The player who opened it is in; any
other comes in with START or attack. Left and right go among the characters no one has picked; attack or START picks (a
character one picks is no other's), jump takes the pick back. Picking does not start the game: with a pick made a
player still adds and sets up CPU players (down and up), and others still come in. The game starts on **START GAME**,
the button under the heading, lit (its frame blinking) once everyone in has picked, a player among them: a picked
player's START or attack (PRESS START TO START THE GAME shows by turns); RONIN's one player at once. Each player is on
a seat of their own: players 5 to 8 play in the mod's second bank of seats, with the compact row of eight boxes. In a
game, START brings in another player at once, on their last character or the next free one; a player out of lives who
presses START chooses again ("1P < LISA >", left and right, attack or START), as the console's continue does with
turtles. Without the other game's data, the choice is the four turtles as ever.

**The turtles' NES look**: a player who **holds START** on a turtle on the choice (two thirds of a second; KEEP
HOLDING START: NES LOOK shows meanwhile) plays it with the NES game TMNT II's pictures of it, in that game's colours;
a press of START or attack picks the turtle as ever. Its tag under the turtle is N and the player's number (N2). Only
the pictures change: the turtle moves, strikes and is hit as the turtle game's does (its own frames' times, its
boxes), its NES pictures standing in for its own by what each shows (standing, walking, the jump, the two swings of
the NES combo, the flying kick in the air, flinching for every blow, dazed, burnt or held state, knocked back,
sitting down for lying), and it makes the NES game's sounds (below). They are the NES game's own pixels, as large as there: a little smaller than the turtle
game's turtles. RESTART keeps the look; the next choice starts without it. With a weapon or a thing in hand an NES
turtle shows none (the thing it carries is above it still). `TMNT_NES=1,3` (seats) gives it in TMNT Arcade and the
tests.

An NES turtle also sounds as there (`src/system/mod_nes.c`): the NES game's swing as it attacks, its hurt as it is hit
or stunned, its fall as it is knocked flying or beaten, and, as its blow lands on an enemy, the NES game's sound of a
blow landing, or of an enemy beaten when it beats it (with the enemy's own sound, as ever), in place of the turtle
game's sounds and voices; eating sounds as ever. They are samples (`sounds.bin`, after the other game's mop: 25 to 29)
taken from the NES game's sound chip (`mod/tools/nes_apu.py`, a model of it enough to play one channel's writes back).
Its music plays all along, so each sound is found by what differs: the NES game's sound engine is asked for each
sound at its entry (803B, the sound's number in A: 03 the swing, 2B a blow landing, 2A an enemy beaten, 3B hurt, 3E
knocked down); from the save state the turtle stands while the Foot soldiers hit it every 54 frames, and in a run for
each sound the first of those requests is changed to it, while the same run with the turtle invincible (no request)
has the music alone. The channels whose writes differ (the noise channel for the swing, the first square and the
noise for the rest), and only while they do, are the sound's.

There is no disassembly of the NES game, so the pictures are taken from it as it plays (`mod/tools/nes_turtles.py`,
`nes_moves.lua`): FCEUX runs it with no display (Qt's offscreen platform), each turtle to its first stage, keeps a save state there, and
from it plays each move alone (standing, walking, an attack, the combo, the jump, the jump's attack, and 15 seconds
standing among the Foot soldiers for the blows), logging every frame's sprite table, sprite palettes, RAM and the
cartridge's (MMC3) bank switches with the cycle of each. Each frame's sprites are then drawn again from the ROM's
CHR with the banks in effect on their lines (the status bar's split switches them partway down the screen), the
turtle's being its palette's (0) and its weapon's (2) about it, less its shadow; its place is RAM 047E (across) and
046C (drawn; 04A2 its ground). The pictures and their animations go to `mod/build/nes_turtles` (not in the
repository), which `mod/build.sh` makes once when the ROM is in `tmnt-port/rom/tmnt2.nes` (or `NES_ROM`); the
converter (`build_simpsons.py`, `nes_turtle_block`) gives each turtle a copy of its set with them, in 624 cells of
the sprite bank's gaps, and their colours in rows 4 to 7 of the pictures' palette page.

**CPU players** (`src/system/mod_cpu.c`) are seats the game plays itself, each at a level from 1 (it does not help
much) to 8 (it does all the work). On the choice, a player who has not picked yet presses **down**: a CPU player comes
in on the first free seat, on a character no one has, at the level the last one was given. That player sets it up: left
and right its character, up and down its level, attack or START picks it, jump takes it away; START held on a turtle
picks it with the NES look (HOLD START FOR THE NES LOOK shows by turns as it is set up). Its tag under the character is
C and its level (C8), in its seat's colour, and NE by turns with it for the NES look. **Up** sets up again the last CPU
player picked. A CPU player's seat is still its controller's: START or attack there brings that player in, the CPU
player moved to the first free seat as it is (set up or not); only with every seat taken does the player take the CPU
player over. In a game, any controller's START drops its player in: on its own seat if free, else on the first free one
(beside one player and six CPU players, the eighth); only with all eight characters in the game does it take a CPU
player over, its own seat's first, its character as it stands, played on (in play) or brought in as a START brings a
player back. A CPU player taken over is not on the next choice. The game starts on START GAME once everyone in has
picked, a player among them, and the next choice starts with the same CPU players (`tmnt.ini`:
`cpu=seat:level:character,...`, with `:nes` after one with the NES look, and `cpu_level=`). The player who opened the
choice, not picked yet, takes them away with **jump**, the last first, and they stay away from the choices after; with
none left, jump goes back to the menu as ever. While there are some, JUMP REMOVES A CPU PLAYER (in that player's
colour) and UP CHANGES A CPU PLAYER show by turns. Not in RONIN or a LAN game.

In a game a CPU player makes its own controls each frame, from the game's memory, as a player's would come: it goes for
the nearest enemy on the screen within its level's reach (a low level only those near it or a player), comes to it a
blow's length off, faces it and strikes; it breaks free when held, and gets past what blocks its way (a step up or
down, then a jump over it). The levels run from level 1, which is nearly no help (slow to think and strike, standing
about, swinging at the air or from too far, never out of a blow's way), to level 8, which plays as a practised player
does:
- it sees an enemy's blow coming, up to 30 frames ahead, by stepping through the enemy's animation as the game will
  (its frames with a blow, and where that blow reaches, `src/engine/sprites.c`'s check_attacks): it gets out of its
  way, in depth or across, whichever is quicker (the other when a wall stops it that way), or strikes first when its
  own blow comes out sooner, or jumps over it when that clears it; a gunman or a thrower aiming along its line, it
  leaves that line;
- it keeps off a Foot soldier's line: a soldier starts an attack only within 4 pixels of its target's depth (its
  attack records), and a turtle's blow reaches 8, so it comes at one from 6 above or below and strikes from there
  (one on the screen: one waiting off it is let be; and the other way when a wall stops its step);
- it keeps its special attack (jump and attack together) for a stage's boss, a quarter of its blows there with no
  blow coming at it (the turtle game's bosses known by their life, Rocksteady's 12 bars to a Foot soldier's 3; the
  other game's by their kind), and now and then when enemies are close on both its sides; never with its health at
  3 bars or less. Levels 4 and 5 make one now and then, at anything; below 4, none;
- it jumps over a danger coming at it across the floor, jump kicks seldom and only with no blow coming (measured, the
  kicks cost more lives than they save), goes for food or the turtle game's pizza when hurt (never with its health
  full; food it has gone for 6 seconds and not got to, out of its reach as on top of Moe's Tavern's bar, it lets be
  15 seconds), takes the weapons lying about and uses them (the slingshot, and a thing or an animal carried, from
  afar, at the enemy's depth), and, as an extra character, teams up with a player's extra character standing still
  beside it: only two of the other game's characters, not the same one, team up, so a CPU turtle never goes to team
  up, nor an extra character to a turtle.

Levels between see less far ahead, think and strike slower, and take up these one by one. Alone, eight starts each,
on the turtles' first stage level 1 lasts 6,300 frames and scores 5.1, level 4 9,400 and 32.2, level 8 12,300 and
52.1 (it reaches Rocksteady and Bebop); on Springfield as Marge 4,000 and 5.8, 6,400 and 41.4, 8,400 and 44.9
(Marge plays as in her own game: slower moves than a turtle's and no blinking after a blow, and most of her runs end
at the wrestler; before, as Donatello's moves, 20,100 and 120.1 at level 8).
(In this game the special attack costs no health.)
Out of lives it comes back by itself three minutes later, with a credit's lives, while a player is in the game; its
box does not ask for START meanwhile. In SPLINTER WAY its coming back is a continue, as a START would be: three, and
then none.

**The title** chooses the game: on the menu's title, **left and right** switch between the turtle game's title and
the other game's, **THE SIMPSONS**, with its music, and so between the two games' stages. The other game's title is
its own attract's title screen (`mod/tools/simptitle.py`, from its ROM set: its sky, its two layers of clouds
sliding apart a quarter of a pixel a frame and its logo, as that game draws them; "© KONAMI 1991" under the menu in
its font), with its theme (that game's opening song, again each time it ends) in place of the menus' song. The
choice is OPTIONS > MOD > GAME's, kept in `tmnt.ini`; the Konami code's LEFT and RIGHT on the menu switch nothing.

**The Simpsons, as itself.** On the other game's title the menu has one line more: **ARCADE** plays **The Simpsons
itself**, cheviman's decompilation of it (the engine's submodule `games/simpsons-decomp`, built as it is) running its
own program as the arcade does, frame for frame (`mod/tests/check_simpsons.sh` compares it with that decompilation's
own runner on every frame of its scenarios); **CROSSOVER**, after it, is what ARCADE was there: the turtle game on the
other game's stages, with its characters and the turtles. The choice then offers the family alone, and each player's
pick is his place at that game's cabinet (Marge, Homer, Bart, Lisa: its four seats); the console brings each in as the
cabinet's coin and START do, and a player's START in the game brings him in at the first free seat, or back in when
his character is out (its continue); START of one who plays is the pause, its QUIT GAME back to the menu (RESTART:
its power-on, the same players). Its game over brings the menu back, the game held in its attract for the next one.
Its picture is shown whole (its 320 columns) and its sound in stereo, as it makes them. Its settings are its own:
OPTIONS > MOD > **SIMPSONS SETTINGS** opens its test mode, as its cabinet's switch does (the player who opened it at its
first seat; its own EXIT, or the pause's QUIT GAME, back to OPTIONS > MOD), and its EEPROM, which its test mode writes,
is kept beside `tmnt.ini` as `simpsons.eeprom`. CPU players, LAN, the cheats, WIDE and eight players are the turtle
game's and CROSSOVER's, not yet this one's (`console/simpsons.c`; `runtime/src/mod_simpsons_game.c` is the library's
side: its controls, its power-on, its EEPROM).

**The Simpsons, Japanese.** OPTIONS > MOD > **SIMPSONS VERSION** chooses which of its sets ARCADE plays: **WORLD**
(MAME's `simpsons`, 4 Players World) or **JAPAN** (MAME's `simpsons2pj`, 2 Players Japan), offered when the game is
built with that set's decompilation and has its assets (above, *Changing the engine*). The Japanese set is its own
program, its own decompilation's, in a library of its own beside the World set's (only the chosen one runs), and it
plays as its cabinet does: two seats, each player picking any of the four on its own **PLAYER SELECT** (the stick,
attack; its count of ten picks for a player who does not). So ARCADE goes to it at once, with no choice before it,
the player who chose it at its first seat; a second player's START brings them in at its second seat, where they pick
too. It takes no START on a stage's title card (the console presses it again until it does, one coin's credit
waiting meanwhile), and one who comes in during the story picks once the stage plays. With JAPAN chosen, its attract
is the one in TMNT's attract, and SIMPSONS SETTINGS opens its own test mode (its page 8 has NUMBER OF PLAYERS before
DIFFICULTY); its EEPROM is kept apart, `simpsons2pj.eeprom`. It is the same game as its decompilation's own runner on
every frame (`mod/tests/check_simpsons.sh`).

**The Japanese set's features in the World set.** OPTIONS > MOD > **JAPANESE FEATURES** brings into the World set what
the Japanese set does and the World set does not, a switch each (21) (ON or OFF, all OFF to begin with; ALL turns every one
on, or off when they all are; the page scrolls). They take the Japanese set's own data from its assets
(`assets/simpsons/game_japan`: its tables, its stages' rows, its animations, its palettes, its texts), so they are
offered where the game is built with that set (CHARACTER CHOICE, the console's own, needs nothing). They are kept in
`tmnt.ini` (`simpsons_japanese=scores,refill,...`), they take effect from the next game, and with SIMPSONS VERSION on
JAPAN the line says JAPAN SET: that set plays as it is. The World program's side of them is a fork of cheviman's
decompilation (`visions85/simpsons-decomp-mod`, branch `mod`; `src/game/japanese_features.c` and the `japanese_*.c` files,
each change beside the World code it replaces), which with every switch off is that decompilation exactly: its 25
scenarios the same on every frame (`mod/tests/check_simpsons.sh`). What each does:

- **SCORES**: each enemy and boss is worth its own points (1 to 200 by its record, the bosses 3 to 10; a knight's
  to the one who beat it), shown with two zeros after them on the gauges, the name entry and the ranking.
- **LIFE REFILL**: each stage's title card fills every player's life to a whole bar.
- **LIFE BONUS**: at the stages' ends, Dreamland's too, VITAL BONUS panels count each character's life left into its
  score, a point for every two, with the Japanese set's own sound for it (its sound program's effects 39 to 3C, which
  the World one does not have: their routines ported, their patches from that set's assets).
- **BONUS GAMES**: the bonus games show their timer and their big sign, and pay points by result and time, no life.
- **LIFE OVER FULL**: food past a full life fills a second bar and a third (up to 78), each in its colour.
- **FOOD BY BUTTON**: food is eaten with ATTACK over it, not by walking onto it.
- **FOOD VALUES**: each food its own life (10, 0C, 08 or 04, by its kind; the foods' first move's 08), where every food
  gives 0C in the World set.
- **PLAYER MOVES**: a player standing still is offered a team-up sooner (18 frames, not 20), a team that does not
  move hits nothing, a team lands as the Japanese set has it (a fall of FC bounces), a player who dies is out of the
  hits at once, and Lisa throws lower.
- **WEAPONS IN THE AIR**: the hammer and the mop swing in a jump, and a weapon's blow is the Japanese set's far knock
  (its hit of kind 15): the enemy is thrown twice as fast and high, past the screen's edge if it goes that far.
- **WEAPON DAMAGE**: weapons hit harder (0C for 08; the slingshot's shot 0C11 for 0411), their swing heard at its start.
- **HAT THROWERS**: a goon's thrown hat does not come back; it hits harder (4, not 2), and the goon throws again
  sooner.
- **ENEMIES**: the enemies' waits before they strike, by the number of players, the Japanese set's; the goons'
  behaviour and the knights' entrances its; a knight dropped while carried fights at once; the robot's reactions to
  a hit; HURRY UP's reach (30, not 24).
- **BOSSES**: no boss has less life (as is sometimes said of that set): their wind-ups lose their shield and they strike at once
  more often (the wrestler, Kabuki, the Burns robot); the Krusty balloon flies off after three hits, the Dreamland
  boss goes up at every fourth, Smithers' invulnerability is shorter, the bear and the football player are tougher;
  the Burns robot keeps its speed into a lunge, a held part's attack or its bombs, slows to a 16th as it aims a lob
  and stops as it breaks (the World robot slows to a quarter each time), and turns back near the screen's top; the
  wrestler gets faster with the rank, stage 3's boss attacks slowly less often, the Dreamland boss changes form
  sooner, and the screen shakes by 2 where the World set's shakes by 3.
- **ITEM BOXES**: things to break in the stages, 25 boxes (one in sight, in Dreamland; the others hidden in the
  scenery, many up in the air, where a jump's blow finds them: in a tree in Springfield, for one) and 3 stacks. A box
  gives the pickup its row names (a food, the broom, the hammer, the slingshot, a throwable, a bomb); a stack breaks
  into packages of fruit where it hides, which stay there until a blow brings them down: in Dreamland, behind the eyes
  of Krusty's moon, a blow at the eyes shows the fruit in them.
- **ATOMIC BOMBS**: four bombs and three of Smithers' lie in the stages, to pick up and throw: they go off where they
  land. Smithers' bombs, his own in his fight too, go off as the atomic one does and hit harder (0C). Some of the
  cemetery's tombstones leave one of his when broken.
- **STRONGBOX**: a boulder in the gorge (Springfield Butte) that one player works at with ATTACK, lifts, and that
  bursts with a food.
- **OBSTACLES**: a load whose carrier is knocked down (the woman in green's barrel) breaks open and leaves a food; one
  player lifts a heavy thing alone; food shaken out of the scenery lies twice as long; the bouncing prop has its
  shadow; the obstacles' heights the Japanese set's.
- **SMITHERS' FRUIT**: fruit scatters as Smithers is beaten.
- **CHARACTER CHOICE**: a player coming in during a game, or continuing, picks any character nobody plays, where the
  World set gives the first free seat: "2P < HOMER > 5" over the game, with the character's face from its panel,
  LEFT and RIGHT among the free ones, ATTACK or START to take one, and at the end of its count (the Japanese set's 5)
  the one shown.
- **ENDING CAST**: Santa's Little Helper, two cats and more join the family's reunion at the ending (seven figures
  more), the family a little closer together.
- **GAME ENDS**: after the ending the game is over, its scores into the ranking (the name entry), where the World game
  goes round again from the first story for the players still in.

Not brought: the attract's demos (recorded on the Japanese program, they would drift in the World one), PLAYER
SELECT's animated portraits (the choice shows the panels' faces), the time bonus's box, the test mode's pages (its two
seats' coin settings), the language (the Japanese set's texts are the same English), and a few lines of its screens'
places (`put_sprite`, `story_1_redraw`, `dream_wave_draw_lines`).

**In CROSSOVER too.** The same switches reach the turtle game on the other game's stages (`runtime/src/mod_japanese.c`;
none in a LAN game), taken at each stage's start. What they change there comes from the Japanese set's own program, made
from your ROM set as the mod is built: `mod/tools/simpjapan.py` runs the converter again for each feature on the World
program with the Japanese program's pieces of the same name over its own, and the bytes of `data.bin` that come out
other are that feature's patches, written in at a stage's start (`simpsons/japanese.bin`, with the pieces of that
program the turtle game's own code reads by name). With every switch off the crossover is as it was, frame for frame.
There:
- **ENEMIES**: the goons' behaviour and strike waits (in every block that has them), the ninjas' delays, the robot's
  reactions to a hit and its life, the knights' entrances, the umbrella goon falling faster, HURRY UP's reach a third
  more, an enemy's height speed stopped as it is hit.
- **HAT THROWERS**: the two kinds mixed: each hat thrower is the Japanese set's kind or the World set's by chance as it
  comes in. The Japanese kind's hat hits for 4 (not 2), flies on off the screen instead of coming back, and its
  thrower waits 16 frames after the throw, not 48.
- **BOSSES**: the wrestler (its tables; no shield as it winds up or guards; backing off whatever life it lost; its
  jump by the players), the Krusty balloon (its tables, boxes and hits; its clap from 80 away, unshielded), stage 3's
  boss, the bear (rarer boulders, its pauses, an unshielded swipe, its boulders at later ranks), the football player
  (its pauses, at once after 8 of its life), the Dreamland boss (its form sooner, knocked high every fourth hit, its
  ball's climb), Smithers (shorter invulnerability, a bomb a player on his runs), the Burns robot (its quick attacks,
  its speed kept into a lunge and its bombs, a 16th as it aims, stopped as it breaks, its lob every 480 frames, its
  first form turning 8 a frame, an unshielded swing, its turn back near the screen's top), and the screen's shake by 2.
- **SCORES**: each enemy gives the Japanese set's points for it (its setup's entry of that set's table: 1 to 200), the
  bosses theirs (3 to 200), past the turtle game's one point.
- **WEAPON DAMAGE**: a swing 12 of an enemy's 40 (not 8), a shot three times as hard, a weapon let fly twice as fast.
  **WEAPONS IN THE AIR**: a swing's blow is the far knock (thrown at 400, up at 500 or 700), the hammer heard as it
  starts.
- **FOOD VALUES**: the foods' life as the Japanese set gives it. **FOOD BY BUTTON**: food is taken with ATTACK (the
  CPU players press for it). **OBSTACLES**: food that jumps out lies 128 frames, not 64; the barrel the woman in green
  drops at Moe's breaks open and leaves its hot dog. **SMITHERS FRUIT**: apples and oranges jump out of Smithers through
  his defeat's blasts.
- **PLAYER MOVES**: a team-up offered after 24 frames, not 32; a team that does not move touches nothing; Marge and
  Homer bounce from a lower fall; Lisa throws lower.
- **BONUS GAMES**: no life for the winners; each point counted to its player's score, and the time left to the winner's.
- **ITEM BOXES**: the Japanese lists' hidden boxes (24 of them, kept with the rest of that set's things in
  `japanese.bin`), each where its list puts it when the camera comes to it, many up in the air: nothing is seen there
  until a player's blow lands on it (the engine's own test of a blow), then a puff, its sound, and what it holds thrown
  up out of it to lie: a food or a weapon, as that set's tables say. Its stacks are hidden too: Krustyland's and
  Dreamland's (behind the moon's eyes) give their two foods at the first blow (that set shows them first and drops
  them at a second); Butte's leaves its thing to throw, a rock of that set's own pictures. Dreamland's one visible box
  stands in that set's own picture (made by the converter from its program) and leaves its bomb when broken. Their
  colours are that set's rows as it has them on the screen with them (from its program, in the extra palette's page
  11's rows 8 to 10, which nothing else draws with).
- **ATOMIC BOMBS**: the Japanese lists' bombs (that set's own and Smithers') lie where they put them, as the power plant's
  bomb of Smithers' to pick up and throw (its pictures for both); and a cemetery barrel that set's table marks leaves
  one when broken. Things the lists put further back than the floor reaches lie at its edge.
- **STRONGBOX**: Butte's strongbox stands where that set's list puts it, in its own pictures; the players work at it
  with their blows (Homer's count twice, as that set's lift counts his presses), and at the eighth it bursts open and
  leaves its food: that set's own food 0B, which the World set has not, a heap of apples and oranges (its pictures
  made by the converter from that set's program), giving 16 of a life of 40 as that set's tables say.
- **LIFE OVER FULL**: food takes life past full on the other game's stages, to 120 (30 bars), and the panels' gauge is
  that set's: 95 steps in three bars, the second and third over the last in that set's colours for them (its fixed
  layer's palettes 1 and 2's pens 10 and 12, in two rows of the panels' own, so that the seats' rows and their
  portraits keep theirs). (The turtle game's own boxes still show 10 bars at most.)
- **LIFE BONUS**: at a stage's end (all but the forest's and the power plant's, as that set counts) VITAL BONUS over
  the stage in that game's font and each player's life left counted into its score, a point for every 2 of a life of
  40, with that set's sound for it (its effect 3B, its patches from its sound program, on the crossover's sound board).
- **ENDING CAST**: at the power plant's reunion the Japanese set's seven more run in from the left and stop among the
  family: Sherri and Terri, Nelson, Principal Skinner, Milhouse, Santa's Little Helper and Snowball II, from that
  set's table, in the colours of that set's scene there. Their pictures are made by the converter as the goons' are,
  into `japanese.bin`'s own block, their cells after all the others' (so that nothing of the World build's moves).
- Already the Japanese set's way there: LIFE REFILL, GAME ENDS, CHARACTER CHOICE (the crossover's own choice).

**The attract** is the chosen game's: with SIMPSONS chosen, the other game's whole attract plays in the turtles'
place, its own picture and sound (its opening with its theme, the family's profiles, its demo, its title, its best
players), in TMNT's attract (after the presentation, or after a while on the menu with nothing pressed) and in TMNT
Arcade's, where left and right switch between the two attracts as they play. It is that game itself: the Simpsons
decompilation, built into a library of its own (`runtime/src/mod_simpsons_game.c`, CMakeLists.txt's
`mod_simpsons_game`) and run beside this game from its own assets (made from its ROM set by its tools; `mod/build.sh`
copies them to `assets/simpsons/game`), a frame of it for each frame that shows it, held where it is while it does
not (`runtime/src/mod_attract.c`). The turtle game's attract goes on underneath, unseen and unheard: a coin, START or
a key are its, as ever.

**OPTIONS > MOD**:

- **GAME**: **TURTLES** (the turtle game's own stages) or **SIMPSONS**: where the games start. SIMPSONS plays the
  other game's stages from its first, Springfield, then Krustyland, the cemetery, Moe's Tavern, Springfield Butte,
  Dreamland, Channel 6 and the Nuclear Power Plant with that game's ending, after which the game is over (GAME OVER, the ranking's name entry for a score that makes it, and the title again). SIMPSONS is written in that game's own font, here and on TMNT Arcade's screen where
  the players choose, as each of its stages' titles is when it begins.
- **CROSS-GAME ENEMIES**: ON (the default) or OFF. One switch for both ways: the other game's enemies on the turtle
  game's stages (below, *The goons*) and the turtle game's Foot soldiers on the other game's stages.
- **COLORS**: IMPROVED (the default) or ORIGINAL. The characters the mod draws in the show's colours where that game's
  differ (Bart's red shirt, Smithers' brown hair and olive jacket, Grampa's pink sweater, lavender trousers and dark
  red slippers, Patty's and Selma's lavender hair and red and blue dresses, Moe, Barney, Skinner, Milhouse, Nelson,
  Sherri and Terri) are so everywhere they appear: as players, in the scenes and their pictures, the ending; ORIGINAL draws them in
  that game's own colours, exactly as its sprites have them (the converter keeps each recoloured cell as it was,
  `twins.bin`, and each recoloured row's colours; the scenes' pictures their colours, their files' `COR1`).
  `TMNT_COLORS=original` or `improved` forces it, for tests. (That game's own attract, which the mod runs as it is, keeps its
  colours.)
- **SIMPSONS SETTINGS**: the other game's own settings, its test mode (above, *The Simpsons, as itself*), of the
  set SIMPSONS VERSION chooses.
- **SIMPSONS VERSION**: **WORLD** (the default) or **JAPAN**: which of the other game's sets ARCADE plays on its title,
  its attract and its settings (above, *The Simpsons, Japanese*), kept in `tmnt.ini`; WORLD alone where the game is
  built without the Japanese set.
- **JAPANESE FEATURES**: the Japanese set's features the World set takes, a switch each (above, *The Japanese set's
  features in the World set*), kept in `tmnt.ini`.
- **HUD**: FULL (the default) or MINIMAL, the boxes while players 5 to 8 are about. In 4:3 they are always the
  compact row of eight (below, *Eight players*). In WIDE, FULL spreads the eight boxes in one row across the whole
  window, each with its character's icon beside its label (the turtle's head in its colours, as the game's box shows
  it, or the other game's character's icon), then the lives, the bar and the score: 48 pixels a box in 16:9 and
  20:9, and in 16:10, where eight of those do not fit, 40 with the label's number alone before the icon. MINIMAL
  keeps the compact row there too.

All four are kept in `tmnt.ini` (`mod_game=`, `cross_game_enemies=`, `colors=improved` or `original`, `mod_hud=full` or `minimal`). A LAN game (MULTIPLAYER) plays the host's, with
the four turtles. The environment still forces them, for tests: `TMNT_STAGE=1` to `9` (a later stage of the other game's to
start on: 2 Krustyland, 3 the cemetery's forest, 4 its cemetery part, 5 Moe's Tavern, 6 Springfield Butte, 7 Dreamland,
8 Channel 6, 9 the Nuclear Power Plant), `TMNT_GOONS=1` or `0`,
`TMNT_NO_FOOT=1`.

**OPTIONS > CHEATS** (`console/menu.c`'s cheats page, `console/console.c`'s `cheats_frame`,
`runtime/src/mod_cheats.c`), each OFF (the default) or ON, in any game of TMNT's (ARCADE, SPLINTER WAY, on both
games' stages) and for every seat in play, all eight:

- **LIVES INFINITE**: a player's lives are 5 again whenever they are fewer.
- **HEALTH INFINITE**: a player's health is full again before every frame. Blows still knock players about as ever,
  but none takes health, so none knocks one out.
- **ONE-HIT KILLS**: a player's blow that lands takes all the life the game counts for the enemy it lands on: the
  Foot soldiers, the turtle game's bosses and the other game's goons go at one blow (things thrown at enemies take
  what they take). So do the other game's bosses, which keep their own count of their life (`src/objects/mod_goon.c`'s
  `blow_takes`): one blow each, and one a form or a phase for those that have them, as at the end of their life
  (Smithers' three phases, Mr. Burns' robot's five forms, Dreamland's boss's four). For tests, `TMNT_CHEATS=one_hit`
  turns it on in TMNT Arcade too.

The first two are the Konami code's level select's LIVES and HEALTH INFINITE, which work only in its own games. None of
them works in a LAN game (MULTIPLAYER), whose devices must all play the same game. They are kept in `tmnt.ini`
(`cheats=lives,health,one_hit,`, the ones that are on), and the headless console's state ends with them (`cheats lives
health one-hit`, or `cheats none`).

**Eight players' controls.** Players 1 to 4 have the keys the port gives them; players 5 to 8 have none, only their
game controllers (the eight in the order they are plugged). OPTIONS > CONTROLS goes through all eight players
(left and right) for their keys and buttons.

**WIDE** (OPTIONS > VIDEO): the other game's stages are drawn as wide as the screen, from their own maps, as far as
each map and the stage's camera go (black past their ends, and the board's 320 columns for the cliff scene's
pictures; the bonus stages' pictures with sides of their own, below); its enemies, the Foot soldiers and the goons come in and go off past the wider screen's sides, and its
things on the map (its props, Krustyland's things) are put in earlier by the side's width, so
none of them shows up from nothing. The boxes stay in the middle as the port's do; with eight players, one row across
the window with the characters' icons, unless OPTIONS > MOD > HUD is MINIMAL.

**The other game's music.** Its stages play its own songs on its sound board (each stage's, the bosses', the
closing and cliff scenes', the robot's), and around them: in TMNT, the choice of characters plays The Simpsons' theme
(its attract's song) when OPTIONS > MOD > GAME is SIMPSONS, until the stage's tune; on its stages, in TMNT and
TMNT Arcade, the continue's countdown plays its continue tune, GAME OVER its game over, and the ranking's name entry
its name entry. A continue taken gives the tune before it back (the stage's, or its boss's), and the stage goes on as
it was. While one of its tunes plays, the turtle game's own music is quiet. `TMNT_GOONS_NO_TUNE=1` leaves them all out.
For tests, `TMNT_SOUND_LOG=1` writes the commands sent to its sound board (and the voices) to the terminal, and
`TMNT_MOD_VOICES=FILE` writes what the mod adds to the sound into FILE (16 bits, the game's mix rate, 55930 Hz).

## Playing TMNT Arcade

Insert a coin (keys 5 to 8, one a player; players 5 to 8 their game controllers' Back). While a player has a credit
and is not in play, left and right go through the eight characters; the name shows under the player's box, with the
character's picture and icon. Each character is had by one player at a time: a choice steps past the ones the others
have. Attack (Z) or jump (X) brings the character in. A player who joins later picks the same way. Up and down
choose the game there (GAME TURTLES or SIMPSONS). CPU players are set with `TMNT_CPU=seat:level,...` (seats 1 to 8;
`TMNT_CPU=2:8,3:1`): they come in as soon as a player is in the game (`TMNT_CPU_COOL=` frames shortens their three
minutes out, `TMNT_CPU_LOG=1` logs them, for tests). The cross-game enemies are as they were before TMNT had the switch: the Foot soldiers on the
other game's stages, and the goons on the turtle game's with `TMNT_GOONS=1`.

## The characters

The extra characters play as in their own game (`src/objects/mod_moves.c`, from that game's player code: its
`players/states.c`, `reactions.c`, `motion.c` and `objects/collisions.c`). A character still runs a turtle's object
(Lisa Leonardo's, Bart Michelangelo's, Marge Donatello's, Homer Raphael's), but what it does and shows is its own,
each animation as that game shows it: every frame for its own time there, one tick more than the number its data
gives (that game counts a frame's time down from the tick after it comes), going round or ending as there
(`mod/tools/build_simpsons.py`, own_moves_block):

- **Standing, walking** at 2 pixels a frame every way, and after 159 frames standing still its animation of standing
  about, with its line.
- **Its attack.** A press looks round it for a frame, 32 to each side and 16 deep: with an enemy there it turns to it
  and makes its combo's next move (the swing, the second swing, the third move, three times over, then the last
  move; the count goes on from one press to the next), else the plain swing, twice, and the second swing the third
  time or with left or right held. After the move it faces as it did. A press during a move is lost, as there; no
  attack behind, no enemy thrown. The swing and the second swing creep along by the stick at an eighth of the walk.
  Four quick presses of the stick make the third move at once (every eighth time the last), a blow that knocks down.
  A blow's box is that game's, on the frames its animation marks as its hits only.
- **Its jump**: up at 7.5 a frame, slowing by 0.25 a frame, by 0.75 once jump is let go after its fourth frame (held,
  116 high and 60 frames in the air; a press alone, 60 high and 34); steered by the stick at 2 a frame, going on
  across as it was with no left or right held; no somersault, no kick off a wall. Attack in the jump (from 24 up
  while it rises): the plain swing's in the air (the same count as on the floor), from 64 up a dive, falling, 4 a
  frame forward and knocking down, lower a hop, 2 forward; its blow strikes on one frame in eight while it is 30 or
  more over its floor, until one lands. Jump and attack together: the jump kick, up at 6 a frame, slowing by
  0.375 a frame (45 high, 32 frames in the air), 0.75 a frame across by the stick, striking in the one frame its
  rise passes 2.25 a frame, a blow that sends flying. Its blows in the air rise and fall by that game's speeds alone
  (the turtle game pulls its own down 4 a frame more).
- **Its box**, for its blows and for the blows on it alike, as there: 14 to each side, 6 deep and 48 high from its
  feet; 16 by 8 after standing still for 32 frames; on a frame its blow strikes, the blow's box.
- **Hit**, it reacts as there to the kind of blow it is: the other game's enemies' their own kind (their hit boxes'
  records, `src/objects/mod_goon.c`'s mod_enemy_kind), the turtle game's by the nearest kind there to the turtle's
  reaction (a flinch an ordinary blow, a knock down a knockdown, knocked back knocked away, knocked flying a heavy
  blow, frozen or blasted dazed, shocked shocked). An ordinary blow makes it reel, or from behind now and then fall
  on its back, and the third knocks it down; from above, on its back, the third squashing it; in the air it is
  knocked up. A heavy blow knocks it away or bounces it off; it is knocked flying along the floor and lies a moment,
  knocked up to land on its feet or not, squashed, flung against the back to stick there and slide down, dazed or
  shocked for a second; then it gets up its own way. No blow reaches it while it reacts, and it does not blink after.
  With no life left, the blow knocks it away, and as it lies it is beaten: its defeat for 120 frames (on its last
  life that game's game over pose), blinking, then gone, and the game takes the player out as it does a turtle. How
  much life a blow takes is the stage's (*Blows and life go by the stage*, below). The turtle game's holds, its
  manhole, Shredder's ray and its pizza stay the turtle's reactions, with the character's pictures.

They have their own voices when they attack, are hurt, are dazed or shocked, are knocked flying, are defeated, eat
a pizza and stand about. Bart wears the show's
red shirt, not that game's light blue one, in play and in Krustyland's cliff scene, from a palette row of his own
(the four share one there, and its shirt's pen is in Marge's and Lisa's costumes too). `TMNT_MOVES_LOG=1` writes
each reaction, jump and attack's choice to the terminal.

The attract mode shows the extra characters too: their profiles after the turtles' (Maggie's among them), their
pictures behind the best ten players, and their heads on the title screen.

### Team-ups

Two of the extra characters **team up**, as in their own game (its players' team moves; `src/system/mod_team.c`):
both standing still on the floor for half a second, holding nothing, touching each other. The pair hugs and one of
them says their line; one sprite shows the two of them (the other player is hidden, out of the blows' reach, and
kept where the pair is). A jump of either undoes it; either's attack or stick starts it, for 480 frames (8 seconds),
and then the two part where they stand:

- **Marge and Homer** roll together, **Bart and Lisa** run hand in hand: whoever moves first steers, the other adds
  blows; every 16 frames they strike whatever they touch, and an attack is a blow that sends flying (Bart and Lisa
  call out every third one).
- **Marge with Bart or Lisa**: Marge carries the kid, harmless; an attack (or the time running out) is her swing of
  the kid, then her throw: the kid flies straight across the screen and back, three times, striking what it meets,
  and drops; the team is over.
- **Homer with Bart or Lisa**: the kid rides on his shoulders; an attack is the kid's strike, or a dive in a jump,
  and they go on.

Either's jump is the pair's (Marge and Homer bounce on a hard landing); a blow that hurts the pair parts them, the
other hurt the same way and losing as much life; the stage's end parts them too. Their pictures are their game's
team animations (`mod/tools/build_simpsons.py`, team_block; `mapping.py`, TEAM_ANIMATIONS), Bart in the show's
colours in his. Two of the original's slips are put right: the pair's reach by the move it makes, and Homer's kid's
strike as strong as the team's other blows. As they team up the pair's speech balloon shows over them 80 frames, the
line of the one who says it; on that game's first stage, for Marge and Homer or Bart and Lisa, its hint instead,
in its place at the pair's first press, blinking, 256 frames. `TMNT_NO_TEAM=1` leaves the
team-ups out, for tests whose players stand about.

### Eight players

Up to eight play at once, each a character of its own. Players 1 to 4 are the cabinet's; players 5 to 8 have
coins and controls of their own (the eight game controllers in the order they are plugged, Back the coin; in a
control script `coin5` to `coin8` and `left5` ... `jump8`). The turtle game has places for four players only: players
5 to 8 have theirs in a second bank of work RAM the mod adds above the board's, 4000 higher (their objects, their
records, their controls and the bits of them), and the game's own routines run for them there where they go
through a player's (`src/system/mod_seats.c`; the turtles' frame, the blows both ways, the enemies' choice of whom
to go after, joining, lives, the area's start).

While players 5 to 8 are about (from when one has lives, on the screen where the players choose too, until the
game is over), the boxes at the top are one compact row of eight (in TMNT's WIDE, unless its HUD is MINIMAL, a row
across the wider window with the characters' icons instead), 40 pixels each across the screen, in place of
the four, all in the turtle game's style whatever the character (`src/system/mod_select.c`,
`compact_boxes`; `runtime/src/video.c`, `draw_compact_seat`): the label (1UP to 8UP; the number of 5 to 8 drawn as
the label's own 1 to 4 are: `label_digit`), under it the lives' digit and the bar of 10, then the score, made of
the pieces of the seat's own box, which the game goes on drawing where it was, out of sight (players 5 to 8's in
a second row 6 rows lower, by its own routines). Players 5 to 8's label and bar are in colours of their own, those
of their markers: lime, white, mint and pink, the bar's gradient from the colour to pale (`update_seat_colours`), so
that none of the eight is like another. A seat out of play shows a word, in its colours, where the lives and the
bar go: COIN or PLAY blinking, GAME OVER, or CONT and the continue's count. With up to four players the
boxes are the game's own, as ever.

When players 5 to 8 come in, a 5UP to 8UP marker blinks over each as the four's 1UP to 4UP do: the converter
makes them from the 1UP marker in your ROM set with its number redrawn (`build_simpsons.py`, `player_markers`),
each with a colour of its own for its number (lime, white, mint and pink), so that none of the eight markers
repeats another's (`runtime/src/video.c`, `update_marker_colours`). They start the area beside the four.

The screen where the players choose their characters (the coin's screen) has, while players 5 to 8 are about,
eight pictures instead of four: each seat with lives has its character's picture at half its size, one under each
box of the compact row, the turtles' pictures and the other game's portraits alike (the board's sprite chip cannot
make a sprite smaller; the mod's zoom does it, `runtime/src/video.c`, `draw_zoomed`). Under them are the names of
those who choose, short (LEO, MIKE, DON, RAPH, LISA, BART, MARGE, HOMER), every other seat's a row lower, then the
stage's choice (`src/system/mod_select.c`, `eight_layout`). A coin of players 5 to 8's alone brings the coin's
screen up, as one of the four's does.

With more than four players, the other game's stages grow harder with each of players 5 to 8, as they do with the
first four: the spawn level goes on rising (to 7, so the records the list keeps for bigger games come in), one more
enemy is allowed about for each, the locks, the waves and the teacup ride each wait for one more enemy fewer
before they let the screen go on, one more teacup goon may be out at once, the wrestler and the Krusty balloon have 16 more life, and the
goons' rank (their speed and their readiness to strike) goes on rising by its step for a player, 3, to 25 with
eight. On the turtle stages one more of the other game's enemies comes a player, with the same rank. Where a table
of that game's has only four players' entries (a goon's waits before its blows), past four it is as for four. The
turtle game's own enemies come as they always do (its spawns go by its difficulty, not its players). On the
skateboard ride players 5 to 8 ride boards as the four do, whoever they play, each on the board of its seat among
the four's (5 on player 1's colour, 6 on 2's...). Bart rides his own skateboard there, in any seat; Marge, Homer and
Lisa stand in the middle of their boards, as the turtles do.

On the other game's stages the turtle game's Foot soldiers come too, beside that stage's own enemies, as the other
game's come on the turtle game's: in turn bare-handed, with a sword, a hammer, knives, a spear, an axe, a gun, a
boomerang and stars, one each 192 pixels the screen moves on or after 8 seconds while it is held, three in four from
the side it moves toward and the rest from behind, at a player's depth; none while as many are about as the players
allow (2 for one or two, then one a player), none from the boss's part on, and those about are gone when the stage
is won. The power plant, all scenes and its two bosses, has them while Smithers fights and while Mr. Burns' robot
does, and none in its scenes: those about go when a fight is over. There a Foot soldier is as hard to beat as a
plain goon there: two ordinary blows. OPTIONS > MOD > CROSS-GAME ENEMIES OFF (or `TMNT_NO_FOOT=1`) leaves them out.
Every stage of both games has the other game's enemies (`mod/tests/check_cross.sh`).

**Blows and life go by the stage.** On the other game's stages every player's blow takes what that game's blow
for the move takes, whoever makes it: the combo's blows and the attacks from a jump 4 of an enemy's life there,
the jump kick 12 (an extra character's swung weapon 8). A turtle's blows there are the same as an extra
character's bare-handed ones. On the turtle game's stages every player's blow takes what a turtle's takes (the
turtle game's own damage, by the move), the extra characters' too: a swung weapon is no harder there. And there
the other game's enemies have as much life as the turtle game's own: a plain goon has a Foot soldier's (3 bars
and 6 of health, three ordinary blows; a jump kick beats it, a blow from behind takes its bars), and the others
half as much again of their life in that game as now (a fat goon five ordinary blows, a man in a suit's helmet
18 of a turtle's 4s, the robot half as much again). On the skateboard ride every one has as much as that ride's own
Foot soldiers on their rocket skateboards: 3 bars and 6 of health, three ordinary blows (a man in a suit's helmet
two, and the one that beats him).

**Their blows on the players go by the stage too.** On the other game's stages a player's 10 bars are that game's
life of 40, a bar each 4 of it, and that game's enemies take of it what they take there, on every hit (their hit
boxes' damage, `src/objects/mod_goon.c`, `mod_enemy_blow`): a goon's strike 4, its jump attack and its strike on the
run 8; the umbrella's push 8 and its other blows 4; the shovel 4; the fat goons 8, their heavy strike after a
wind-up 12; the mallet 12; the zombie's swipe 8 and its leap 12; the lumberjack 8; the gorilla's punch 4 and its
leap 12; the rabbit 8; the ninjas' slash and hop 4, their low strike and dive 8; the robot 8; the donut's roll 8;
the men in suits, the clown, the hose's puff and the ghost 4; the bomb 12, the ninja's star 4, the devil's bolt
and the saxophone's note 8, and the hat a goon throws 2 (a bar every other hit). The stages' things that strike
(doors, the ice-cream cart, boulders...) take what they take there on every hit as well, and the bosses their own
tables' blows, the wrestler's among them. Played side by side with that game on its own scripts, a player loses about
as much life a hit as there, and is knocked out about as often. (Before, those enemies took a Foot soldier's blow,
two bars every third hit: half or less of that game's.) The turtle game's own Foot soldiers there keep theirs. The
bars come off as the blow lands, and the blow counts once toward the turtle game's three that knock a turtle down,
as a Foot soldier's does: a turtle flinches at the first two of a goon's ordinary blows and goes down at the third,
as a player there does (the things' and the doors' knock down every other one, as before); an extra character
reacts as in its own game (*The characters*).

At an area's end, players 5 to 8 go out with the four, as the game takes its four out (`src/scenes/area_exits.c`,
each of its loops over the four's turtles going on to theirs, `next_seat_object`): they walk to the spot and
vanish, jump into the manhole, leap out of the sewer, board the van, gather and ride off, and so on, each where the
player of the four of its column goes, and the exit goes on when all eight are done. The exit waits, as for the
four, until none of them is knocked out. In the story's pictures between the areas (the kidnap, the van's crash)
the turtle of a column is there when either of its two players plays; April's thanks go, as ever, to the best of
the four. Between the areas, when the game's boxes are off the screen, so is the compact row.

### The players' boxes

Each player's box at the top of the screen goes with its character, not the stage: a turtle has the turtle game's
box, and one of the other game's characters that game's own panel, side by side in the same game, on every stage.
The panel is that game's, converted from your ROM set (`hud.bin`, `mod/tools/simphud.py`), and shows what the
turtle game knows of that player as that game shows it: the character's portrait, the score, the life gauge (4 cells of 8 steps; a turtle game's bar is 4 of that game's 40 life),
which goes down or up toward the life a step every 3 frames as there, the lives in big digits; out of play, PRESS START
when the seat has bought lives, else INSERT COIN; GAME OVER for a while once its lives run out, and, while the
turtle game's continue counts down (when nobody plays), CONTINUE and the count in big digits, then GAME OVER. The
words in a panel flash white and pink as there, a round of 40 frames. On the ranking after a game (the name entry) every player has
the turtle game's box, with the score and the place over the picture, as the game draws them there; the other game's
characters' pictures are their portraits.

The other game's stages write their text in that game's own font, converted with its panels (`hud.bin`: its
printer's tiles for 0 to 9, A to Z, the space and the apostrophe): each stage's title as it begins, STAGE 1 DOWNTOWN
SPRINGFIELD to STAGE 4 MOE'S TAVERN. Without that data the turtle game's letters stand in.

When players 5 to 8 played in the game, the ranking is all eight's (`src/system/mod_ranking.c`; the game's own is the
cabinet's four): every player's score goes into the table with the game's rules (above every score no higher, the
places of those already in it moving down), and the screen has eight columns of 40 pixels, each with the player's
label (1P to 8P, players 5 to 8 in their markers' colours), place, score, character's picture at half its size and,
for the top ten, initials. Every one of the top ten types his own at once with his own controls, as the game's name
entry has them (left and right a letter, a button the next), then BEST 10 PLAYERS as ever.

### Springfield, a stage of the other game's (a first step)

In TMNT, left and right on the menu's title (or OPTIONS > MOD > GAME) choose the game; in TMNT Arcade, left and
right on any player's stick while its attract plays (and nobody has a credit), or up and down on the screen where
the players choose their characters: **TURTLES**, the turtle game's own stages as they are, or **SIMPSONS**, the other game's. Nothing of
the turtle game's is taken away: with SIMPSONS, Springfield, its downtown, is played first, then Krustyland, the
cemetery, Moe's Tavern, Springfield Butte, Dreamland, Channel 6 and the Nuclear Power Plant, and after that game's
ending the game is over (before, the turtle game's stages followed). `TMNT_STAGE=1` to `9` starts on one of the other game's stages, for tests.

Both are played on that game's own stage engine (below). What is that game's in Springfield: its backdrop, both
layers, laid out as its program lays them and drawn with its own colours (`mod/tools/build_stage.py`, which the
converter runs with the rest, writes it into `stage.bin`); its enemies of that stage, from its program's own list,
each coming in on its side of the screen, at its depth, its own way (walking in, running in for its frames, or out
of a doorway: the arcade's, the pet shop's, the fire station's, behind the shop's front until it is on the
pavement); none of the turtle game's burning building's things (its Foot soldiers come beside them, as on the
other game's stages that follow); its tune, on its sound
board; its floor, from that game's floor map, with two raised strips at its back.

Its things that are only seen are there too, where its list has them: the shops' doors and the fence's gates
(gone when they open), the fire station's shutter, the lamp posts, the tree, the clouds, the
parked police car, and those who stand about (a woman in an apron, a boy, a man with a broom, a schoolboy, a girl
with a burger, a pig in a window). Two of its things to throw lie where it has them, and its bluebird comes. The
two men in hats, a tall one and a short one (that game's police car object, its gangsters' looks), walk in from the
screen's right once it is at 672, stand taunting 128 frames and walk off to the right; a blow makes them flinch and
walk off at once. Krustyland's pair do the same, where their stop starts its teacup ride. Its
title shows in place of the turtle game's, and the screen scrolls as far as that game's does, to the bridge.

It starts and ends as that game's stage. It starts with **its opening** (that game's `stage_1_events`, its story
scripts 38 to 3E; `src/objects/mod_goon.c`'s `springfield_opening`), 161 frames before its play, the screen still:
the whole family stands outside the jewellers, startled, Homer sitting dazed where Smithers knocked him down;
Smithers stands with Maggie, a man in a suit at each side of him, and Grampa, Patty and Selma stand about. Patty and
Selma walk off; one of the players calls "MAGGIE!" (the line over them, their voice), Homer falls flat, the family
stands, Smithers runs off to the right with Maggie, the men after him, those of the family nobody plays walk off to
the left, and Grampa goes. Then the players have their characters where the family stood (a turtle in the place of
the family member of its seat). The players, their markers and the turtle game's coming in are out of sight
meanwhile, and the stage's enemies, the Foot soldiers and the HURRY UP wait for its end. Its looks are its own
block's (the mod's type 112, their shadows as this game's; Grampa, Patty and Selma in the show's colours, as in the
ending: his pink sweater, lavender trousers and dark red slippers, their lavender hair, Patty's red dress and Selma's
blue one with her pink necklace and earrings) and those of Channel 6's closing scenes and the power plant's.
`TMNT_NO_OPENING=1` leaves it out (the checks whose Springfield scripts are timed from the stage's start use it). After its boss the players stop
and its closing scene plays (Smithers gets away with Maggie in the Krusty balloon, which rises up the screen to
its tune) before the next stage follows. Its boss, the wrestler, comes when the screen is at the bridge, with his tune, as there: down from above in
his suit under a lighting rig, which stays hanging; his suit torn off, he drops, gets up and taunts. He walks at a
player and in reach punches, guards (out of reach of the blows, striking back), or jumps at the player and lands
with a blow all round him; he flinches when hit, and every fifth hit or a blow that sends flying knocks him down.
His life and his blows are that game's (every player's blow takes what that game's for its move does: see
"Blows and life go by the stage"). Knocked down with too little life left for the players in the game, he is beaten: his tune, the
rig goes up, he blinks out, and the stage is over once the players are ready. The backdrop shakes as he lands.
His colours and the arena's are that game's palette effects, run as its palette jobs (converted into stage.bin):
the arena's lights go down as he drops in and come up again as he lands and as he is beaten, he sparkles posing,
flashes red when hit, and as his life goes by fifths he flickers pale, pulses red and at the last flashes red.
(That game shows no gauge for him.)
Its doors are that game's: the arcade's saloon doors rattle and swing shut, its enemies burst through, and they
swing behind them, 16 frames an enemy, and settle shut; the shop's door swings open, lets its goons out and shuts
again; the fire station's gates break. The woman in the apron walks in and wanders about in front of her
restaurant; hit its door and she runs over and it swings open as she steps into the doorway. The boy in sunglasses
runs in, turns away off the pavement, stops, and walks and dashes off to the left; the two bystanders are startled
when the police car stops and run off; the pig poses in the pet shop's window. The tree's three bluebirds fly in as
it comes on the screen (the third swooping from the front, four times its size), perch on it, look about, and fly
off when hit or once the tree has scrolled by. The girl with the burger walks in, the tree drops an apple each time
it is hit, one for each player (up to eight) and the girl drops her burger, all four of its things to throw lie where it has them (a sign, a round
street sign, a flower pot, a bowling ball), and the parked police car is solid as there: its shape is in the
stage's floor as that game writes it (its hood and trunk 24 high, its roof 40), so it stops whoever walks into it,
and one who jumps onto it stands on it. The lamp posts and the tree are solid too, as there: each walls off three
cells of the floor where it stands (that game's `scenery_block_floor`; the trees that drop food on Krustyland,
Springfield Butte and Channel 6 the same). The fire station's shutter rolls up when the screen reaches it, with its
sound, behind the building's front, and the fire engine is behind it. The clouds over the bridge drift left, each at
its own speed, and come round again from the screen's right, as there (that game's looping scenery). The turtle game's
HURRY arrow does not show there; that game's own HURRY UP comes (the stage engine, below). The doors that swing out strike as there, with their boxes' reach: the shop's
knocks down whoever is in front of it as it opens, and the restaurant's hits on every swing and knocks down on
every other (it can be hit, and strikes, from right in front of it, between the raised strips). A leaf drifts off
the tree as a bird lands on it or leaves it. The boy walks off the pavement until he is off its raised strip, as
there. The wrestler's body is that game's size (32 a side, 96 high: the turtle game's box 192).

### Krustyland, the other game's second stage (a first step)

It is played the same way as Springfield, on that game's stage engine, from its own file (`stage2.bin`, which
`mod/tools/build_stage.py` writes with Springfield's):

- **Its backdrop:** that game's two layers of the amusement park, laid out as its program lays them, with its own
  colours: the gate and the train, the ticket booths, the pond, the cages, the show hall and the Krusty head, and
  the boardwalk past it.
- **Its floor:** that game's floor map, from its blocks' floor patterns. Its band is 128 pixels deep, two rows
  deeper than Springfield's; the gate's corner and the Krusty head's jaws are walls, and so is the train's raised
  base (see the engine below).
- **Its enemies:** that stage's, from its program's own list, with its locks of the scroll. Each comes as one of
  the mod's goons with its way in: the plain goon, the ones with a hat, an umbrella, a shovel and bombs, the fat
  goons, the clown on a ball and the man with a mallet; walking or running in, down under a balloon, the umbrella's
  float, the shovel's charge, or a fat goon carrying in a thing to throw. Its last event, before the boss, holds
  the screen and sends in its waves: three goons under balloons (the third with three players or more), and the
  screen moves on once they are down.
- **Its tune and its title:** that game's tune for the stage, and STAGE 2, KRUSTYLAND.
- **Its teacup ride:** that game's, on the big pond-red ring of its backdrop. Once fewer than two enemies are about
  (the screen held meanwhile) three arms of the ride, not seen, swing six teacup goons round it, each a fat goon in a
  teacup, sitting in their cups. The police car (Lou and Eddie, where it stops, as in Springfield) stops, and 64
  frames later the cups spin; then each goon leaps off its cup when its arm comes round to the front, down onto
  the floor, striking as it lands (a goon's second only once its first has landed, and no more out at once than
  the players allow: 2, 3, 4, 5). Landed, it sits a moment and fights: it comes level with its player in depth,
  keeping its distance, spins and charges across at it, striking as it goes, until a side of the screen turns it
  back with a hop. Hit, it is knocked up and away; beaten, its man tumbles out of the cup, lies a moment and is
  gone. While the ride is on the screen's left the screen is held; once every goon is beaten it sends in a last
  goon, and the screen moves on. Its sounds are that game's.
- **Its boss, the Krusty balloon:** that game's (its `bosses/krusty_balloon.c`), with its tables, sounds and
  colours. Once the screen stops at the boardwalk it rises from behind the fence to the boss's tune as the sky
  turns to evening, comes forward growing, goes back shrinking, drops onto the floor with a thud and bounces up to
  float 32 above it. It chases a player at a pixel a frame, keeping 64 to its own side of them, and close enough it
  claps, both its hands striking at once (at once by chance, or when it has lost 12 of its life since, else after
  half a second). Hit, it squashes and stretches; every fifth hit it flies up and drops onto the nearest player,
  and now and then instead flies to the back, grows, and throws eleven little balloons that sway, burst open and
  drop what they held (a player struck by it is hurt; a blow pops a balloon). Its colours flash when it is hit and
  pulse, then flicker, as its life goes. Its life is 160 (16 more a player past four); the hit that leaves it at
  64, 32, 16 or 0 or under (for 1 to 4 players) sends it up beaten: it swells to twice its size at the screen's
  middle, the players stop where they are, and once they all stand still it falls, and the stage is over. Its
  arena, as there, stops a move that would take it out (76F to 8E0 across); a flight up when it is knocked can come
  down a little out of it at the screen's side, where that stop held it for good, out of the players' reach, so
  here a move back in goes on.

- **Its things,** that game's, where its list has them and doing what they do there:
  - at the entrance two little heads and the toy train's smoke; newspaper boxes, a ball and a soda can to pick up
    and throw; a dog and a quieter one that run through and stand now and then (pick one up and throw it), and the
    rabbit that stands by the path until a blow sends it running
  - the drink stall: touch or hit it and the man hands a drink out, a thing to throw, three times (once each is
    taken); the man eating at his stand: walk into his food (not striking) and eat it
  - Milhouse walks in with a hammer, stands a while and walks off: an extra character with nothing in hand that
    touches him and presses attack takes it. The girl with a hot dog (with three players or more, two) walks in,
    stands and walks off; walk into her food to eat it
  - the orange tree: each blow shakes it and an orange jumps out, one for each player (up to eight); after that a
    rabbit pops out of it with a sign, "all gone, beat it!"
  - the Krusty ice-cream cart: stand on it; once a player is in front of it and to its left it charges down the
    screen and off it, striking players and enemies, and one or two goons with hats rise from behind it to fight
  - the gorilla in its cage calls out as the screen comes to it; touch or hit it and it swipes through the bars
  - the bear's cage: at 1056 the bear wakes, roars and comes forward; its bars fly off and crash down, squashing who
    is under them, and the bear runs off to the right, bouncing away whoever it touches
  - the Show Hall's three shutters roll up now and then from 1248, by that game's timetable, each letting out a
    one-eared rabbit (by the players: two to five in all) that stands in the doorway, then steps out to fight
  - at the back a man crawls by, and later a bluebird swoops past

- **Its end,** as that game's: the beaten balloon lands, the stage breaks open into a pit where it fell (that game's
  map of it broken, over the backdrop), and its closing scene plays: Smithers leaps up out of it with Maggie, opens
  his umbrella and drops in, dust rises, broken planks and bits fly up and fall, and the players hop after him and
  drop in too. Then its cliff scene, full screen, to its tune and without the panels: the stage on its rock at the
  cliff's top, and Smithers dropping off it, then each player's family member in turn (Marge, Homer, Bart and Lisa
  by the seat, or the extra character the player is), screaming and falling into the distance; then the cliff's
  face scrolling up past the family, and all of it growing dark. Attack or jump skips it after its first four
  seconds. Then the turtle game's stages follow. Smithers is in the show's colours in both, not that game's (brown
  hair, not blue; an olive jacket, not white; teal trousers, not grey; a white shirt, not pink; a purple bow tie,
  not red; black shoes and white socks), from a palette row of his own, so that Lisa and Maggie, who share his row
  there, keep theirs.

### The cemetery, the other game's third stage

That game's third stage, the Springfield Discount Cemetery, is two parts: a forest, then the cemetery itself. **The
forest is in** (`stage3.bin`; that game's step 6, its map scene 86, whose maps and blocks are scene 85's): its
backdrop, both layers, in its own colours; its enemies from its list, on its own engine as the other stages: the
goons (plain, with a hat that never throws it, with an umbrella walking in, running in or floating down, with bombs
throwing one as they run in, the striker, the one that keeps away), the zombies, which come up out of the ground
where its list has them, the one that takes hold of a player, and the ghost on a rope; its seven locks while more
than two enemies are about, its four waves of zombies, its last lock until none are; the turtle game's Foot soldiers
beside them; its tune (that game's song 84) and its title, STAGE 3, DISCOUNT CEMETERY. Its things are its own
(`src/objects/mod_goon.c`, the forest's things, on that game's object scripts): the frog on the cemetery's sign,
which hops down onto the ground when the screen brings it close and hops off into the distance; the small frogs that
sit on the path and hop over it to the right; the birds that fly off far back at its end; the moon, which comes
into the sky from the right near its end, behind its trees, with a cloud going by; its skulls to pick up and throw;
and the slingshot lying where its list has it. It has no boss: at its end the
lightning lights the screen white with that game's thunder (its story actor's stage cue), and the stage is over. Then **the cemetery itself** (`stage4.bin`; its step 7, map scene 87): an elevator going down a crypt's
shaft, as there. Its front layer is the elevator, which stays where it is, its back layer the shaft, 2048 pixels high,
going up past it: the speed growing a step every other frame, holding, then slowing to a stop 1280 down, with that
game's sounds and its tune's next part, the shaft drawn by that game's offsets (a stretch of it seen twice on the way).
On the elevator the players push nothing. Its enemies come by the ride, from its list: goons, strikers and fat goons
riding the shaft's ledges up from under the elevator, behind it, some running in from its sides, and leaping up onto
it (the mod's way in E_RISE), and goons with umbrellas floating down. When the elevator stops, its floor is joined
to the corridor's (that game's six rows of nine cells). As there, the screen stays where it is until two of the
ride's enemies or fewer are left (the Foot soldiers beside them not counted); then the players walk off it to the
corridor's end, the Moe's Tavern door on its red carpet, and once the screen stops there, **its boss, two gangsters**
(`src/objects/mod_goon.c`, from that game's `bosses/stage_3_boss.c` and its tables, in the cemetery's own colours):
the door opens, the two come out of it and it shuts behind them, with their tune (that game's E8); they cry out and
go each for a player, strike from close in (one of them further against a player down, the other leaping off across
the screen), taunt a player who is down, and every while one jumps onto the other's shoulders and he fights carrying
it until a blow knocks both away apart. Hit hard or beaten they are knocked away; once both lie beaten their
defeat's tune plays, they blink out and the door opens again. Then its closing scene, as there (that game's story
scripts 58 and 59): once the players stand still they wait a moment, walk to a mark before the door for two seconds,
and walk off to the right through the doorway, behind its wall; 224 frames after it began the stage is over and the
turtle game's stages follow (there, Moe's Tavern is next). On the way down the plaques of the shaft's floors go by behind the elevator, and the
corridor has that game's barrels: standing where they stood there, a raised floor to stand on, broken by a blow,
some with an apple or an orange in them (by the players' scores, as there). `TMNT_NO_BOSS=1` leaves the gangsters
and the closing scene out (the stage ends at the corridor's end once its enemies are beaten).

### Moe's Tavern, the other game's fourth stage

That game's fourth stage (`stage5.bin`; its step 8, map scene 88, its camera's slot 5): its backdrop, both layers, in
its own colours, 2560 pixels across; its enemies from its list on its own engine, the types Krustyland has and its
own: the goon with a hat waiting for the screen and stepping in, the goon running in once the screen comes to it,
the one with a hat jumping in, the fat goons walking in, standing at their place until seen and grabbing; its locks;
the turtle game's Foot soldiers beside them; its tune (that game's song 85) and its title, STAGE 4, MOE'S TAVERN. For now the stage ends at its camera's end once its enemies are beaten,
and the turtle game's stages follow. Its things are in, each as there (`src/objects/mod_goon.c`, Moe's Tavern's
things, in the stage's own palette): its toilets' doors, which swing open as the screen comes, striking, and let its
goons out; Moe, who comes out behind his bar, and walks about it; Barney, posing until he is hit or the screen moves
on; the man walking past; the belly dancer's stage, whose curtain rises holding the screen, the dancer dancing on
it and stepping down, her watchers; Bleeding Gums Murphy, wailing at a blow; the arcade machines and the long table;
the woman in green, who tosses her barrel at the players; the shops' fronts at the street's end, which swing open
one after another and let out a goon, a fat goon and a goon with a hat; the booths' scenery, which comes down once
the screen has stopped there and lays the floor under them; its barrel, crate and the things on its tables to throw,
its plate and hot dog, and its slingshot. At the street's end **its boss, the football player** (from that game's
`bosses/football_player.c` and its tables): he waits behind the booths, steps out once their scenery has come down,
to his tune (that game's CC), and runs at the players, faster as he is hurt; in reach he tackles, knocking a player
down; every while he throws a football and breathes fire, a burst that goes out from him along the floor; he rests,
wanders, taunts a player who is down, flinches or is knocked back, and once, low, poses hurt. He flashes when hit,
and his colours go to red as his life goes (that game's palette effects, as the other bosses'). Beaten, his defeat's tune, he
lies, blinks out, and the scenery there rises. Then its closing scene, as there (story scripts 0C to 0F): the
players walk to a mark, then onto a platform behind the booths, which rises with them out of sight to the stage's
last tune (97); and Springfield Butte follows.

### Springfield Butte, the other game's fifth stage (a first step)

That game's fifth stage (`stage6.bin`; its step 9, map scene 89, its camera's slot 6): its backdrop, both layers, in
its own colours, 3072 pixels across and climbing as it goes (its camera goes up to 31); its river's and its lake's
water going round as there (the palette effect 0F its start asks for); its floor, that game's floor map: a ledge 32
high and the plateau 80 high at the back, the low ground before them, the strip across the river at the plateau's
height, and the river a wall. Its enemies from its list on its own engine, at the heights the list puts them (the
plateau's and the strip's on them), the types Krustyland and Moe's Tavern have and its own: the one with an umbrella
floating down, the lumberjack, the gorilla walking in, the fat goon that grabs; its locks, its waves, the turtle
game's Foot soldiers beside them (on the strip as high as the player they come for). Its tune (that game's song 86)
goes on through its parts as the screen comes to them, as there (7F01 to 7F07, then 7F00); its title, STAGE 5,
SPRINGFIELD BUTTE. Its things are in, each as there (`src/objects/mod_goon.c`, Springfield Butte's things, in its
palette): its tree, which drops an orange when hit, one for each player (up to eight), and at its first blow lets its beehive fall, which lies as a thing
to throw and lets out its swarm; Nelson, who walks in and hands an extra character his slingshot; the gorge rocks
on the strip, which break when walked into or hit (an extra character that walks into one trips, its own pose of it
32 frames, and says so); the bluebird flying off under the strip, from four times its size to its own; the boulder
that drops from high up, knocking players up and striking enemies, and bounces off toward the front into the gorge,
growing; the raccoon that runs through the forest, to pick up and throw; the bear peeking out of the bushes; and
Sideshow Bob with his cart, whose roast a player walking into it eats. Its things to throw: the rocks, a boulder, a
tree stump and a stone. The food and the weapons that enemies leave lie on the raised floor they were on, and what
comes down in the river is gone.

At the stage's end **its boss, the bear** (from that game's `bosses/bear.c` and its tables), in his cave behind a
pile of logs: once the screen has stopped the stage's tune fades, his own begins (that game's 8E), the logs shake,
and he breaks out, the logs flying, steps out and roars. He walks at a player, each of his steps a stomp that shakes
the screen and now and then brings a boulder bouncing down from the back of the scene; in reach he rears up and
swipes, a blow that knocks down; every so often he winds up and charges across the arena; a player down, he taunts.
Hit he flinches, or is knocked away, bringing boulders down as he lands, and gets up slowly; he flashes when hit and
his colours go as his life goes (that game's palette effects). Beaten (his defeat's tune), he lies, puffs into smoke
and turns into the man in the bear suit, who blinks out; and the stage is over.

Then its closing scene, as there (story scripts 24 to 2B): the screen drifts down to the river as the family walks
to the middle and cheers; Maggie floats in down the river on her swim ring; one of them calls "MAGGIE!" (their
voice and balloon); they jump into the river with a splash and swim after her as the screen goes on to the
waterfall, while Smithers swoops down in Krusty's toy helicopter (to its tune) and carries her off, her ring left
empty with a bluebird on it; and the family tumbles over the waterfall. Then its end scene (stage_5_end): the
waterfall from above, the family falling one after another into the lake below, each with a scream and a splash,
then the family afloat on its bank, its water's colours going round (those of the family nobody plays left out,
as there), and everything grows dark; attack or jump skips it. The family in these is the
players' characters (by their seat for a turtle, as in Krustyland's cliff scene), in the show's colours (Bart's red
shirt, Smithers' brown hair and olive jacket). Then Dreamland follows.

### Dreamland, the other game's sixth stage (a first step)

That game's sixth stage (`stage7.bin`; its step 11, map scene 8A, its camera's slot 9): its backdrop, both layers,
in its own colours, 2304 pixels across: the clouds, with the Krusty moon, the school, the power plant and the
Simpsons' house on them, before the starry sky, which, as there, scrolls up a line a frame without end, going round
(that game's sky is 512 pixels across and goes round across too; here it is repeated as wide as the stage); the
clouds and every sprite with them bob up and down a pixel every 8 frames, 4 pixels over 32 frames. Its floor from
its map. Its enemies from its list on its own engine: the donuts, each by its own way in from its list (that
game's twelve: after its wait, flying across big and dropping in from the side, dropping in from high up at the
side, or walking in), the saxophones, the men in yellow suits, each by the way in its list names (one of the
program's sixteen, which also says which of the three), and the devils on clouds; its locks; the turtle game's Foot
soldiers beside them. Its tune (that game's A4); its title, STAGE 6, DREAMLAND.

Its **Marge clouds** (that game's `objects/marge_cloud.c`; `src/objects/mod_goon.c`, Dreamland's Marge cloud), each
waiting unseen at its place until a player comes near: it rises as a little cloud and comes up as Marge's hair,
looks for a player and swings at one in reach (a blow on its swing's frames), or nags when nobody is near; with a
player down it waits; after more than three swings and nags it sinks away and drifts unseen toward a player chosen
at random, to come up again there. Hit it flinches; its life 8, beaten it puffs away. As there, it is not counted
among the enemies about (its locks hold for the others alone). Its **letters**: by the school, one after another,
the letters of MAGGIE! fall in from high up and land in a row, bouncing as they land (and a star, early on); each
is a thing to throw, as Springfield's are. And the **flag** waving on its school's pole. (That game's sign that rises behind its clouds, its
scripted object 4, is not seen there and is left out.)

At the stage's end **its boss** (that game's `bosses/dreamland_boss.c` and its pieces; `src/objects/mod_goon.c`,
Dreamland's boss, from its tables in that game's program): once the screen has stopped, the stage's tune fades
and it drops in from high up, four times its size, slamming down; it shrinks to its own size, its tune begins (A5),
and it poses and taunts. Then it fights in four forms, each until the players' mark for it (by the players), as
there:
- a big ball that chases the nearest player in shorter and shorter legs and, level with a player in depth, winds
  up and charges across the screen, a blow that knocks down; hit, it flashes red and charges; every eighth blow
  knocks it high, to land as a blow and bounce;
- after flickering, a ball that poses and leaps at the nearest player, as high and as far as how far that player
  is, landing as a blow; it can be hit only while it poses or crouches, and reels now and then;
- one that walks across the screen, turning, and spits a ball now and then that flies out, climbing, turns to home
  in on its target and bursts where it lands or when its time is up; every eighth blow makes it reel;
- after pulsing, the ball again with its chain of 23 pieces, which sways along its paths and whips out at a player in
  one of its three lashes, its head and every other link striking, glowing, while it creeps between lashes.
Beaten, it walks to the middle, its chain pops piece by piece from its head, it bursts with three pieces flung at
the viewer, bounces twice and blinks out; and the stage is over. Its higher leaps go out of the screen's top, unseen
up there, as there; in its second form its shadow follows it (that game's shadow sprite, drawn as this game's
shadows are, darkening what is under it).

Then its closing scene, as there (`stage_6_end`, `stage_6_wake`): the stage's tune gives way to its end's (AB) and
everything but the players' panels grows whiter and whiter until the dream is gone; then the family lies waking on
the lake's bank (Springfield Butte's end scene's picture, its water's colours going round, those of the family
nobody plays left out), the bank waving under
them as the dream's wave dies away; attack or jump skips it. Then, as there, the second bonus stage, its car scene,
and Channel 6.

### Channel 6, the other game's seventh stage

That game's seventh stage (`stage8.bin`; its step 13, map scene 8C, its camera's slot 7, its list 9): its backdrop,
both layers, in its own colours, 3072 pixels across: the studio with its news desk, the corridor with its crates and
its balcony, the moon set, and the Japanese set with its boss's platform, checked against that game's own picture
of its start. Its floor from its map, with its raised parts (the desk's stage and the platform 32 up, the crates
64, the balcony 96, the steps up to it), which the players and the enemies stand on and step up and down as on
Springfield Butte. Its camera by its record (its end at 2256 across). Its title, STAGE 7, CHANNEL 6; its tune
(that game's 93) by its parts, as there (its list of `stage_music_lists`): the robot brings its own (9B), the moon
set cleared the stage's again, the screen at 1552 its second half's (DD), and its boss his (DC).

Its enemies from its list on its own engine, each at its record's height (many come in on the balcony or the
crates and hop down, or on the platform): the goons of the stages before (plain, with a hat, with an umbrella
floating down, the strikers, those with a shovel, the fat ones and the one that punches, the man with a mallet,
those that keep away, the brawler with a hat), **the robot** (two of them from the fourth level on), and **the
ninjas**, each coming in the way its record says, as there: fighting at once from the screen's side, running in,
dashing in (one along the crates' edge, 64 up, from which it drops), or running in along the screen's foot, in front
of the platform, and somersaulting up onto it. Its locks; the turtle game's Foot soldiers beside them.

Its **things** (`src/objects/mod_goon.c`, Channel 6's things, from that game's `objects/doors.c`, `goon_lift.c`,
`kent_brockman.c`, `stage_props.c`, `shaking_scenery.c`):
- the **big screen's pictures**, MISSING and Mr. Burns by turns, and the three **monitors'**; **Kent Brockman** at his
  desk, reading: a blow makes him look up, the next four startle him, and the sixth knocks his papers over for good
  (he sits further back than a player can walk; as there, a blow reaches him 64 deep, his box's depth, from in front
  of the desk: `mod_blow_depth`);
- four **studio doors**, two on the floor and two on the balcony: each swings open once the screen brings it under
  its place, knocking down a player it hits, and lets out its enemy (a goon with a hat, a goon or a fat goon; with
  three players or more two), which stands in the doorway and steps out; then it closes;
- the **goons' lift**: it comes down behind its wall with two fat goons on it, stops at the balcony, where its upper
  gate opens and the first gets off, goes on down to the floor, where its lower gate opens and the other walks out,
  waits, and rises away;
- two **cherry trees** in the Japanese set: a blow shakes one and an apple jumps out, one a player (the second's: one
  more); then, on every blow, a rabbit holds out its sign: "all gone, beat it!";
- lying about: the telephone, a soda can and two throwing stars, things to throw; a plate and a burger; and a weapon
  of each kind (the mop, the hammer, the slingshot), on the floor and on the balcony.

At **the moon set** the robot brings the stage's second tune with it, as there; the screen holds until the robots are
beaten and nobody is about, then the stage's own tune again, and two goons come in from the sides. Its four **waves**,
at the Japanese set and the boss's platform, are ninjas all, each coming in the way its wave says: fighting at once,
appearing in smoke, climbing up at the garden wall's foot and dropping forward, leaping in, dashing in, as two, or
falling in from high up.

Its **boss**, the kabuki actor with his spear (that game's `bosses/stage_7_boss.c`), and his four helpers
(`stage_7_boss_helper.c`): the sliding doors along the Japanese set's back, behind the stage's front layer. Once the
screen has stopped at the stage's end the two middle doors slide apart, then all four; he comes forward out of the
dark room behind them, poses on their line as they slide shut, and fights:
- he walks at his target (kept 64 frames, then the nearest player standing), to a point at his side of it; in reach
  he **swings his spear**, a blow that knocks down, at once by a chance by the players or when he has lost enough
  since his last, else after a pause;
- once he has walked his wait by the players, facing a target far across from him, he **charges**, spinning his
  spear, his heading turning toward the nearest player, for 160 frames;
- hit, he flashes and flinches; the third hit, or a heavy blow, sends him **jumping away** to the screen's other
  half or knocks him down, where he lies a while and gets up; with his target down he stands on guard;
- every 512 frames **a door turns over and a ninja steps out** of it: from a door by chance and the next ones on, as
  many as there may be about (one, two with three players or more, one more every two players past four) less the
  enemies there are;
- a knock that lands him with his life at the players' mark or under it (his life 224, 16 more a player past four)
  is his last: his defeat's tune, every ninja about gone in its smoke, he lies, cries out, and blinks away; then the
  stage is over. His colours go by his life as the other bosses'.

His arena is that game's, across the stage and in depth, so in WIDE he keeps to it as there. `TMNT_NO_BOSS=1` leaves
him out (his doors stay shut), and the stage's closing scenes with him.

Then its **closing scene**, as there (its `stage_7_closing_scene`: story scripts 33 to 37 and
`scenes/stage_7_scenes.c`), the family being the players' characters (a turtle by its seat), drawn by their own
animations, the players themselves out of sight meanwhile:
- the family cheers, then walks to the platform's front and stands, as the **curtain** is drawn across the stage
  behind them, six panels one after another;
- **Smithers** runs by in front of the platform with Maggie, and the screen sets off to the right after him, the
  family walking with it, off the platform's end (a hop down) and out of the studio;
- there stands the Krusty Toys **helicopter** (it is in the stage's map; its rotors, its window and the face on its
  side are over it), Smithers and Maggie at its window. It starts to rise; the family stops short, "MAGGIE!" (the
  line, and each one's call), runs under it, jumps, and hangs on to its skids as it carries them up and away.

And its **end scene** (`stage_7_end`): the power plant from afar, the small helicopter flying across with the family
hanging under it, climbing and shrinking, then far off coming back in from the right and sinking toward the plant.
Attack or jump skips it from its 128th frame. Then the screen is black until the next stage, the power plant, starts.
In WIDE the closing scene shows more of the studio at the left (the stage's map ends at the helicopter); the end
scene's picture is that game's 288 columns, at the screen's left as the other stages' end pictures are.

At the moon set its props are there, the two green aliens (one with fewer than three players), things to pick up
and throw at the robots as the stage's others: they fall in from above, creep toward a place beside the nearest
player every 64 frames, and rise and shrink away once the robots are beaten, as there (thrown, they burst where
they land as the stage's other things do; there they bounce off the screen's edges three times). In his jump away the boss has a
shadow on the floor under him (the turtle game's own, for an object in the air).

### The Springfield Nuclear Power Plant, the other game's eighth stage, and that game's ending

That game's eighth and last stage (`stage9.bin`; its step 15, map scene 8D's area 1, its camera's slot 8, its list
0B): its backdrop, both layers, in its own colours: the plant's corridor, then Mr. Burns' office; its floor from its
map; its camera by its record; its title, STAGE 8, NUCLEAR POWER PLANT. The stage has no enemies of its list's but
its two bosses, and no Foot soldiers come here either.

So far it has its beginning. First its **entrance scene**, as there (its `stage_8_start`): the plant's yard, the
Krusty Toys helicopter coming down into it with the family hanging under it; each lets go, drops, sits dazed a
while, gets up and runs off; Smithers jumps out of the helicopter with Maggie and runs in at the yard's door, which
opens for him. Attack or jump skips it from its 64th frame. Then its **opening** (its story scripts 5C and 5D): the
family, the players' characters, walks in and along the corridor, the screen going with them, behind the wall at its end (the stage's front layer) and
through the door into the office, which opens for them and shuts behind them; there the players have their
characters again. The glints on the office's windows are there, and Mr. Burns' portrait on its wall. The camera's
last stop is 15 short of that game's: its map has filler past the office's right wall, which its own screen, 16
narrower a side than the mod's, never reaches; here the screen's right edge stops at the wall, and WIDE's right side
with it.

Then its **first boss, Smithers** (its `bosses/stage_8_boss.c`; `src/objects/mod_goon.c`, the power plant's first
boss). He walks in from the right, the screen held, says "Welcome to my world" (his balloon and his voice), poses,
and from there the stage's tune plays; then he throws his first bombs, two a player. He fights in three phases: his
life is 128, and twice, once it is down to 72, it is 128 again and the next begins; in the third he is beaten at the
players' mark (68, 32, 16 or 0 left for one to four).

- First he walks about, at the nearest player or any way, and every 86 frames throws bombs (4, 6, 8 or 10 by the
  players; six are about at most), standing or as he goes, now and then several throws on end; with a player down he
  laughs.
- Second he runs to and fro across the office, turning at its walls, bombs flying as he runs; then walks at a player
  dropping bombs that bounce along the floor, and runs again. After a few reels he cannot be hit for a while.
- Third he keeps away from a player, now and then dashes at one, and when he is cornered, or every fifth time, jumps
  across the office dropping bombs as he flies.

With a player close he kicks twice, a blow that knocks down. A bomb flies at a player by chance and bursts where it
lands, its blast striking for 21 frames; in his second phase it may bounce on. Hit, he flashes (his colours lighter
three times, as that game's palette effect) and reels, or falls and gets up after a heavy blow or in the air.
Beaten, he staggers, bursts go off about him, he lies and blinks away, and the stage is over. He is in the show's
colours, as everywhere in the mod, in a row of the stage's own palette page (with the lighter row beside it);
`TMNT_NO_BOSS=1` leaves him out (the stage is then over a few seconds after its opening).

The screen is free during his fight, as there, and that showed a fault of the mod's camera on all of that game's
stages, now put right: a player put somewhere else in one frame (one back with a new life) counted as having walked
there and pushed the screen that far at once; a push of 128 or more went the wrong way in what the players and the
objects are placed by, and left them 256 off the backdrop for good (seen in WIDE: Mr. Burns' portrait over the
windows). Such a move is no push now.

Then **the scene after him and Mr. Burns' robot** (its `bosses/burns_robot.c`, `burns_robot_parts.c`;
`src/objects/mod_goon.c`, the power plant's second boss). The players stand still, then walk to their places before
the portrait as the screen goes there; the wall bursts open where it hangs (the stage's front layer's cells over the
hole are blanked, `mod_stage_hole`), and the robot stands in it with Maggie in its hand, steps out, says "Welcome to
your grave, suckers", tosses Maggie away, and the fight is on with its tune.

The robot has five forms, a sprite set each: walking, on its tracks, its tank, the tank with less left of it, and the
tank broken; its life in each 160, 160, 128, 128 and 224, a form broken at the players' mark (64, 32, 16 or 0 left
for one to four). It walks at the nearest player, faster with each form, stopped only by the floor's edges. Close,
it swings (its first form has a second swing, both arms; from its tank on it slides on as it swings), a blow that
knocks down; every 640 frames it lobs a bomb (three in its last form), which lands, slides on and blasts, the screen
shaken; on its tracks it fires a volley of shots across the office when its target is out of reach; its tank holds a
part out before it as it comes. No blow reaches it from its wind-up to its move's end; hit, it flashes (that game's
palette effect) and cannot be hit for 16 frames. Its first two forms, broken, shake, shed two pieces, fall, lie and
get up as the next; its tank sheds its pieces as it goes. Its last form broken, it staggers off and stops, and Mr.
Burns steps out of it as it falls away and gives up a few seconds later. `TMNT_NO_ROBOT=1` ends the stage with
Smithers.

Then its **closing scenes** (its `rescued_maggie_run`, and `stage_8_end` of `scenes/stage_ends.c`;
`src/objects/mod_goon.c`, the power plant's closing scenes). Maggie drops back in beside Mr. Burns, bounces off,
sits up, looks about and crawls to him, while the players walk to their places by him, the screen going there. Then
the end scene: Mr. Burns' face and Maggie's hand with her pacifier (a picture of the stage's map, its pieces over it
as sprites), the picture's other side, Maggie putting it in his mouth; the office again, Mr. Burns lying, Maggie by
him until a player takes her up, the family's members nobody plays walking in from the left with their voices, and
with all four played Patty, Selma and Grampa after them; and the family together, its colours going round. The
pictures are `stage9.bin`'s 3 to 6, with the yard's two; their sprites' colours two rows of that scene's palette
set put in the stage's page.

And **that game's ending** (its `scenes/ending.c`): the night sky over the town, its stars twinkling, the family on
the hill seen from behind, and the staff roll over them, a page every 161 frames (the titles in that game's small
font, the names in its big one, `hud.bin`'s `FNT2`; `mod_text_line` with `MOD_TEXT_BIG` and `MOD_TEXT_STAGE`), the
sky creeping up meanwhile; the family's gesture now and then; near the end one of them tosses a diamond up, which
comes down past them growing; THANK YOU FOR PLAYING; the family drifts up and shrinks, and the picture dims. It lasts
62 seconds; attack or jump ends it from its 193rd frame; `TMNT_NO_ENDING=1` leaves it out. The game is
over after it: that game's GAME OVER over the ending's picture, then the turtle game's ranking's name entry or its
title (`scenes/game.c`, `area_exit_next_area`; that game itself shows no GAME OVER after its ending).

**That game's GAME OVER** is shown on its stages in the turtle game's GAME OVER box's place (`scenes/continue.c`;
`src/system/mod_simpsons_stage.c`, `mod_simpsons_game_over`), when the last player is out and after the ending: its
letters across the screen (its `game_over_draw`'s picture, `hud.bin`'s `GOV1`), their colour pulsing as its palette
effect 0B has it, the stage darkened, 384 frames as there (a button ends it as the turtle game's), with
its game over tune. The stage and the sprites darken by half, the players' panels are gone and the letters stay
bright, as that game's own GAME OVER shows it. Its picture is `stage9.bin`'s 7 and 8, drawn
with two of the yard's rows, which a palette effect of the converter's own sets to its colours as it begins, with
the text's three colours in the file's last row.

The stage's palette effects (the office's lights, the robot's flash, the pictures' colours going round, the stars)
are stepped each frame by `mod_boss_shade(6)`; they hold up to 40 colours each now (8 before).

Its looks' marked frames (a bomb let go, a shot fired, its pieces shed) are found by a box that strikes nobody, which
the converter puts on them.

Smithers also leaves a bomb lying where he stands when all of a throw's are out, which a player can pick up and
throw back at him (a thing to throw, as Krustyland's ball; it bursts of itself after 256 frames), and in his third
phase he is in his angrier colours (that game's turn of his row, on the show's colours). Mr. Burns can be struck as
he stands there: he gives up at once, and who struck him takes Maggie up in the reunion, where the players are
drawn as the family by its own looks, as in the stage's opening. `TMNT_ROBOT_VOLLEY=1` has the robot fire its volley
wherever its target is, for tests.

The robot's bombs flash the screen white as they blast, and its shots burst on a player they strike as at a wall.
In the office before the end scene the players, once by Mr. Burns, are drawn as the family in its glad pose. A
player whose character is a turtle stays a turtle there and in the reunion: it jumps for joy where it stands (the
turtle game has no cheer for its players), and the turtles shout "Cowabunga" (the turtle game's coin's sound's sample,
once: its sound command 8D). After
the staff roll's last page comes that game's maker's logo (its fixed layer's tiles, in the font's small letters'
places), with its flash; the staff roll's text and the logo stay bright as the picture dims. The robot does not
walk past the screen's sides (there its floor ends within that game's narrower screen). The stage's own backdrop is black until its entrance scene is on, and the players'
coming in and their markers are not shown before or in it (they showed for half a second before the yard).

Its sprites are the first to go **in the sprite bank's gaps**: the bank was full, but the cells that each sprite's
alignment leaves unused between the earlier ones were blank, about 18,000 of them. A block marked `gaps` in
`mod/tools/mapping.py` now goes there (`build_simpsons.py`, `Bank`), none of the earlier sprites moved; a sprite four
cells high goes as its two halves. And since those cells are no longer blank, the turtle game's own sprite lists no
longer take the bank's two extra code bits from their colour byte (`MOD_SPRITE_COLOUR`): only the mod's own do.

### The bonus stages

That game's two bonus stages (its `src/stages/bonus_1.c`, `bonus_2.c`, `src/bonus/`; `src/objects/mod_goon.c`, the
bonus stages), for up to eight players: the first after Springfield, the second after Dreamland, before the next
stage. Their pictures and their fixed layer come from their own files (`bonus1.bin`, `bonus2.bin`), their sprites
from blocks of their own in their palette. The fixed layer (HIT BUTTONS, the results' boxes, their texts and points)
is in front of the sprites, as there, so the balloons and heads never cover the scores. `TMNT_NO_BONUS=1` leaves
them out.

So far, as there: the title card (the TV set, its BONUS STAGE board rising behind its screen, its two buttons being
hit, HIT BUTTONS blinking, and the stage's title in a speech balloon, spoken; attack or jump skips it), the
contest's backdrop, READY and GO with their voices, the players' tags (CPU where nobody plays one of the four), and
the results: each group of equal results placed after the last, its sign (WINNER, 2ND, 3RD, 4TH, and for eight
players 5TH to 8TH, made from that game's 4TH and its digits) hopping onto its box, the box's text typed (PLAYER
POINTS, C P U POINTS or NO POINTS), and the points counted up together, players 5 to 8's boxes in a second row; each first
place played has 20 more life of 40. Players 5 to 8 play in a second row, further back and smaller, with their tags
5P to 8P (made from that game's 1P to 4P and its digits).

Their pictures go past that game's 288 columns (even in 4:3 their 16 black columns at each side are filled), and in
WIDE as wide as the screen: sides made when they are converted (`mod/tools/build_stage.py`, `BONUS_SIDES`). The
title card's TV set goes on across as a wall of TV sets; the first's backdrop is turned over at its edges above its
horizon (the hills, the river) and below it the road's lines are drawn on toward the edges from where they meet; the
second's grass and bushes are turned over at its edges. The car scene after the second stays that game's width:
its family is cut off at the picture's edges, which a wider screen would show. The helicopter over Channel 6 there
has its own colours (a row of that scene's palette in the bonus stages' page).

With more than four players and a screen wide enough for a seat of 48 pixels at least (16:9 and 20:9), everyone
plays in one row instead of two, in the middle, players 1 to 8 from the left (a seat not shown leaves no gap): a
seat 50 pixels across in 16:9, 60 in 20:9, everyone drawn as small as that needs (three quarters their size in
20:9). Their results' boxes and signs go every other one higher and lower, so that they do not meet; the boxes may
be past the board's columns (the fixed layer has 12 columns more at the left, and 64 in all). In 16:10 and 4:3 it
stays two rows.

Bart is in his show's colours here too (his red shirt, his blue shorts), as in the game: his bonus looks in a row
of his own of the bonus stages' page, and his shirt red in the car scene's picture.

**The second bonus stage**, waking up (`src/bonus/wake_up.c`): each player's own character lies asleep, slapped by a
glove; where nobody plays one of the four seats, the computer plays it, with a grey glove, as a character nobody else
is (of the family first, that seat's own if it can, else a turtle: no one is shown twice): one of the family as its big sleeping
head, its eyes opening as its level rises; a turtle in its own frames, lying down and getting up in steps as its
level rises. Each press of attack or jump raises the level (the computer's by chance, as there); it falls, faster
after a while with none; a press while it lies still slaps it and it reacts (shaking, squashed and stretched, its
eyes jumping aside, bouncing). The first level full, or the time up, ends it; the winners beam and their gloves make a
V (a turtle stands up). On the title card the first player's character shows how. Then the scene after it, as
there: the family in their car on the road to Channel 6 (those nobody plays left out); attack or jump skips it.

**The first bonus stage**, the balloons (`src/bonus/balloon.c`): each player's own character at a pump, its balloon its
own head (one of the family's), or a turtle's its own head blown up, in the look of the 1987 cartoon: the mod's
pictures, drawn with PixelLab, each turtle its own face (Leonardo smiling, Michelangelo laughing, Donatello grinning,
Raphael winking) and its own bandana's colour (`mod/art/turtle_heads/pens_*.npy`, 128 by 128 pens of the character
choice screen's palette rows; the picture's point under the balloon's knot, so that the hose meets it however big it
grows). A turtle's head is drawn three quarters as big as its zooms say, so that full it is as wide as its seat's room,
as the family's heads are. A turtle pumps as the family do: facing out with its fists on the handle, standing, then
crouching lower in each of a stroke's three frames, 4 ticks each, the other game's pump in front of it with its handle
as far down as the fists (`mod/art/turtle_pump/pens_TURTLE_FRAME.npy`, drawn with PixelLab, each turtle its own with
its own weapons, 80 by 80 pens of the turtles' sixteen in its own colours). A seat nobody plays is the computer's, as
in the second. Each press pumps, and for a moment the balloon grows, up or across by chance (up three times in four,
the other way once that one is at its most); with no presses it shrinks. The first balloon full, or the time up, ends
it. On the title card the first player's character shows how, a press every 4 frames. After the results each balloon
still too small is pumped up by itself, and each flies off with its character hanging from it, in the order of their
places. With more than four players everyone is drawn three quarters their size (the balloons as much lower and nearer
their pumps, so that the hoses still meet them), players 5 to 8 just behind on the road and a little to the right;
their balloons, on longer hoses, float above the front row's, every balloon at most a band's height when full (not
twice its height, as with four), so the two rows' balloons never meet (a turtle's head as much less wide, so that its
face keeps its shape). (That game's computer stand-ins, whose balloons pop, are not used: the computer plays a
character as the players do.)

### The other game's stage engine

Springfield and Krustyland run on that game's own stage machinery, ported from its decompilation
(`src/system/mod_simpsons_stage.c`), from each stage's own data (its file's camera, floor and waves). The players,
the goons, the blows and the boxes are this game's; the stage around them is that game's:

- **The camera** follows the stage's record as there: it moves right only, until the record's next entry (the
  stage's end: 1359 across in Springfield, 1871 in Krustyland), and there keeps between the boss's part's two
  stops; up and down it keeps between 0 and 31.
- **The players push it** as there: a player walking right past the screen's line moves it by its walk, unless a
  player is still on the left, and goes on walking (one walking into the screen's side pushes by its walking
  speed); walking to the front or the back past the stage's lines moves it down or up, 2 pixels a frame. The
  turtle game's own push at the screen's edges is off on these stages: a player there just walks.
- **The list** comes as there: each record when the camera reaches it, in order. With more enemies about than the
  level allows (the players less one plus the difficulty setting, up to 7; one more allowed for each player past
  four) the camera holds and nothing comes. A record that needs a higher level, or whose list in
  that game is full, is passed over. Those a door or a car lets out come after their wait.
- **Its events:** a lock holds the camera while more enemies than its number are about; Krustyland's waves hold it
  while they run, each wave coming once the last is down.
- **Its end:** once the stage is won (its boss gone; with `TMNT_NO_BOSS=1`, the camera at its end and nobody
  about), the enemies are cleared and the players' controls cut; once they all stand still, the closing scene, and
  then the next stage at once.
- **Its floor:** that game's floor map, where a cell is a wall or floor at a height, with its rule for raised
  floors: a player gets onto one only from as high as it is (jumping onto it), stands on it, and falls off its
  edge back to the floor below. In Springfield the restaurant's awning is 80 up and the arcade's canopy 88; in
  Krustyland the ticket booths' counters 32. Jump onto one, walk along it, and walk off its end to come down. The turtle game's floor map has no such floors (its raised floors are steps walked up),
  so the mod writes each raised floor where it is seen, as many rows up as it is high, with its foot a wall; opens
  that foot to a player only while the player is as high as it (so the turtle game's collision lets a jump carry
  it over); and after the turtle game has moved a player, undoes a move onto a floor higher than the player was and
  sets its floor to the one it is over (and, where it undoes a step into a raised floor's side, gives the player
  back its footing: the turtle game takes a cell of no floor beside it for a ledge to step off). Where the turtle
  game finds no floor at all for a player's step up or down (twenty rows of walls), it puts the player at a place
  of its own, always floor on its own stages; on these it can be behind the scenery for good (Moe's Tavern's bar,
  from its pool table, where the camera then waited for that player), so there the step is not taken and the move
  is undone as one into a wall. In Springfield
  Butte and Channel 6, for now their own: as there, a move that a wall stops is tried across alone, then up or down alone (that only
  as the stick pushes), so that a player slides along a ledge or a bank it walks into at a slant; a player the
  turtle game's knock down has landed below the raised floor it was on is back on it; and one inside a wall (where
  the screen's side has pushed it) steps out onto the nearest floor. The goons stay on the
  floor below (the feet stay walls to them), but in Springfield Butte, where they fight on the plateau and the
  strip, and Channel 6, with its stages, its balcony and its boss's platform: there each enemy stands on the floor it
  is over, stepping up and down the ledges as it goes (that game's
  enemies climb and hop down them), only its walls stopping them (the river, the cliffs), back on its floor after a
  knock down, and out of the river onto the nearest floor.
- **Between stages** the engine is at rest: from when the next stage is chosen, at a stage's exit, until its own
  first area's layers are put and its camera starts. (Before, the next stage's first frame still had the last
  stage's camera and its list's place: a stage with a longer list than the one before had its enemies from there on
  put in at once at its start, eight of Channel 6's after Dreamland, and its backdrop was not switched on until the
  players had come in, some 30 frames of the turtle game's own first area behind them.) A stage's backdrop is shown
  from the frame its camera starts, at its start; a title card before it is on black. After a bonus stage the screen
  stays black until the next stage's title: the stage it followed is not shown again.
- **Its HURRY UP:** as there (that game's `objects/hurry_up.c`; `src/objects/mod_goon.c`, the HURRY UP), while the
  stage still scrolls on (its camera record's entry says so: never at a boss's part), with no enemy in play and the
  camera neither held nor moving, frames count, and after 256 the white glove comes in at the screen's right with
  its balloon, HURRY UP, and its sound, for some 19 seconds; then it flies to each player in play in turn, from one
  at random, 8 a frame, and slaps the player it reaches: 20 of that game's 40 (5 bars), a blow that knocks down. It
  goes in a puff once it has been to them all, or as soon as the camera moves. A player stuck where the screen
  waits for him (walking into a wall at a stage's foot) is moved on so, as there; without it such a stage stood
  still for good. Its pictures are that game's (the set AE, the mod's type 111). `TMNT_NO_HURRY_UP=1` leaves it out.
- **Its jump:** on these stages every character, a turtle too, jumps that game's jump (player_stand, player_jump: up
  at 7.5 a frame under a gravity of 0.25, three times that once the button is let go after its fourth frame; held,
  116 high and 60 frames in the air, where the turtle game's is 57 high; a press alone 60 high), so the awnings are
  in reach with jump held. A turtle keeps its somersault at the top; an extra character jumps as there everywhere
  (*The characters*). The jump kick and the attacks in the air keep their own.

Checked against the original running headless (its own four-player scripts, with RAM dumps): the camera changes
its record's entry at the same places, ranges over the same heights, and the spawn level and the list's timing
match. `TMNT_STAGE_LOG=1` writes the camera, the locks, the waves and the end to the terminal, and
`TMNT_STAGE_TRACE=1` a line every 40 frames (frame, camera x and y, the list's next record, the entry, held, the
level, the players) to compare with the original's. `TMNT_STAGE_EMPTY=1` leaves the stage's list out (no enemies,
no things), for tests of the floor and the camera.

### The goons (a trial)

In TMNT, OPTIONS > MOD > CROSS-GAME ENEMIES (on by default) adds the other game's suited goons to the enemies (in TMNT
Arcade, `TMNT_GOONS=1 "build/bin/TMNT Arcade"`): the Foot soldiers all stay, and
the goons come in beside them on their own timing, from the screen's sides: one each 192 pixels the screen moves
on, or after 8 seconds without one while it is held, three in four from the side it moves toward and the rest
from behind, at the depth of a player in play (those that come up out of the ground come up on the screen near
that player); none while as many are about as the players allow (2 for one or two players, 3, 4), and none once the
area's own list of enemies is through (its end and its boss), but in the last area, Krang's android body and
Shredder, which is all bosses, they come while its own enemies are about. On the skateboard ride they ride on with
the screen, 6 pixels a frame, as its own Foot soldiers and their things do (and what they throw with them), and
ride its Foot soldiers' rocket skateboards, the flame flickering (not the fliers, the ghost on a rope, the swarm or
the clown on its ball). Every third is an animal or a thing to throw. In turn the plain goon, the goons
with a hat, with an umbrella, with a shovel and with bombs, the four fat goons, the zombie, the lumberjack, the
gorilla, the one-eared rabbit, the three ninjas, the zombie that takes hold, the donut, the zombie that goes
under the ground, the devil on a cloud, the saxophone, the three men in yellow suits, the clown on a ball, the
goon with a fireman's hose, the man with a mallet, the ghost on a rope, the swarm, the goon with three other
behaviours and the one with a hat with another, and the robot.

- The one with a **hat** comes at a player from its side, circles it, and from afar throws its hat, which flies
  out and back and strikes whom it meets.
- The one with an **umbrella** swings it, thrusts it, pushes with it open, and charges with it out; it paces to
  and fro before a player. Its push is held out for a moment, as there, and takes twice an ordinary blow's (here
  a bar each time).
- The one with a **shovel** strikes close, at arm's length and from afar, each after a wait.
- The one with **bombs** throws one, which bursts where it lands and strikes the players about it, and slides
  into a player's legs. The burst takes three times an ordinary blow's (here two bars).
- The **ninjas** slash, strike low after a crouch, jump and dive, throw stars, vanish in smoke, and rush: the
  rush ends in a leap, which comes back off the screen's side once, as there. They come in one of that game's
  seven ways, by chance.
- These four **goons come in** one of their own ways of that game's, by chance, or simply walking in from the
  screen's side: the plain goon down under a balloon (it can be hit on its way; the balloon rises away when it lets
  go), running in from the screen's side, or running in with a bomb that it throws before it fights; the one
  with an umbrella running in, or floating down under it; the one with a shovel charging in swinging it; the
  one with a hat striking a pose at the screen's foot and leaping in. The speeds and times are that program's;
  the places are the turtle game's screen's (its stages have none of their own for these enemies). The two
  that come from above start as high as there (238 and 240), and can be hit once they are under 224.
- Four more have a way in of that game's, half the time (the fat goon three times in four), measured from it
  running: the **fat goon** runs in from the screen's side, or comes down under a balloon from near the viewer, four times its
  size and shrinking, out of reach until it lands; the **gorilla** walks in from the side and stands a
  moment; the **donut** drops in from above the screen's side, slowing, and comes down in its landing; the
  **goon with a hose** walks in at a slant from the screen's foot.
- And three more of those: the **fat goon** runs in with a folded sign on its head (that game's second stage's),
  lines up with a player and throws it, which strikes whom it meets and bursts where it lands (hit first, the
  goon drops it); the **donut** flies across from the screen's middle first, small and growing, as it flies off
  its shop's sign there, and then drops in; the **goon** waits at the screen's foot, strikes the pose it gets
  out of a car with there, and walks up the screen; the one with a **hat** stands in its pose where it comes
  in and steps out of it. The sign's box is that program's, its blow twice an ordinary one's (here a bar, two
  with three players or more), and it lands with its sound, bounces once and bursts; the sign and the bomb
  leave on their throws' marked frames. (There too the goon strikes that pose at the screen's foot with no car
  in sight: the police car of its first stage is parked scenery.)
- Smaller ones: the **goon** also walks in from the screen's side and stands a moment, or walks in at a slant
  from the screen's foot; the one with a **hat** has the goon's pose at the screen's foot too (they share its
  code there); the **goon** and the **fat goon** also walk in up the screen from its foot, a little across, as
  in that game's first stage; the **clown on a ball** pauses where it comes in, out of play, until a player is near
  (there, until the scroll has brought it to the screen's middle). Not in: the ways in from the back of a stage,
  behind its scenery, which the turtle game's stages have no place for.
- **Animals:** that game's three animals that harm nobody come through now and then (every third that comes in
  is an animal or a thing to throw, in turn): a cat, a squirrel and a dog. One runs in from the screen's side, stops and stands a while,
  runs on, stands again and runs off. A blow reaches it while it stands and knocks it away as there: it flies toward the viewer growing, comes down and runs off. It scores nothing. An extra character with nothing in hand that presses attack beside one standing
  picks it up, as there, and carries it over its head (the character's own carrying animations, and as high as
  that game holds it for each); its next attack throws it, the way it faces, with a yelp: an enemy of that
  game's it touches takes that game's blow (8 of its life, one that sends flying), a Foot soldier one twice as
  hard as a bare-handed one, and where it lands it is knocked away and runs off. Hit, a player lets go of what
  it carries, as there: an animal runs off and a thing lies again.
  Jump and attack together put it down. Two more come the same way: the **bluebird** flies in, sits looking
  round, and flies off when its time is up or a blow reaches it; the white **rabbit** runs in and stands about
  until a blow sends it off crying, or 8 seconds pass. `TMNT_GOONS_NO_ANIMALS=1` keeps them all out. Not in:
  that game's wandering zombie and the goons on its teacup ride.
- **Things to throw:** three of that game's things of a scene come the same way, down from above: a newspaper
  box, a folded sign and a barrel. One lies 20 seconds. An extra character picks it up and carries it as it does
  an animal (its own animations for that), and throws it with its next attack: it flies 4 a frame, strikes the
  enemies it touches (that game's blow, 8 of its life, of an ordinary one's kind; a Foot soldier twice a
  bare-handed one), lands with its sound, bounces once and bursts. Put down, it lies again. A blow does nothing
  to it lying, as there. The sign a fat goon carries in is one of these once the goon is hit and drops it; thrown
  by the goon it takes three of a turtle's bars, four with three players or more (12 and 16 of a life of 40
  there).
- **Turtles** take some of this too. A turtle carries and throws an animal or a thing as an extra character
  does, and its own attack is the throw. The turtle game has no pictures of carrying (its own throw is a grab and
  a flip, not a lift); the mod's are made for it, if they are there: a turtle standing with the thing overhead,
  four of walking with it and one of throwing it, redrawn from Leonardo's own with PixelLab and drawn in each
  turtle's colours (`mod/art/turtle_carry/pens_*.npy`, 96 by 96 pens of the turtles' sixteen, the object's
  point at 40, 88; their work files, made from the game's pictures, stay in `mod/build/turtle_carry`, out of the
  repository). The converter makes each
  turtle a copy of its set with them (`turtle_carry_block`), shown while it carries (`mod_animation`), the thing
  61 up and 4 ahead the way it faces, on its hands, and in its throw 34 up and 28 ahead, in its hands out in front. Without them it walks as it always does with the thing 52 up.
- **Turtles with the mop and the slingshot** hold them as the extra characters do, with the other game's own
  mop and slingshot in their hands: Marge's (`build_simpsons.py`, `WEAPON_PIECES`), the mop's held piece and its
  four of the swing as they are, the slingshot cut out of her frames held and aimed, and its own piece letting go.
  The turtles' pictures are the mod's, if they are there: standing, four of walking and the use's (the swing four,
  the shot three), redrawn from Leonardo's own with PixelLab with empty fists, in the pens the four share
  (`mod/art/turtle_weapons/pens_remove_*.npy`, 128 by 112, the turtle's point at 48, 100; their work files in
  `mod/build/turtle_weapons`, out of the repository) and `weapons.json` there, which says which weapon piece goes in each and where (fitted where
  PixelLab's own weapon had been, then by eye). The weapon is drawn behind the turtle, its fists over the handle,
  in that game's colours. The converter makes each turtle a copy of its set with each (`turtle_weapon_block`):
  standing and walking with it, and every attack but the throw of a held enemy the weapon's use, at that game's
  pace (`mod_animation` puts the use in place of the attack as it starts). Jumping, hurt, knocked down and getting
  up, it shows Leonardo's own frames with his swords taken out (`mod/tools/unarm.py`: the long thin strokes of the
  swords' greys and their outline; `Unarmed`), in its own colours as the pictures are, the sprites no sword is in
  his own cells with its palette row: its straight jumps with the weapon in his fist (`weapons.json`'s jumps, placed
  as his grip moves from his standing frame's), its somersaults and the rest without, as the other game's characters
  show none in theirs, though they keep it. The mop's strikes from its last
  frame, from just before the turtle out to where the mop reaches; the slingshot strikes nobody and its pellet leaves from the fork, 44 up, as its
  shot comes. Without the pictures a turtle takes only the slingshot, which shows nothing in its hand: its attack
  is its own, a pellet leaving it besides, 20 times, from 32 up. It never takes the hammer, having no pictures
  with it, and drops a weapon with jump and attack together, having no throw of one. With turtles alone in the
  game the weapons they take are the ones enemies leave.
- **Sizes:** the other game's board draws a sprite bigger or smaller by a zoom (40 is its own size, 20 twice,
  80 half), and its program moves a zoomed object's sprites nearer to or further from the object's place by a
  table of its own. Both are here as there: the runtime draws the extra sprites as that board's sprite chip
  does (about the sprite's middle, its cells made to meet), and the engine places them by that program's table,
  read from your ROM set. The turtle game's own sprites are untouched. A sprite of that game's that is not one
  of the turtle game's sizes (four cells in a row, or in a column) is two sprites here; each knows which half
  it is, so zoomed they are placed and drawn about the whole sprite's middle and meet as its cells do there.
- The **fat** goon has half as much life again. It walks up and swings, strikes after a wind-up, jumps to come
  down on a player, and backs into one belly out. Three more look the same and fight their own way: one
  grabs a player and holds it (breaking free knocks it down), one only strikes, one grabs and jumps.
- The **zombie** comes up out of the ground, swipes and steps back, and from afar leaps at a player. Its
  other, red-brown in green, swipes too, and sinks into the ground to come up nearer. A third, a hand out of
  the ground first, has no blow: it walks at a player and takes hold (breaking free knocks it back).
- The **donut** rolls at a player and, from further off, throws a small one. It is drawn a third bigger than
  its sprites, as there (its zoom is 30: 40 is a sprite's own size, and a smaller number is bigger).
- The **devil on a cloud** and the **saxophone** fly, bobbing, to and fro about a player, by their own tables
  there. The devil stops, calls its lightning and lets a bolt down under it; the saxophone throws notes as it
  flies, three in a row, which burst where they land. A blow reaches one from a jump, or from the ground when it
  dips; hit, it stops, shakes and flashes. They take more blows than the others (seven and six), and after a
  while (10 and 20 seconds) rise away unbeaten. The saxophone leaps in as there, half its size and
  growing.
- The **men in yellow suits** are three: one with tongs, one with tongs and a glowing rod, one bare-handed.
  Each has one quick blow. Three blows knock its helmet off, which flies up and bursts where it lands; the man
  stands a moment, then fights on without it, and the next blow beats him. Their ways in are that game's, read
  from it running: after a wait of its own (a quarter of a second to a second) the one with tongs shows left of
  the screen's middle, half its size, and jumps up growing, or leaps fast across, in turn; the bare-handed
  one jumps straight up at the middle; the one with a rod walks in from the right. Hit, they react as there:
  a flinch, or knocked up and back to lie a moment and get up; beaten, one drops where it is, shows its defeat
  and blinks out. An extra character's blow is to them what it is in that game: an ordinary one takes a third
  of the life a man has with its helmet, a weapon's swing two thirds, the jump kick all of it; the combo's
  second swing, an attack from high in a jump and the move after four quick presses knock it down, the jump
  kick and a weapon send it up too. A turtle's blow takes what that game's for its move does on its stages (a
  third, the jump kick all of it), and on the turtle game's a third whoever makes it; it knocks it up by this
  mod's pairing.
  Its jump in, its landing and the blow that hits it sound as there, and it is drawn in front of everything
  as it rises. The one with a rod stands just past the screen's side until the scroll brings it on; when the
  screen does not scroll (the turtle game's stays put while its enemies are not beaten) it walks on by itself
  after two seconds. Where the floor is not as deep as that game's, they land where the players are; and they
  come in on the goons' own timing (above), the turtle game's stages having no places for them.
- The **clown on a ball** mostly hops away from a player, four hops at a time; near one it rocks on its ball,
  striking on both sides, or jumps to come down on one; from afar it stops a while. The **goon with a fireman's
  hose** walks up level with a player and, after a wind-up, lets a puff out in front of it, three times in
  four. Both take a blow and are beaten as the men in suits are, as that game's enemies of their sort.
- The **man with a mallet** is set up there as a fat goon, with as much life, and has one attack, that game's
  strongest strike: its blow takes three times an ordinary one's, here two bars each time.
- The **ghost on a rope** hangs above the floor; with a player near under it, it comes down, stays a moment,
  striking in front of it, and goes up again. Any blow brings it down: it flashes, falls, and where it lands
  in a puff it is a plain goon, which gets up with one blow's worth of life. Here it hangs where it came in,
  and goes after 20 seconds when no blow has brought it down (the turtle game waits for its enemies).
- The **swarm** buzzes out, rising in a widening spiral, and then flies at the nearest player three times, a
  second each, circling at the end of each; then it circles, harmless, and flies off. No blow reaches it.
- The **goon** comes again with three more of that game's behaviour records for it: one that grabs most of the
  time close up, one that never grabs, one that grabs close and mostly keeps its distance. And the **goon with
  a hat** again in another colour, which never throws its hat: it backs off at mid range and walks up to strike.
- The **robot** is that game's seventh stage's, a hard one: 16 blows (12 with one player or three). It shocks,
  near, far, or stepping forward: the lightning is in its animation, and what strikes is sparks that are not
  seen along it. It strikes with its arms, out of the blows' reach as it does; it has a combination (a wind-up,
  two shocks, a wind-up, a turn round, two shocks). Its blows and sparks take twice an ordinary blow's. Hit, it
  flashes and strikes back at once, then does what that game's table says by turns, one of them sending the
  glow of its antennae off, big, into the back. Beaten, it breaks down flashing and bursts into eight pieces,
  which fly out, bounce and end in sparks. Its tune plays while one is about, on that game's sound board, and the turtle game's own music is quiet
  meanwhile, its FM chip's music channels only: its sound effects are heard as ever (`TMNT_GOONS_NO_TUNE=1`
  leaves the tune out).

The other game draws an enemy of one of its scenes with sprite palettes only that scene loads. The extra palette
here has a page for each such scene (the zombies', the lumberjack's and the gorilla's, the rabbit's, the
ninja's and the robot's, the donut's, the goon with a hose's), and a
sprite's cell says which page it is drawn with.

A goon is run by that game's own
behaviour record for it (which move and which attack it picks, at which distance and how often), read from your
ROM set. As in that game a player has two sides: two goons at most close in on one, each on a side, the others
keep their distance until a side is free, and all back off while the player is down; they share themselves out
between the players. One that waits while its player is down comes at it again as soon as it is up, as there (that
game's `enemy_wait_for_target_to_stand`; the robot, which does nothing else then, used to wait for good). It walks at its target, lines up, keeps its distance, rushes, strikes, and grabs: a held
player breaks free as from a Foot soldier (the buttons or the stick), which throws the goon off and costs it
life; a blow from another player frees them as well. Hit, it flinches (from the front or from behind), is knocked
down or sent flying, lies and gets up, as there; which of a turtle's blows knock it down is this mod's pairing
(the combo's third and last, the throw, and every blow from the air). An extra character's blow is of the kind it
is in its own game, and picks the reaction as there for every enemy: its combo's ordinary blows are the two
flinches, its jump kick and a swung weapon send the enemy flying (or knock down one that has no animation of
that), and its quick-press flurry knocks it down. Its defeat scores a point. From further off it jumps at its target and strikes coming down, or runs
a little instead: how often it jumps is by the other game's rank, of which only the difficulty's and the players'
terms are counted here (so rarely with one player, mostly with four). Stopped on its way to its
target (a wall, a thing in the way) for 8 frames, it goes round as there: at an angle to its target, the other way
each time it is stopped again, and after the third time straight along what stops it. That game's climb of a
step is not here; instead, where the turtle game's floors are at different heights, an enemy whose target is on
another floor hops over the ledge's edge beside it as a Foot soldier does (a crouch, the hop, a moment still). The goons and
the fat goons do it as they climb a step in their own game: no crouch, their jump's animation, 4 frames still.
An enemy that stands on a thing of the stage's hops off it toward its target, and one with nothing under it any
more comes down to its floor. For tests: `TMNT_GOONS_LOG=1` writes what the goons do to the terminal,
`TMNT_GOONS_ACTION=4` makes every attack the one named (in hex), `TMNT_GOONS_LIFE=12` gives them that much life,
`TMNT_GOONS_MOVE=d` makes every move the one named (in hex: d is the walk round what stops it),
`TMNT_GOONS_EDGE=4` makes every one hop once as over a ledge's edge (1 to 3 up: back, right, left; 4 to 6 down:
forward, right, left),
`TMNT_GOONS_ZOOM=20` draws every one at the zoom named (in hex: 40 its own size, 20 twice, 80 half),
`TMNT_GOONS_WAY=1` gives every one the way in named (a ninja's seven are 0 to 6; a goon's, a fat goon's, the
gorilla's, the donut's, the clown's and the goon with a hose's are 0 to 7, 0 walking in: 4 is the goons'
poses and the fat goon's sign, 5 and 6 the goon's walk at a slant and from the side, 5 the pose at the screen's
foot of the one with a hat, 7 the goon's and the fat goon's walk up the screen),
`TMNT_GOONS_TYPE=2` makes every one the type named, or `TMNT_GOONS_TYPE=0,42` the types listed in turn
(`TMNT_GOONS_ANIMALS=1` brings the animals and things to throw as well) (0 the goon, 1 a hat, 2 an umbrella, 3 a shovel, 4 bombs,
5 the fat one, 6 to 8 the fat ones that grab, that strike, that grab and jump, 9 the zombie, 10 the lumberjack,
11 the gorilla, 12 the one-eared rabbit, 13 to 15 the ninjas, 16 the zombie that takes hold, 17 the donut,
18 the zombie that goes under the ground, 19 the devil on a cloud, 20 the saxophone, 21, 23 and 25 the men in
suits, 22, 24 and 26 the same without their helmets, 27 the clown on a ball, 28 the goon with a hose, 29 the
man with a mallet, 30 the ghost on a rope, 31 the swarm, 32 to 34 the goon with its other behaviours, 35 the
one with a hat with its other, 36 the robot, 37 to 39 the cat, the squirrel and the dog, 40 the bluebird, 41 the rabbit that stands about, 42 to 44 the newspaper box, the sign and the barrel, 45
Springfield's things only seen, 46 to 48 its round sign, flower pot and bowling ball, 49 a solid thing to stand on, 50 the
wrestler, 51 Krustyland's teacup goon, which comes only with its ride, 52 the Krusty balloon, which comes only at
Krustyland's end; `TMNT_NO_BOSS=1` leaves both stages' bosses out).

### Things to pick up

The other game's food and its three weapons come too, read from your ROM set: what each looks like, what a food
gives, how the food that jumps out of things there falls and bounces, each character's animations with a weapon
in hand and throwing one away, the slingshot's 20 shots and its pellet, the mop's swing sound.

- Taking a thing, an extra character stops and shows that it has it, as there.
- **Food** is eaten by the player that walks onto it, a turtle as well: a burger, a hot dog, a roast and the
  like give 3 of the 10 bars, an apple or an orange that jumps out gives 1 and is gone after a moment.
- **The mop, the hammer and the slingshot** are the extra characters', and the turtles' where their pictures with
  them are there (the mop and the slingshot: above, *Turtles with the mop and the slingshot*; the hammer never), so
  the others come only while an extra character is in the game. Stand on one and press attack to take it. Every
  attack is then the weapon's swing (a blow twice as hard on the other game's stages; on the turtle game's as
  hard as a turtle's), or the slingshot's shot. As in that game the slingshot
  has 20 shots, and the mop and the hammer last, through blows too, until you throw them away: jump and attack
  together, and the weapon flies ahead and hits what it meets. A new stage starts with empty hands.

Where they come from is this mod's own, as the turtle game's stages have no places for them:

- **Lying in the stages.** The things that lie in the other game's stages, or are brought in by a passer-by
  there, lie in the turtle game's too, in the order that game's stages have them: the hammer; the slingshot; a
  plate, a hot dog and the slingshot; the slingshot; the mop, a plate, the hammer, a burger and the slingshot.
  Then the list starts again, and it starts over with each new game. One is put each 480 pixels the screen moves
  on, just past the side it moves toward and at the depth of a player in play. It lies there until the screen
  comes to it, as that game's list puts one 48 pixels past the screen's side. As it comes on the screen it is moved
  to the nearest depth with floor under it, within 32 pixels, so it does not lie in a wall or off a ledge; with no
  floor that near, it is left out. The hot dog and the burger
  come there only from its level 3, so here only from the turtle game's difficulty 4 (the setting plus the
  players). As with what enemies leave, the mop and the hammer come only while an extra character plays. None
  come in the demo, on the highway, while three things lie, or once an area is down to its boss.
- **Left by enemies.** A beaten enemy leaves one now and then: one in four, and of those one in three is a weapon
  when a character who can hold it plays.

For tests, `TMNT_PICKUPS=0` makes every beaten enemy leave that thing (a food's number, or 64 to 66 for the mop,
the hammer and the slingshot), `TMNT_NO_PLACED=1` leaves out the things lying in the stages, `TMNT_WEAPONS=6,7,8,7`
puts a weapon in each seat's hand from the start, and `TMNT_PICKUPS_LOG=1` writes what becomes of them to the
terminal.

## What is here

```
setup.sh                      a new machine, from the ROM sets to the built game
mod/build.sh                  the extra characters' assets and the game again, after a change
mod/pin.sh                    pins the engine's commit (tmnt-port's HEAD, pushed) in setup.sh
mod/tools/build_simpsons.py   the converter: sprites, palettes and their pages, animation sets, portraits, icons, voices
mod/tools/mapping.py          which animation of a character each of a turtle's animations shows
mod/tools/unarm.py            Leonardo's swords taken out of his frames, for the turtles with the other game's weapons
mod/tools/sheets.py           review sheets of both games' animations (needs Pillow)
mod/tests/                    control scripts for the headless game
mod/tests/check_scroll.sh     runs the one whose screen scrolls and counts what the enemies and things do after
mod/tests/check_game_over.sh  runs five players (three of them players 5 to 8) until the game is over and back
mod/tests/check_stages.sh     plays the other game's stages through on its engine (mod/tests/stages.txt, Krustyland
                              with eight players: stages_eight.txt, Springfield Butte, Dreamland and Channel 6: butte.txt), and checks the
                              camera, the locks, the waves, the teacup ride, the bosses beaten, the ends, players 5
                              to 8's spawn level, and the stages' order
mod/tests/check_ledge.sh      jumps onto Krustyland's booths' counters and Springfield's awning and canopy, and off their ends
mod/tests/check_cross.sh      CROSS-GAME ENEMIES on every stage: the turtle game's Foot soldiers on each of the other
                              game's nine stages (the power plant's while its bosses fight, none in its scenes), and
                              the other game's enemies in each of the turtle game's ten areas (the engine's
                              tests/controls/area0.txt to area9.txt), the skateboard ride and the last area among them
mod/tests/check_opening.sh    Springfield's opening, with four of the other game's characters and with a turtle: its MAGGIE!
                              81 frames on, its end 160 after its start, and no enemy of the stage's before it
mod/tests/check_team.sh       the team-ups: each of the four moves made by its pair (team_up.txt), and a pair's blows on
                              enemies (team_enemies.txt)
                              (mod/tests/ledge_krusty.txt, ledge_spring.txt)
mod/tests/check_ranking.sh    eight players with set scores to the ranking of eight, two of them typing their initials
                              (mod/tests/eight_ranking.txt), and checks the table after it
mod/tests/check_console.sh    the console version, TMNT (tmnt_console_headless): OPTIONS > MOD through its menus taken
                              by the game (console_mod_page.txt), eight players in on its choice playing Krustyland
                              through in 20:9 (console_eight.txt), and four playing Springfield then Krustyland in 20:9
                              (console_four.txt, stages_wide.txt), and the menu's title switched between the two games,
                              with the other game's theme (title_switch.txt), and TMNT Arcade's attract's attract
                              switched between the two games' (title_arcade.txt); and START GAME
                              (console_start_game.txt, the runner's --start-button: its scripts' choice otherwise
                              starts the game once everyone in has picked, as they were made for): the game waiting,
                              players 1 and 2 and a CPU player picked, till player 1's START
mod/tests/check_cheats.sh     OPTIONS > CHEATS: a game with LIVES INFINITE, HEALTH INFINITE and ONE-HIT KILLS turned on
                              there (console_cheats.txt) keeps player 1's health full and his lives at 5 and scores
                              more than one without them (console_no_cheats.txt), where the blows take both; and with
                              TMNT_CHEATS=one_hit the wrestler and the Krusty balloon beaten at one blow (stages.txt)
mod/tests/check_simpsons.sh   The Simpsons as itself: its own scenarios the same in this game as in its decompilation's
                              runner on every frame (state, picture, sound; all 25 with ALL=1), and after a power-on; its
                              ARCADE from the menus with Homer, a second player's START, QUIT GAME; its game over back to
                              the menus; SIMPSONS SETTINGS' difficulty kept in simpsons.eeprom. JAPANESE FEATURES: every
                              one on through its first stage, the Japanese set's tables taken and its things put in, no
                              stop; CHARACTER CHOICE from the menus (console_simpsons_choice.txt). Its Japanese set the same
                              (when built with it): its scenarios the same as its decompilation's runner's, Homer and Bart
                              picked on its PLAYER SELECT (console_simpsons_japan.txt, simpsons_japan.txt), its
                              difficulty kept in simpsons2pj.eeprom (simpsons_settings_japan.txt), and SIMPSONS VERSION
                              JAPAN from the menus (console_simpsons_version.txt)
mod/tests/check_nes.sh        the turtles' NES look: held START on TMNT's choice gives it, a press not
                              (console_nes.txt), and to a CPU player set up so (console_cpu_nes.txt), its sounds
                              playing; the first stage played with and without it, its pictures other, its
                              game the same, and its NES sounds played (skipped without mod/build/nes_turtles)
mod/tests/check_cpu.sh        the CPU players: one alone at level 1 and at 8, four games each (cpu_alone.txt; 8 scores
                              more than twice as much and lasts longer), one out of lives coming back (cpu_beside.txt),
                              two set up on TMNT's choice (console_cpu.txt) in the game at their levels; the last
                              game's one back on the next choice, and taken away there for good by player 1's jump
                              (console_cpu_remove.txt); player 2's START in a game beside six CPU players bringing him
                              in on the eighth seat, and beside seven taking over his own seat's
                              (console_cpu_join.txt); on the choice his START taking his seat as a CPU player is set up
                              on it, the CPU player moved to seat 3 (console_cpu_takeover_choice.txt), and with every
                              seat taken taking it over (console_cpu_choice_full.txt); level 8's special attacks at
                              bosses, none at level 1; one teaming up with a player's Marge on Springfield, and none
                              going to team up as a turtle or with a player's turtle; one in SPLINTER WAY using its
                              three continues and no more (console_cpu_way.txt, cpu_way_lives.txt); and four as the
                              other game's characters playing Moe's Tavern to its end (cpu_four.txt), none of them, nor
                              the level 8 games' ones, going for food with its health full
mod/tests/check_moves.sh      the extra characters' own moves (TMNT_MOVES_LOG): Lisa's reactions to Springfield's goons
                              (reeling, on her back, the third blow knocking her down, up again), none a turtle's, and a
                              turtle's first blow there a flinch; her full jump and her shortest (moves_jumps.txt: 60
                              frames and 116 high, 34 and 60) and her jump kick (32 frames and 45 high); her attack
                              turning to an enemy beside her and throwing none, where Leonardo throws one
                              (moves_attack.txt)
```

To change which animation shows for a move, edit `mod/tools/mapping.py` and run `mod/build.sh`.

### The other game's sound board

The other game's sounds that are not one sample are made by its sound program on its two sound chips. That
program and those chips run in this game, beside its own: the build compiles the Simpsons decompilation's sound
program and chips (its `src/sound/` and its runtime's sound board, where `setup.sh` cloned it) with
`runtime/src/mod_simpsons_board.c` into a library of their own, `libmod_simpsons_sound` beside the game in
`build/bin` (apart from the game because the two games' sound programs have many names in common). It runs on
that game's sound program and sample ROMs, which the converter copies from your ROM set beside the assets. The
game hands it a sound as that game's program would, by the word it queues for its sound board, and mixes in what
it plays, so any sound of that game's can be had by its word: the characters' voices and the weapons' sounds
come from it too. Built without that decompilation, or run without those ROMs, the game plays the voices and the
mop from their samples (`sounds.bin`) and the turtle game's sounds in the others' place.

`TMNT_CHARACTERS=7,6,5,4 "build/bin/TMNT Arcade"` starts the four seats on given characters (0-3 the turtles, 4 Lisa,
5 Bart, 6 Marge, 7 Homer), for tests.

## Known gaps

- The attract mode's demo shows the characters last chosen.
- The extra characters' reactions to what only the turtle game has (its enemies' holds, the manhole, Shredder's ray,
  the pizza) are the turtle's, with their pictures paired to its by eye, as are its stages' own entries and exits
  (the manhole, the van, the sewer...) and a defeated player's greyed icon. That game's game over's second sprite is
  not shown, nor its hit's spark and flash.
- The NES look has no pictures of the NES turtle getting up, holding an enemy overhead, held, burnt or dazed: it
  shows what is nearest (flinching, sitting, a swing). The NES combo has two swings, so a turtle's three ground
  attacks show those two. Its sounds are five; the NES game's others (its jump has none)
  and its music are not taken, and an enemy hit by an NES turtle sounds the turtle game's way too.
- CPU players do not go for a thing or an animal to carry: they take one only when it is at hand as they strike
  (and then throw it at an enemy from afar). They team up only with a player's character standing still beside them,
  never two CPU players together, and they jump kick seldom, on purpose (measured, the kicks cost more lives than
  they save). Level 8 is no perfect player: alone it still loses its lives on the turtles' first
  stage, mostly to the gunmen's shots (too quick to leave their line once fired), to Foot soldiers it is lined up
  with as it strikes, and to Rocksteady, whose own attacks it reads no further than their blows' frames. As one of
  the other game's characters on Springfield, most of its runs end at the wrestler, one of whose moves lands three
  times on end. Outside
  SPLINTER WAY they come back from game over free. A seat of theirs is theirs for the game (its controller takes it
  over only on the choice).
- The extra cells reach 49,136 of the 49,152 the sprite chip's codes have (`mod/tools/build_simpsons.py`, Bank), but
  a third of that is the cells each sprite's alignment leaves unused between the others': about 16,000, room for
  some 2,800 sprites of two by two cells (the converter says how much is left as it ends). More pictures go there,
  as the goons added last do (Bank's 'gaps'), a sprite four cells high as its two halves; the others' are not
  moved, as some of the game's own sprites, drawn from cells past their own, keep that from being safe for now.
  A cell can be drawn with the turtle game's own colours (page FD, `MOD_BOARD_PAGE`), so that one set of
  pictures in the pens the four turtles share is each turtle's in its colours.
- The other game's sounds that are here: the characters' voices, the weapons' (the mop's swing, the hammer's
  blow, the slingshot's shot, a weapon thrown away), and its enemies' where that game's code plays one: every
  enemy hit; the bomb's burst and its goon's slide; the fat goon's bump and its squeeze; the zombies coming up,
  their leap and its landing, the one that takes hold climbing out and beaten; the lumberjack's swing; the
  ninja's smoke and its parting in two; the mallet's strike; the ghost's drop and its landing; the swarm's
  buzz; the robot's shocks, wind-ups and break-up; the donut's small one; the devil appearing, its bolt and its landing; the saxophone's leap, its
  notes, its own hit and its landing; the men in suits' jump and landing; the goon with a hose's puff. (The
  plain goons, the gorilla and the rabbit have none of their own there.)

## Legal

The port and the decompilations are their authors' (BSD-3-Clause); the engine's repository changes files of theirs under
the same terms, and this repository is under that license too (`LICENSE`). The games, their characters and their data belong to their owners. Not affiliated with Konami or with
either game's licensors.
