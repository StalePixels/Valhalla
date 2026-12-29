#!/bin/sh
# rules.sh LIST SALT [PLACE]: plays test/rules/LIST.list on the Next and in the same rules
# on this computer, and compares the text and the whole state at each order.
[ -n "$3" ] && export H="$3"
cd "$(dirname "$0")/../.." || exit 1
mkdir -p build/test
export V_LOG="$PWD/build/test/next-$1.log" V_MAP="$PWD/build/${BUILD_TYPE:-debug}/tmp/Valhalla.map" V_SALT="$2"
export V_LIST="$PWD/build/test/$1.list" PINESY_HARNESS_PROBE="$PWD/test/next/rules.lua"
sed 's/ +[0-9]*$//' "test/rules/$1.list" > "$V_LIST"
cc -Isrc/rules -o "build/test/ours-$1" test/rules/ours.c src/rules/rules.c src/asks/asks.c src/asks/parse.c src/asks/words.c src/state.c src/text.c || exit 1
V_LIMIT=${V_LIMIT:-55} test/next/play.sh "rules-$1" 900 "key 12.5 {ENTER}" > /dev/null
"build/test/ours-$1" "original/Valhalla (299).tzx" "$V_LIST" "$2" > "build/test/ours-$1.log"
python3 test/next/rules.py "$1"
