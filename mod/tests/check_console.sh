#!/bin/sh
# Checks the mod in the port's console version, TMNT (tmnt_console_headless): its menus, its choice of eight
# characters, OPTIONS > MOD, and the other game's stages in WIDE (20:9).
#
#   settings   OPTIONS > MOD through the menus (mod/tests/console_mod_page.txt): GAME to SIMPSONS and CROSS-GAME
#              ENEMIES off, then ARCADE. The game must start on the other game's first stage, Springfield (its list's
#              enemies come), with no Foot soldier and none of the other game's enemies on a turtle stage, and the
#              console must say so.
#   eight      eight players in on the choice (console_eight.txt), each on a seat of their own, Krustyland in 20:9
#              (mod/tests/stages_eight.txt): its list's enemies, its things, its teacup ride, the Krusty balloon
#              beaten, its closing and cliff scenes, Foot soldiers beside its own (CROSS-GAME ENEMIES on by default).
#   wide       four players (console_four.txt) on Springfield in 20:9 (stages_wide.txt): its closing scene, Krustyland after
#              it, and all of Krustyland's as above.
#   start      START GAME (console_start_game.txt, --start-button): player 1 picks, then adds a CPU player and player 2
#              comes in and picks, the game not started meanwhile; it starts on player 1's START, the three in it.
#   title      the menu's title (title_switch.txt): RIGHT shows the other game's title, plays its theme (8000) and
#              chooses its stages; LEFT the turtles' again (its theme stopped); RIGHT again; the Konami code's LEFT
#              switches nothing; then, nothing pressed, the attract: the other game's in the turtles' place. And
#              TMNT Arcade's attract (attract_arcade.txt): RIGHT the other game's attract in its place, LEFT the
#              turtles' (the other's held), RIGHT the other's again from where it was, its sound heard.
#
# The control scripts are the arcade checks', from the frame the console's game has begun (their coins and jumps
# before it would be the menus' BACK).
#
# Ends with 1 when a run is not so.
#
#   mod/tests/check_console.sh [frames, 40000 unless given]
here=$(cd "$(dirname "$0")" && pwd)
tmnt=${TMNT_PORT:-$(dirname "$(dirname "$here")")/tmnt-port}    # (TMNT_PORT: another checkout of the engine, as a worktree of it)
frames=${1:-40000}
results=$(mktemp -d) || exit 1
cd "$tmnt" || exit 1

# run NAME FRAMES ACTIONS SCRIPT FROM [OPTIONS...]: the run's whole log, the script's lines from frame FROM on
run() {
	name=$1 count=$2 actions=$3 script=$4 from=$5
	shift 5
	awk -v from="$from" '/^#/ || $1 + 0 >= from' "$here/$script" > "$results/$name.txt"
	mkdir -p "$results/$name.pictures"    # (pictures in the game and at the end: the console says its state with each)
	TMNT_GOONS_LOG=1 TMNT_STAGE_LOG=1 build/bin/tmnt_console_headless --assets assets --actions "$here/$actions" \
		--script "$results/$name.txt" --frames "$count" --video-dump 3000 $((count - 1)) --video-dir "$results/$name.pictures" \
		"$@" > "$results/$name" 2>&1
}

run settings 8000 console_mod_page.txt stages.txt 1700 &
# (the title's switch: its pages and the other game's sounds at frames 800, 1100, 1300 and 1500)
TMNT_SOUND_LOG=1 TMNT_STAGE_LOG=1 build/bin/tmnt_console_headless --assets assets --actions "$here/title_switch.txt" --frames 3600 \
	--video-dump 800 1100 1300 1500 --video-dir "$results" > "$results/title" 2>&1 &
# (and TMNT Arcade's attract switched between the two games')
TMNT_STAGE_LOG=1 build/bin/tmnt_game_headless --script "$here/attract_arcade.txt" --frames 7800 > "$results/arcade_attract" 2>&1 &
build/bin/tmnt_console_headless --assets assets --actions "$here/console_start_game.txt" --start-button --frames 1300 \
	--video-dump 990 1200 --video-dir "$results" > "$results/start" 2>&1 &
TMNT_STAGE=2 run eight "$frames" console_eight.txt stages_eight.txt 900 --wide 2 &
TMNT_STAGE=1 run wide "$((frames + 8000))" console_four.txt stages_wide.txt 900 --wide 2 &    # (more: the first bonus stage between)
wait

awk '
	/^frame [0-9]+: page/ { last = $0 }
	/comes in on the other game/ { came++ }
	/Foot soldier of kind/ { foot++ }
	/comes in from the (left|right)/ { goons++ }
	END {
		said = last ~ /stage 1, cross-game enemies off/
		bad = !said || came < 1 || foot > 0 || goons > 0
		printf "settings: %s %s, %d of Springfield'"'"'s enemies, %d Foot soldiers, %d goons on a turtle stage\n",
			bad ? "FAILED" : "passed", said ? "SIMPSONS and CROSS-GAME ENEMIES OFF taken" : "THE SETTINGS NOT TAKEN",
			came, foot, goons
	}' "$results/settings" > "$results/1"

# stages LABEL WANT_SPRINGFIELD WANT_EIGHT RUN: the other game's stages played through
stages() {
	awk -v name="$1" -v springfield="$2" -v want_eight="$3" '
		/^frame 3000: page/ { playing = $0 }
		/comes in on the other game/ { came++ }
		/Foot soldier of kind/ { foot++ }
		/Krustyland.s thing [0-9]+ .* comes/ { things++ }
		/Springfield.s closing scene is over/ { spring_over = 1 }
		spring_over && /the camera starts at 0, 0/ { krusty_after = 1 }
		/the teacup ride is over/ { ride = 1 }
		/Krusty balloon lands beaten/ { beaten = 1 }
		/Krustyland.s closing scene is over/ { closing = 1 }
		/Krustyland.s cliff scene is over/ { cliff = 1 }
		END {
			eight = playing ~ /page game, .*slots 0 1 2 3, .*slots 5-8 4 5 6 7/
			bad = came < 30 || things < 14 || !ride || !beaten || !closing || !cliff || foot < 5 \
				|| (springfield && (!spring_over || !krusty_after)) || (want_eight && !eight)
			printf "%s: %s %d enemies from the lists, %d of Krustyland'"'"'s things, its teacup ride %s, the Krusty balloon %s, %s, %s, %d Foot soldiers%s\n",
				name, bad ? "FAILED" : "passed", came, things, ride ? "over" : "NOT OVER", beaten ? "beaten" : "NOT BEATEN",
				closing ? "its closing scene over" : "NO CLOSING SCENE", cliff ? "its cliff scene over" : "NO CLIFF SCENE", foot,
				(!springfield ? "" : sprintf(", Springfield%s, %s", spring_over ? "'"'"'s closing scene over" : " NOT OVER",
					krusty_after ? "Krustyland after it" : "NO KRUSTYLAND AFTER IT")) \
				(!want_eight ? "" : eight ? ", each player on a seat of their own" : ", PLAYERS 5 TO 8 NOT ON THEIR SEATS")
		}' "$results/$4"
}
stages "eight players, Krustyland, 20:9" 0 1 eight > "$results/2"
stages "four players, Springfield then Krustyland, 20:9" 1 0 wide > "$results/3"
# the title's switch: RIGHT the other game's stages and its theme (8000), LEFT the turtles' (its theme stopped), RIGHT
# again; the Konami code's LEFT switches nothing
awk '
	/^frame (800|1100|1300|1500): page menu/ { for (i = 1; i <= NF; i++) if ($i == "stage") stage[$2 + 0] = $(i + 1) + 0 }
	/^sound command 8000/ { themes++ }
	/^sound command 0000/ { stopped++ }
	/the other game.s attract starts/ { attract = $2 + 0 }
	END {
		bad = stage[800] != 1 || stage[1100] != 0 || stage[1300] != 1 || stage[1500] != 1 || themes != 2 || stopped != 2 \
			|| attract < 3000
		printf "the title'"'"'s switch: %s the stages by the title %d %d %d (and %d after the code'"'"'s LEFT), its theme %d times, stopped %d times, %s\n",
			bad ? "FAILED" : "passed", stage[800], stage[1100], stage[1300], stage[1500], themes, stopped,
			attract ? sprintf("the other game'"'"'s attract after it at frame %d", attract) : "NO OTHER GAME'"'"'S ATTRACT"
	}' "$results/title" > "$results/4"
# TMNT Arcade's: the other game's attract from the first RIGHT, held while the turtles' shows (its 600th frame some
# 600 frames after the second RIGHT, not the first), its sound heard
awk '
	/the other game.s attract starts/ { start = $2 + 0 }
	/the other game.s attract at its frame 600,/ { at = $2 + 0; loud = $NF + 0 }
	END {
		bad = start < 6900 || start > 6902 || at < 7590 || at > 7640 || loud < 100
		printf "TMNT Arcade'"'"'s attract: %s the other game'"'"'s from frame %d, its 600th frame at %d (held while the turtles'"'"' showed), its sound %d\n",
			bad ? "FAILED" : "passed", start, at, loud
	}' "$results/arcade_attract" > "$results/5"

# START GAME: the choice still at 990 (everyone in picked since 850), the game from player 1's START with players 1
# and 2 and the CPU player on seat 3
awk '
	/^frame 990: page choice/ { waited = 1 }
	/^frame 1200: page game, .*slots 0 1 2 -1, coins 1 1 / { started = 1 }
	END {
		printf "START GAME: %s %s, %s\n", waited && started ? "passed" : "FAILED",
			waited ? "the choice waited with everyone in picked" : "THE GAME DID NOT WAIT",
			started ? "the game started on START with players 1 and 2" : "THE GAME DID NOT START SO"
	}' "$results/start" > "$results/6"

cat "$results/1" "$results/2" "$results/3" "$results/4" "$results/5" "$results/6"
if grep -q FAILED "$results/1" "$results/2" "$results/3" "$results/4" "$results/5" "$results/6"; then
	echo "(the runs' logs: $results)"
	exit 1
fi
rm -r "$results"
