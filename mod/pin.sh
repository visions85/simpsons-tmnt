#!/bin/sh
# Pins the engine's commit in setup.sh: tmnt-port's HEAD, once it is pushed to the engine's repository, so that a
# new machine's setup gets the engine as it is now. Commit setup.sh after it.
set -e
here=$(cd "$(dirname "$0")" && pwd)
root=$(dirname "$here")
commit=$(git -C "$root/tmnt-port" rev-parse HEAD)
git -C "$root/tmnt-port" fetch -q origin
if [ -z "$(git -C "$root/tmnt-port" branch -r --contains "$commit" --list 'origin/*')" ]; then
	echo "tmnt-port's HEAD ($commit) is not on the engine's repository yet: push it first" >&2
	exit 1
fi
sed -i.bak "s/^TMNT_PORT_COMMIT=[0-9a-f]*/TMNT_PORT_COMMIT=$commit/" "$root/setup.sh"
rm -f "$root/setup.sh.bak"
echo "setup.sh pins tmnt-port $commit"
