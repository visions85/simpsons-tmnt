#!/bin/sh
# Sets the game up on a new machine (macOS or Linux) from your own ROM sets, and builds it.
#
#   1. Put MAME's tmnt.zip and simpsons.zip in roms/ beside this script (and, for the turtles' NES look, the NES
#      game's TMNT II: The Arcade Game (USA) as roms/tmnt2.nes, with fceux and xorg-server-xvfb installed). For The
#      Simpsons' Japanese set (MAME's simpsons2pj) too, a merged simpsons.zip, or simpsons2pj.zip beside a split one.
#   2. Have git, cmake, ninja, SDL3 and python3 with NumPy:
#        macOS:  xcode-select --install;  brew install cmake ninja sdl3 numpy
#        Arch:   pacman -S cmake ninja sdl3 python-numpy
#   3. ./setup.sh
#
# It clones the engine (visions85/tmnt-port: cheviman's TMNT port, TMNT Arcade and the console version TMNT, with
# this mod's changes as its commits; a private repository, cloned with your GitHub access as this one is) at the
# commit this mod pins, with its submodules, among them the Simpsons decompilations (visions85/simpsons-decomp-mod,
# private: cheviman's World one with the Japanese features, its branch mod, in games/simpsons-decomp; and the public
# visions85/simpsonsj-decomp, the Japanese set's, its branch japan, in games/simpsonsj-decomp), extracts both games' assets from your ROM sets, builds the extra characters' assets and the
# games.
set -e
here=$(cd "$(dirname "$0")" && pwd)
cd "$here"

TMNT_PORT_REPO=${TMNT_PORT_REPO:-https://github.com/visions85/tmnt-port.git}
TMNT_PORT_COMMIT=2e8a47dc4e6b1585e75760d26bdc509706420582      # (the engine's branch mod: mod/pin.sh moves it)

for zip in roms/tmnt.zip roms/simpsons.zip; do
	if [ ! -f "$zip" ]; then
		echo "Put your own MAME tmnt.zip and simpsons.zip in $here/roms/ first (missing: $zip)" >&2
		exit 1
	fi
done
if ! python3 -c "import numpy" 2>/dev/null; then
	echo "python3 needs NumPy (macOS: brew install numpy)" >&2
	exit 1
fi

same_repository() {    # (two addresses of one GitHub repository: over SSH or https, with .git or without)
	[ "$(printf '%s' "$1" | sed 's#^git@github.com:#https://github.com/#; s#\.git$##')" \
		= "$(printf '%s' "$2" | sed 's#^git@github.com:#https://github.com/#; s#\.git$##')" ]
}
fetch() {    # a repository (its folder, its URL) at its commit, with its submodules
	if [ ! -d "$1/.git" ]; then
		git clone "$2" "$1"
	elif ! same_repository "$(git -C "$1" remote get-url origin)" "$2"; then
		# (a checkout from before the engine had its own repository: cheviman's tmnt-port with the mod's patch applied.
		#  His is kept as 'upstream'; the patch's changes, which the engine's commits hold, are stashed, not lost)
		git -C "$1" remote rename origin upstream 2>/dev/null || git -C "$1" remote remove origin
		git -C "$1" remote add origin "$2"
		git -C "$1" stash push -q -u -m "setup.sh: the old checkout's changes, before the engine's repository" || true
	fi
	# (the repository first without its submodules: an older checkout's may be at addresses of before, which the
	#  submodule sync after the checkout brings up to date, and a fetch would follow them first)
	(cd "$1" && { git fetch -q --no-recurse-submodules origin "$3" 2>/dev/null || git fetch -q --no-recurse-submodules origin; } \
		&& git checkout -q "$3" && git submodule sync -q --recursive && git submodule update --init --recursive)
}
fetch tmnt-port "$TMNT_PORT_REPO" "$TMNT_PORT_COMMIT"
simpsons=tmnt-port/games/simpsons-decomp    # (the engine's submodule, at the commit the engine pins)

# both games' assets from the ROM sets, with the port's and the decompilation's own tools
mkdir -p tmnt-port/rom "$simpsons/rom"
cp roms/tmnt.zip tmnt-port/rom/
cp roms/simpsons.zip "$simpsons/rom/"
if [ -f roms/tmnt2.nes ]; then cp roms/tmnt2.nes tmnt-port/rom/; fi    # (the turtles' NES look: mod/build.sh)
(cd tmnt-port && python3 tools/verify_rom.py && python3 tools/extract_assets.py)
(cd "$simpsons" && python3 tools/verify_rom.py && python3 tools/extract_assets.py)

# The Simpsons' Japanese set (the engine's submodule games/simpsonsj-decomp, or SIMPSONSJ_DECOMP): its assets from the
# same ROMs, with its own tools (once: a decompilation given or beside this folder is its own work, and keeps what it
# made)
simpsonsj=${SIMPSONSJ_DECOMP:-}
for candidate in tmnt-port/games/simpsonsj-decomp ../simpsonsj-decomp; do
	if [ -z "$simpsonsj" ] && [ -f "$candidate/tools/extract_assets.py" ]; then
		simpsonsj=$candidate
	fi
done
[ -n "$simpsonsj" ] && simpsonsj=$(cd "$simpsonsj" && pwd)
if [ -n "$simpsonsj" ] && [ ! -f "$simpsonsj/assets/eeprom.txt" ]; then
	mkdir -p "$simpsonsj/rom"
	if [ -f roms/simpsons2pj.zip ]; then    # (a split set: the clone's files beside its parent's, loose)
		mkdir -p "$simpsonsj/rom/simpsons2pj"
		unzip -oqj roms/simpsons.zip -d "$simpsonsj/rom/simpsons2pj"
		unzip -oqj roms/simpsons2pj.zip -d "$simpsonsj/rom/simpsons2pj"
	else
		cp roms/simpsons.zip "$simpsonsj/rom/"    # (a merged one: its clones' files are found by their hashes)
		rmdir "$simpsonsj/rom/simpsons2pj" 2>/dev/null || true    # (an empty one, which its tools would read in its place)
	fi
	(cd "$simpsonsj" && SIMPSONS_SET=simpsons2pj python3 tools/verify_rom.py \
		&& SIMPSONS_SET=simpsons2pj python3 tools/extract_assets.py) \
		|| echo "(The Simpsons' Japanese set is not set up: its ROMs, simpsons2pj, are not in roms/simpsons.zip)" >&2
fi
export SIMPSONSJ_DECOMP=$simpsonsj    # (for mod/build.sh)

# the extra characters' assets, and the game
./mod/build.sh
