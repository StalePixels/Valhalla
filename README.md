# Valhalla Enhancer

A mod for the ZX Spectrum Next of the 1983 Spectrum adventure Valhalla, by Legend, with 256-colour pictures of all 81 places and hardware sprites for its 39 characters. The people, the rules, the texts and the pace are those of the original. Its start-up is that of [SPO/OGE](https://github.com/StalePixels/SPOOGE).

<img src="docs/screenshots/valheim.png" width="320" height="256" alt="Thor, Leer, Loki and a dragon in front of Valheim"> <img src="docs/screenshots/hell.png" width="320" height="256" alt="A burnt castle on the ice of Hell"> <img src="docs/screenshots/hall.png" width="320" height="256" alt="Loki's hall, with a cupboard">

You live among the gods and monsters of the North. They walk, trade, eat, fight and die whether you do something or not. Type what you want to do, or what somebody else should do for you. Six things with a name are hidden in Asgard, Midgard and Hell, and some ways open only to those who carry the right one.

## Get the game

The game is on SPUN, the Next's package manager: [Valhalla Enhancer](https://spun.nextbestnetwork.com/catalogue/uclco4). On a Next with SPUN:

```
.spun get uclco4
```

Or download the [zip](https://spun.nextbestnetwork.com/catalogue/uclco4/download) and copy its files to a folder on the SD card. The game's page is [www.stalepixels.com/dev/spooge/valhalla](https://www.stalepixels.com/dev/spooge/valhalla/).

## Start it

Open `Valhalla.nex` in the NextZXOS Browser. The first run downloads the original tape image through the Next's WiFi and saves it as `Valhalla (299).tzx`, beside the NEX. Later runs need no network. You can also put the file there yourself. It must be 47944 bytes with CRC32 `C67A3699`. The program checks it at each start, and never writes over a file that is on the card.

A key ends the loading screen, or wait ten seconds.

## Play

Type a sentence and press ENTER. You can shorten words, and small mistakes are understood. A word that the game does not know turns red.

| What you type | |
|---|---|
| `north`, `sw`, `go to loki` | walk |
| `get`, `drop`, `throw the axe at thor` | things |
| `eat`, `drink` | keep your strength |
| `attack leer`, `attack leer with the sword` | fight |
| `give loki the wine`, `offer thor 50 crowns for the shield`, `sell the ring to saga` | trade |
| `open the chest`, `put the key in the cupboard`, `shut the chest` | you need a key to open |
| `jump` | through a ringway, if you have the ring |
| `summon boldir` | call somebody |
| `loki, give me the axe` | ask somebody to do it |
| `who`, `what`, `where`, `list`, `how`, `help` | the people here, the things here, the ways out, what you carry, how you feel, a hint |
| `l`, `r` | one step aside |
| `pause` | everything stops until your next sentence |
| `save`, `load` | one game, in `VALHALLA.SAV` beside the NEX |

| Key | |
|---|---|
| Arrows, DELETE | in the line |
| EDIT | clear the line |
| CAPS LOCK | the last line again |
| SYMBOL SHIFT and Q, A | read older rows, newer rows |

Mind your language. Mary does not like it.

## Build

You need Docker, git, make and Python 3.9 or later with Pillow.

```
git submodule update --init
make release
```

This gives `build/release/Valhalla.nex`. The build does not need the tape.

## How it is made

- [docs/map.md](docs/map.md): what is on the original tape, and how the game plays.
- [tools/art/README.md](tools/art/README.md): the pictures of the places.
- [AGENTS.md](AGENTS.md): how this program works, for a change.
- [test/README.md](test/README.md): the tests.

Nothing of the original is in this repository or in the program.

## Licence

The framework in the program, Git Init to Games Hit, is Copyright (c) 2026 Xalior/Stale Pixels, under the [MIT licence](https://github.com/StalePixels/gitinit2gameshit/blob/main/LICENSE).
