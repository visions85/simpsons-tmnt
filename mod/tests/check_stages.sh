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
# game's characters (mod/tests/butte.txt: its players wander up and down the screen, so that one held off by a
# wall's corner gets round it): 40 or more enemies from its list, its locks, its things (its toilets' doors opening,
# its curtain rising, its shops' fronts swinging open, its booths' scenery coming down, Moe coming out), its camera
# at its record's end, its boss, the football player, coming out, throwing and beaten, its closing scene over, and then the
# fifth stage. Springfield Butte (TMNT_STAGE=6), with the other game's characters as four CPU players (mod/tests/cpu_stage.txt): 40 or more
# enemies from its list, its locks, its waves over, its camera climbing (up to 24 or more) and at its record's end
# (1980 across), its tune's eight parts, its things (8 or more come: its tree, whose beehive falls and lets its swarm
# out, Nelson, the gorge rocks, the bluebird, the boulder landing, the bear peeking, Sideshow Bob, his roast eaten),
# its boss, the bear, out of his cave, charging, beaten and the man in the bear suit, the stage over, its closing
# scene (Maggie floating in and carried off) and its end scene over, and then the sixth stage. Dreamland
# (TMNT_STAGE=7), with the other game's characters (mod/tests/butte.txt): 35 or more enemies from its list (its
# donuts by their three ways in, its men in yellow suits, its saxophones, its devils on clouds), its Marge clouds
# (3 or more rising and beaten: one rises as a player comes near it, so how many is the players' way's), its
# letters falling in (the star and the seven of MAGGIE!), the flag on its school, its locks, its boss dropping in,
# through its four forms, its chain out, beaten and gone, the stage over, its closing scene (the dream growing white,
# the family waking) over, the second bonus stage (its results and the car scene after it), and then the seventh
# stage (12000 frames more than the others: its boss's fight is long).
# Channel 6 (TMNT_STAGE=8), with the other game's characters (mod/tests/butte.txt): 60 or more enemies from its list
# (its ninjas, 15 or more, one at least by its run and jump up onto the boss's platform; its robot, which brings its
# tune), its locks, its things (3 or more doors opening, its lift coming down and rising away, Kent Brockman hit, its
# two cherry trees), its moon set cleared (the stage's tune again, two goons), its tune's four parts after its first
# (the robot's, the stage's again, its second half's, its boss's), its four waves begun and over, its camera at its
# record's end (2256 across), its boss (his doors put in and opened, he out of them, his spear's swing, his charge,
# a ninja out of a door that turns over, beaten and gone), the stage over, its closing scene (its curtain drawn,
# Smithers running by, the helicopter taking off, the line "MAGGIE!", the family hanging on) and its end scene, and
# then its eighth stage, the power plant. The power plant (TMNT_STAGE=9), so far: its opening (the family's walk
# along its corridor, the door into the office open, the players there), its first boss, Smithers (his walk in, his
# line, his bombs, his three phases, his jump and his dash in the third, beaten and gone), the scene after him (the
# wall burst), Mr. Burns' robot (out of the wall, its line, its five forms broken, Mr. Burns beaten), the stage over, its closing scenes, the ending's staff roll (which the script's presses skip), and then
# the turtle game's first area.
# Ends with 1 when a run is not so.
#
#   mod/tests/check_stages.sh [frames, 40000 unless given]
here=$(cd "$(dirname "$0")" && pwd)
tmnt=${TMNT_PORT:-$(dirname "$(dirname "$here")")/tmnt-port}    # (TMNT_PORT: another checkout of the engine, as a worktree of it)
frames=${1:-40000}
results=$(mktemp -d) || exit 1
cd "$tmnt" || exit 1

# run NAME STAGE CHARACTERS [SCRIPT [FRAMES [CPU]]]: the run's log lines that count (CPU: TMNT_CPU's players, when
# CPU players play it)
run() {
	env ${6:+TMNT_CPU=$6} TMNT_NO_TEAM=1 TMNT_STAGE=$2 TMNT_CHARACTERS=$3 TMNT_GOONS_LOG=1 TMNT_STAGE_LOG=1 TMNT_STAGE_TRACE=1 build/bin/tmnt_game_headless \
		--script "$here/${4:-stages.txt}" --frames "${5:-$frames}" 2>&1 >/dev/null \
		| grep -E "comes in on the other game's stage|starts its way in|forest.s lightning|^stage: wanted|^simpsons stage: |closing scene is over|cliff scene is over|teacup ride|^trace |Krusty balloon (rises|lands beaten)|^thing |Foot soldier of kind|gangster|football player|the bear|end scene|Butte.s closing scene|Marge cloud|Dreamland.s flag|Dreamland.s boss|Dreamland.s closing|bonus stage|Channel 6|power plant|Smithers (walks in|speaks|throws|goes on|jumps|dashes|is beaten|is gone)|scene after Smithers|wall bursts|Mr. Burns|power plant.s closing scenes" > "$results/$1"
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
run moes 5 4,5,6,7 butte.txt &
run butte 6 4,5,6,7 cpu_stage.txt "$frames" 1:8,2:8,3:8,4:8 &     # (four CPU players: cpu_stage.txt)
run dreamland 7 4,5,6,7 butte.txt $((frames + 12000)) &
run channel6 8 4,5,6,7 butte.txt $((frames + 4000)) &      # (more: its closing scenes after its boss)
run plant 9 4,5,6,7 butte.txt 26000 &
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
# Dreamland (TMNT_STAGE=7): its enemies, its donuts' ways in, its locks, the stage over, then the seventh stage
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
	over && /the camera starts at 0, 0/ { after = 1 }      # (the seventh stage after it: Channel 6)
	END {
		bad = came < 35 || suits < 10 || saxophones < 1 || devils < 1 || !walk || !flight || !drop || risen < 3 || beaten < 3 \
			|| letters < 8 || !flag || !boss || forms < 4 || !chain || !gone || !white || !wakes || !closing || !bonus_results || !car || !bonus || locks < 7 || !over || !after
		printf "Dreamland, the other game'"'"'s characters: %s %d enemies from its list (%d men in yellow suits, %d saxophones, %d devils), its donuts %s, %s and %s, %d Marge clouds risen and %d beaten, %d letters, %s, %s, %d of its forms, %s, %s, %s, %s, %d locks, %s, %s\n",
			bad ? "FAILED" : "passed", came, suits, saxophones, devils, walk ? "walking in" : "NOT WALKING IN",
			flight ? "flying across" : "NOT FLYING ACROSS", drop ? "dropping in" : "NOT DROPPING IN", risen, beaten, letters,
			flag ? "the flag on its school" : "NO FLAG", boss ? "its boss dropping in" : "NO BOSS", forms,
			chain ? "its chain out" : "NO CHAIN", gone ? "the boss beaten and gone" : "THE BOSS NOT BEATEN",
			white && wakes && closing ? "its closing scene over (the dream white, the family waking)" : "NO CLOSING SCENE",
			bonus_results && car && bonus ? "the second bonus stage after it (its results, the car scene)" : "NO BONUS STAGE", locks,
			over ? "the stage over" : "THE STAGE NOT OVER", after ? "Channel 6 after it" : "NO CHANNEL 6 AFTER IT"
	}' "$results/dreamland" > "$results/9"
# Channel 6 (TMNT_STAGE=8): its enemies, its ninjas and their way in, its robot, its locks, its tune's parts, its
# camera at its record's end, its boss, the stage over, then the turtle game's
awk '
	/comes in on the other game/ { came++ }
	/comes in on the other game.s stage \(type 1[345],/ { ninjas++ }
	/comes in on the other game.s stage \(type 36,/ { robots++ }
	/starts its way in 7 / { jumps++ }
	/a lock while/ { locks++ }
	/Channel 6.s tune goes on to its part [1-4]/ { tune++; parts[$NF]++ }
	/Channel 6.s boss.s doors are put in/ { boss_doors = 1 }
	/Channel 6.s boss has his doors opened/ { opened = 1 }
	/Channel 6.s boss comes out/ { out = 1 }
	/Channel 6.s boss swings his spear/ { swings++ }
	/Channel 6.s boss charges/ { charges++ }
	/Channel 6.s boss.s door [0-3] turns over/ { turns++ }
	/starts its way in 8 / { steps++ }
	/Channel 6.s boss is beaten/ { beaten = 1 }
	/Channel 6.s boss is gone/ { gone = 1 }
	/Channel 6.s closing scene: starts/ { scene_start = 1 }
	/Channel 6.s closing scene: its curtain is drawn/ { curtain = 1 }
	/Channel 6.s closing scene: Smithers runs by/ { smithers = 1 }
	/Channel 6.s closing scene: the helicopter takes off/ { take_off = 1 }
	/Channel 6.s closing scene: MAGGIE!/ { line = 1 }
	/Channel 6.s closing scene: the family hangs on/ { hang = 1 }
	/Channel 6.s closing scene is over/ { scene_over = 1 }
	/Channel 6.s end scene starts/ { end_start = 1 }
	/Channel 6.s end scene is over/ { end_over = 1 }
	/Channel 6.s robot brings its tune/ { robot_tune = 1 }
	/Channel 6.s moon set is cleared/ { cleared = 1 }
	/Channel 6.s door opens/ { doors++ }
	/Channel 6.s lift comes down/ { lift = 1 }
	/Channel 6.s lift rises away/ { lift_gone = 1 }
	/Channel 6.s Kent Brockman is hit/ { kent = 1 }
	/Channel 6.s thing 1 .* comes/ { trees++ }
	/its waves begin/ { waves++ }
	/its waves are over/ { waves_over++ }
	/goes on to its record.s entry 1/ { at_end = 1 }
	/the stage is over/ { over = 1 }
	end_over && /the power plant.s opening starts/ { after = 1 }      # (its eighth stage after it)
	END {
		in_order = tune == 4 && parts[1] == 1 && parts[2] == 1 && parts[3] == 1 && parts[4] == 1
		boss = boss_doors && opened && out && swings && charges && turns && steps && beaten && gone
		closing = scene_start && curtain && smithers && take_off && line && hang && scene_over && end_start && end_over
		bad = came < 60 || ninjas < 15 || robots < 1 || jumps < 1 || locks < 10 || !in_order || !at_end || !over || !after \
			|| !robot_tune || !cleared || doors < 3 || !lift || !lift_gone || !kent || trees != 2 || waves != 4 || waves_over != 4 \
			|| !boss || !closing
		printf "Channel 6, the other game'"'"'s characters: %s %d enemies from its list (%d ninjas, %d by the run and jump up; %d robots), %d locks, %d doors open, %s, %s, %d cherry trees, %s, %d waves begun and %d over, %s, %s, %s, %s, %s, %s\n",
			bad ? "FAILED" : "passed", came, ninjas, jumps, robots, locks, doors,
			lift && lift_gone ? "its lift down and away" : "NO LIFT", kent ? "Kent Brockman hit" : "KENT BROCKMAN NOT HIT", trees,
			robot_tune && cleared ? "its moon set cleared" : "ITS MOON SET NOT CLEARED", waves, waves_over,
			in_order ? "its tune'"'"'s four parts on" : sprintf("ITS TUNE'"'"'S PARTS %d (1: %d, 2: %d, 3: %d, 4: %d)", tune, parts[1], parts[2], parts[3], parts[4]),
			at_end ? "its camera at its record'"'"'s end" : "ITS CAMERA NOT AT ITS END",
			boss ? sprintf("its boss out of his doors (%d swings, %d charges, %d ninjas out of his doors) beaten and gone", swings, charges, steps) \
				: sprintf("ITS BOSS NOT ALL THERE (doors %d, opened %d, out %d, swings %d, charges %d, doors turned %d, ninjas out %d, beaten %d, gone %d)",
					boss_doors, opened, out, swings, charges, turns, steps, beaten, gone),
			over ? "the stage over" : "THE STAGE NOT OVER",
			closing ? "its closing scene (the curtain, Smithers, the helicopter, the family hanging on) and its end scene over" \
				: sprintf("ITS CLOSING SCENES NOT ALL THERE (start %d, curtain %d, Smithers %d, take-off %d, line %d, hang %d, over %d, end scene %d to %d)",
					scene_start, curtain, smithers, take_off, line, hang, scene_over, end_start, end_over),
			after ? "the power plant after it" : "NO POWER PLANT AFTER IT"
	}' "$results/channel6" > "$results/10"
# the power plant (TMNT_STAGE=9), so far: its entrance scene (skipped by the script's presses), its opening (the
# family's walk, the office's door open, the players there), its first boss, Smithers (in, his line, his bombs, his
# three phases, his jump and his dash, beaten and gone), the stage over once he is, then the turtle game's
awk '
	/the power plant.s entrance scene starts/ { yard = 1 }
	/the power plant.s entrance scene is over/ { yard_over = 1 }
	yard_over && /the power plant.s opening starts/ { started = 1 }
	/the power plant.s office door opens/ { door = 1 }
	/the power plant.s opening is over \(the camera at 80[0-4];/ { arrived = 1 }
	arrived && /Smithers walks in/ { in_ = 1 }
	in_ && /Smithers speaks/ { spoke = 1 }
	spoke && /Smithers throws [0-9]+ bombs/ { throws++ }
	/Smithers goes on to his next phase/ { phases++ }
	phases == 2 && /Smithers jumps/ { jumps++ }
	phases == 2 && /Smithers dashes/ { dashes++ }
	phases == 2 && /Smithers is beaten/ { beaten = 1 }
	beaten && /Smithers is gone/ { gone = 1 }
	gone && /the power plant.s scene after Smithers starts/ { scene = 1 }
	scene && /the power plant.s wall bursts \(its piece out\)/ { wall = 1 }
	wall && /Mr. Burns. robot stands in the wall/ { robot = 1 }
	robot && /Mr. Burns. robot speaks/ { robot_spoke = 1 }
	robot_spoke && /Mr. Burns. robot fights/ { fights = 1 }
	fights && /Mr. Burns. robot goes on as its next form/ { forms++ }
	/Mr. Burns. robot (swings|lobs|holds|fires)/ { moves++ }
	forms == 4 && /Mr. Burns. robot is gone: Mr. Burns stands there/ { out = 1 }
	out && /Mr. Burns is beaten/ { burns = 1 }
	burns && /the stage is over/ { over = 1 }
	over && /closing scenes: Maggie sits by Mr. Burns/ { maggie = 1 }
	maggie && /closing scenes: Mr. Burns. face/ { face = 1 }
	face && /closing scenes: Maggie.s pacifier/ { pacifier = 1 }
	pacifier && /closing scenes: the reunion in the office/ { reunion = 1 }
	reunion && /closing scenes: the family together/ { together = 1 }
	together && /closing scenes: the ending.s staff roll/ { roll = 1 }
	roll && /closing scenes: (over|its staff roll skipped)/ { closed = 1 }
	closed && /the game is over after its last stage/ { ended = 1 }
	ended && /its GAME OVER/ { after = 1 }
	END {
		boss = in_ && spoke && throws >= 5 && phases == 2 && jumps && dashes && beaten && gone
		second = scene && wall && robot && robot_spoke && fights && forms == 4 && moves >= 12 && out && burns
		bad = !yard || !yard_over || !started || !door || !arrived || !boss || !second || !over || !closed || !after
		printf "the power plant, the other game'"'"'s characters: %s %s, %s, %s, %s, %s (%d throws of bombs, %d phases after his first, %d jumps, %d dashes) %s, %s (%d forms after its first, %d of its moves), %s, %s, %s\n", bad ? "FAILED" : "passed",
			yard && yard_over ? "its entrance scene" : "NO ENTRANCE SCENE", started ? "its opening after it" : "NO OPENING", door ? "the office'"'"'s door open" : "ITS DOOR NOT OPEN",
			arrived ? "the players in the office" : "THE PLAYERS NOT THERE", in_ && spoke ? "Smithers in with his line" : "NO SMITHERS", throws, phases, jumps, dashes,
			beaten && gone ? "beaten and gone" : "NOT BEATEN", second ? "the wall burst, Mr. Burns'"'"' robot out of it, broken and Mr. Burns beaten" : "MR. BURNS'"'"' ROBOT NOT ALL THERE", forms, moves,
			over ? "the stage over" : "THE STAGE NOT OVER",
			closed ? "its closing scenes (Maggie by Mr. Burns, his face, her pacifier, the reunion, the family together) and the ending'"'"'s staff roll" : sprintf("ITS CLOSING SCENES NOT ALL THERE (%d %d %d %d %d %d %d)", maggie, face, pacifier, reunion, together, roll, closed),
			after ? "the game over after it, with that game'"'"'s GAME OVER" : "THE GAME NOT OVER AFTER IT"
	}' "$results/plant" > "$results/11"
cat "$results/1" "$results/2" "$results/3" "$results/4" "$results/5" "$results/6" "$results/7" "$results/8" "$results/9" "$results/10" "$results/11"
if grep -q "FAILED" "$results/1" "$results/2" "$results/3" "$results/4" "$results/5" "$results/6" "$results/7" "$results/8" "$results/9" "$results/10" "$results/11"; then
	rm -r "$results"
	exit 1
fi
rm -r "$results"
exit 0
