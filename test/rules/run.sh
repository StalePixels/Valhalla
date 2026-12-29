#!/bin/sh
# run.sh LIST SALT [PLACE]    plays LIST.list in the original and in src/rules on
#                             this computer, and compares after each order and pass
# run.sh random SEED COUNT PASSES [near]    the same with COUNT random orders
# run.sh words FILE           the words that both find in the lines of FILE
# SALT and SEED pin the random numbers.
cd "$(dirname "$0")/../.." || exit 1
: "${V_MAME:?set V_MAME to the command for MAME, such as "/path/to/Pinesy --"}"
: "${V_ROM:?set V_ROM to the ROM of the 48K Spectrum}"
D="$PWD/build/test/orig-$1-$2" T="$PWD/original/Valhalla (299).tzx"
mkdir -p "$D/roms/spectrum" && cp "$V_ROM" "$D/roms/spectrum/spectrum.rom" || exit 1
export V_LOG="$D/log" V_TAPE="$T"
case $1 in
words) export V_WORDS="$2"; D="$PWD/build/test/orig-words"; mkdir -p "$D"; V_LOG="$D/log"
    cc -Isrc/rules -o "$D/ours" test/rules/words.c src/asks/words.c || exit 1 ;;
random) python3 test/rules/lists.py "$2" "$3" "$4" $5 > "$D/list"; export V_LIST="$D/list" V_SALT="$2" ;;
*) cp "test/rules/$1.list" "$D/list"; export V_LIST="$D/list" V_SALT="$2"
    [ -n "$3" ] && export H="$3" ;;
esac
SDL_VIDEODRIVER=dummy timeout -k 5 "${V_LIMIT:-55}" $V_MAME spectrum -rompath "$PWD/build/test/orig-$1-$2/roms" -video none -sound none \
    -nothrottle -skip_gameinfo -autoboot_delay 0 -autoboot_script test/rules/original.lua \
    -cfg_directory "$D/cfg" -nvram_directory "$D/nv" -snapshot_directory "$D/sn" > "$D/out" 2>&1
if [ "$1" = words ]; then
    grep ' =' "$D/log" > "$D/a"
    "$D/ours" "$T" < "$2" > "$D/b"
    diff "$D/a" "$D/b" && echo "words: the same for $(wc -l < "$D/a") lines"
else
    cc -Isrc/rules -o "$D/ours" test/rules/ours.c src/rules/rules.c src/asks/asks.c src/asks/parse.c src/asks/words.c src/state.c src/text.c || exit 1
    timeout 20 "$D/ours" "$T" "$D/list" "$V_SALT" > "$D/ours.log"
    python3 test/rules/compare.py "$1 $2" "$D/log" "$D/ours.log"
fi
