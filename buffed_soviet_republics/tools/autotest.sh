#!/bin/bash
# Script autotest: installs test-only on_action/events, starts HOI4 as SOV in debug mode,
# waits for "BSR_TEST DONE" in game.log, stops the game, removes the test files and prints
# BSR_TEST lines + error.log lines mentioning this mod.
# Usage: tools/autotest.sh [extra hoi4 args...]
MOD="$(cd "$(dirname "$0")/.." && pwd)"
USERDIR="$(cd "$MOD/../.." && pwd)"
GAME="$HOME/.local/share/Steam/steamapps/common/Hearts of Iron IV"
LOG="$USERDIR/logs/game.log"
ERR="$USERDIR/logs/error.log"
TIMEOUT="${AUTOTEST_TIMEOUT:-600}"

cleanup() {
	rm -f "$MOD/common/on_actions/bsr_zz_autotest_on_actions.txt" "$MOD/events/bsr_zz_autotest_events.txt"
}
trap cleanup EXIT
python3 -I "$MOD/tools/gen.py" && python3 -I "$MOD/tools/gen_autotest.py" || exit 1
cp "$MOD/tools/autotest/bsr_autotest_on_actions.txt" "$MOD/common/on_actions/bsr_zz_autotest_on_actions.txt"
cp "$MOD/tools/autotest/bsr_autotest_events.txt" "$MOD/events/bsr_zz_autotest_events.txt"

cd "$GAME"
./run_hoi4 ${AUTOTEST_START:--start_tag=SOV} -start_speed=5 -nosound -debug "$@" >/dev/null 2>&1 &
PID=$!
echo "started pid $PID"
for ((t = 0; t < TIMEOUT; t += 5)); do
	sleep 5
	if ! kill -0 "$PID" 2>/dev/null; then echo "game exited"; break; fi
	if [ -z "$AUTOTEST_NODONE" ] && grep -q "BSR_TEST DONE" "$LOG" 2>/dev/null; then echo "done"; break; fi
done
if [ -z "$AUTOTEST_KEEP" ]; then pkill -P "$PID" 2>/dev/null; kill "$PID" 2>/dev/null; sleep 3; fi

echo "=== BSR_TEST lines"
grep "BSR_TEST" "$LOG" | sed 's/^\[[^]]*\]\[[^]]*\]: //'
echo "=== error.log (this mod)"
grep -n "BSR_\|bsr_\|buffed_soviet\|BSR_republic" "$ERR" | grep -v "Invalid supported_version\|thumbnail" | head -60
