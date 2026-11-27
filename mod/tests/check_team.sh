#!/bin/sh
# Checks the other game's team-ups (src/system/mod_team.c) on Springfield, two of its characters: player 2 walks to
# player 1 and both stand still, so they team up (mod/tests/team_up.txt, the stage's list left out).
#   Marge and Homer (move 0) and Bart and Lisa (move 1) must team up and part when their 480 frames are over;
#   Marge and Bart (move 2) must team up, swing the kid and throw it; Homer and Lisa (move 3) must team up, strike
#   and dive. And Marge and Homer among Springfield's enemies (mod/tests/team_enemies.txt): their blows must land.
# Played without Springfield's opening (TMNT_NO_OPENING): the scripts' frames are counted from the stage's start.
# Ends with 1 when a run is not so.
here=$(cd "$(dirname "$0")" && pwd)
tmnt=${TMNT_PORT:-$(dirname "$(dirname "$here")")/tmnt-port}    # (TMNT_PORT: another checkout of the engine, as a worktree of it)
results=$(mktemp -d) || exit 1
cd "$tmnt" || exit 1

# run NAME CHARACTERS SCRIPT [EMPTY]
run() {
	if [ -n "$4" ]; then export TMNT_STAGE_EMPTY=1; else unset TMNT_STAGE_EMPTY; fi
	TMNT_NO_OPENING=1 TMNT_STAGE=1 TMNT_NO_FOOT=1 TMNT_CHARACTERS=$2 TMNT_GOONS_LOG=1 build/bin/tmnt_game_headless \
		--script "$here/$3" --frames 1900 2>&1 >/dev/null | grep -E "^team |hit: blow" > "$results/$1"
}
run marge_homer 6,7 team_up.txt 1 &
run bart_lisa 5,4 team_up.txt 1 &
run marge_bart 6,5 team_up.txt 1 &
run homer_lisa 7,4 team_up.txt 1 &
run enemies 6,7 team_enemies.txt &
wait

# check NAME LABEL MOVE WANTED...: the run's team-up of that move and each wanted line
check() {
	name=$1 label=$2 move=$3
	shift 3
	bad=0 said=""
	grep -q "team up (move $move," "$results/$name" || { bad=1; said="$said, NO TEAM-UP"; }
	for wanted in "$@"; do
		if grep -q "$wanted" "$results/$name"; then said="$said, $wanted"; else bad=1; said="$said, NOT: $wanted"; fi
	done
	[ $bad = 0 ] && echo "$label: passed, they team up (move $move)$said" || echo "$label: FAILED$said"
}
check marge_homer "Marge and Homer" 0 "part (its time is over)" > "$results/1"
check bart_lisa "Bart and Lisa" 1 "part (its time is over)" > "$results/2"
check marge_bart "Marge and Bart" 2 "swings the kid" "throws player" > "$results/3"
check homer_lisa "Homer and Lisa" 3 "strikes" "dives" > "$results/4"
awk '
	/team up/ && !on { on = $3 + 0 }
	/part|parts/ && on && !off { off = $3 + 0 }
	/hit: blow/ && on && $4 + 0 >= on && (!off || $4 + 0 <= off) { landed++ }
	END {
		printf "Marge and Homer among enemies: %s %d of their blows landed\n", landed ? "passed" : "FAILED", landed
	}' "$results/enemies" > "$results/5"
cat "$results/1" "$results/2" "$results/3" "$results/4" "$results/5"
if grep -q FAILED "$results/1" "$results/2" "$results/3" "$results/4" "$results/5"; then
	echo "(the runs' logs: $results)"
	exit 1
fi
rm -r "$results"
exit 0
