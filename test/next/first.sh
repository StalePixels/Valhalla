#!/bin/sh
# first.sh: the first start, with only the NEX on the card. The tape comes from the
# real server, at real speed, and must be the file in original/.
cd "$(dirname "$0")/../.." || exit 1
: "${PINESY_HARNESS:?set PINESY_HARNESS to the folder of pinesy-harness}"
: "${PINESY_HARNESS_IMAGES:?set PINESY_HARNESS_IMAGES to a folder for the clones of the SD card}"
export PINESY_HARNESS_IMAGES="$PINESY_HARNESS_IMAGES/first" PINESY_HARNESS_RUNS="$PWD/build/test/first"
unset PINESY_HARNESS_PROBE
mkdir -p "$PINESY_HARNESS_RUNS"
cat > "$PINESY_HARNESS_RUNS/first.scn" <<S
put $PWD/build/${BUILD_TYPE:-release}/Valhalla.nex /val/Valhalla.nex
autostart CD "/val"
autostart .nexload Valhalla.nex
live cdn.nextbestnetwork.com
seconds 45
snap 12 20 30 44
expect 44 VALHALLA\\x00 8 00
S
python3 "$PINESY_HARNESS/run.py" --keep-image "$PINESY_HARNESS_RUNS/first.scn" > "$PINESY_HARNESS_RUNS/out" 2>&1
grep -h "expect\|exit" "$PINESY_HARNESS_RUNS/first/latest/summary.txt"
python3 - "$PINESY_HARNESS_RUNS/first/latest/sd.img" <<P
import os, struct, subprocess, sys
img = os.path.realpath(sys.argv[1])
start = struct.unpack('<I', open(img, 'rb').read(512)[0x1C6:0x1CA])[0] * 512
got = subprocess.run(['mcopy', '-i', f'{img}@@{start}', '::/val/Valhalla (299).tzx', '-'], capture_output=True).stdout
print('download:', 'MATCH' if got == open('original/Valhalla (299).tzx', 'rb').read() else f'DIFFERENT, {len(got)} bytes')
os.remove(img)
P
