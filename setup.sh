#!/bin/sh
# Sets the game up on a new machine (macOS or Linux) from your own ROM sets, and builds it.
#
#   1. Put MAME's tmnt.zip and simpsons.zip in roms/ beside this script.
#   2. Have git, cmake, ninja, SDL2 and python3 with NumPy:
#        macOS:  xcode-select --install;  brew install cmake ninja sdl2 numpy
#        Arch:   pacman -S cmake ninja sdl2 python-numpy
#   3. ./setup.sh
#
# It clones the two decompilations at the commits this mod was made against, applies the mod's patch to the
# TMNT one, extracts both games' assets from your ROM sets, builds the extra characters' assets and the game.
set -e
here=$(cd "$(dirname "$0")" && pwd)
cd "$here"

TMNT_COMMIT=06abc14daf59c83ae83ab34a0386c2360cced94e
SIMPSONS_COMMIT=78b39f4bd87eae6e00a0d431e4a273a64080d153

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

fetch() {    # a decompilation at its commit, with its shared core
	if [ ! -d "$1/.git" ]; then
		git clone "https://github.com/cheviman/$1.git" "$1"
	fi
	(cd "$1" && git fetch -q origin "$2" 2>/dev/null || true; git checkout -q "$2" && git submodule update --init --recursive)
}
fetch tmntarcade-decomp "$TMNT_COMMIT"
fetch simpsons-decomp "$SIMPSONS_COMMIT"

# the mod's changes to the TMNT decompilation, once
(
	cd tmntarcade-decomp
	if git apply --check ../mod/tmntarcade-decomp.patch 2>/dev/null; then
		git apply ../mod/tmntarcade-decomp.patch
		echo "Applied the mod's patch"
	elif git apply --reverse --check ../mod/tmntarcade-decomp.patch 2>/dev/null; then
		echo "The mod's patch is already applied"
	else
		echo "The mod's patch does not apply to tmntarcade-decomp as it is" >&2
		exit 1
	fi
)

# both games' assets from the ROM sets, with the decompilations' own tools
mkdir -p tmntarcade-decomp/rom simpsons-decomp/rom
cp roms/tmnt.zip tmntarcade-decomp/rom/
cp roms/simpsons.zip simpsons-decomp/rom/
(cd tmntarcade-decomp && python3 tools/verify_rom.py && python3 tools/extract_assets.py)
(cd simpsons-decomp && python3 tools/verify_rom.py && python3 tools/extract_assets.py)

# the extra characters' assets, and the game
./mod/build.sh
