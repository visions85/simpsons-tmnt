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
#   japanese features  the Japanese set's features in the World set (OPTIONS > MOD > JAPANESE FEATURES), when the game is
#              built with that set's assets: every one on (--simpsons-japanese all) through its stage1 scenario, every
#              table and piece of that set's taken, its things put in and VITAL BONUS's count with that set's sound 3B
#              (SIMPSONS_JAPANESE_LOG); with a hammer given to each player at frame 2600, the far knock; through stage6,
#              Dreamland's count; through stage8, the ending's cast and the game over after it (GAME ENDS); no stop of
#              the program in any (every one off is the exactness above); CHARACTER CHOICE from the menus
#              (console_simpsons_choice.txt): player 2's START in the game, RIGHT twice, LEFT, attack: Bart's seat
# and its Japanese set (MAME's simpsons2pj, its own decompilation and library: --simpsons-version japan), when the game is
# built with it (assets/simpsons/game_japan) and that decompilation's simpsons_game_headless is (build/bin-jp):
#   japanese exactness  its own control scripts (its tests/controls/: attract, one_player and stage1 of them, or its first
#              three; all with ALL=1) here and there: the same hashes on every frame
#   japanese game       ARCADE (console_simpsons_japan.txt, simpsons_japan.txt): at once its own PLAYER SELECT, Homer
#              picked there; player 2's START during the first stage, in at its second seat, Bart picked; QUIT GAME
#   japanese settings   SIMPSONS SETTINGS (simpsons_settings_japan.txt): its test mode, its difficulty EASY, written into
#              its own EEPROM (6C and the sum 7F, as the World set's)
#   japanese version    OPTIONS > MOD > SIMPSONS VERSION: JAPAN from the menus (console_simpsons_version.txt), then its
#              SIMPSONS SETTINGS the Japanese set's test mode, back to OPTIONS > MOD
# Prints one line each and exits 1 if any fails.
here=$(cd "$(dirname "$0")" && pwd)
root=$(dirname "$(dirname "$here")")
tmnt=${TMNT_PORT:-$root/tmnt-port}    # (TMNT_PORT: another checkout of the engine, as a worktree of it)
simpsons=${SIMPSONS_DECOMP:-}
# (the first with its simpsons_game_headless built and its assets extracted, which it reads: a worktree's copy can
#  have the one without the other)
for candidate in "$tmnt/games/simpsons-decomp" "$root/tmnt-port/games/simpsons-decomp" "$root/simpsons-decomp"; do
	if [ -z "$simpsons" ] && [ -x "$candidate/build/bin/simpsons_game_headless" ] && [ -f "$candidate/assets/tiles/tiles.txt" ]; then
		simpsons=$candidate
	fi
done
if [ -z "$simpsons" ]; then
	echo "the Simpsons decompilation's simpsons_game_headless is not built, or its assets not extracted (mod/build.sh): skipped"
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
echo "restart: $restart powered on again at its frame 1500, the same as a fresh run from there ($(wc -l < "$results/restart.state" | tr -d " ") frames)"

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

# ---- the Japanese set's features in the World set ----
if [ ! -f "$tmnt/assets/simpsons/game_japan/eeprom.txt" ]; then
	echo "japanese features: skipped (the game is built without the Japanese set)"
else
	japanese_run() {    # (a scenario with every feature on, the features' log)
		SIMPSONS_JAPANESE_LOG=1 build/bin/tmnt_console_headless --assets assets --simpsons-japanese all \
			--simpsons-script "$1" --simpsons-frames "$2" 2>&1 > /dev/null
	}
	stage1="$simpsons/tests/controls/stage1.txt"
	features=$(japanese_run "$stage1" "$(frames_of "$stage1")")
	taken=$(echo "$features" | grep -c " the Japanese set's$")
	put=$(echo "$features" | grep -c "a spawn of type .. at .... into")
	counted=$(echo "$features" | grep -c "sound effect 3B")
	{ cat "$stage1"; for object in 4A80 4B40 4C00 4CC0; do echo "2600 poke $object 07"; done; } > "$results/hammers.txt"
	far=$(japanese_run "$results/hammers.txt" 4000)
	knocks=$(echo "$far" | grep -c "a far knock of")
	stage6=$(japanese_run "$simpsons/tests/controls/stage6.txt" "$(frames_of "$simpsons/tests/controls/stage6.txt")")
	dreamland=$(echo "$stage6" | grep -c "stage 6's count on that set's script")
	stage8=$(japanese_run "$simpsons/tests/controls/stage8.txt" "$(frames_of "$simpsons/tests/controls/stage8.txt")")
	ends=$(echo "$stage8" | grep -c "the ending's cast\|the game ends after the ending")
	stops=$(printf '%s\n%s\n%s\n%s\n' "$features" "$far" "$stage6" "$stage8" | grep -c "stopped")
	choice=$(TMNT_STAGE_LOG=1 build/bin/tmnt_console_headless --assets assets --simpsons-japanese choice \
		--actions "$here/console_simpsons_choice.txt" --frames 2720 2>&1 > /dev/null | grep -o "player 2 takes seat [0-9]")
	if [ "$taken" -ge 24 ] && [ "$put" -ge 1 ] && [ "$counted" -ge 1 ] && [ "$knocks" -ge 1 ] && [ "$dreamland" = 1 ] \
		&& [ "$ends" = 2 ] && [ "$stops" = 0 ] && [ "$choice" = "player 2 takes seat 3" ]; then
		verdict=passed
	else
		verdict=FAILED
		bad=1
	fi
	echo "japanese features: $verdict every one on through stage 1 ($taken of that set's tables and pieces taken, $put of its things put in, its count's sound $counted times), $knocks far knocks with hammers, Dreamland's count $dreamland, the ending's cast and the game's end $ends of 2, $stops stops; CHARACTER CHOICE: ${choice:-none} (Bart's)"
fi

# ---- the Japanese set ----
simpsonsj=${SIMPSONSJ_DECOMP:-}
for candidate in "$tmnt/games/simpsonsj-decomp" "$root/tmnt-port/games/simpsonsj-decomp" "$(dirname "$root")/simpsonsj-decomp"; do
	if [ -z "$simpsonsj" ] && [ -x "$candidate/build/bin-jp/simpsons_game_headless" ] && [ -f "$candidate/assets/tiles/tiles.txt" ]; then
		simpsonsj=$candidate
	fi
done
if [ -z "$simpsonsj" ] || [ ! -f "$tmnt/assets/simpsons/game_japan/eeprom.txt" ] \
	|| ! ls "$tmnt"/build/bin/*mod_simpsonsj_game* > /dev/null 2>&1; then
	echo "japanese: skipped (the game is built without the Japanese set, or its decompilation's build/bin-jp/simpsons_game_headless is not built)"
else
	jscenarios=""
	for scenario in attract one_player stage1; do
		[ -f "$simpsonsj/tests/controls/$scenario.txt" ] && jscenarios="$jscenarios $scenario"
	done
	[ -z "$jscenarios" ] && jscenarios=$(cd "$simpsonsj/tests/controls" && ls *.txt | head -3 | sed 's/\.txt$//' | tr '\n' ' ' | sed 's/^/ /; s/ $//')
	[ -n "$ALL" ] && jscenarios=$(cd "$simpsonsj/tests/controls" && ls *.txt | sed 's/\.txt$//' | tr '\n' ' ' | sed 's/^/ /; s/ $//')
	for scenario in $jscenarios; do
		script="$simpsonsj/tests/controls/$scenario.txt"
		frames=$(frames_of "$script")
		(
			(cd "$simpsonsj" && build/bin-jp/simpsons_game_headless --script "$script" --frames "$frames" \
				--hashes "$results/j_$scenario.a.state" --video-hashes "$results/j_$scenario.a.video" \
				--sound-hashes "$results/j_$scenario.a.sound" > /dev/null 2>&1) &
			build/bin/tmnt_console_headless --assets assets --simpsons-version japan --simpsons-script "$script" \
				--simpsons-frames "$frames" --simpsons-hashes "$results/j_$scenario.p.state" \
				--simpsons-video-hashes "$results/j_$scenario.p.video" --simpsons-sound-hashes "$results/j_$scenario.p.sound" \
				> /dev/null 2>&1
			wait
		) &
	done
	mkdir -p "$results/jgame" "$results/jsettings" "$results/jversion"
	build/bin/tmnt_console_headless --assets assets --simpsons-version japan --actions "$here/console_simpsons_japan.txt" \
		--script "$here/simpsons_japan.txt" --frames 2800 --video-dump 1290 2390 2590 2790 --video-dir "$results/jgame" \
		> "$results/jgame.out" 2>&1 &
	build/bin/tmnt_console_headless --assets assets --simpsons-version japan --actions "$here/console_simpsons_settings.txt" \
		--script "$here/simpsons_settings_japan.txt" --simpsons-eeprom "$results/jsettings/simpsons2pj.eeprom" --frames 2400 \
		--video-dump 2290 2390 --video-dir "$results/jsettings" > "$results/jsettings.out" 2>&1 &
	TMNT_STAGE_LOG=1 build/bin/tmnt_console_headless --assets assets --actions "$here/console_simpsons_version.txt" \
		--frames 2400 --video-dump 2290 2390 --video-dir "$results/jversion" > "$results/jversion.out" 2> "$results/jversion.err" &
	wait

	jbad=0
	passed=0
	for scenario in $jscenarios; do
		same=yes
		for kind in state video sound; do
			if ! [ -s "$results/j_$scenario.a.$kind" ] || ! cmp -s "$results/j_$scenario.a.$kind" "$results/j_$scenario.p.$kind"; then
				same="no ($kind from line $(cmp "$results/j_$scenario.a.$kind" "$results/j_$scenario.p.$kind" 2>&1 | grep -o 'line [0-9]*' | cut -d' ' -f2))"
				break
			fi
		done
		if [ "$same" = yes ]; then
			passed=$((passed + 1))
		else
			echo "japanese exactness: FAILED $scenario: $same"
			jbad=1
		fi
	done
	[ "$jbad" = 0 ] && echo "japanese exactness: passed $passed scenarios the same on every frame (state, picture, sound):$jscenarios"
	[ "$jbad" = 0 ] || bad=1

	j1=$(line 1290 "$results/jgame.out"); j2=$(line 2390 "$results/jgame.out"); j3=$(line 2590 "$results/jgame.out")
	j4=$(line 2790 "$results/jgame.out")
	if echo "$j1" | grep -q "page simpsons, .*simpsons game playing.*players 01.*seats 0 -1 -1 -1.*japanese set, choosing 00, characters 02" \
		&& echo "$j2" | grep -q "seats 0 1 -1 -1.*choosing 02" && echo "$j3" | grep -q "players 03.*choosing 00, characters 06" \
		&& echo "$j4" | grep -q "^page menu"; then
		verdict=passed
	else
		verdict=FAILED
		bad=1
	fi
	echo "japanese game: $verdict Homer on its PLAYER SELECT ($(echo "$j1" | grep -o 'characters [0-9A-F]*')), player 2 at its second seat choosing ($(echo "$j2" | grep -o 'choosing [0-9A-F]*')), Bart in ($(echo "$j3" | grep -o 'characters [0-9A-F]*')), QUIT GAME: $(echo "$j4" | grep -o '^page [a-z]*')"

	k1=$(line 2290 "$results/jsettings.out"); k2=$(line 2390 "$results/jsettings.out")
	jchanges=$(python3 - "$results/jsettings/simpsons2pj.eeprom" "$tmnt/assets/simpsons/game_japan/eeprom.txt" <<'PYTHON'
import re, sys
try:
    saved = open(sys.argv[1], 'rb').read()
    text = re.sub(r'#.*', '', open(sys.argv[2]).read())
    factory = [int(value, 16) for value in re.findall(r'\b[0-9A-Fa-f]{2}\b', text)][:128]
    print(' '.join('%02X:%02x>%02x' % (cell, factory[cell], saved[cell]) for cell in range(128) if factory[cell] != saved[cell]))
except Exception as problem:
    print('NONE (%s)' % problem)
PYTHON
)
	if echo "$k1" | grep -q "simpsons settings test mode.*japanese set" && echo "$k2" | grep -q "^page mod" \
		&& echo "$jchanges" | grep -q "^6C:01>00 7F:"; then verdict=passed; else verdict=FAILED; bad=1; fi
	echo "japanese settings: $verdict its test mode, back to $(echo "$k2" | grep -o '^page [a-z]*'), its EEPROM's changes: ${jchanges:-none}"

	v1=$(line 2290 "$results/jversion.out"); v2=$(line 2390 "$results/jversion.out")
	if grep -q "the other game's Japanese set chosen" "$results/jversion.err" \
		&& echo "$v1" | grep -q "simpsons settings test mode.*japanese set" && echo "$v2" | grep -q "^page mod"; then
		verdict=passed
	else
		verdict=FAILED
		bad=1
	fi
	echo "japanese version: $verdict SIMPSONS VERSION JAPAN from the menus, its SIMPSONS SETTINGS the Japanese set's, back to $(echo "$v2" | grep -o '^page [a-z]*')"
fi

[ "$bad" = 0 ] && rm -rf "$results" || echo "(the runs' logs: $results)"
exit "$bad"
