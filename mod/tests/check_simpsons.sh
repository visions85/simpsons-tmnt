#!/bin/sh
# The Simpsons played as itself (tmnt-port's runtime/src/mod_simpsons_game.c, mod_attract.c, console/simpsons.c):
#   exactness  its own control scripts (simpsons-decomp's tests/controls/: the attract, one_player, four_players,
#              eeprom_reset, test_options and stage1; all of them with ALL=1) run in this game
#              (tmnt_console_headless --simpsons-script) and by its decompilation's own simpsons_game_headless (mod/build.sh
#              builds it): the same state, picture and sound hashes on every frame
#   restart    the attract powered on again at its frame 1500: from there the same hashes as a fresh run's
#   game       from the menus (console_simpsons_join.txt): its title, its ARCADE, Homer on the choice; he plays at his seat
#              (its second); player 2's START brings him in at the first free one (Marge's); the pause's QUIT GAME, the menu
#   game over  the same game left alone (console_simpsons.txt): its game over brings the menus back by themselves (the
#              menu, or the attract after a while on it)
#   settings   OPTIONS > MOD > SIMPSONS SETTINGS (console_simpsons_settings.txt): its test mode, its difficulty set to EASY
#              (simpsons_settings.txt), the pause's QUIT GAME back to OPTIONS > MOD; its EEPROM written
#              (--simpsons-eeprom): the factory one but the difficulty (68's fifth, 6C: EASY, 00) and its sum (7F)
# Prints one line each and exits 1 if any fails.
here=$(cd "$(dirname "$0")" && pwd)
root=$(dirname "$(dirname "$here")")
tmnt=${TMNT_PORT:-$root/tmnt-port}    # (TMNT_PORT: another checkout of the engine, as a worktree of it)
simpsons=${SIMPSONS_DECOMP:-}
for candidate in "$tmnt/games/simpsons-decomp" "$root/tmnt-port/games/simpsons-decomp" "$root/simpsons-decomp"; do
	if [ -z "$simpsons" ] && [ -x "$candidate/build/bin/simpsons_game_headless" ]; then
		simpsons=$candidate
	fi
done
if [ -z "$simpsons" ]; then
	echo "the Simpsons decompilation's simpsons_game_headless is not built (mod/build.sh): skipped"
	exit 0
fi
results=$(mktemp -d) || exit 1
cd "$tmnt" || exit 1
bad=0

# (a scenario's frames: its script's 'end', else its last line's frame and 600 more)
frames_of() {
	end=$(grep -m1 -E "^[0-9]+ +end" "$1" | awk '{print $1}')
	[ -n "$end" ] && echo "$end" || grep -E "^[0-9]+" "$1" | tail -1 | awk '{print $1 + 600}'
}

scenarios="attract one_player four_players eeprom_reset test_options stage1"
if [ -n "$ALL" ]; then
	scenarios=$(cd "$simpsons/tests/controls" && ls *.txt | sed 's/\.txt$//')
fi
for scenario in $scenarios; do
	script="$simpsons/tests/controls/$scenario.txt"
	frames=$(frames_of "$script")
	(
		(cd "$simpsons" && build/bin/simpsons_game_headless --script "$script" --frames "$frames" --hashes "$results/$scenario.a.state" \
			--video-hashes "$results/$scenario.a.video" --sound-hashes "$results/$scenario.a.sound" > /dev/null 2>&1) &
		build/bin/tmnt_console_headless --assets assets --simpsons-script "$script" --simpsons-frames "$frames" \
			--simpsons-hashes "$results/$scenario.p.state" --simpsons-video-hashes "$results/$scenario.p.video" \
			--simpsons-sound-hashes "$results/$scenario.p.sound" > /dev/null 2>&1
		wait
	) &
done
build/bin/tmnt_console_headless --assets assets --simpsons-script "$simpsons/tests/controls/attract.txt" --simpsons-frames 3000 \
	--simpsons-restart-at 1500 --simpsons-hashes "$results/restart.state" --simpsons-video-hashes "$results/restart.video" \
	--simpsons-sound-hashes "$results/restart.sound" > /dev/null 2>&1 &
mkdir -p "$results/game" "$results/over" "$results/settings"
build/bin/tmnt_console_headless --assets assets --actions "$here/console_simpsons_join.txt" --frames 2700 \
	--video-dump 2290 2590 2690 --video-dir "$results/game" > "$results/game.out" 2>&1 &
TMNT_STAGE_LOG=1 build/bin/tmnt_console_headless --assets assets --actions "$here/console_simpsons.txt" --frames 10000 \
	--video-dump 9990 --video-dir "$results/over" > "$results/over.out" 2> "$results/over.err" &
build/bin/tmnt_console_headless --assets assets --actions "$here/console_simpsons_settings.txt" \
	--script "$here/simpsons_settings.txt" --simpsons-eeprom "$results/settings/simpsons.eeprom" --frames 2400 \
	--video-dump 2290 2390 --video-dir "$results/settings" > "$results/settings.out" 2>&1 &
wait

passed=0
for scenario in $scenarios; do
	same=yes
	for kind in state video sound; do
		if ! [ -s "$results/$scenario.a.$kind" ] || ! cmp -s "$results/$scenario.a.$kind" "$results/$scenario.p.$kind"; then
			same="no ($kind from line $(cmp "$results/$scenario.a.$kind" "$results/$scenario.p.$kind" 2>&1 | grep -o 'line [0-9]*' | cut -d' ' -f2))"
			break
		fi
	done
	if [ "$same" = yes ]; then
		passed=$((passed + 1))
	else
		echo "exactness: FAILED $scenario: $same"
		bad=1
	fi
done
[ "$bad" = 0 ] && echo "exactness: passed $passed scenarios the same on every frame (state, picture, sound)"

restart=passed
for kind in state video sound; do
	head -n 1500 "$results/attract.a.$kind" > "$results/fresh.$kind"
	head -n 1500 "$results/restart.$kind" > "$results/before.$kind"
	tail -n +1501 "$results/restart.$kind" | head -n 1500 > "$results/after.$kind"
	if ! cmp -s "$results/fresh.$kind" "$results/before.$kind" || ! cmp -s "$results/fresh.$kind" "$results/after.$kind"; then
		restart=FAILED
		bad=1
	fi
done
echo "restart: $restart powered on again at its frame 1500, the same as a fresh run from there ($(wc -l < "$results/restart.state") frames)"

line() { grep "^frame $1:" "$2" | sed 's/^[^:]*: //'; }
g1=$(line 2290 "$results/game.out"); g2=$(line 2590 "$results/game.out"); g3=$(line 2690 "$results/game.out")
if echo "$g1" | grep -q "page simpsons, .*simpsons game playing.*players 02.*seats -1 0 -1 -1" \
	&& echo "$g2" | grep -q "players 03.*seats 1 0 -1 -1" && echo "$g3" | grep -q "^page menu"; then
	verdict=passed
else
	verdict=FAILED
	bad=1
fi
echo "game: $verdict Homer at his seat ($(echo "$g1" | grep -o 'players [0-9A-F]*')), player 2 in at Marge's ($(echo "$g2" | grep -o 'players [0-9A-F]*')), QUIT GAME: $(echo "$g3" | grep -o '^page [a-z]*')"

over=$(grep -o "frame [0-9]*: the other game itself: over" "$results/over.err" | head -1 | cut -d: -f1)
o1=$(line 9990 "$results/over.out")
if [ -n "$over" ] && echo "$o1" | grep -q -E "^page (menu|attract).*simpsons held"; then verdict=passed; else verdict=FAILED; bad=1; fi
echo "game over: $verdict its game over at ${over:-NEVER}, then $(echo "$o1" | grep -o '^page [a-z]*')"

s1=$(line 2290 "$results/settings.out"); s2=$(line 2390 "$results/settings.out")
changes=$(python3 - "$results/settings/simpsons.eeprom" "$tmnt/assets/simpsons/game/eeprom.txt" <<'EOF'
import re, sys
try:
    saved = open(sys.argv[1], 'rb').read()
    text = re.sub(r'#.*', '', open(sys.argv[2]).read())
    factory = [int(value, 16) for value in re.findall(r'\b[0-9A-Fa-f]{2}\b', text)][:128]
    print(' '.join('%02X:%02x>%02x' % (cell, factory[cell], saved[cell]) for cell in range(128) if factory[cell] != saved[cell]))
except Exception as problem:
    print('NONE (%s)' % problem)
EOF
)
if echo "$s1" | grep -q "simpsons settings test mode" && echo "$s2" | grep -q "^page mod" \
	&& echo "$changes" | grep -q "^6C:01>00 7F:"; then verdict=passed; else verdict=FAILED; bad=1; fi
echo "settings: $verdict its test mode, back to $(echo "$s2" | grep -o '^page [a-z]*'), its EEPROM's changes: ${changes:-none}"

[ "$bad" = 0 ] && rm -rf "$results" || echo "(the runs' logs: $results)"
exit "$bad"
