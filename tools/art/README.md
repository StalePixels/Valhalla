# The pictures of the locations

`draw.py` draws one picture for each of the 81 locations into `art/loc/NNN.png`: 320 x 168, 8-bit palette, each with a palette of its own. It needs PIL and numpy. The pictures replace what the original draws with lines, fills and random numbers. They are drawn from nothing, and hold nothing of the original.

    tools/art/draw.py 71 53
    tools/art/draw.py --sheet build/art/sheet.png 71 53

## Files

- `loc/pNNN.py`: one location. `draw()` returns a `Pic`.
- `fam_NAME.py`: what the locations of one family share.
- `places.py`: what stands where, in cells of the game.
- `figures.py`: the cells of the figures and things. `loading.py`: the loading screen. `panel.py`: the carved panel.
- `pix.py`: the canvas and the colours. `build.py`: stone walls, towers, battlements, windows, gates, doors, huts.

## The same place

Everything that the original's drawing shows is in the picture, in the same place, with the same shape and size:

- The original's point (x, y) is (x + 32, y + 32) here. Column c is x = 32 + 8c, row r is y = 32 + 8r. The 32 pixels at the left, at the right and above are new: go on with the scene there.
- The line of each hill, mountain, treeline, shore, cave roof and cave floor goes through the same points, to within 2 pixels. So does each pool, building, beam and window.
- The land, the season, the material and the colour have the same meaning: black and red walls are the burnt walls of Hell, yellow is sandstone or wood, white is pale stone or plaster, the yellow band in the foreground is a road.

## Where they are

Locations 1 to 45 are Hell. The rest is Asgard when `(h - 1) % 9` is above 4, and Midgard otherwise. North is h + 9, east is h + 1.

- Hell: smoke, embers and a red glow at the horizon, black rock, sour plants. It must still be easy to see every thing.
- Midgard: a cool, clear northern day.
- Asgard: gold and rose light, rich colours.

The light comes from the upper left in every picture out of doors.

## The style

One style for all 81. It has banded skies with lit clouds, faceted mountains with snow, ground in long flat patches with tufts, cut stone with a light from the left, and lit windows and torches.

- Colours are those of the Next, 3 bits for each channel. Everything is drawn directly in them, one whole pixel at a time.
- Give each material a ramp of 5 to 9 colours. Light and shade move a surface along its ramp, with a clear edge between the steps.
- No dither, no single stray pixels, no blur, no conversion from true colour.
- Depth: what is far has less contrast and is nearer to the colour of the sky.

## Where the figures walk

Figures of 24 pixels stand with their feet near y = 151, anywhere from x = 32 to 287. Dragons are 40 pixels high. From y = 120 to 160 the picture is calm: middle tones, low contrast, no large dark or bright thing in the open.

## Nothing that is not in the game

No figure, animal, weapon, shield, helmet, ring, jewel, key, food, drink, chest or cupboard is in a picture: the game puts them there. No writing. A door, a gate and a window is only where the original has one. The flag is a sprite, so a picture has its pole only.
