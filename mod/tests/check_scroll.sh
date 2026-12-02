#!/bin/sh
# Runs mod/tests/scroll.txt, where the screen scrolls, in four ways, and counts what the other game's enemies and
# things do once it has scrolled past 650: a blow of theirs must land, a hold be taken, a thing be picked up, a
# slingshot's pellet hit, a thing placed in the stage come on the screen lying, and none of them may leave the
# floor. (Before the mod measured a player against its objects on the screen, none of their blows landed here.)
# Ends with 1 when a count is not what it must be.
#
#   mod/tests/check_scroll.sh [frames, 9000 unless given]
here=$(cd "$(dirname "$0")" && pwd)
tmnt=${TMNT_PORT:-$(dirname "$(dirname "$here")")/tmnt-port}    # (TMNT_PORT: another checkout of the engine, as a worktree of it)
frames=${1:-9000}
results=$(mktemp -d) || exit 1
cd "$tmnt" || exit 1

# check NAME WANTED... -- VARIABLE=VALUE...: a run with the variables set, and what it must count more than none of
check() {
	name=$1
	shift
	wanted=
	while [ "$1" != "--" ]; do
		wanted="$wanted $1"
		shift
	done
	shift
	line=$(env "$@" TMNT_GOONS=1 TMNT_GOONS_LOG=2 TMNT_PICKUPS_LOG=1 build/bin/tmnt_game_headless \
		--script "$here/scroll.txt" --frames "$frames" 2>&1 | awk -v wanted="$wanted" '
		/^scroll/ { if ($8 + 0 > far) far = $8 + 0 }
		/comes in/ { came++ }
		$4 + 0 >= 2400 && /starts attack/ { attacks++ }
		$4 + 0 >= 2400 && /its blow landed/ { key = $2 " " int($4 / 30); if (!seen[key]++) landed++ }
		$4 + 0 >= 2400 && /takes hold/ { holds++ }
		$4 + 0 >= 2400 && /jumps out/ { left++ }
		$4 + 0 >= 2400 && /taken by/ { taken++ }
		$4 + 0 >= 2400 && /shoots/ { shots++ }
		$4 + 0 >= 2400 && /what flew hits/ { pellets++ }
		/placed past/ { placed++ }
		/lies there/ { lay++ }
		/ routine [0-9]+ x / { if (($10 + 0 > 300 || $10 + 0 < 0) && $12 + 0 == 0) off++ }    # (on the floor, not on its way in through the air)
		END {
			count["landed"] = landed; count["holds"] = holds; count["taken"] = taken; count["pellets"] = pellets; count["lay"] = lay
			bad = far < 1000 || off > 0
			n = split(wanted, names, " ")
			for (i = 1; i <= n; i++)
				bad = bad || count[names[i]] + 0 == 0
			printf "%s scrolled to %d, %d enemies came in; past 650: %d attacks, %d landed, %d holds; %d things left, %d taken; %d shots, %d hits; %d placed, %d came lying; %d off the floor", bad ? "FAILED" : "passed", far, came, attacks, landed, holds, left, taken, shots, pellets, placed, lay, off
		}')
	echo "$name: $line"
}

# (the four at once, each writing its line to a file)
# (the goons with more life where their blows must land: coming in at the screen's side, where the players walking on
#  hammering attack meet them, with their own life most are beaten before they strike)
check "turtles, food, goons with more life" landed taken lay -- TMNT_PICKUPS=0 TMNT_GOONS_LIFE=12 > "$results/1" &
check "the extra characters, slingshots" landed taken pellets lay -- TMNT_CHARACTERS=4,5,6,7 TMNT_PICKUPS=66 > "$results/2" &
check "the extra characters, food, goons with more life" landed taken -- TMNT_CHARACTERS=4,5,6,7 TMNT_PICKUPS=0 TMNT_GOONS_LIFE=12 > "$results/3" &
check "turtles, every goon a plain one that grabs" holds -- TMNT_GOONS_ACTION=f TMNT_GOONS_TYPE=0 TMNT_GOONS_LIFE=12 > "$results/4" &
wait
cat "$results"/1 "$results"/2 "$results"/3 "$results"/4
if grep -q ": FAILED" "$results"/1 "$results"/2 "$results"/3 "$results"/4; then
	rm -r "$results"
	exit 1
fi
rm -r "$results"
exit 0
