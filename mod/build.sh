#!/bin/sh
# Rebuilds the extra characters' assets from the two ROM sets, and the game.
# Needs: tmnt-port cloned beside this folder with its submodules, the Simpsons decompilation among them
# (games/simpsons-decomp; ../setup.sh does it; or, from before, simpsons-decomp beside tmnt-port), their rom/ folders holding
# tmnt.zip and simpsons.zip, and both `python3 tools/extract_assets.py` runs already done. The Simpsons' Japanese set
# (simpsons2pj) is built too when its decompilation is found (SIMPSONSJ_DECOMP, tmnt-port/games/simpsonsj-decomp, or
# simpsonsj-decomp beside this folder) with its assets extracted.
set -e
here=$(cd "$(dirname "$0")" && pwd)
root=$(dirname "$here")
tmnt=$root/tmnt-port
simpsons=$tmnt/games/simpsons-decomp
if [ ! -f "$simpsons/src/sound/main.c" ]; then
	simpsons=$root/simpsons-decomp    # (a setup from before the engine's submodule)
fi
simpsonsj=${SIMPSONSJ_DECOMP:-}    # (the Japanese set's decompilation, when there is one)
for candidate in "$tmnt/games/simpsonsj-decomp" "$(dirname "$root")/simpsonsj-decomp"; do
	if [ -z "$simpsonsj" ] && [ -f "$candidate/runtime/src/game.c" ] && [ -d "$candidate/src/system" ]; then
		simpsonsj=$candidate
	fi
done
[ -n "$simpsonsj" ] && simpsonsj=$(cd "$simpsonsj" && pwd)
mkdir -p "$tmnt/rom/x" "$simpsons/rom/x"
unzip -oqj "$tmnt/rom/tmnt.zip" -x '*/*' -d "$tmnt/rom/x"
unzip -oqj "$simpsons/rom/simpsons.zip" -x '*/*' -d "$simpsons/rom/x"
# (the turtles' NES look, from the NES game TMNT II, once: its pictures taken from it as it plays in FCEUX with no
#  display, into mod/build/nes_turtles; mod/tools/nes_turtles.py. Without the ROM or FCEUX, the turtles have only their
#  own look)
nes_rom=${NES_ROM:-$tmnt/rom/tmnt2.nes}
if [ -f "$nes_rom" ] && [ ! -f "$here/build/nes_turtles/turtle3.npz" ]; then
	if command -v fceux >/dev/null || [ -x /opt/homebrew/bin/fceux ] || [ -x /usr/local/bin/fceux ]; then
		(cd "$here/tools" && python3 nes_turtles.py capture "$nes_rom" "$here/build/nes_turtles" \
			&& python3 nes_turtles.py extract "$nes_rom" "$here/build/nes_turtles") \
			|| echo "(the NES look could not be taken this time: the turtles have only their own look; mod/build.sh tries again)"
	else
		echo "(the NES look needs FCEUX: Arch: pacman -S fceux; macOS: brew install fceux)"
	fi
fi
# (with the Japanese set's decompilation and its assets, that set's program too: its features on the other game's
#  stages, japanese.bin, mod/tools/simpjapan.py)
set -- "$tmnt/rom/x" "$simpsons/rom/x" "$simpsons/assets" "$tmnt/assets/simpsons"
if [ -n "$simpsonsj" ] && [ -f "$simpsonsj/assets/data/layout.txt" ] && [ -f "$simpsonsj/assets/eeprom.txt" ] \
	&& ! cmp -s "$simpsonsj/assets/eeprom.txt" "$simpsons/assets/eeprom.txt"; then
	set -- "$@" --japanese "$simpsonsj/rom" "$simpsonsj/assets/data/layout.txt"
fi
(cd "$here/tools" && python3 build_simpsons.py "$@")
# (the other game itself, for its attract in this one's place: its decompilation's assets, made from its ROM set by
#  its own tools, copied beside the mod's: runtime/src/mod_attract.c)
if [ -f "$simpsons/assets/eeprom.txt" ]; then
	mkdir -p "$tmnt/assets/simpsons/game"
	cp -R "$simpsons/assets/." "$tmnt/assets/simpsons/game/"
fi
# (and its Japanese set's, from its own decompilation, for OPTIONS > MOD > SIMPSONS VERSION: JAPAN. Its assets are that
#  set's when its EEPROM's factory bytes are not the World set's)
if [ -n "$simpsonsj" ] && [ -f "$simpsonsj/assets/eeprom.txt" ] \
	&& ! cmp -s "$simpsonsj/assets/eeprom.txt" "$simpsons/assets/eeprom.txt"; then
	mkdir -p "$tmnt/assets/simpsons/game_japan"
	cp -R "$simpsonsj/assets/." "$tmnt/assets/simpsons/game_japan/"
elif [ -n "$simpsonsj" ]; then
	echo "(the Japanese set's decompilation in $simpsonsj has no assets of that set: SIMPSONS_SET=simpsons2pj python3 tools/extract_assets.py there)"
fi
# (the two games, TMNT (the console version) and TMNT Arcade, and their headless runners for the mod's checks)
cmake -S "$tmnt" -B "$tmnt/build/native" -G Ninja -DCMAKE_BUILD_TYPE=Release -DMOD_SIMPSONS_DECOMP="$simpsons" \
	-DMOD_SIMPSONSJ_DECOMP="$simpsonsj" >/dev/null
cmake --build "$tmnt/build/native" --parallel --target tmnt_console tmnt tmnt_console_headless tmnt_game_headless
# (and the Simpsons decompilation's own headless runner, which mod/tests/check_simpsons.sh compares the game in this one
#  with, frame for frame)
if ! { cmake -S "$simpsons" -B "$simpsons/build/native" -G Ninja -DCMAKE_BUILD_TYPE=Release >/dev/null \
	&& cmake --build "$simpsons/build/native" --parallel --target simpsons_game_headless >/dev/null; }; then
	echo "(the Simpsons decompilation's simpsons_game_headless is not built: check_simpsons.sh's comparisons need it)"
fi
# (the Japanese set's own, in build/bin-jp, when its decompilation is the engine's: one beside this folder is its own
#  work, built by itself)
if [ "$simpsonsj" = "$tmnt/games/simpsonsj-decomp" ] && ! { cmake -S "$simpsonsj" -B "$simpsonsj/build/native-jp" -G Ninja \
	-DCMAKE_BUILD_TYPE=Release -DSIMPSONS_SET=simpsons2pj -DSIMPSONS_BIN_DIR="$simpsonsj/build/bin-jp" >/dev/null \
	&& cmake --build "$simpsonsj/build/native-jp" --parallel --target simpsons_game_headless >/dev/null; }; then
	echo "(the Japanese set's simpsons_game_headless is not built: check_simpsons.sh's comparisons of it need it)"
fi
if [ "$(uname)" = Darwin ]; then
	# (the .app in build/bin finds its assets in the folder it is started from: mod/package_mac.sh puts them inside it)
	echo "Run: cd $tmnt && build/bin/TMNT.app/Contents/MacOS/TMNT   (TMNT Arcade: build/bin/\"TMNT Arcade.app\"/...)"
	echo "Or mod/package_mac.sh: the two apps with everything inside them, in dist/, to open from the Finder"
else
	echo "Run: cd $tmnt && build/bin/TMNT   (TMNT Arcade: build/bin/\"TMNT Arcade\")"
fi
