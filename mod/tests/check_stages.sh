#!/bin/sh
# Runs mod/tests/stages.txt on the other game's stages, played on its own stage engine, and checks them through and
# the order they come in. Krustyland (TMNT_STAGE=2), with the other game's characters and with the turtles: its
# enemies must come in from its list (30 or more), its lock and its waves must come and go, its teacup ride must
# put in its riders, go once the police car stops and be over, its camera must reach its record's last entry (the
# screen at 1871 across, the boss's part), its things must come in (14 or more: the props, the tree, the stalls, the
# cart, the cages, the shutters, the people) with its cart charging, its bear's bars crashing down and its Show Hall's
# shutters rolling up, its boss, the Krusty balloon, must come in and be beaten, its closing scene and its cliff scene must play, Foot soldiers of the turtle game's must come beside its own (5 or
# more), and then the
# third stage's forest must follow (its camera starting at 0, 0 again). Springfield
# (TMNT_STAGE=1): its camera must reach its last entry (1359), its closing scene must end, and Krustyland must follow
# (its camera starting at 0, 0). Krustyland again with eight players (mod/tests/stages_eight.txt): the same, and its
# spawn level must go past four players' (to 7: players 5 to 8 count). The third stage's forest (TMNT_STAGE=3), with
# the other game's characters: 60 or more enemies from its list, its 8 locks, its 4 waves, its lightning at its end,
# Foot soldiers beside them, and then what follows it. The cemetery (TMNT_STAGE=4), with the other game's
# characters: its elevator's enemies (15 or more), its six floors' plaques going by, a barrel of its corridor broken,
# its boss, the two gangsters, out of their door, one carrying the other at least once, both beaten, its closing scene
# (the players through the door), and then what follows it (Moe's Tavern). Moe's Tavern (TMNT_STAGE=5), with the other
# game's characters: 40 or more enemies from its list, its locks, its things (its toilets' doors opening, its curtain
# rising, its shops' fronts swinging open, its booths' scenery coming down, Moe coming out), its camera at its
# record's end, its boss, the football player, coming out, throwing and beaten, its closing scene over, and then the
# fifth stage. Springfield Butte (TMNT_STAGE=6), with the other game's characters (mod/tests/butte.txt): 40 or more
# enemies from its list, its locks, its waves over, its camera climbing (up to 24 or more) and at its record's end
# (1980 across), its tune's eight parts, its things (8 or more come: its tree, whose beehive falls and lets its swarm
# out, Nelson, the gorge rocks, the bluebird, the boulder landing, the bear peeking, Sideshow Bob, his roast eaten),
# its boss, the bear, out of his cave, charging, beaten and the man in the bear suit, the stage over, its closing
# scene (Maggie floating in and carried off) and its end scene over, and then the sixth stage. Dreamland
# (TMNT_STAGE=7), with the other game's characters (mod/tests/butte.txt): 35 or more enemies from its list (its
# donuts by their three ways in, its men in yellow suits, its saxophones, its devils on clouds), its Marge clouds
# (6 or more rising, 4 or more beaten), its letters falling in (the star and the seven of MAGGIE!), the flag on its
# school, its locks, its boss dropping in, through its four forms, its chain out, beaten and gone, the stage over,
# its closing scene (the dream growing white, the family waking) over, the second bonus stage (its results and the
# car scene after it), and then the turtle game's first area (12000 frames more than the others: its boss's fight is long).
# Ends with 1 when a run is not so.
#
#   mod/tests/check_stages.sh [frames, 40000 unless given]
here=$(cd "$(dirname "$0")" && pwd)
tmnt=$(dirname "$(dirname "$here")")/tmnt-port
frames=${1:-40000}
results=$(mktemp -d) || exit 1
cd "$tmnt" || exit 1

# run NAME STAGE CHARACTERS [SCRIPT [FRAMES]]: the run's log lines that count
run() {
	TMNT_STAGE=$2 TMNT_CHARACTERS=$3 TMNT_GOONS_LOG=1 TMNT_STAGE_LOG=1 TMNT_STAGE_TRACE=1 build/bin/tmnt_game_headless \
		--script "$here/${4:-stages.txt}" --frames "${5:-$frames}" 2>&1 >/dev/null \
		| grep -E "comes in on the other game's stage|starts its way in|forest.s lightning|^stage: wanted|^simpsons stage: |closing scene is over|cliff scene is over|teacup ride|^trace |Krusty balloon (rises|lands beaten)|^thing |Foot soldier of kind|gangster|football player|the bear|end scene|Butte.s closing scene|Marge cloud|Dreamland.s flag|Dreamland.s boss|Dreamland.s closing|bonus stage" > "$results/$1"
}

# krustyland RUN LABEL
krustyland() {
	awk -v name="$2" '
		/comes in on the other game/ { came++ }
		/a lock while/ { locks++ }
		/its waves are over/ { waves = 1 }
		/the teacup ride is over/ { ride = 1 }
		/goes on to its record.s entry 1/ { at_end = 1 }
		/Krusty balloon rises/ { boss = 1 }
		/Foot soldier of kind/ { foot++ }
		/Krustyland.s thing [0-9]+ .* comes/ { things++ }
		/ice-cream cart charges/ { cart = 1 }
		/cage bars crash down/ { bars = 1 }
		/Show Hall shutter rolls up/ { shutters++ }
		/Krusty balloon lands beaten/ { beaten = 1 }
		/Krustyland.s closing scene is over/ { closing = 1 }
		/Krustyland.s cliff scene is over/ { cliff = 1 }
		cliff && /the camera starts at 0, 0/ { after = 1 }      # (the third stage after it: its forest)
		/^trace / { if ($8 + 0 > level) level = $8 + 0 }
		END {
			bad = came < 30 || !locks || !waves || !ride || !at_end || !boss || !beaten || !after || (want_level && level < want_level) \
				|| things < 14 || !cart || !bars || !shutters || !closing || !cliff || foot < 5
			printf "%s: %s %d enemies from its list, %d locks, its waves %s, its teacup ride %s, %d things (the cart %s, the bars %s, %d shutters up), %d Foot soldiers, %s, %s, %s, %s, %s%s\n", name,
				bad ? "FAILED" : "passed", came, locks, waves ? "over" : "NOT OVER", ride ? "over" : "NOT OVER",
				things, cart ? "charging" : "NOT CHARGING", bars ? "down" : "NOT DOWN", shutters, foot,
				at_end ? "its camera at its end" : "ITS CAMERA NOT AT ITS END",
				beaten ? "its boss beaten" : boss ? "ITS BOSS NOT BEATEN" : "NO BOSS",
				closing ? "its closing scene over" : "NO CLOSING SCENE", cliff ? "its cliff scene over" : "NO CLIFF SCENE",
				after ? "the forest after it" : "NO FOREST AFTER IT",
				want_level ? sprintf(", its spawn level up to %d", level) : ""
		}' want_level="${3:-0}" "$results/$1"
}

run krusty_simpsons 2 4,5,6,7 &
run krusty_turtles 2 0,1,2,3 &
run springfield 1 0,1,2,3 &
run krusty_eight 2 0,1,2,3,4,5,6,7 stages_eight.txt &
run forest 3 4,5,6,7 &
run cemetery 4 4,5,6,7 &
run moes 5 4,5,6,7 &
run butte 6 4,5,6,7 butte.txt &
run dreamland 7 4,5,6,7 butte.txt $((frames + 12000)) &
wait
krustyland krusty_simpsons "Krustyland, the other game's characters" > "$results/1"
krustyland krusty_turtles "Krustyland, the turtles" > "$results/2"
krustyland krusty_eight "Krustyland, eight players" 7 > "$results/4"
awk '
	/goes on to its record.s entry 1/ { at_end = 1 }
	/closing scene is over/ { over = 1 }
	over && /the camera starts at 0, 0/ { next_stage = 1 }
	/bonus stage 1: its results/ { bonus_results = 1 }
	/bonus stage 1: player [0-9] wins/ { winner = 1 }
	/bonus stage 1: is over/ { bonus = 1 }
	END {
		bad = !at_end || !over || !next_stage || !bonus_results || !winner || !bonus
		printf "Springfield, the turtles: %s %s, %s, %s, %s\n", bad ? "FAILED" : "passed",
			at_end ? "its camera at its end" : "ITS CAMERA NOT AT ITS END", over ? "its closing scene over" : "ITS CLOSING SCENE NOT OVER",
			bonus_results && winner && bonus ? "the first bonus stage after it (its results, a winner, the balloons flown)" : "NO BONUS STAGE",
			next_stage ? "Krustyland after it" : "NO KRUSTYLAND AFTER IT"
	}' "$results/springfield" > "$results/3"
# the third stage's forest (TMNT_STAGE=3): its enemies from its list (60 or more), its eight locks, its four waves, its
# lightning at its end, and then the stage's next part or the turtle game's first area
awk '
	/comes in on the other game/ { came++ }
	/a lock while/ { locks++ }
	/its waves are over/ { waves++ }
	/Foot soldier of kind/ { foot++ }
	/the forest.s lightning is over/ { lightning = 1 }
	lightning && (/the camera starts at / || (/^stage: wanted 0/ && $10 + 0 == 256)) { after = 1 }
	END {
		bad = came < 60 || locks < 8 || waves < 4 || !lightning || !after || foot < 5
		printf "the forest, the other game'"'"'s characters: %s %d enemies from its list, %d locks, %d waves over, %d Foot soldiers, %s, %s\n",
			bad ? "FAILED" : "passed", came, locks, waves, foot, lightning ? "its lightning" : "NO LIGHTNING",
			after ? "on after it" : "NOTHING AFTER IT"
	}' "$results/forest" > "$results/5"
# the cemetery (TMNT_STAGE=4): its elevator's enemies, its plaques, a barrel broken, the two gangsters out of their door,
# carrying, beaten, its closing scene, and then the turtle game's first area
awk '
	/comes in on the other game/ && !/type (59|60),/ { came++ }
	/the cemetery.s plaque [0-9] comes/ { plaques++ }
	/the cemetery.s barrel [0-9] breaks/ { barrels++ }
	/the cemetery.s closing scene is over/ { closing = 1 }
	/gangster comes out of the door/ { out++ }
	/gangster carries the other/ { carried = 1 }
	/the gangsters are beaten/ { beaten = 1 }
	closing && (/the camera starts at / || (/^stage: wanted 0/ && $10 + 0 == 256)) { after = 1 }
	END {
		bad = came < 15 || plaques < 6 || barrels < 1 || out < 2 || !carried || !beaten || !closing || !after
		printf "the cemetery, the other game'"'"'s characters: %s %d enemies from its list, %d plaques, %d barrels broken, %d gangsters out of their door, %s, %s, %s, %s\n",
			bad ? "FAILED" : "passed", came, plaques, barrels, out, carried ? "one carrying the other" : "NEVER CARRYING",
			beaten ? "both beaten" : "NOT BEATEN", closing ? "its closing scene over" : "NO CLOSING SCENE",
			after ? "on after it" : "NOTHING AFTER IT"
	}' "$results/cemetery" > "$results/6"
# Moe's Tavern (TMNT_STAGE=5): its enemies, its locks, its camera at its end, the stage over, then Springfield Butte
awk '
	/comes in on the other game/ { came++ }
	/a lock while/ { locks++ }
	/goes on to its record.s entry 1/ { at_end = 1 }
	/the stage is over/ { over = 1 }
	/Moe.s Tavern.s toilet door opens/ { doors++ }
	/Moe.s Tavern.s curtain rises/ { curtain = 1 }
	/Moe.s Tavern.s shop front swings open/ { fronts++ }
	/Moe.s Tavern.s booths. scenery comes down/ { booths = 1 }
	/Moe.s Tavern.s Moe comes out/ { moe = 1 }
	/the football player comes out/ { boss = 1 }
	/the football player throws a football/ { throws++ }
	/the football player is beaten/ { beaten = 1 }
	/Moe.s Tavern.s closing scene is over/ { closing = 1 }
	over && /the camera starts at 0, 0/ { after = 1 }       # (the fifth stage after it: Springfield Butte)
	END {
		bad = came < 40 || locks < 5 || doors < 2 || !curtain || fronts < 3 || !booths || !moe || !at_end || !boss || throws < 1 \
			|| !beaten || !closing || !over || !after
		printf "Moe'"'"'s Tavern, the other game'"'"'s characters: %s %d enemies from its list, %d locks, %d toilet doors open, %s, %d shop fronts open, %s, %s, %s, %d footballs, %s, %s, %s, %s, %s\n",
			bad ? "FAILED" : "passed", came, locks, doors, curtain ? "its curtain up" : "ITS CURTAIN NOT UP", fronts,
			booths ? "its booths down" : "ITS BOOTHS NOT DOWN", moe ? "Moe out" : "NO MOE",
			boss ? "the football player out" : "NO BOSS", throws, beaten ? "beaten" : "NOT BEATEN",
			closing ? "its closing scene over" : "NO CLOSING SCENE",
			at_end ? "its camera at its end" : "ITS CAMERA NOT AT ITS END",
			over ? "the stage over" : "THE STAGE NOT OVER", after ? "Springfield Butte after it" : "NO BUTTE AFTER IT"
	}' "$results/moes" > "$results/7"
# Springfield Butte (TMNT_STAGE=6): its enemies, its locks, its waves, its camera up and at its end, its tune's parts,
# the stage over, then Dreamland
awk '
	/comes in on the other game/ { came++ }
	/a lock while/ { locks++ }
	/its waves are over/ { waves = 1 }
	/the camera at/ { x = $8 + 0; y = $9 + 0; if (x > most) most = x; if (y > high) high = y }
	/Springfield Butte.s tune goes on to its part/ { parts++ }
	/Springfield Butte.s thing [0-9]+ .* comes/ { things++ }
	/Springfield Butte.s tree.s beehive falls/ { hive = 1 }
	/Springfield Butte.s beehive.s swarm buzzes out/ { swarm = 1 }
	/Springfield Butte.s bluebird comes out of the distance/ { bird = 1 }
	/Springfield Butte.s boulder lands/ { boulder = 1 }
	/Springfield Butte.s Sideshow Bob.s roast is eaten/ { bob = 1 }
	/the bear breaks out of his cave/ { bear = 1 }
	/the bear charges/ { charges++ }
	/the bear is beaten/ { beaten = 1 }
	/the bear is the man in the bear suit/ { man = 1 }
	/Springfield Butte.s closing scene: Maggie floats in/ { maggie = 1 }
	/Springfield Butte.s closing scene: the helicopter carries Maggie off/ { carried = 1 }
	/Springfield Butte.s closing scene is over/ { closing = 1 }
	/Springfield Butte.s end scene is over/ { end_scene = 1 }
	/the stage is over/ { over = 1 }
	end_scene && /the camera starts at 0, 0/ { after = 1 }      # (the sixth stage after it: Dreamland)
	END {
		bad = came < 40 || locks < 5 || !waves || high < 24 || most < 1980 || parts < 8 || !over || !after \
			|| things < 8 || !hive || !swarm || !bird || !boulder || !bob || !bear || charges < 1 || !beaten || !man || !maggie || !carried || !closing || !end_scene
		printf "Springfield Butte, the other game'"'"'s characters: %s %d enemies from its list, %d locks, %s, its camera up to %d and across to %d, %d parts of its tune, %d things (%s, %s, %s, %s, %s), %s, %d charges, %s, %s, %s, %s, %s, %s, %s\n",
			bad ? "FAILED" : "passed", came, locks, waves ? "its waves over" : "ITS WAVES NOT OVER", high, most, parts,
			things, hive ? "the beehive down" : "NO BEEHIVE", swarm ? "its swarm out" : "NO SWARM",
			bird ? "the bluebird" : "NO BLUEBIRD", boulder ? "the boulder down" : "NO BOULDER",
			bob ? "Sideshow Bob'"'"'s roast eaten" : "BOB'"'"'S ROAST NOT EATEN",
			bear ? "the bear out of his cave" : "NO BEAR", charges, beaten ? "the bear beaten" : "THE BEAR NOT BEATEN",
			man ? "the man in the bear suit" : "NO MAN IN THE BEAR SUIT",
			maggie && carried ? "Maggie carried off" : "NO MAGGIE CARRIED OFF", closing ? "its closing scene over" : "NO CLOSING SCENE",
			end_scene ? "its end scene over" : "NO END SCENE",
			over ? "the stage over" : "THE STAGE NOT OVER", after ? "Dreamland after it" : "NO DREAMLAND AFTER IT"
	}' "$results/butte" > "$results/8"
# Dreamland (TMNT_STAGE=7): its enemies, its donuts' ways in, its locks, the stage over, then the turtle game's
awk '
	/comes in on the other game/ && !/type (7[789]|8[0-4]),/ { came++ }
	/comes in on the other game.s stage \(type (7[89]|8[0-4]),/ { letters++ }
	/Marge cloud rises/ { risen++ }
	/Marge cloud is beaten/ { beaten++ }
	/Dreamland.s flag on its school.s pole comes/ { flag = 1 }
	/Dreamland.s boss drops in/ { boss = 1 }
	/Dreamland.s boss takes its next form \(phase [1-4]/ { forms++ }
	/Dreamland.s boss puts out its chain/ { chain = 1 }
	/Dreamland.s boss is gone/ { gone = 1 }
	/Dreamland.s closing scene: the dream grows white/ { white = 1 }
	/Dreamland.s closing scene: the family wakes/ { wakes = 1 }
	/Dreamland.s closing scene is over/ { closing = 1 }
	/bonus stage 2: its results/ { bonus_results = 1 }
	/bonus stage 2: the road to Channel 6/ { car = 1 }
	/bonus stage 2: is over/ { bonus = 1 }
	/comes in on the other game.s stage \(type 2[135],/ { suits++ }
	/comes in on the other game.s stage \(type 20,/ { saxophones++ }
	/comes in on the other game.s stage \(type 19,/ { devils++ }
	/starts its way in 8 / { walk = 1 }
	/starts its way in 9 / { flight = 1 }
	/starts its way in 18 / { drop = 1 }
	/a lock while/ { locks++ }
	/the stage is over/ { over = 1 }
	over && /^stage: wanted 0/ && $10 + 0 == 256 { after = 1 }
	END {
		bad = came < 35 || suits < 15 || saxophones < 1 || devils < 1 || !walk || !flight || !drop || risen < 6 || beaten < 4 \
			|| letters < 8 || !flag || !boss || forms < 4 || !chain || !gone || !white || !wakes || !closing || !bonus_results || !car || !bonus || locks < 7 || !over || !after
		printf "Dreamland, the other game'"'"'s characters: %s %d enemies from its list (%d men in yellow suits, %d saxophones, %d devils), its donuts %s, %s and %s, %d Marge clouds risen and %d beaten, %d letters, %s, %s, %d of its forms, %s, %s, %s, %s, %d locks, %s, %s\n",
			bad ? "FAILED" : "passed", came, suits, saxophones, devils, walk ? "walking in" : "NOT WALKING IN",
			flight ? "flying across" : "NOT FLYING ACROSS", drop ? "dropping in" : "NOT DROPPING IN", risen, beaten, letters,
			flag ? "the flag on its school" : "NO FLAG", boss ? "its boss dropping in" : "NO BOSS", forms,
			chain ? "its chain out" : "NO CHAIN", gone ? "the boss beaten and gone" : "THE BOSS NOT BEATEN",
			white && wakes && closing ? "its closing scene over (the dream white, the family waking)" : "NO CLOSING SCENE",
			bonus_results && car && bonus ? "the second bonus stage after it (its results, the car scene)" : "NO BONUS STAGE", locks,
			over ? "the stage over" : "THE STAGE NOT OVER", after ? "the turtle game after it" : "NOTHING AFTER IT"
	}' "$results/dreamland" > "$results/9"
cat "$results/1" "$results/2" "$results/3" "$results/4" "$results/5" "$results/6" "$results/7" "$results/8" "$results/9"
if grep -q "FAILED" "$results/1" "$results/2" "$results/3" "$results/4" "$results/5" "$results/6" "$results/7" "$results/8" "$results/9"; then
	rm -r "$results"
	exit 1
fi
rm -r "$results"
exit 0
