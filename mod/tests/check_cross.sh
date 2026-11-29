#!/bin/sh
# CROSS-GAME ENEMIES on every stage, both ways (src/objects/mod_goon.c: foot_arrivals, mod_turtle_arrivals).
# The other game's nine stages, each from its start with its characters (TMNT_STAGE=1 to 9; mod/tests/stages.txt for
# the first four, butte.txt for the rest, as check_stages.sh plays them): 3 or more of the turtle game's Foot soldiers
# must come on it in its first 6000 frames. The power plant, all scenes and two bosses, is played on to Mr. Burns:
# its Foot soldiers must come while Smithers and the robot fight, none before Smithers walks in, none between his end
# and the robot's fight, none after the robot is gone.
# The turtle game's ten areas, each from its start (the engine's tests/controls/area0.txt to area9.txt, four turtles)
# with the other game's enemies on (TMNT_GOONS=1): 3 or more of them must come in its first 8000 frames, the
# skateboard ride (area 6), where they ride on with the screen, and the last area (9), all bosses, among them.
# Prints a line each and exits 1 if any fails.
here=$(cd "$(dirname "$0")" && pwd)
tmnt=${TMNT_PORT:-$(dirname "$(dirname "$here")")/tmnt-port}    # (TMNT_PORT: another checkout of the engine, as a worktree of it)
cd "$tmnt" || exit 1
results=$(mktemp -d) || exit 1
bad=0

stage_run() {   # STAGE SCRIPT FRAMES
	TMNT_GOONS_LOG=1 TMNT_NO_TEAM=1 TMNT_STAGE=$1 TMNT_CHARACTERS=4,5,6,7 build/bin/tmnt_game_headless \
		--script "$here/$2" --frames "$3" 2> "$results/stage$1.err" > /dev/null
}
area_run() {    # AREA
	TMNT_GOONS=1 TMNT_GOONS_LOG=1 build/bin/tmnt_game_headless --script "tests/controls/area$1.txt" --frames 8000 \
		2> "$results/area$1.err" > /dev/null
}
for stage in 1 2 3 4; do stage_run $stage stages.txt 6000 & done
for stage in 5 6 7 8; do stage_run $stage butte.txt 6000 & done
stage_run 9 butte.txt 16000 &
wait
for area in 0 1 2 3 4 5 6 7 8 9; do area_run $area & done
wait

names="Springfield Krustyland forest cemetery Moe's_Tavern Springfield_Butte Dreamland Channel_6 power_plant"
stage=0
for name in $names; do
	stage=$((stage + 1))
	name=$(echo "$name" | tr '_' ' ')
	count=$(grep -c "a Foot soldier of kind .* (stage $stage)" "$results/stage$stage.err")
	if [ "$count" -ge 3 ]; then
		echo "stage $stage, $name: passed $count Foot soldiers came"
	else
		echo "stage $stage, $name: FAILED $count Foot soldiers came (3 or more wanted)"
		bad=1
	fi
done
# (the power plant's: only while its bosses fight)
plant=$(awk '
	/Smithers walks in/ && !walked { walked = $4 + 0 }
	/Smithers is gone/ { gone = $2 + 0 }
	/robot fights/ && !fights { fights = $2 + 0 }
	/robot is gone/ { over = $2 + 0 }
	/a Foot soldier of kind/ { at = $4 + 0; n++
		if (!walked || at < walked) early++
		else if (gone && at > gone && (!fights || at < fights)) between++
		else if (over && at > over) late++
		else if (!gone) smithers++
		else robot++ }
	END { printf "%d %d %d %d %d %d", smithers, robot, early, between, late, (walked && gone && fights && over) }
' FS='[ :]+' "$results/stage9.err")
set -- $plant
if [ "$1" -ge 1 ] && [ "$2" -ge 1 ] && [ "$3" -eq 0 ] && [ "$4" -eq 0 ] && [ "$5" -eq 0 ] && [ "$6" -eq 1 ]; then
	echo "power plant's fights: passed $1 Foot soldiers in Smithers' fight, $2 in the robot's, none in its scenes"
else
	echo "power plant's fights: FAILED Smithers' $1, the robot's $2, before Smithers $3, between $4, after $5 (its fights logged: $6)"
	bad=1
fi

for area in 0 1 2 3 4 5 6 7 8 9; do
	count=$(grep -c "comes in from the .* area $area)" "$results/area$area.err")
	if [ "$count" -ge 3 ]; then
		echo "area $area: passed $count of the other game's enemies came"
	else
		echo "area $area: FAILED $count of the other game's enemies came (3 or more wanted)"
		bad=1
	fi
done
echo "(the runs' logs: $results)"
exit $bad
