#!/bin/bash
# Headless-ish autotest: installs test-only on_action/events, starts HOI4 as GER,
# waits for "ID_TEST DONE" (or timeout) in game.log, stops the game, removes test files.
# Usage: tools/autotest.sh [extra hoi4 args...]
MOD="$(cd "$(dirname "$0")/.." && pwd)"
USERDIR="$(cd "$MOD/../.." && pwd)"
GAME="$HOME/.local/share/Steam/steamapps/common/Hearts of Iron IV"
LOG="$USERDIR/logs/game.log"
ERR="$USERDIR/logs/error.log"
TIMEOUT="${AUTOTEST_TIMEOUT:-600}"
# usage: AUTOTEST_DAYS=330 tools/autotest.sh -start_speed=5

cleanup() {
	rm -f "$MOD/common/on_actions/id_zz_autotest_on_actions.txt" "$MOD/events/id_zz_autotest_events.txt"
}
trap cleanup EXIT

cp "$MOD/tools/autotest/id_autotest_on_actions.txt" "$MOD/common/on_actions/id_zz_autotest_on_actions.txt"
cp "$MOD/tools/autotest/id_autotest_events.txt" "$MOD/events/id_zz_autotest_events.txt"
# end day (default: past the day-1450 checkpoint)
sed -i "s/@DONE_DAY@/${AUTOTEST_DAYS:-1452}/" "$MOD/common/on_actions/id_zz_autotest_on_actions.txt"

cd "$GAME"
./run_hoi4 ${AUTOTEST_START:--start_tag=GER} -nosound -debug "$@" >/dev/null 2>&1 &
PID=$!
echo "started pid $PID"

for ((t = 0; t < TIMEOUT; t += 5)); do
	sleep 5
	if ! kill -0 "$PID" 2>/dev/null; then echo "game exited"; break; fi
	if [ -z "$AUTOTEST_NODONE" ] && grep -q "ID_TEST DONE" "$LOG" 2>/dev/null; then echo "done"; break; fi
done
pkill -P "$PID" 2>/dev/null; kill "$PID" 2>/dev/null
sleep 3

echo "=== ID_TEST lines"
grep "ID_TEST" "$LOG" | grep -v "ID_TEST day" | sed 's/^\[[^]]*\]\[[^]]*\]: //'
echo "last day: $(grep 'ID_TEST day' "$LOG" | tail -1)"
echo "=== error.log (id_ related)"
grep -n "id_\|immersive" "$ERR" | grep -v "Invalid supported_version\|thumbnail" | head -40
