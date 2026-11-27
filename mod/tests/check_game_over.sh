#!/bin/sh
# Runs mod/tests/eight_game_over.txt, where five players (three of them players 5 to 8) come in and stand still
# until they are all out of lives, and looks at the game's bytes: at frame 3000 a game must be on with players in
# play; at the end it must be over (no game on, nobody in play or out of lives), back in the attract mode. The
# characters are the turtles for players 1 to 4 and the other game's for 5 to 8, then the other way round. Ends with
# 1 when a run is not so.
#
#   mod/tests/check_game_over.sh [frames, 16000 unless given]
here=$(cd "$(dirname "$0")" && pwd)
tmnt=${TMNT_PORT:-$(dirname "$(dirname "$here")")/tmnt-port}    # (TMNT_PORT: another checkout of the engine, as a worktree of it)
frames=${1:-16000}
results=$(mktemp -d) || exit 1
cd "$tmnt" || exit 1

# a byte of the work RAM (its address, 06xxxx) in a dump
byte() {
	od -An -tu1 -j $(($1 - 0x60000)) -N1 "$2" | tr -d ' '
}

# check NAME CHARACTERS
check() {
	mkdir -p "$results/$1"
	# (a dump a run: the headless game takes one frame to dump)
	TMNT_NO_TEAM=1 TMNT_CHARACTERS=$2 build/bin/tmnt_game_headless --script "$here/eight_game_over.txt" --frames 3001 \
		--dump 3000 --dump-dir "$results/$1" > /dev/null 2>&1
	TMNT_NO_TEAM=1 TMNT_CHARACTERS=$2 build/bin/tmnt_game_headless --script "$here/eight_game_over.txt" --frames "$frames" \
		--dump $((frames - 1)) --dump-dir "$results/$1" > /dev/null 2>&1
	early="$results/$1/3000_work_ram.bin"
	late="$results/$1/$((frames - 1))_work_ram.bin"
	if [ ! -f "$early" ] || [ ! -f "$late" ]; then
		echo "$1: FAILED, no dumps"
		return
	fi
	on=$(byte 0x600A3 "$early"); playing=$(byte 0x600A1 "$early")
	on_after=$(byte 0x600A3 "$late"); playing_after=$(byte 0x600A1 "$late"); out_after=$(byte 0x600B3 "$late")
	if [ "$on" != 0 ] && [ "$playing" != 0 ] && [ "$on_after" = 0 ] && [ "$playing_after" = 0 ] && [ "$out_after" = 0 ]; then
		echo "$1: passed (at 3000 a game on, players $playing in play; at the end no game on)"
	else
		echo "$1: FAILED (at 3000 game on $on, players $playing; at the end game on $on_after, players $playing_after, out of lives $out_after)"
	fi
}

check "turtles 1 to 4, the other game's 5 to 8" 0,1,2,3,4,5,6,7 > "$results/1.txt" &
check "the other game's 1 to 4, turtles 5 to 8" 4,5,6,7,0,1,2,3 > "$results/2.txt" &
wait
cat "$results/1.txt" "$results/2.txt"
if grep -q ": FAILED" "$results/1.txt" "$results/2.txt"; then
	rm -r "$results"
	exit 1
fi
rm -r "$results"
exit 0
