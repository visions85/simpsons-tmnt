#!/bin/sh
# Rebuilds the extra characters' assets from the two ROM sets, and the game.
# Needs: both decompilations cloned beside this folder (../setup.sh does it), their rom/ folders holding
# tmnt.zip and simpsons.zip, and both `python3 tools/extract_assets.py` runs already done.
set -e
here=$(cd "$(dirname "$0")" && pwd)
root=$(dirname "$here")
tmnt=$root/tmntarcade-decomp
simpsons=$root/simpsons-decomp
mkdir -p "$tmnt/rom/x" "$simpsons/rom/x"
unzip -oqj "$tmnt/rom/tmnt.zip" -x '*/*' -d "$tmnt/rom/x"
unzip -oqj "$simpsons/rom/simpsons.zip" -x '*/*' -d "$simpsons/rom/x"
(cd "$here/tools" && python3 build_simpsons.py "$tmnt/rom/x" "$simpsons/rom/x" "$simpsons/assets" "$tmnt/assets/simpsons")
# (only the game: the decompilation's other targets are its developers' reference tools)
cmake -S "$tmnt" -B "$tmnt/build/native" -G Ninja -DCMAKE_BUILD_TYPE=Release >/dev/null
cmake --build "$tmnt/build/native" --parallel --target tmnt tmnt_game_headless
echo "Run: cd $tmnt && build/bin/tmnt"
