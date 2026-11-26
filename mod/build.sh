#!/bin/sh
# Rebuilds the extra characters' assets from the two ROM sets, and the game.
# Needs: tmnt-port and simpsons-decomp cloned beside this folder (../setup.sh does it), their rom/ folders holding
# tmnt.zip and simpsons.zip, and both `python3 tools/extract_assets.py` runs already done.
set -e
here=$(cd "$(dirname "$0")" && pwd)
root=$(dirname "$here")
tmnt=$root/tmnt-port
simpsons=$root/simpsons-decomp
mkdir -p "$tmnt/rom/x" "$simpsons/rom/x"
unzip -oqj "$tmnt/rom/tmnt.zip" -x '*/*' -d "$tmnt/rom/x"
unzip -oqj "$simpsons/rom/simpsons.zip" -x '*/*' -d "$simpsons/rom/x"
# (the turtles' NES look, from the NES game TMNT II, once: its pictures taken from it as it plays in FCEUX under Xvfb,
#  into mod/build/nes_turtles; mod/tools/nes_turtles.py. Without the ROM or FCEUX, the turtles have only their own look)
nes_rom=${NES_ROM:-$tmnt/rom/tmnt2.nes}
if [ -f "$nes_rom" ] && [ ! -f "$here/build/nes_turtles/turtle3.npz" ]; then
	if command -v fceux >/dev/null && command -v xvfb-run >/dev/null; then
		(cd "$here/tools" && python3 nes_turtles.py capture "$nes_rom" "$here/build/nes_turtles" \
			&& python3 nes_turtles.py extract "$nes_rom" "$here/build/nes_turtles")
	else
		echo "(the NES look needs fceux and xvfb-run: Arch: pacman -S fceux xorg-server-xvfb)"
	fi
fi
(cd "$here/tools" && python3 build_simpsons.py "$tmnt/rom/x" "$simpsons/rom/x" "$simpsons/assets" "$tmnt/assets/simpsons")
# (the other game itself, for its attract in this one's place: its decompilation's assets, made from its ROM set by
#  its own tools, copied beside the mod's: runtime/src/mod_attract.c)
if [ -f "$simpsons/assets/eeprom.txt" ]; then
	mkdir -p "$tmnt/assets/simpsons/game"
	cp -R "$simpsons/assets/." "$tmnt/assets/simpsons/game/"
fi
# (the two games, TMNT (the console version) and TMNT Arcade, and their headless runners for the mod's checks)
cmake -S "$tmnt" -B "$tmnt/build/native" -G Ninja -DCMAKE_BUILD_TYPE=Release >/dev/null
cmake --build "$tmnt/build/native" --parallel --target tmnt_console tmnt tmnt_console_headless tmnt_game_headless
echo "Run: cd $tmnt && build/bin/TMNT   (TMNT Arcade: build/bin/\"TMNT Arcade\")"
