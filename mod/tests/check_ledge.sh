#!/bin/sh
# Raised floors on the other game's stages (src/system/mod_simpsons_stage.c, mod_simpsons_floor_rule). Krustyland
# (mod/tests/ledge_krusty.txt): a player jumps onto the ticket booths' counters and must stand on them (its floor 0 to
# 32), then walk off its end and come down (32 to 0). Springfield (mod/tests/ledge_spring.txt): a player jumps onto
# the restaurant's awning, 80 up (0 to 80), walks off its end (80 to 0), and jumps onto the arcade's canopy, 88 up
# (0 to 88), jump held: the jump on these stages is that game's, 116 high held (60 at the shortest). A turtle and one
# of the other game's characters.
# Springfield is played without its opening (TMNT_NO_OPENING): the script's frames are counted from the stage's start.
# Ends with 1 when a run is not so.
here=$(cd "$(dirname "$0")" && pwd)
tmnt=${TMNT_PORT:-$(dirname "$(dirname "$here")")/tmnt-port}    # (TMNT_PORT: another checkout of the engine, as a worktree of it)
cd "$tmnt" || exit 1

krusty=$(TMNT_STAGE=2 TMNT_STAGE_EMPTY=1 TMNT_STAGE_LOG=1 TMNT_CHARACTERS=4 build/bin/tmnt_game_headless \
	--script "$here/ledge_krusty.txt" --frames 2200 2>&1 >/dev/null | grep "player 0's floor")
spring() {
	TMNT_NO_OPENING=1 TMNT_STAGE=1 TMNT_STAGE_EMPTY=1 TMNT_STAGE_LOG=1 TMNT_CHARACTERS=$1 build/bin/tmnt_game_headless \
		--script "$here/ledge_spring.txt" --frames 1800 2>&1 >/dev/null | grep "player 0's floor"
}
bad=0
if echo "$krusty" | grep -q "floor 0 -> 32" && echo "$krusty" | grep -q "floor 32 -> 0"; then
	echo "Krustyland: passed, onto the booths' counters (32 up) and down off its end"
else
	echo "Krustyland: FAILED, the floors were: $krusty"
	bad=1
fi
for character in 0 4; do
	floors=$(spring $character)
	if echo "$floors" | grep -q "floor 0 -> 80" && echo "$floors" | grep -q "floor 80 -> 0" && echo "$floors" | grep -q "floor 0 -> 88"; then
		echo "Springfield, character $character: passed, onto the awning (80 up), off it, and onto the canopy (88 up)"
	else
		echo "Springfield, character $character: FAILED, the floors were: $floors"
		bad=1
	fi
done
exit $bad
