#!/bin/sh
# MOD test: the CPU players (src/system/mod_cpu.c), in tmnt-port's headless runners (build them first: mod/build.sh).
#   levels      a CPU player alone on the turtles' first stage (TMNT_CPU=1:1, then 1:8; mod/tests/cpu_alone.txt, a
#               game started and left to it): level 8 scores more than level 1, and lasts as long or longer
#   comeback    a level-1 CPU player beside a player whose lives are kept up (cpu_beside.txt), its three minutes out
#               600 frames (TMNT_CPU_COOL): it runs out of lives and comes back in, 600 frames (and its join) later
#   choice      TMNT's choice (console_cpu.txt): down adds a CPU player on seat 2, set to level 8, and one on seat 3,
#               set to level 1; both in the game at those levels, playing beside player 1
# Prints one line each and exits 1 if any fails.
here=$(cd "$(dirname "$0")" && pwd)
tmnt=$(dirname "$(dirname "$here")")/tmnt-port
results=$(mktemp -d) || exit 1
cd "$tmnt" || exit 1

TMNT_CPU=1:1 TMNT_CPU_LOG=1 build/bin/tmnt_game_headless --script "$here/cpu_alone.txt" --frames 20000 2> "$results/one" >/dev/null &
TMNT_CPU=1:8 TMNT_CPU_LOG=1 build/bin/tmnt_game_headless --script "$here/cpu_alone.txt" --frames 20000 2> "$results/eight" >/dev/null &
TMNT_CPU=2:1 TMNT_CPU_COOL=600 TMNT_CPU_LOG=1 build/bin/tmnt_game_headless --script "$here/cpu_beside.txt" --frames 12000 \
	2> "$results/comeback" >/dev/null &
TMNT_CPU_LOG=1 build/bin/tmnt_console_headless --assets assets --actions "$here/console_cpu.txt" --frames 4000 \
	> "$results/choice" 2>&1 &
wait

# (a seat's last line in play: its frame and score)
last() {
	grep "^cpu $2 frame [0-9]*: level" "$results/$1" | tail -1 | awk '{for (i = 1; i <= NF; i++) if ($i == "score") s = $(i + 1);
		printf "%d %d\n", $4, s}'
}
set -- $(last one 1) $(last eight 1)
if [ "${4:-0}" -gt "${2:-0}" ] && [ "${3:-0}" -ge "${1:-0}" ]; then verdict=passed; bad=0; else verdict=FAILED; bad=1; fi
echo "levels: $verdict level 1 lasted to frame ${1:-none} scoring ${2:-0}, level 8 to ${3:-none} scoring ${4:-0}"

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
[ "$bad" = 0 ] && rm -rf "$results" || echo "(the runs' logs: $results)"
exit "$bad"
