#!/bin/sh
# Springfield's opening (src/objects/mod_goon.c's springfield_opening; that game's stage_1_events): played from the
# stage's start with four of the other game's characters and with one turtle (mod/tests/scroll.txt's first frames,
# nothing pressed in it). It must start, its "MAGGIE!" be called 81 frames on (sound 3F08 to 3F0B), and its last
# frame be 160 after its first (161 in all); no enemy of the stage's list (its goon types 0 to 36) may come before
# it is over, and one must come after it.
# Ends with 1 when a run is not so.
here=$(cd "$(dirname "$0")" && pwd)
tmnt=${TMNT_PORT:-$(dirname "$(dirname "$here")")/tmnt-port}    # (TMNT_PORT: another checkout of the engine, as a worktree of it)
results=$(mktemp -d) || exit 1
cd "$tmnt" || exit 1
printf '700 press coin1\n710 press coin2\n720 press coin3\n730 press coin4\n760 press jump1\n770 press jump2\n780 press jump3\n790 press jump4\n' \
	> "$results/four.txt"
printf '700 press coin1\n760 press jump1\n' > "$results/one.txt"
TMNT_STAGE=1 TMNT_CHARACTERS=6,7,5,4 TMNT_GOONS_LOG=1 TMNT_SOUND_LOG=1 build/bin/tmnt_game_headless \
	--script "$results/four.txt" --frames 1500 2> "$results/four" >/dev/null &
TMNT_STAGE=1 TMNT_CHARACTERS=0 TMNT_GOONS_LOG=1 TMNT_SOUND_LOG=1 build/bin/tmnt_game_headless \
	--script "$results/one.txt" --frames 1500 2> "$results/one" >/dev/null &
wait
bad=0
for run in four one; do
	log="$results/$run"
	start=$(grep -m1 "Springfield's opening: starts" "$log" | sed 's/^frame \([0-9]*\).*/\1/')
	call=$(grep -m1 "Springfield's opening: MAGGIE!" "$log" | sed 's/^frame \([0-9]*\).*/\1/')
	over=$(grep -m1 "Springfield's opening: over" "$log" | sed 's/^frame \([0-9]*\).*/\1/')
	voice=$(grep -c "^sound command 3f0[89ab]" "$log")
	first=$(grep "comes in on the other game's stage (type \(0\|[1-9]\|[12][0-9]\|3[0-6]\)," "$log" | head -1 \
		| sed 's/^goon [0-9]* frame \([0-9]*\).*/\1/')
	if [ -n "$start" ] && [ -n "$call" ] && [ -n "$over" ] && [ $((call - start)) -eq 81 ] && [ $((over - start)) -eq 160 ] \
		&& [ "$voice" -ge 1 ] && [ -n "$first" ] && [ "$first" -ge "$over" ]; then
		verdict=passed
	else
		verdict=FAILED
		bad=1
	fi
	echo "$run: $verdict started at ${start:-NEVER}, MAGGIE! at ${call:-NEVER} ($voice voices), over at ${over:-NEVER}, the first enemy at ${first:-NONE}"
done
[ "$bad" = 0 ] && rm -rf "$results" || echo "(the runs' logs: $results)"
exit "$bad"
