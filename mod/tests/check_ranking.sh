#!/bin/sh
# The ranking of eight (src/system/mod_ranking.c): eight players come in, their scores set (150, 250 ... 850: players
# 5 to 8 the best), and stand still until the game is over (mod/tests/eight_ranking.txt); players 8 and 5 type their
# initials. After it the table must have all eight scores in their places among the table's own (850, 750, 650, 550,
# 450, 350, then the table's 312 and 257, 250, 206 and 164, then 150: player 1's, 12th), player 8's initials DCA at
# the top and player 5's B^A fourth, and the game must have gone on to BEST 10 PLAYERS. Ends with 1 when not so.
# Played without Springfield's opening (TMNT_NO_OPENING): the initials are typed at frames counted from its start.
#
#   mod/tests/check_ranking.sh
here=$(cd "$(dirname "$0")" && pwd)
tmnt=${TMNT_PORT:-$(dirname "$(dirname "$here")")/tmnt-port}    # (TMNT_PORT: another checkout of the engine, as a worktree of it)
results=$(mktemp -d) || exit 1
cd "$tmnt" || exit 1

TMNT_NO_OPENING=1 TMNT_NO_TEAM=1 TMNT_CHARACTERS=0,1,2,3,4,5,6,7 TMNT_STAGE=1 build/bin/tmnt_game_headless --script "$here/eight_ranking.txt" \
	--frames 10089 --dump 10088 --dump-dir "$results" > /dev/null 2>&1
python3 - "$results/10088_work_ram.bin" <<'EOF'
import sys
ram = open(sys.argv[1], "rb").read()      # (the work RAM from 060000, as the 68000 has it)
scores = [ram[0x3500 + 2 * i:0x3502 + 2 * i].hex() for i in range(12)]
names = [ram[0x35C8 + 4 * i:0x35CB + 4 * i].decode("latin-1") for i in range(10)]
want = ["0850", "0750", "0650", "0550", "0450", "0350", "0312", "0257", "0250", "0206", "0164", "0150"]
bad = scores != want or names[0] != "DCA" or names[3] != "B^A" or ram[0x0001] != 1
print("the ranking of eight: %s scores %s, initials %s, %s" % ("FAILED" if bad else "passed", " ".join(s.lstrip("0") for s in scores),
	" ".join(names[:4]), "back in the attract" if ram[0x0001] == 1 else "STILL IN THE GAME"))
sys.exit(1 if bad else 0)
EOF
status=$?
rm -r "$results"
exit $status
