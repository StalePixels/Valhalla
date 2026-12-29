# The tests

| Test | What it checks | It needs |
|---|---|---|
| `rules/run.sh LIST SALT [PLACE]` | the original in MAME's 48K Spectrum and `src/rules` on this computer get the same orders and random numbers. Text, figure commands, people, places, things and columns are compared after each order and each pass | `V_MAME`, `V_ROM`, a C compiler |
| `rules/run.sh random SEED COUNT PASSES [near]` | the same with random orders, and free passes of the world between them. `near` takes the people and things of the start | the same |
| `rules/run.sh words FILE` | both find the same words in the lines of FILE | the same |
| `next/rules.sh LIST SALT [PLACE]` | the NEX gets a list and has the same text and state as the rules on this computer | `PINESY_HARNESS`, `PINESY_HARNESS_IMAGES` |
| `next/first.sh` | the first start downloads the tape from the real server | the same, a network |
| `next/play.sh NAME SECONDS "STEPS"` | plays the NEX with keys and snapshots. With `next/stage.lua` as the probe, `V_SET` sets up a scene. `next/pace.lua` measures the ticks in a second | the same |
| `leaks.py` | no bytes of the tape in the NEX, nor in a file for git | |
| `../tools/map/check.py` | the map of the tape | |

All need the tape in `original/`. `BUILD_TYPE` is `debug` or `release`. The results are in `build/test/`.

| Variable | What it is |
|---|---|
| `V_MAME` | the command for MAME |
| `V_ROM` | the ROM of the 48K Spectrum |
| `PINESY_HARNESS` | the folder of pinesy-harness |
| `PINESY_HARNESS_IMAGES` | a folder for the clones of the SD card |
| `PINESY_HARNESS_PROBE`, `V_MAP` | for a probe with `play.sh`: its path, and the link map of the build |

## The lists

A line has the numbers of words, as `docs/map.md` counts them, `#n` for a number of crowns, and `+n` for n passes of the world after the order. `P person byte value`, `M place byte value`, `W word load` and `F food` set up a scene first.

| List | Place | What it plays |
|---|---|---|
| `box`, `weak` | 48, 14 | chest and cupboard, the key, strength |
| `ring` | 71 | ringways, and orders with something missing |
| `thief` | 71 | a full place, and Klepto |
| `trade`, `sell` | 71 | offers, sales, refusals |
| `odd` | 71 | weapons, shields, throwing, rude words, hunger |
| `more` | 71 | others who act, pause, food on arrival |
| `places` | any | what a place needs and forbids, help |
