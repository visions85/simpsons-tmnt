#!/bin/sh
# MOD test: the turtles' NES look (mod/tools/nes_turtles.py, build_simpsons.py's nes_turtle_block,
# runtime/src/mod_characters.c's mod_animation), in tmnt-port's headless runners (build them first: mod/build.sh).
# Skipped when the look was not made (no NES ROM: mod/build/nes_turtles).
#   choice    TMNT's choice (console_nes.txt): player 2 holds START on Donatello, player 1 taps it on Leonardo; in
#             the game seat 2 has the NES look and seat 1 not (the console's state: "NES looks 02")
#   cpu       the same with CPU players (console_cpu_nes.txt): one on seat 2 set up with START held on its turtle,
#             one on seat 3 with START tapped; in the game seat 2 has the NES look, its sounds playing, and seat 3 not
#   look      the turtles' first stage played the same (mod/tests/scroll.txt) with and without TMNT_NES=1: its
#             pictures differ, and the game the same (the turtle's place and the score every second, from the CPU
#             players' log of the seats in play)
#   sounds    in those two runs, the NES look's sounds (sounds.bin's 25 to 29: swing, blow landing, enemy beaten, hurt,
#             knocked down) played with it, its swing among them, and none without it
# Prints one line each and exits 1 if any fails.
here=$(cd "$(dirname "$0")" && pwd)
tmnt=${TMNT_PORT:-$(dirname "$(dirname "$here")")/tmnt-port}    # (TMNT_PORT: another checkout of the engine, as a worktree of it)
if [ ! -f "$here/../build/nes_turtles/turtle3.npz" ]; then
	echo "the NES look: skipped (not made: mod/build/nes_turtles)"
	exit 0
fi
results=$(mktemp -d) || exit 1
cd "$tmnt" || exit 1

build/bin/tmnt_console_headless --assets assets --actions "$here/console_nes.txt" --frames 2000 --video-dump 1990 \
	--video-dir "$results" > "$results/choice" 2>&1 &
TMNT_SOUND_LOG=1 build/bin/tmnt_console_headless --assets assets --actions "$here/console_cpu_nes.txt" --frames 2400 --video-dump 2390 \
	--video-dir "$results" > "$results/cpu" 2>&1 &
TMNT_SOUND_LOG=1 TMNT_CPU_LOG=1 build/bin/tmnt_game_headless --script "$here/scroll.txt" --frames 4000 --video-hashes "$results/own.v" \
	2> "$results/own" >/dev/null &
TMNT_NES=1 TMNT_SOUND_LOG=1 TMNT_CPU_LOG=1 build/bin/tmnt_game_headless --script "$here/scroll.txt" --frames 4000 --video-hashes "$results/nes.v" \
	2> "$results/nes" >/dev/null &
wait

bad=0
looks=$(grep -o "NES looks [0-9A-F]*" "$results/choice" | tail -1)
if [ "$looks" = "NES looks 02" ]; then verdict=passed; else verdict=FAILED; bad=1; fi
echo "choice: $verdict ${looks:-NO STATE} (seat 2 held START, seat 1 tapped it)"

looks=$(grep -o "NES looks [0-9A-F]*" "$results/cpu" | tail -1)
slots=$(grep -o "turtle [0-9]*, slots [-0-9]* [-0-9]* [-0-9]*" "$results/cpu" | tail -1 | sed "s/.*, //")
sounds=$(grep -cE '^voice (25|26|27|28|29)$' "$results/cpu")
if [ "$looks" = "NES looks 02" ] && [ "$slots" = "slots 0 1 2" ] && [ "$sounds" -gt 0 ]; then verdict=passed; else verdict=FAILED; bad=1; fi
echo "cpu: $verdict ${looks:-NO STATE}, ${slots:-NO SLOTS}, its sounds $sounds times (CPU seat 2 set up with START held, seat 3 tapped)"

differ=$(cmp -l "$results/own.v" "$results/nes.v" 2>/dev/null | wc -l | tr -d " ")
same=$(grep '^cpu 1 frame' "$results/own" | sed 's/, inputs.*//' > "$results/own.play"; grep '^cpu 1 frame' "$results/nes" \
	| sed 's/, inputs.*//' > "$results/nes.play"; cmp -s "$results/own.play" "$results/nes.play" && echo yes || echo no)
seconds=$(wc -l < "$results/nes.play" | tr -d " ")
if [ "$differ" -gt 0 ] && [ "$same" = yes ] && [ "$seconds" -gt 10 ]; then verdict=passed; else verdict=FAILED; bad=1; fi
echo "look: $verdict the pictures differ ($differ bytes of their hashes), the game the same ($same, $seconds seconds of seat 1)"

nes=$(grep -cE '^voice (25|26|27|28|29)$' "$results/nes")
swings=$(grep -c '^voice 25$' "$results/nes")
own=$(grep -cE '^voice (25|26|27|28|29)$' "$results/own")
if [ "$swings" -gt 0 ] && [ "$own" = 0 ]; then verdict=passed; else verdict=FAILED; bad=1; fi
echo "sounds: $verdict the NES look's sounds $nes times with it ($swings swings), $own without"
[ "$bad" = 0 ] && rm -rf "$results" || echo "(the runs' logs: $results)"
exit "$bad"
