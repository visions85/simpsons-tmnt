#!/bin/sh
# MOD test: the extra characters' own moves, as in their own game (src/objects/mod_moves.c), in tmnt-port's headless
# runner (build it first: mod/build.sh), with TMNT_MOVES_LOG=1.
#   reactions   Lisa standing on Springfield (mod/tests/cpu_alone.txt, its player 1 standing): the goons' blows give
#               her own reactions (reeling 1E, on her back 16, knocked down 15 by a third blow, up again 23 or 24,
#               standing), never a turtle's reaction to them (only the turtle game's holds stay the turtle's)
#   turtle      Leonardo the same: a goon's first blow there makes him flinch, not knocks him down (that game's damage
#               on every hit, the turtle game's count of three to a knockdown)
#   jumps       Lisa on the turtles' first stage (moves_jumps.txt): jump held, her full jump (60 frames in the air,
#               116 high, as there); pressed for a frame, her shortest (34 frames, 60 high); jump and attack
#               together, her jump kick (32 frames in the air, 45 high: up at 0x600, 0x60 less a frame, as there)
#   attacks     Lisa pressing attack among the Foot soldiers (moves_attack.txt): she turns to one beside her for her
#               combo's move, and never throws one; Leonardo the same throws one
# Prints one line each and exits 1 if any fails.
here=$(cd "$(dirname "$0")" && pwd)
tmnt=${TMNT_PORT:-$(dirname "$(dirname "$here")")/tmnt-port}    # (TMNT_PORT: another checkout of the engine, as a worktree of it)
results=$(mktemp -d) || exit 1
cd "$tmnt" || exit 1

TMNT_STAGE=1 TMNT_CHARACTERS=4 TMNT_MOVES_LOG=1 build/bin/tmnt_game_headless --script "$here/cpu_alone.txt" --frames 6000 \
	2>&1 >/dev/null | grep "^moves 1" > "$results/reactions" &
TMNT_STAGE=1 TMNT_CHARACTERS=0 TMNT_MOVES_LOG=1 build/bin/tmnt_game_headless --script "$here/cpu_alone.txt" --frames 6000 \
	2>&1 >/dev/null | grep "^moves 1" > "$results/turtle" &
TMNT_CHARACTERS=4 TMNT_MOVES_LOG=1 build/bin/tmnt_game_headless --script "$here/moves_jumps.txt" --frames 3100 \
	2>&1 >/dev/null | grep "^moves 1" > "$results/jumps" &
TMNT_CHARACTERS=4 TMNT_MOVES_LOG=1 build/bin/tmnt_game_headless --script "$here/moves_attack.txt" --frames 7000 \
	2>&1 >/dev/null | grep "^moves 1" > "$results/attacks4" &
TMNT_CHARACTERS=0 TMNT_MOVES_LOG=1 build/bin/tmnt_game_headless --script "$here/moves_attack.txt" --frames 7000 \
	2>&1 >/dev/null | grep "^moves 1" > "$results/attacks0" &
wait
bad=0

own=$(grep -cE "reaction (1E|16|15)$" "$results/reactions")
down=$(grep -cE "reaction 15$" "$results/reactions")
up=$(grep -cE "reaction (23|24)$" "$results/reactions")
stands=$(grep -c ": stands$" "$results/reactions")
turtles=$(grep -cE ": reaction ([0-9]|1[013]|2[23]) \(state" "$results/reactions")
if [ "$own" -ge 3 ] && [ "$down" -ge 1 ] && [ "$up" -ge 1 ] && [ "$stands" -ge 1 ] && [ "$turtles" -eq 0 ]; then
	echo "reactions: passed $own of her own ($down knocked down by a third blow), up $up times, standing $stands times, none a turtle's"
else
	echo "reactions: FAILED $own of her own ($down knocked down by a third blow), up $up times, standing $stands times, $turtles a turtle's"
	bad=1
fi

first=$(grep -m1 -E ": reaction [0-9]+ \(state" "$results/turtle" | sed -E 's/.*: reaction ([0-9]+) .*/\1/')
case "$first" in
0|1|2|3|6) echo "turtle: passed Leonardo's first blow from a goon on Springfield a flinch (reaction $first)" ;;
*) echo "turtle: FAILED Leonardo's first blow from a goon on Springfield reaction ${first:-NONE}, not a flinch"; bad=1 ;;
esac

full=$(grep -c "lands: 60 frames in the air, 116 high" "$results/jumps")
short=$(grep -c "lands: 34 frames in the air, 60 high" "$results/jumps")
if [ "$full" -ge 1 ] && [ "$short" -ge 1 ]; then
	echo "jumps: passed $full full (60 frames, 116 high) and $short shortest (34 frames, 60 high)"
else
	echo "jumps: FAILED $full full, $short shortest; the landings: $(grep lands "$results/jumps" | sed 's/.*lands: //' | sort | uniq -c | tr '\n' ';')"
	bad=1
fi
kick=$(grep -c "lands from its jump kick: 32 frames in the air, 45 high" "$results/jumps")
if [ "$kick" -ge 1 ]; then
	echo "kick: passed her jump kick 32 frames in the air, 45 high"
else
	echo "kick: FAILED her jump kick: $(grep -E "jump kick" "$results/jumps" | sed 's/.*: //' | tr '\n' ';')"
	bad=1
fi

turned=$(grep -c "attack: an enemy beside it" "$results/attacks4")
threw=$(grep -c "throws an enemy" "$results/attacks4")
leo=$(grep -c "throws an enemy" "$results/attacks0")
if [ "$turned" -ge 1 ] && [ "$threw" -eq 0 ] && [ "$leo" -ge 1 ]; then
	echo "attacks: passed Lisa turned to an enemy beside her $turned times and threw none; Leonardo threw $leo"
else
	echo "attacks: FAILED Lisa turned to an enemy beside her $turned times and threw $threw; Leonardo threw $leo"
	bad=1
fi
echo "(the runs' logs: $results)"
exit $bad
