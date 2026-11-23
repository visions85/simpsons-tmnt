#!/bin/sh
# Runs mod/tests/scroll.txt on the other game's stages and checks the order they come in. Krustyland (TMNT_STAGE=2),
# with the other game's characters and with the turtles: its enemies must come in from its list (30 or more), its
# screen must scroll near its end (1871 across; the layer, logged every 600 frames, seen at 1700 or more) and the
# turtle game's first area must follow (the backdrop no longer wanted). Springfield (TMNT_STAGE=1): once its closing scene is over, Krustyland must follow
# (the backdrop wanted again, from the start of its layer). Ends with 1 when a run is not so.
#
#   mod/tests/check_stages.sh [frames, 16000 unless given]
here=$(cd "$(dirname "$0")" && pwd)
tmnt=$(dirname "$(dirname "$here")")/tmntarcade-decomp
frames=${1:-16000}
results=$(mktemp -d) || exit 1
cd "$tmnt" || exit 1

# run NAME STAGE CHARACTERS: the run's log lines that count
run() {
	TMNT_STAGE=$2 TMNT_CHARACTERS=$3 TMNT_GOONS_LOG=1 TMNT_STAGE_LOG=1 build/bin/tmnt_game_headless \
		--script "$here/scroll.txt" --frames "$frames" 2>&1 >/dev/null \
		| grep -E "comes in on the other game's stage|^stage: |closing scene is over" > "$results/$1"
}

# krustyland RUN LABEL: its enemies, how far it scrolled, and whether the turtle game's area followed
krustyland() {
	awk -v name="$2" '
		/comes in on the other game/ { came++ }
		/^stage: wanted 1/ { x = $9 + 0; if (x > far) far = x; shown = 1 }
		/^stage: wanted 0/ && shown { after = 1 }
		END {
			bad = came < 30 || far < 1700 || !after
			printf "%s: %s %d enemies from its list, scrolled to %d, %s\n", name, bad ? "FAILED" : "passed", came,
				far, after ? "the turtle game'"'"'s first area after it" : "no turtle area after it"
		}' "$results/$1"
}

run krusty_simpsons 2 4,5,6,7 &
run krusty_turtles 2 0,1,2,3 &
run springfield 1 0,1,2,3 &
wait
krustyland krusty_simpsons "Krustyland, the other game's characters" > "$results/1"
krustyland krusty_turtles "Krustyland, the turtles" > "$results/2"
awk '
	/closing scene is over/ { over = 1 }
	over && /^stage: wanted 1/ && $9 + 0 < 400 { next_stage = 1 }
	END {
		printf "Springfield, the turtles: %s %s\n", (over && next_stage) ? "passed" : "FAILED",
			!over ? "its closing scene never ended" : next_stage ? "Krustyland after its closing scene" : "no Krustyland after it"
	}' "$results/springfield" > "$results/3"
cat "$results/1" "$results/2" "$results/3"
if grep -q "FAILED" "$results/1" "$results/2" "$results/3"; then
	rm -r "$results"
	exit 1
fi
rm -r "$results"
exit 0
