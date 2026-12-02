# Eight characters for TMNT

A crossover mod of [tmnt-port](https://github.com/cheviman/tmnt-port), the native port of Konami's 1989
*Teenage Mutant Ninja Turtles* arcade game. It brings in Konami's 1991 *The Simpsons* arcade game:

- **Eight characters.** Marge, Homer, Bart and Lisa join the four turtles, each playing as in their own game, with
  their own moves, team-ups and weapons.
- **Eight players** at once.
- **All eight Simpsons stages**, from Springfield to the Nuclear Power Plant and its ending, playable with the
  family or the turtles, alongside the turtles' own stages.
- **Cross-game enemies.** The Simpsons' goons turn up on the turtles' stages (riding rocket skateboards on the
  highway), and Foot soldiers on the Simpsons' stages.
- **The Simpsons itself**, the original game, playable from the menu in its World or Japanese version.
- **The Japanese version's features** (its scoring, VITAL BONUS, item boxes, the ending's extra cast and more), as
  switches you can turn on in the World version and in the crossover.
- **Extras:** the turtles' NES look, CPU players, cheats and wide screen.

**No game data is included.** Everything is made on your machine from your own ROMs.

## Screenshots

Eight players at once, in 16:9:

| | |
|---|---|
| ![The character select with all eight characters picked](docs/screenshots/character-select.png) | ![Eight players in Krustyland](docs/screenshots/krustyland.png) |
| The character select: four turtles and four Simpsons | Krustyland |
| ![Eight players in the turtles' burning building](docs/screenshots/burning-building.png) | ![Eight players in Dreamland](docs/screenshots/dreamland.png) |
| The turtles' burning building | Dreamland |
| ![Eight players at Springfield Butte](docs/screenshots/springfield-butte.png) | ![Eight players on the skateboard ride, the goons on rocket skateboards](docs/screenshots/skateboard-ride.png) |
| Springfield Butte | The skateboard ride, the goons on rocket skateboards |

## Setting up (Linux or macOS)

1. Get the mod:

   ```bash
   git clone https://github.com/visions85/simpsons-tmnt.git && cd simpsons-tmnt
   ```

2. Put your MAME `tmnt.zip` and `simpsons.zip` in a `roms/` folder there. A merged `simpsons.zip` also gives you
   the Japanese version.
3. Install the tools:
   - macOS: `xcode-select --install`, then `brew install cmake ninja sdl3 numpy`
   - Arch Linux: `pacman -S cmake ninja sdl3 python-numpy`
4. Run `./setup.sh`. It fetches the engine ([visions85/tmnt-port](https://github.com/visions85/tmnt-port), where
   the mod's game code lives), extracts both games' data from your ROMs, converts the Simpsons' characters and
   stages, and builds everything.
5. Play:

   ```bash
   cd tmnt-port && build/bin/TMNT
   ```

   On a Mac, `mod/package_mac.sh` makes `TMNT.app` and `TMNT Arcade.app` in `dist/`.

For the turtles' NES look, also put your dump of the NES *Teenage Mutant Ninja Turtles II: The Arcade Game* in
`roms/` as `tmnt2.nes`, and install FCEUX (Arch Linux: `pacman -S fceux`; macOS: `brew install fceux`).

## Playing

- **TMNT** is the home version, with a menu. ARCADE opens the character select with all eight characters.
  Hold START on a turtle there for its NES look.
- **OPTIONS > MOD** has the mod's settings: which game's stages come first (TURTLES or SIMPSONS), the cross-game
  enemies, the characters' colours, the Simpsons' own settings and version, the Japanese features, and the
  eight-player HUD. **OPTIONS > CHEATS** has infinite lives, infinite health and one-hit kills.
- **TMNT Arcade** is the cabinet version: insert a coin, then left and right choose your character.

[docs/DETAILS.md](docs/DETAILS.md) describes everything in detail: each character, stage and enemy, the tools,
and the checks.

## Credits and legal

Built on Sebastian Toyos's ([cheviman](https://github.com/cheviman)) tmnt-port and
[simpsons-decomp](https://github.com/cheviman/simpsons-decomp) (BSD-3-Clause). The Japanese Simpsons comes from
[visions85/simpsonsj-decomp](https://github.com/visions85/simpsonsj-decomp), and its features from
[visions85/simpsons-decomp-mod](https://github.com/visions85/simpsons-decomp-mod). The mod is under the same
BSD 3-Clause License as cheviman's projects (`LICENSE`). The games, their characters and their data belong to their
owners. This project is not affiliated with Konami or with either game's licensors.
