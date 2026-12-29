#!/bin/sh
# play.sh NAME SECONDS "DIRECTIVES": plays the NEX on a Next from NextZXOS. The
# directives are lines of a pinesy-harness scenario, with ; between them.
# BUILD_TYPE is debug or release. The results are in build/test/NAME.
cd "$(dirname "$0")/../.." || exit 1
: "${PINESY_HARNESS:?set PINESY_HARNESS to the folder of pinesy-harness}"
: "${PINESY_HARNESS_IMAGES:?set PINESY_HARNESS_IMAGES to a folder for the clones of the SD card}"
export PINESY_HARNESS_IMAGES="$PINESY_HARNESS_IMAGES/$1" PINESY_HARNESS_RUNS="$PWD/build/test/$1"
export V_NEX="$PWD/build/${BUILD_TYPE:-debug}/Valhalla.nex" V_TAPE="$PWD/build/test/v.tzx"
mkdir -p "$PINESY_HARNESS_RUNS"
[ -e build/test/v.tzx ] || ln -s "$PWD/original/Valhalla (299).tzx" build/test/v.tzx     # the harness takes no spaces
{ cat test/next/play.scn; echo "seconds $2"; echo "timeout ${V_LIMIT:-60}"; echo "$3" | tr ';' '\n' | sed 's/^ *//'; } > "$PINESY_HARNESS_RUNS/play.scn"
python3 "$PINESY_HARNESS/run.py" "$PINESY_HARNESS_RUNS/play.scn" > "$PINESY_HARNESS_RUNS/out" 2>&1
s=$?
cat "$PINESY_HARNESS_RUNS"/play/latest/summary.txt | grep -i "expect\|exit\|fail\|MISSING" | head -20
exit $s
