#!/bin/sh
# MOD test: OPTIONS > CHEATS (console/menu.c's cheats_page, console/console.c's cheats_frame, runtime/src/mod_cheats.c)
# in TMNT's console version (tmnt_console_headless; build it first: mod/build.sh). Two games of player 1 alone on the
# turtles' first stage, the menus gone through the same way (console_cheats.txt turns LIVES INFINITE, HEALTH INFINITE
# and ONE-HIT KILLS on there; console_no_cheats.txt passes over them), player 1 standing where he comes in and
# attacking every 8 frames until frame 13000 (his place, bars, lives and score every second: the CPU players' log of
# the seats in play):
#   cheats    the console's state says the three are on; once he is in, his health is full (10 bars) every second,
#             his lives never fewer than 5, and he scores more than without them (each blow beats its enemy)
#   none      the console's state says none; without them the enemies' blows took bars and lives (so the first run's
#             full health and lives are the cheats')
#   bosses    ONE-HIT KILLS on the other game's bosses, which keep their own count of their life (TMNT_CHEATS=one_hit,
#             in TMNT Arcade, the stage check's stages.txt): Springfield's wrestler and Krustyland's balloon are each
#             beaten by the first blow that lands on them (they take 48 and 40 blows without it)
# Prints one line each and exits 1 if any fails.
here=$(cd "$(dirname "$0")" && pwd)
tmnt=${TMNT_PORT:-$(dirname "$(dirname "$here")")/tmnt-port}    # (TMNT_PORT: another checkout of the engine, as a worktree of it)
results=$(mktemp -d) || exit 1
cd "$tmnt" || exit 1

frame=1600
while [ "$frame" -le 13000 ]; do
	echo "$frame press attack1"
	frame=$((frame + 8))
done > "$results/attack.txt"
for run in cheats no_cheats; do
	mkdir -p "$results/$run.pictures"    # (a picture at the end: the console says its state with it)
	TMNT_CPU_LOG=1 build/bin/tmnt_console_headless --assets assets --actions "$here/console_$run.txt" \
		--script "$results/attack.txt" --frames 13000 --video-dump 12990 --video-dir "$results/$run.pictures" \
		> "$results/$run" 2>&1 &
done
TMNT_CHEATS=one_hit TMNT_NO_TEAM=1 TMNT_STAGE=1 TMNT_CHARACTERS=4,5,6,7 TMNT_GOONS_LOG=1 build/bin/tmnt_game_headless \
	--script "$here/stages.txt" --frames 14000 2> "$results/wrestler" >/dev/null &
TMNT_CHEATS=one_hit TMNT_NO_TEAM=1 TMNT_STAGE=2 TMNT_CHARACTERS=4,5,6,7 TMNT_GOONS_LOG=1 build/bin/tmnt_game_headless \
	--script "$here/stages.txt" --frames 18000 2> "$results/balloon" >/dev/null &
wait

# (a run's seconds with player 1 in, his fewest bars and lives then, and his last score, in decimal)
summary() {
	sed -n 's/^cpu 1 frame [0-9]*: level [0-9]* at \([-0-9]*,[-0-9]*\) routine [0-9]* bars \([0-9]*\) lives \([0-9a-f]*\) score \([0-9a-f]*\),.*/\1 \2 \3 \4/p' "$1" \
		| awk 'function hex(s,   i, n) { n = 0; for (i = 1; i <= length(s); i++) n = 16 * n + index("0123456789abcdef", substr(s, i, 1)) - 1; return n }
			$1 != "0,0" { seconds++; if (seconds == 1 || $2 + 0 < bars) bars = $2 + 0; if (seconds == 1 || hex($3) < lives) lives = hex($3); score = hex($4) }
			END { printf "%d %d %d %d\n", seconds, bars, lives, score }'
}
bad=0
on_state=$(grep -o "cheats[a-z -]*$" "$results/cheats" | tail -1)
off_state=$(grep -o "cheats[a-z -]*$" "$results/no_cheats" | tail -1)
set -- $(summary "$results/cheats")
on_seconds=$1 on_bars=$2 on_lives=$3 on_score=$4
set -- $(summary "$results/no_cheats")
off_seconds=$1 off_bars=$2 off_lives=$3 off_score=$4

if [ "$on_state" = "cheats lives health one-hit" ] && [ "$on_seconds" -gt 100 ] && [ "$on_bars" -eq 10 ] && [ "$on_lives" -ge 5 ] \
	&& [ "$on_score" -gt "$off_score" ]; then verdict=passed; else verdict=FAILED; bad=1; fi
echo "cheats: $verdict ${on_state:-NO STATE}: $on_seconds seconds in play, his health at least $on_bars bars and his lives $on_lives, scoring $on_score (without them $off_score)"
if [ "$off_state" = "cheats none" ] && [ "$off_seconds" -gt 10 ] && [ "$off_bars" -lt 10 ] && [ "$off_lives" -lt 5 ]; then verdict=passed; else verdict=FAILED; bad=1; fi
echo "none: $verdict ${off_state:-NO STATE}: $off_seconds seconds in play, his health down to $off_bars bars and his lives to $off_lives"
wrestler_hits=$(grep -c "the wrestler is hit" "$results/wrestler")
wrestler_beaten=$(grep -c "the wrestler is beaten" "$results/wrestler")
balloon_hits=$(grep -c "the Krusty balloon is hit" "$results/balloon")
balloon_beaten=$(grep -c "the Krusty balloon lands beaten" "$results/balloon")
if [ "$wrestler_beaten" -ge 1 ] && [ "$wrestler_hits" -eq 1 ] && [ "$balloon_beaten" -ge 1 ] && [ "$balloon_hits" -eq 1 ]; then
	verdict=passed; else verdict=FAILED; bad=1; fi
echo "bosses: $verdict the wrestler $([ "$wrestler_beaten" -ge 1 ] && echo beaten || echo NOT BEATEN) (blows landed: $wrestler_hits), the Krusty balloon $([ "$balloon_beaten" -ge 1 ] && echo beaten || echo NOT BEATEN) (blows landed: $balloon_hits)"
[ "$bad" = 0 ] && rm -rf "$results" || echo "(the runs' logs: $results)"
exit "$bad"
