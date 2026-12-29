# The map of the tape

The original is `Valhalla (299).tzx`, 47944 bytes, for a 48K Spectrum. All its blocks are plain ROM blocks (TZX block 10), with no protection, so a place in the file is all that is needed to read a thing. The tape is always the same file, so every place is a constant. `tools/map/map.json` has them as a list, and `tools/map/check.py` decodes them all.

## The blocks

| Block | File offset | Length | Address | What it is |
|---|---|---|---|---|
| `VALHALLA` | 70 | 203 | | the BASIC loader |
| `vlogo` | 304 | 6912 | 0x4000 | the loading screen |
| `vmc` | 7247 | 12185 | 0xD066 | machine code: parser, line editor, scenery, figures |
| `vdrive` | 19463 | 28480 | 23755 | the game: a BASIC program of 20513 bytes, then its variables |

An address in `vmc` is at file offset address - 46103. The variables start at file offset 39976.

## Tables in the variables

| Table | Offset | Form |
|---|---|---|
| words | 40630 | 255 entries of 11 bytes: length, 9 letters, class. The number of an entry is the number of the word everywhere |
| persons and things | 43461 | 100 entries of 3 bytes, for words 1 to 100: for a person a mark (from 0x39 on, it steps aside before a fight), the load and the home place; for a thing 0, the weight and the price |
| people | 43769 | 39 entries of 20 bytes, for words 1 to 39 |
| places | 44557 | 81 entries of 18 bytes |
| sides | 46021 | 39 numbers of 5 bytes. The third is 1 when the person looks to the right |
| special places | 46362 | 36 entries of 9 bytes |

**Classes of words:** 1 persons, things and directions; 2 verbs; 3 links (with, to, from, for); 5 words that are left out; 6 rude words; 7 commands to the program. Word 1 is the player. 2 to 39 are the others. 40 to 47 are the short directions and 88 to 95 the long ones, both from north clockwise. 63 to 87 are things, 96 food, 97 money, 99 "me".

**A person:** bytes 1 to 12 are what it carries: weapon, shield, helmet, then nine places for the rest. 13 is the place, 14 the column, 15 and 16 the money, high byte first. 17 is the side in its high half, 0 evil to 15 good. 18 has the greatest strength in its high half: `high * 16 + 15`. 19 has the courage in its high half and in its low half how readily the person moves. 20 is the strength.

**A place:** byte 1 is the land, or 128 + the number of a special place. 2 has a bit for each free way out, north in bit 7 and then clockwise. 3 is where the ring takes you, or 0. 4 and 5 are money. 6 to 17 are six things with their columns; column 255 is in the chest or cupboard. 18 is a piece of scenery.

**A special place:** the land, the word of its name, what you need, what must not be there, the ways that these open, and four pieces of scenery. A need or a ban above 39 is a thing that you carry. At or below 39 it is a person who must be there or must not.

**Lands:** 1 ice, 2 marsh, 3 plain, 4 lakes, 5 forest, 6 mountains, 7 cave, 8 hall. The places are 9 to a row. North is + 9, east + 1. Places 1 to 45 are Hell. Of the others, `(place - 1) mod 9` above 4 is Asgard, and the rest Midgard. Place 80 is VALHALLA. The game starts in 71.

The texts are in the BASIC program. `src/rules/texts.h` has the place of each one; `tools/map/texts.py` writes it.

## A pass of the game

1. A new random seed. Then ten times, until a line waits: **the world acts**.
2. In half of the passes, the flag moves.
3. **Company:** when nobody is noted as present, everybody in view is. With an even chance, nothing. With fewer than 2 others somebody comes, with more than 4 somebody goes.
4. When a line waits: the player's order.

**The world acts.** A person n from 2 to 39 is chosen. It comes when it is elsewhere and either its home place is here, or it is where the player was before, `low half of byte 19 > random * 8`, and its side differs from the player's by less than 5 or more than 11. If not, one of those present is chosen, s, and a thing of the place and one that s carries. Two others are chosen, a and b, and with a chance of 1 in 4 a is the player. They change so that a is nearer to s in side. s is brave when its courage is above 7, and with a chance of 1 in 10 the other way round. A brave one asks somebody else to act, with an even chance. Then one of six, with equal chances: leave (half of the time); take, eat or drink the thing; drop something, when not brave; attack b, or throw something at b, when their sides differ by 7 or more; give something to a, when their sides differ by 3 or less; walk a step aside.

**Being asked.** Somebody who is asked to act refuses with a chance of 1 in 3; or when it is the player who asks the same person again, 7 times in 8; or when `side difference - low half of the asker's byte 17 / 2` is above 2. A refusal gives the one who asked 4 strength.

**Strength.** Each act costs 5. With no strength left, the person dies. Food gives 64, wine 32, but nothing when the eater stands in the same column as the food. A person who arrives has full strength.

**Load.** A thing can be taken when its weight plus the load is not above the strength. Weight 0 cannot be taken. There is one weapon, one shield and one helmet for each person.

**Fights.** Strength plus 40 for a weapon, or 80 for one with a number above 66. A shield gives 32 and a helmet 64, but only one of the two fighters gets it: the attacker when he is the weaker one, else the other, and only with a weapon. Two or three rounds. A difference below 20 is a draw, and both lose 32. Below 64 the loser, unless it is the player, loses 64 and goes to any place, and the winner loses 32. Otherwise the loser dies. When the player had a part in it, the side of the attacker changes by 1 with an even chance: up for an attack on an evil one, down for a good one.

**Death.** The things after the first three go to random places with room. The player comes back at 30, 39 or 21, anybody else anywhere, with full strength.

**Throwing.** Sword 10, axe 20, lightning 30, fireball 40, anything else 2 strength from the one that is hit, who then attacks. Lightning and the fireball are used up.

**Trade.** A seller refuses when `random * side difference > 9`. The price is `price * (1 + difference / 32)`, and a person buys from the player at `price * (1 - difference / 32)`. A thing counts for its price, money for its number of crowns.

**No room.** When a place has six things, Klepto comes and takes the new one to a place near by. If it is a thing with a name, he takes an ordinary one that is there.

**Food.** On arrival in a place, each free entry gets food or wine with a chance of 1 in 3, while less than 100 of it is in the world. The count starts at 230.

**Chest and cupboard.** Opening needs the key, and `(35 - number of the special place) * 6` strength.

**Help** says "Sorry.." half of the time, and 9 times in 10 when it has answered in this place before.

**VALHALLA.** On arrival in 80, all others come one after another and congratulate the player.

## The faults that the player can see

The new game has them too.

- A warning about weakness makes the game forget the last strength, so the next warning does not come.
- Food from the ground in one's own column gives nothing.
- Something that you order somebody else to give, throw or put is lost when they refuse at the wrong moment: it has left the hand already.
- Rock, lightning and fireball have no picture on the ground.
- A word with one letter too many is mostly unknown, but one with a letter missing or two letters changed is known.
- "1 000" is one number.

## Random numbers

The ROM's sequence: `seed = 75 * (seed + 1) - 1` modulo 65537, and the number is seed / 65536. The original takes a new seed from the frame counter in every pass and after every row of text.

## Reading a line

A line has at most 63 characters. A word is known when all its letters fit, or most of them: the entry with the most fitting letters from the start wins, and the length may differ by 2. One letter may be missing, two may have changed places. The first letter must be right.

## Figures

The cells are 8 x 8 pixels, one bit for each, the top row first. `tools/map/cells.py` has the places of all of them.

| Table | Address | Form |
|---|---|---|
| looks | 0xE8AA | 5 bytes for each person: number, body type * 2 + side, a bit for each thing worn, a bit for each limb that can be hidden, more limb bits and the pace in bits 6 and 7 |
| bodies | 0xE7D4 | 7 addresses. A body has: cell group * 2 + side, the number of things that can be worn, a place and a cell for each, then the parts to a 0 |
| things worn | 0xEB7E | for each type, the changes when a thing goes into the hand: thing, bit worn, limbs that show, limbs that hide |
| cells of the things | 0xEB8C | thing * 2 + side for each cell from 0xEBBC on |

A part has flags, a place and a cell. Flag bits 0 and 1 are 1 for one cell, and 2 for a part that walks: a cell for standing, the first cell of the walk, and the number of steps - 1 in a high half. Bit 4 shows it when standing, bit 5 hides it when walking, bit 7 makes it a limb with a bit of its own. A place has the row in bits 0 to 2 and the column in bits 4 to 6, both in cells from the feet, with bit 7 for the other side. The types are man, dwarf, dragon, giant, wolf, snake and raven.

A figure walks one pixel in 3.8 fiftieths of a second, 5 for the heavy ones (byte 5, bit 7) and 7.6 for a dragon.

## Scenery

It has no pictures. The code draws hills, water, stone, roofs and trees from random numbers, with the number of the place as the seed, so a place always looks the same. The bitmaps are doors, windows, the flag, chest and cupboards. `tools/art/places.py` has what stands where in each place. The new game shows pictures of its own.

## Time

At 50 frames a second: a thought of the world 35 frames, and 57 more before a person acts; a look around for company 150; a row of text about 16; an arm that moves 3. The tones are 147 Hz for 5 frames (a throw, Mary's slap), 262 Hz for half a frame (a clash), 110 Hz for 2.5 (a lid), and 131 Hz for 25, 25, 8 and 25 (death).
