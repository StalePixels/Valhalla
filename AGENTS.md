# Valhalla

A mod for the ZX Spectrum Next of the Spectrum adventure Valhalla. The NEX reads the original tape: words, texts, people, places and the cells of the figures. The rules are our own C and give the same results as the original's. It is written in C for z88dk with zsdcc, on the framework at `lib/gitinit2gameshit` (the `sp_` functions) and on SPO/OGE, the start-up that `spooge.py` made.

## The program

| File | What it does |
|---|---|
| `src/world.h` | the pages, the rows of the screen, the requests to bank show |
| `src/main.c` | start-up: the tape and the cells to RAM, then the game |
| `src/state.c` | the state that the banks share, random numbers, what a place is like |
| `src/text.c` | sentences from the words and texts of the tape |
| `src/keys.c` | the keyboard and the line that the player types |
| `src/outside.c` | what the rules call: the tape, time, sound, the saved game, the way to the other banks |
| `src/rules/rules.c` | bank 16: orders, people, fights, trade, the world |
| `src/show/` | bank 17: `figures.c` people and things as sprites, `scene.c` the pictures, `rows.c` the panel and the text rows |
| `src/asks/` | bank 18: `words.c` letters to words, `parse.c` words to an order, `asks.c` who, what, where, how, help, list |

`docs/map.md` has the tape, the tables and the rules in words.

**The tape is a constant.** The start-up checks its size and CRC32, so every text and table has a fixed place in the file. `src/rules/texts.h` has the texts, the top of each file the tables. Nothing searches or parses the tape. Never write a text of the game in our source.

**The rules know no screen.** `rules.h` lists what they call, under "The outside". So they also run on a computer, and the tests compare them there with the original. Take each random number that the original takes, in the same order, also where it cannot matter. Its faults stay, with a comment.

**Time.** Interrupts are off. `tick()` is one fiftieth of a second at 50 and at 60 Hz, and reads the keys. Everything that waits, waits with it. `think()` is the time that a thought takes in the original; a line of the player ends it.

**The saved game** is `world_t w`, as it is. A change to `world_t` makes old files useless.

**Pictures of the places** are in `art/loc/`, wholly our own and in git. `tools/art/draw.py` draws them. `tools/scenes.py` packs them behind the program in the NEX, before the data of SPO/OGE. `scene.c` unpacks one to the Layer 2 that is not shown, then changes over.

**Figures.** Each one on the screen has a page of RAM with its finished pictures, six 4-bit tiles for each, six sprites, and a palette of its own (the 14th figure and later ones share). `w.look` says what it wears and which limbs show. The masks give each pixel a material, and `tools/art/figures.py` has the colours of each character.

**Made files:** `src/rules/texts.h` by `tools/map/texts.py`; `gfx/pictures.json` and `src/show/cells.h` by `tools/map/cells.py`; `src/show/colours.h` and `art/cell/` by `tools/art/figures.py`; `src/show/panel.h` and `src/show/places.h` by `tools/art/panel.py`; `art/loading/screen.png` by `tools/art/loading.py`. After a change of a cell or of the loading screen: `tools/masks.py palette figure art/cell/man0.png`, `tools/masks.py make`.

**MMU2 and MMU3** are the window for other pages. `window_close()` puts pages 10 and 11 back, before any wait and before any file call.

Write no negative constant index such as `p[-50]`: the address comes out wrong in this build. Point at the first of the bytes and use positive ones.

## Where to read

- The framework's `README.md`, then `docs/tools.md` and `docs/getting-started.md`.
- `docs/map.md`, `tools/art/README.md`, `test/README.md`.
- One doc per library folder in the framework's `docs/`. Read a folder's doc
  before you call its functions: it gives each function's arguments, the MMU
  slots and registers it changes, the library functions it calls, and where it
  may be linked.

## How this project is built

- `Makefile` is the hand-written build. It includes `banks.mk`.
- `banks.mk` belongs to `sp.py`. Do not edit it; run `sp.py` to change it.
- `src/main.lst` lists the files compiled into main memory. Each bank has
  `src/<bank>/<bank>.lst`. Paths in a `.lst` are relative to the `.lst`.
  A line `@path.lst` takes in another list; `sp.py lib add` writes one for a
  library function with a list of its own (the framework's docs/tools.md).
- `make` builds `build/debug/Valhalla.nex`. `make release` builds `build/release/Valhalla.nex`,
  with zsdcc's slower, deeper register allocator search. Each type builds only
  what changed in its own folder: change type without `make clean`.

## Use sp.py, not hand edits

`sp.py` is `lib/gitinit2gameshit/tools/sp.py`. Run it from this directory.

- `sp.py bank add NAME NUMBER` makes a 16K bank and adds it to `banks.mk`.
  `sp.py bank add NAME PAGE --page` makes an 8K page instead.
- `sp.py bank list` shows main memory and the banks, with their files.
- `sp.py lib add FUNCTION BANK` adds a library function, and every library
  function it calls, to a list. `BANK` is a bank name, a bank number, a page
  name, or `main`. Read its warnings: they quote the doc rules about where the
  function may be linked.
- `sp.py core set VERSION` states the core version the project requires, for
  example 3.03.03. A framework folder that needs a newer core stops the build.
- `sp.py check` compiles every framework file.
- `sp.py size` lists the bytes that each bank and page uses and has free, after
  a build. With a bank or page name, or `main`, it lists what is in it.
- `sp.py trk compile SONG.spm --out FILE` compiles a song for the music player,
  the framework's `tracker` folder (`docs/tracker.md`).

Your own `.c` files go in the `.lst` of the bank, or of main memory, where they
belong. Code in a bank runs at 0xC000; call it from main memory with `sp_far16`
or `sp_far16_ptr`. Code in a page runs at 0xC000 too; call it with `sp_far8` or
`sp_far8_ptr` (see the framework's `docs/mem.md`).

## The original game

The program reads its graphics and data from the original files on the SD card.

**Nothing of the original goes into git, the NEX or a release zip**: no code, no
data, no picture made from it. `.gitignore` covers the original files and the
finished PNGs. Masks and palettes are tracked.

- `game.cfg` has the original files, their size and CRC32, the server, the
  start-up screen's text and colours, and the place of the loading screen.
  `tools/config.py` checks it and writes `src/config.h`.
- A `.z80` file is unpacked to RAM at start-up, from its `page` in `game.cfg` on.
  A place in it is a place in the unpacked memory, in every table, tool and call.
  `tools/originals.py` gives the tools those bytes.
- `src/spooge.h` has the memory plan, the results and the start-up.
- `src/disk/disk.h` is the interface for the game: load a group of pictures and
  its data, load a palette, find a picture, read any bytes of an original file.
- `gfx/pictures.json` has the tables of the pictures and the data.
  `tools/pack.py` writes `src/disk/pics.h` and `src/disk/regions.h` from it.
  `gfx/README.md` describes the tables, the masks and `tools/masks.py`.
- `spooge.mk` has the build rules for all of these. The `Makefile` includes it.

Do not edit `src/config.h`, `src/disk/pics.h` or `src/disk/regions.h`: `make`
writes them. A change to the tables can change the numbers in them.

The pages `boot` (40) and `disk` (41) run at 0xC000. Main memory calls them with
`sp_far8` and `sp_far8_ptr`, and a request or a file name for them is in main
memory. The start-up runs with interrupts off. `src/boot/net.lst` has the
network functions, and `make` leaves it out when no file has an `nbn_path`.

`src/world.h` has the pages of the game, and `src/spooge.h` those of the start-up.
