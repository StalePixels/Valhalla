/* Bank show: what its files offer each other. */
#ifndef SHOW_H
#define SHOW_H

#include <stdint.h>
#include "../world.h"

/* Screen places: x of column 0, and the row of the feet. */
#define X0      32
#define FEET    151U

/* The original's machine code is in the tape: the place of an address in it. */
#define CODE_AT(address) ((uint16_t)((address) - 46103U))

/* rows.c: the panel and the rows of text. */
void panel_start(void);
void row_add(const char *s);
void rows_back(void);
void rows_on(void);
void rows_newest(void);

/* scene.c: the pictures of the places. */
void scene_show(uint8_t place);
void scene_flag(void);

/* figures.c: people and things. */
void figures_start(void);
void figures_clear(void);
void figures_settle(void);              /* takes away who has gone */
void figure_put(uint8_t who, uint8_t x, uint8_t up, uint8_t side);
void figure_move(uint8_t who, uint8_t x1, uint8_t x2, uint8_t up, uint8_t side);
void figure_fall(uint8_t who, uint8_t x, uint8_t side);
void figure_eat(uint8_t who, uint8_t x, uint8_t from_ground, uint8_t drink);
void figure_get(uint8_t who, uint8_t thing, uint8_t from_ground, uint8_t x);
void figure_drop(uint8_t who, uint8_t thing, uint8_t to_ground, uint8_t x, uint8_t up, uint8_t side);
void figure_arm(uint8_t who, uint8_t up);
void figure_guard(uint8_t who, uint8_t pose);
void figure_blush(uint8_t x);
void bolt_fly(uint8_t lightning, uint8_t x1, uint8_t x2);
void box_show(uint8_t open);

/* Sprites and 4-bit patterns by number: 6 for each figure, then these. */
#define S_THINGS   (FIGURES * 6)
#define THING_MAX  8
#define S_BOX      (S_THINGS + THING_MAX)
#define S_FLAG     (S_BOX + 1)          /* two sprites, one pattern */
#define S_BOLT     (S_FLAG + 2)

/* A tile of 16 x 16 on its way to a pattern: one byte for each pixel. */
extern uint8_t tile_now[256];
void tile_clear(uint8_t with);
void tile_cell(uint8_t cell, uint8_t x, uint8_t y, uint8_t mirror);
void tile_send(uint8_t pattern, uint8_t edge);

/* places.h: how the chest or cupboard of each place looks, and its flags. */
uint8_t box_style(uint8_t place);

#endif
