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
# It clones tmnt-port (the TMNT port: TMNT Arcade and the console version, TMNT) and the Simpsons decompilation at
# the commits this mod was made against, applies the mod's patch to the port, extracts both games' assets from your
# ROM sets, builds the extra characters' assets and the games.
set -e
here=$(cd "$(dirname "$0")" && pwd)
cd "$here"

TMNT_PORT_COMMIT=aba58859fbc82f214bf3e82c928cd20d12902bc4      # (tmnt-port's release 1.1.2)
SIMPSONS_COMMIT=0574c734734e4b050688664d47aeb48108e4fdff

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

fetch() {    # a repository of cheviman's at its commit, with its submodules
	if [ ! -d "$1/.git" ]; then
		git clone "https://github.com/cheviman/$1.git" "$1"
	fi
	(cd "$1" && git fetch -q origin "$2" 2>/dev/null || true; git checkout -q "$2" && git submodule update --init --recursive)
}
fetch tmnt-port "$TMNT_PORT_COMMIT"
fetch simpsons-decomp "$SIMPSONS_COMMIT"

# the mod's changes to the port, once
(
	cd tmnt-port
	if git apply --check ../mod/tmnt-port.patch 2>/dev/null; then
		git apply ../mod/tmnt-port.patch
		echo "Applied the mod's patch"
	elif git apply --reverse --check ../mod/tmnt-port.patch 2>/dev/null; then
		echo "The mod's patch is already applied"
	else
		echo "The mod's patch does not apply to tmnt-port as it is" >&2
		exit 1
	fi
)

# both games' assets from the ROM sets, with the port's and the decompilation's own tools
mkdir -p tmnt-port/rom simpsons-decomp/rom
cp roms/tmnt.zip tmnt-port/rom/
cp roms/simpsons.zip simpsons-decomp/rom/
if [ -f roms/tmnt2.nes ]; then cp roms/tmnt2.nes tmnt-port/rom/; fi    # (the turtles' NES look: mod/build.sh)
(cd tmnt-port && python3 tools/verify_rom.py && python3 tools/extract_assets.py)
(cd simpsons-decomp && python3 tools/verify_rom.py && python3 tools/extract_assets.py)

# the extra characters' assets, and the game
./mod/build.sh
