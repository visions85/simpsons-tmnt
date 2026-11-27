#!/bin/sh
# Sets the game up on a new machine (macOS or Linux) from your own ROM sets, and builds it.
#
#   1. Put MAME's tmnt.zip and simpsons.zip in roms/ beside this script (and, for the turtles' NES look, the NES
#      game's TMNT II: The Arcade Game (USA) as roms/tmnt2.nes, with fceux and xorg-server-xvfb installed).
#   2. Have git, cmake, ninja, SDL3 and python3 with NumPy:
#        macOS:  xcode-select --install;  brew install cmake ninja sdl3 numpy
#        Arch:   pacman -S cmake ninja sdl3 python-numpy
#   3. ./setup.sh
#
# It clones the engine (visions85/tmnt-port: cheviman's TMNT port, TMNT Arcade and the console version TMNT, with
# this mod's changes as its commits; a private repository, cloned with your GitHub access as this one is) at the
# commit this mod pins, with its submodules, among them cheviman's Simpsons decompilation (games/simpsons-decomp),
# extracts both games' assets from your ROM sets, builds the extra characters' assets and the games.
set -e
here=$(cd "$(dirname "$0")" && pwd)
cd "$here"

TMNT_PORT_REPO=${TMNT_PORT_REPO:-git@github.com:visions85/tmnt-port.git}
TMNT_PORT_COMMIT=55893164361e3a0146bf7057a43938c55cff9493      # (the engine's branch mod: mod/pin.sh moves it)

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

fetch() {    # a repository (its folder, its URL) at its commit, with its submodules
	if [ ! -d "$1/.git" ]; then
		git clone "$2" "$1"
	elif [ "$(git -C "$1" remote get-url origin)" != "$2" ]; then
		# (a checkout from before the engine had its own repository: cheviman's tmnt-port with the mod's patch applied.
		#  His is kept as 'upstream'; the patch's changes, which the engine's commits hold, are stashed, not lost)
		git -C "$1" remote rename origin upstream 2>/dev/null || git -C "$1" remote remove origin
		git -C "$1" remote add origin "$2"
		git -C "$1" stash push -q -u -m "setup.sh: the old checkout's changes, before the engine's repository" || true
	fi
	(cd "$1" && { git fetch -q origin "$3" 2>/dev/null || git fetch -q origin; } && git checkout -q "$3" && git submodule update --init --recursive)
}
fetch tmnt-port "$TMNT_PORT_REPO" "$TMNT_PORT_COMMIT"
simpsons=tmnt-port/games/simpsons-decomp    # (the engine's submodule: cheviman's, at the commit the engine pins)

# both games' assets from the ROM sets, with the port's and the decompilation's own tools
mkdir -p tmnt-port/rom "$simpsons/rom"
cp roms/tmnt.zip tmnt-port/rom/
cp roms/simpsons.zip "$simpsons/rom/"
if [ -f roms/tmnt2.nes ]; then cp roms/tmnt2.nes tmnt-port/rom/; fi    # (the turtles' NES look: mod/build.sh)
(cd tmnt-port && python3 tools/verify_rom.py && python3 tools/extract_assets.py)
(cd "$simpsons" && python3 tools/verify_rom.py && python3 tools/extract_assets.py)

# the extra characters' assets, and the game
./mod/build.sh
