# Eight characters for the TMNT arcade decompilation

A mod of [tmntarcade-decomp](https://github.com/cheviman/tmntarcade-decomp), the native C decompilation of
Konami's 1989 arcade game: the four players of Konami's 1991 *The Simpsons* arcade game join the four turtles as
characters to choose from.

**This repository holds no game data.** Sprites, palettes, portraits and voices are converted on your machine
from your own ROM sets (MAME's `tmnt` and `simpsons`), with the two decompilations' own extraction tools and the
converter here.

## Setting up (macOS or Linux)

1. Put your `tmnt.zip` and `simpsons.zip` in a `roms/` folder beside `setup.sh`.
2. Install the tools:
   - macOS: `xcode-select --install`, then `brew install cmake ninja sdl2 numpy`
   - Arch: `pacman -S cmake ninja sdl2 python-numpy`
3. Run `./setup.sh`. It clones both decompilations at the commits this mod was made against, applies
   `mod/tmntarcade-decomp.patch`, extracts both games' assets, converts the extra characters and builds the game.
4. Play: `cd tmntarcade-decomp && build/bin/tmnt`

The macOS build has not been tried yet.

## Playing

Insert a coin (keys 5 to 8, one a player). While a player has a credit and is not in play, left and right go
through the eight characters; the name shows under the player's box, with the character's picture and icon.
Attack (Z) or jump (X) brings the character in. A player who joins later picks the same way.

The extra characters' attacks are their own game's, from its data: each attack's frames and how long they
show, its reach on its strike frames, the combo's order (the swing, the second swing, the third move, and
every third round the last move), the attack from high or low in a jump, the jump kick (jump and attack
together), the third move at once after four quick presses of the stick, and their walking speed. The rest of
what a character does (the jump itself, the throw, what happens when it is hit) is one turtle's with the
character's sprites: Lisa as Leonardo, Bart as Michelangelo, Marge as Donatello, Homer as Raphael. They have
their own voices when they attack, are hurt, are defeated, are knocked flying and eat a pizza.

The attract mode shows the extra characters too: their profiles after the turtles' (Maggie's among them), their
pictures behind the best ten players, and their heads on the title screen.

### The goons (a trial)

`TMNT_GOONS=1 build/bin/tmnt` adds the other game's suited goons to the enemies: the Foot soldiers all stay, and
every second plain (purple) one that comes in brings a goon in beside it, in turn the plain goon, the goons
with a hat, with an umbrella, with a shovel and with bombs, the four fat goons, the zombie, the lumberjack, the
gorilla, the one-eared rabbit, the three ninjas, the zombie that takes hold, the donut, the zombie that goes
under the ground, the devil on a cloud and the saxophone.

- The one with a **hat** comes at a player from its side, circles it, and from afar throws its hat, which flies
  out and back and strikes whom it meets.
- The one with an **umbrella** swings it, thrusts it, pushes with it open, and charges with it out; it paces to
  and fro before a player.
- The one with a **shovel** strikes close, at arm's length and from afar, each after a wait.
- The one with **bombs** throws one, which bursts where it lands and strikes the players about it, and slides
  into a player's legs.
- The **fat** goon has half as much life again. It walks up and swings, strikes after a wind-up, jumps to come
  down on a player, and backs into one belly out. Three more look the same and fight their own way: one
  grabs a player and holds it (breaking free knocks it down), one only strikes, one grabs and jumps.
- The **zombie** comes up out of the ground, swipes and steps back, and from afar leaps at a player. Its
  other, red-brown in green, swipes too, and sinks into the ground to come up nearer. A third, a hand out of
  the ground first, has no blow: it walks at a player and takes hold (breaking free knocks it back).
- The **donut** rolls at a player and, from further off, throws a small one.
- The **devil on a cloud** and the **saxophone** fly, bobbing, to and fro about a player, by their own tables
  there. The devil stops, calls its lightning and lets a bolt down under it; the saxophone throws notes as it
  flies, three in a row, which burst where they land. A blow reaches one from a jump, or from the ground when it
  dips; hit, it stops, shakes and flashes. They take more blows than the others (seven and six), and after a
  while (10 and 20 seconds) rise away unbeaten. The saxophone leaps in from the front as there, twice its size
  and shrinking (the turtle game's sprite chip cannot draw a sprite bigger, so the runtime here draws the other
  game's sprites so when asked).
- The **lumberjack** swings its log, and stands a while after every other swing. The **gorilla** punches,
  leaps at a player from afar and walks off. The **one-eared rabbit** strikes and steps back.
- The **ninjas** are three: one fights hand to hand, one throws stars, one does some of each and vanishes in
  smoke to come out nearer. They strike hopping back, slash, strike low after a crouch, jump high to dive on a
  player, and rush in with a leap.

The other game draws an enemy of one of its scenes with sprite palettes only that scene loads. The extra palette
here has a page for each such scene (the zombies', the lumberjack's and the gorilla's, the rabbit's, the
ninja's, the donut's), and a
sprite's cell says which page it is drawn with.

A goon is run by that game's own
behaviour record for it (which move and which attack it picks, at which distance and how often), read from your
ROM set. As in that game a player has two sides: two goons at most close in on one, each on a side, the others
keep their distance until a side is free, and all back off while the player is down; they share themselves out
between the players. It walks at its target, lines up, keeps its distance, rushes, strikes, and grabs: a held
player breaks free as from a Foot soldier (the buttons or the stick), which throws the goon off and costs it
life; a blow from another player frees them as well. Hit, it flinches (from the front or from behind), is knocked
down or sent flying, lies and gets up, as there; which of a turtle's blows knock it down is this mod's pairing
(the combo's third and last, the throw, and every blow from the air). Its defeat scores a point. From further off it jumps at its target and strikes coming down, or runs
a little instead: how often it jumps is by the other game's rank, of which only the difficulty's and the players'
terms are counted here (so rarely with one player, mostly with four). It does not walk round ground it cannot
cross or climb steps yet. For tests: `TMNT_GOONS_LOG=1` writes what the goons do to the terminal,
`TMNT_GOONS_ACTION=4` makes every attack the one named (in hex), `TMNT_GOONS_LIFE=12` gives them that much life,
`TMNT_GOONS_TYPE=2` makes every one the type named (0 the goon, 1 a hat, 2 an umbrella, 3 a shovel, 4 bombs,
5 the fat one, 6 to 8 the fat ones that grab, that strike, that grab and jump, 9 the zombie, 10 the lumberjack,
11 the gorilla, 12 the one-eared rabbit, 13 to 15 the ninjas, 16 the zombie that takes hold, 17 the donut,
18 the zombie that goes under the ground, 19 the devil on a cloud, 20 the saxophone).

### Things to pick up

The other game's food and its three weapons come too, read from your ROM set: what each looks like, what a food
gives, how the food that jumps out of things there falls and bounces, each character's animations with a weapon
in hand and throwing one away, the slingshot's 20 shots and its pellet, the mop's swing sound.

- Taking a thing, an extra character stops and shows that it has it, as there.
- **Food** is eaten by the player that walks onto it, a turtle as well: a burger, a hot dog, a roast and the
  like give 3 of the 10 bars, an apple or an orange that jumps out gives 1 and is gone after a moment.
- **The mop, the hammer and the slingshot** are for the extra characters only (a turtle has no pictures holding
  one), so they come only while one of those is in the game. Stand on one and press attack to take it. Every
  attack is then the weapon's swing, a blow twice as hard, or the slingshot's shot. As in that game the slingshot
  has 20 shots, and the mop and the hammer last, through blows too, until you throw them away: jump and attack
  together, and the weapon flies ahead and hits what it meets. A new stage starts with empty hands.

Where they come from is this mod's own: the turtle game's stages have no places for them, so a beaten enemy
leaves one now and then (one in four; of those one in three a weapon, when a character who can hold it plays).
For tests, `TMNT_PICKUPS=0` makes every beaten enemy leave that thing (a food's number, or 64 to 66 for the mop,
the hammer and the slingshot), `TMNT_WEAPONS=6,7,8,7` puts a weapon in each seat's hand from the start, and
`TMNT_PICKUPS_LOG=1` writes what becomes of them to the terminal.

## What is here

```
setup.sh                      a new machine, from the ROM sets to the built game
mod/build.sh                  the extra characters' assets and the game again, after a change
mod/tmntarcade-decomp.patch   the changes to the decompilation's runtime and game code
mod/tools/build_simpsons.py   the converter: sprites, palettes and their pages, animation sets, portraits, icons, voices
mod/tools/mapping.py          which animation of a character each of a turtle's animations shows
mod/tools/sheets.py           review sheets of both games' animations (needs Pillow)
mod/tests/                    control scripts for the headless game
mod/tests/check_scroll.sh     runs the one whose screen scrolls and counts what the enemies and things do after
```

To change which animation shows for a move, edit `mod/tools/mapping.py` and run `mod/build.sh`.

`TMNT_CHARACTERS=7,6,5,4 build/bin/tmnt` starts the four seats on given characters (0-3 the turtles, 4 Lisa,
5 Bart, 6 Marge, 7 Homer), for tests.

## Known gaps

- The ranking screen after a game has not been checked with the extra characters.
- The attract mode's demo shows the characters last chosen.
- Where a character shows a turtle's move with its own sprites, the pairing is by eye; a few reactions (frozen in
  ice, a defeated player's greyed icon) are stand-ins.
- The jump's arc is the turtles'; the team attacks and the objects to carry and throw have not come over.
- Of the weapons' sounds only the mop's swing is the other game's (the rest are that game's FM chip's).
- Only the players' voices come from the other game: no other sound effects, no music.

## Legal

The decompilations are their authors' (BSD-3-Clause); the patch here changes files of theirs under the same
terms. The games, their characters and their data belong to their owners. Not affiliated with Konami or with
either game's licensors.
