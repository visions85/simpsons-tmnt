#!/bin/sh
# MOD test: the CPU players (src/system/mod_cpu.c), in tmnt-port's headless runners (build them first: mod/build.sh).
#   levels      a CPU player alone on the turtles' first stage (TMNT_CPU=1:1, then 1:8; mod/tests/cpu_alone.txt, a
#               game started and left to it, and three more started 13, 26 and 39 frames later): over the four,
#               level 8 scores more than twice what level 1 does, and lasts longer
#   comeback    a level-1 CPU player beside a player whose lives are kept up (cpu_beside.txt), its three minutes out
#               600 frames (TMNT_CPU_COOL): it runs out of lives and comes back in, 600 frames (and its join) later
#   choice      TMNT's choice (console_cpu.txt): down adds a CPU player on seat 2, set to level 8, and one on seat 3,
#               set to level 1; both in the game at those levels, playing beside player 1
#   remove      TMNT's next choice (console_cpu_remove.txt): the last game's CPU player is back on it, in the game
#               when player 1 picks; the jump of player 1 (who opened the choice) takes it away, and it stays away
#               when the choice is left and opened again
#   join        player 2's START in a game beside six CPU players (console_cpu_join.txt): he comes in on the free
#               seat, the eighth, the CPU players playing on; beside seven (every seat taken) he takes over his own
#               seat's CPU player; and on the choice, as player 1 still sets up a CPU player on seat 2, his START takes
#               that seat (console_cpu_takeover_choice.txt)
#   hold        player 2 beside one CPU player (seat 2) and free seats (console_cpu_hold.txt): his START held takes
#               the CPU player over; tapped, he comes in on seat 3 beside it
#   specials   in the levels' games: level 1 makes no special attack, level 8 as many at a boss as elsewhere or more
#   team        on Springfield a level-6 CPU player as Homer beside a player's Marge standing still (cpu_alone.txt, its
#               player 1 standing): it goes to her and they team up
#   no team     the same with a level-8 CPU player as Leonardo beside Marge, and as Homer beside a player's Leonardo:
#               neither goes to team up, nor teams up
#   continues   TMNT's SPLINTER WAY (console_cpu_way.txt) with a level-1 CPU player beside player 1, whose lives are
#               kept up (cpu_way_lives.txt), its three minutes out 60 frames: it comes back three times (its
#               continues), and then not, player 1 still playing on
#   food        in the levels' games and four level-8 CPU players as the other game's characters on Moe's Tavern (their
#               lives kept up: cpu_four.txt): they go for food only when hurt, never with their health full; and they
#               play the stage through to its end (going for food they cannot get to, as on top of its bar, they let
#               it be after a while)
# Prints one line each and exits 1 if any fails.
here=$(cd "$(dirname "$0")" && pwd)
tmnt=${TMNT_PORT:-$(dirname "$(dirname "$here")")/tmnt-port}    # (TMNT_PORT: another checkout of the engine, as a worktree of it)
results=$(mktemp -d) || exit 1
cd "$tmnt" || exit 1

for k in 0 1 2 3; do
	awk -v k="$k" '/^[0-9]/ {$1 = $1 + 13 * k} {print}' "$here/cpu_alone.txt" > "$results/alone$k.txt"
	TMNT_CPU=1:1 TMNT_CPU_LOG=1 build/bin/tmnt_game_headless --script "$results/alone$k.txt" --frames 20000 2> "$results/one$k" >/dev/null &
	TMNT_CPU=1:8 TMNT_CPU_LOG=1 build/bin/tmnt_game_headless --script "$results/alone$k.txt" --frames 20000 2> "$results/eight$k" >/dev/null &
done
TMNT_CPU=2:1 TMNT_CPU_COOL=600 TMNT_CPU_LOG=1 build/bin/tmnt_game_headless --script "$here/cpu_beside.txt" --frames 12000 \
	2> "$results/comeback" >/dev/null &
TMNT_CPU_LOG=1 build/bin/tmnt_console_headless --assets assets --actions "$here/console_cpu.txt" --frames 4000 \
	> "$results/choice" 2>&1 &
grep -v ' back$' "$here/console_cpu_remove.txt" > "$results/kept.txt"
mkdir -p "$results/remove_frames" "$results/kept_frames"
build/bin/tmnt_console_headless --assets assets --actions "$here/console_cpu_remove.txt" --frames 3700 \
	--video-dump 1990 3600 --video-dir "$results/remove_frames" > "$results/remove" 2>&1 &
build/bin/tmnt_console_headless --assets assets --actions "$results/kept.txt" --frames 3700 \
	--video-dump 3600 --video-dir "$results/kept_frames" > "$results/kept" 2>&1 &
mkdir -p "$results/takeover_frames" "$results/join_frames" "$results/full_frames"
awk '/^1400 accept/ {print "1300 down"; print "1350 accept"; print "1450 accept"; next} {print}' "$here/console_cpu_join.txt" \
	> "$results/full.txt"
TMNT_CPU_LOG=1 build/bin/tmnt_console_headless --assets assets --actions "$here/console_cpu_join.txt" --frames 2700 \
	--video-dump 2600 --video-dir "$results/join_frames" > "$results/join" 2>&1 &
TMNT_CPU_LOG=1 build/bin/tmnt_console_headless --assets assets --actions "$results/full.txt" --frames 2700 \
	--video-dump 2600 --video-dir "$results/full_frames" > "$results/full" 2>&1 &
sed 's/^1500 start 2 60$/1500 start 2/' "$here/console_cpu_hold.txt" > "$results/tap.txt"
mkdir -p "$results/hold_frames" "$results/tap_frames"
TMNT_CPU_LOG=1 build/bin/tmnt_console_headless --assets assets --actions "$here/console_cpu_hold.txt" --frames 2700 \
	--video-dump 2600 --video-dir "$results/hold_frames" > "$results/hold" 2>&1 &
TMNT_CPU_LOG=1 build/bin/tmnt_console_headless --assets assets --actions "$results/tap.txt" --frames 2700 \
	--video-dump 2600 --video-dir "$results/tap_frames" > "$results/tap" 2>&1 &
build/bin/tmnt_console_headless --assets assets --actions "$here/console_cpu_takeover_choice.txt" --frames 2100 \
	--video-dump 2000 --video-dir "$results/takeover_frames" > "$results/takeover_choice" 2>&1 &
TMNT_STAGE=1 TMNT_CHARACTERS=6,7 TMNT_CPU=2:6 TMNT_CPU_LOG=1 build/bin/tmnt_game_headless --script "$here/cpu_alone.txt" \
	--frames 9000 2> "$results/team" >/dev/null &
TMNT_STAGE=1 TMNT_CHARACTERS=6,0 TMNT_CPU=2:8 TMNT_CPU_LOG=1 build/bin/tmnt_game_headless --script "$here/cpu_alone.txt" \
	--frames 9000 2> "$results/turtle_cpu" >/dev/null &
TMNT_STAGE=1 TMNT_CHARACTERS=0,7 TMNT_CPU=2:8 TMNT_CPU_LOG=1 build/bin/tmnt_game_headless --script "$here/cpu_alone.txt" \
	--frames 9000 2> "$results/turtle_player" >/dev/null &
TMNT_STAGE=5 TMNT_CHARACTERS=4,5,6,7 TMNT_CPU=1:8,2:8,3:8,4:8 TMNT_CPU_LOG=1 TMNT_STAGE_LOG=1 build/bin/tmnt_game_headless \
	--script "$here/cpu_four.txt" --frames 14000 2> "$results/moes" >/dev/null &
TMNT_CPU_COOL=60 TMNT_CPU_LOG=1 build/bin/tmnt_console_headless --assets assets --actions "$here/console_cpu_way.txt" \
	--script "$here/cpu_way_lives.txt" --frames 110000 > "$results/way" 2>&1 &
wait

# (a level's four runs: the mean of the last frame seat 1 was in play, and of its score then (the log's, in hex))
mean() {
	for k in 0 1 2 3; do grep "^cpu 1 frame [0-9]*: level" "$results/$1$k" | tail -1; done | awk '
		function hex(text,   n, i, c) { n = 0; for (i = 1; i <= length(text); i++) { c = index("0123456789abcdef", substr(tolower(text), i, 1));
			if (c == 0) break; n = n * 16 + c - 1 } return n }
		{for (i = 1; i <= NF; i++) if ($i == "score") s = $(i + 1); f += $4; t += hex(s); n++}
		END {if (n) printf "%d %d\n", f / n, t / n; else print "0 0"}'
}
set -- $(mean one) $(mean eight)
if [ "$4" -gt $(($2 * 2)) ] && [ "$3" -gt "$1" ]; then verdict=passed; bad=0; else verdict=FAILED; bad=1; fi
echo "levels: $verdict over four games level 1 lasted to frame $1 scoring $2, level 8 to $3 scoring $4"

back=$(grep '^cpu 2 frame [0-9]*: level' "$results/comeback" | awk '{f = $4 + 0; if (p && f - p > 60) { n++; if (f - p >= 600 && f - p <= 800) good++ } p = f}
	END {printf "%d %d", n, good}')
set -- $back
if [ "$1" -ge 1 ] && [ "$1" = "$2" ]; then verdict=passed; else verdict=FAILED; bad=1; fi
echo "comeback: $verdict out of lives $1 times, back each time 600 to 800 frames later: $2"

two=$(grep -c '^cpu 2 frame [0-9]*: level 8 at [1-9]' "$results/choice")
three=$(grep -c '^cpu 3 frame [0-9]*: level 1 at [1-9]' "$results/choice")
one=$(grep -c '^cpu 1 frame [0-9]*: level 0 at [1-9]' "$results/choice")
if [ "$two" -gt 10 ] && [ "$three" -gt 10 ] && [ "$one" -gt 10 ]; then verdict=passed; else verdict=FAILED; bad=1; fi
echo "choice: $verdict seat 2 in play at level 8 ($two seconds), seat 3 at level 1 ($three), player 1 ($one)"

first=$(grep -c '^frame 1990: page game.*slots 0 1 -1 -1,' "$results/remove")
kept=$(grep -c '^frame 3600: page game.*slots 0 1 -1 -1,' "$results/kept")
gone=$(grep -c '^frame 3600: page game.*slots 0 -1 -1 -1,' "$results/remove")
if [ "$first$kept$gone" = 111 ]; then verdict=passed; else verdict=FAILED; bad=1; fi
echo "remove: $verdict a CPU player on seat 2 in the first game ($first), back in the next one picked as it was ($kept)," \
	"out of it once player 1's jump took it away on the choice ($gone)"

eighth=$(grep -c '^frame 2600: page game.*slots 0 7 2 3,.*slots 5-8 4 5 6 -1,' "$results/join")
in_play=$(awk '/^cpu 8 frame [0-9]*: level 0 at [1-9]/ && $4 + 0 > 2100' "$results/join" | wc -l)
cpus=$(awk '/^cpu [2-7] frame [0-9]*: level 4 at/ && $4 + 0 > 2100 {print $2}' "$results/join" | sort -u | wc -l)
own=$(awk '/^cpu 2 frame [0-9]*: level/ && $4 + 0 > 2100' "$results/full" | grep -c ': level 0 at')
still=$(awk '/^cpu 2 frame [0-9]*: level [1-8] at/ && $4 + 0 > 2100' "$results/full" | wc -l)
joined=$(grep -c '^frame 2000: page game.*slots 0 1 -1 -1, coins 1 1 ' "$results/takeover_choice")
if [ "$eighth" = 1 ] && [ "$in_play" -gt 3 ] && [ "$cpus" = 6 ] && [ "$own" -gt 3 ] && [ "$still" = 0 ] && [ "$joined" = 1 ]; then
	verdict=passed; else verdict=FAILED; bad=1; fi
echo "join: $verdict beside six CPU players player 2 came in on seat 8 ($eighth, $in_play seconds in play, the $cpus CPU" \
	"players on); beside seven he took over seat 2 ($own seconds, its CPU player $still after); on the choice ($joined)"

held=$(grep -c '^frame 2600: page game.*slots 0 1 -1 -1,' "$results/hold")
taken=$(awk '/^cpu 2 frame [0-9]*: level [1-8] at/ && $4 + 0 > 1600' "$results/hold" | wc -l)
tapped=$(grep -c '^frame 2600: page game.*slots 0 2 -1 -1,' "$results/tap")
beside=$(awk '/^cpu 2 frame [0-9]*: level 4 at [1-9]/ && $4 + 0 > 1600' "$results/tap" | wc -l)
if [ "$held" = 1 ] && [ "$taken" = 0 ] && [ "$tapped" = 1 ] && [ "$beside" -gt 3 ]; then verdict=passed; else verdict=FAILED; bad=1; fi
echo "hold: $verdict player 2's START held took seat 2's CPU player over ($held, the CPU player $taken seconds after);" \
	"tapped, he came in on seat 3 ($tapped), the CPU player playing on beside him ($beside seconds)"

none=$(cat "$results"/one? | grep -c ': special attack')
at_boss=$(cat "$results"/eight? | grep -c ': special attack at a boss$')
elsewhere=$(cat "$results"/eight? | grep -c ': special attack$')
if [ "$none" = 0 ] && [ "$at_boss" -ge "$elsewhere" ]; then verdict=passed; else verdict=FAILED; bad=1; fi
echo "specials: $verdict level 1 made $none, level 8 $at_boss at a boss and $elsewhere elsewhere"

went=$(grep -c '^cpu 2 frame [0-9]*: goes to team up' "$results/team")
teamed=$(grep -c '^cpu 2 frame [0-9]*: teamed up' "$results/team")
if [ "$went" -ge 1 ] && [ "$teamed" -ge 1 ]; then verdict=passed; else verdict=FAILED; bad=1; fi
echo "team: $verdict the CPU player (Homer) went to team up with player 1 (Marge) $went times, teamed up $teamed times"

set -- $(grep -c '^cpu 2 frame [0-9]*: goes to team up' "$results/turtle_cpu") $(grep -c '^cpu 2 frame [0-9]*: teamed up' "$results/turtle_cpu") \
	$(grep -c '^cpu 2 frame [0-9]*: goes to team up' "$results/turtle_player") $(grep -c '^cpu 2 frame [0-9]*: teamed up' "$results/turtle_player")
in_play=$(grep -c '^cpu 2 frame [0-9]*: level 8 at [1-9]' "$results/turtle_cpu")
in_play2=$(grep -c '^cpu 2 frame [0-9]*: level 8 at [1-9]' "$results/turtle_player")
if [ "$1$2$3$4" = 0000 ] && [ "$in_play" -gt 30 ] && [ "$in_play2" -gt 30 ]; then verdict=passed; else verdict=FAILED; bad=1; fi
echo "no team: $verdict a CPU Leonardo beside Marge went to team up $1 times and teamed up $2 ($in_play seconds in play);" \
	"a CPU Homer beside Leonardo $3 and $4 ($in_play2 seconds)"

# (its comebacks: gaps of more than a second between its lines, the frame counter going round at 65536; then the
# lines of player 1 after its last)
set -- $(awk '/^cpu 2 frame [0-9]*: level/ {f = $4 + 0; if (p && (f - p > 60 || (f < p && f + 65536 - p > 60))) n++; p = f; after = 0}
	/^cpu 1 frame [0-9]*: level/ {after++} END {printf "%d %d", n, after}' "$results/way")
if [ "$1" = 3 ] && [ "$2" -ge 50 ]; then verdict=passed; else verdict=FAILED; bad=1; fi
echo "continues: $verdict came back $1 times (3 continues), out for good while player 1 played $2 seconds more"
hungry=$(cat "$results"/eight? "$results/moes" | grep -c ': goes for food (')
full=$(cat "$results"/eight? "$results/moes" | grep -c ': goes for food (10 bars)')
let_be=$(cat "$results"/eight? "$results/moes" | grep -c ': lets food it cannot get to be')
over=$(grep -c 'the stage is over' "$results/moes")
if [ "$full" = 0 ] && [ "$hungry" -ge 1 ] && [ "$over" -ge 1 ]; then verdict=passed; else verdict=FAILED; bad=1; fi
echo "food: $verdict went for food $hungry times, $full of them with health full, let $let_be be; four CPU players at" \
	"Moe's Tavern $([ "$over" -ge 1 ] && echo "to its end" || echo "NOT TO ITS END")"
[ "$bad" = 0 ] && rm -rf "$results" || echo "(the runs' logs: $results)"
exit "$bad"
