/* What main memory and the banks share: the pages, the tick, the keys and the
 * text rows. */
#ifndef WORLD_H
#define WORLD_H

#include <stdint.h>
#include "spooge.h"

/* --- pages of 8K ------------------------------------------------------------
 *
 * 32, 33      bank rules (16)
 * 34, 35      bank show (17)
 * 36, 37      bank asks (18)
 * 18 to 27    Layer 2, 320 x 256
 * 48 to 53    the player's tape
 * 54, 55      the original's machine code, for the masks (gfx/pictures.json)
 * 56, 57      the cells in colour (gfx/pictures.json)
 * 58, 59      a packed picture on its way from the card
 * 60 to 69    the second Layer 2
 * 70 to 87    the pictures of the figures, one page for each
 */
#define BANK_RULES      16
#define BANK_SHOW       17
#define BANK_ASKS       18
#define PAGE_TAPE       48
#define TAPE_SIZE       47944U
#define PAGE_CELLS      56
#define PAGE_COLOURS    58
#define PAGE_STREAM     59
#define PAGE_SHADOW     60
#define PAGE_FIGURES    70
#define FIGURES         18

/* A window for main memory and for bank show: MMU2 has page 10 and MMU3 page 11
 * at all other times. Interrupts are off, so nothing else needs them. */
#define WINDOW2         ((uint8_t *)0x4000)
#define WINDOW3         ((uint8_t *)0x6000)
#define window_close()  do { ZXN_WRITE_MMU2(10); ZXN_WRITE_MMU3(11); } while (0)
#define CARD_BUF        ((uint8_t *)0x4000)     /* 4K in page 10, for reads */
#define CARD_BUF_SIZE   4096

/* --- the screen: rows of 8 pixels -------------------------------------------
 *
 * A 60 Hz screen does not show the last rows of the 32. Text and line end with
 * row 27, the last row of the 256 x 192 area, which every screen shows. */
#define ROW_TEXT        21      /* right under the picture */
#define TEXT_ROWS       5
#define ROW_LINE        26      /* two rows of input */
#define ROW_FOOT        28      /* carved wood */
#define COL_TEXT        4       /* the 32 columns of the game */

#define TILES           ((uint8_t *)0x6C00)
#define TILE_MAP        ((uint8_t *)0x6000)
#define A_BRIGHT        0x00    /* palettes of 16 colours: attribute bits 7:4 */
#define A_DIM           0x10
#define A_LINE          0x20
#define A_WRONG         0x30
#define A_WOOD          0x40
#define A_CURSOR        0x50

/* --- main memory ------------------------------------------------------------*/

/* One fiftieth of a second, at 50 and at 60 Hz. Reads the keys. */
void tick(void);
void ticks(uint16_t n);

/* The player's line. */
extern uint8_t line_ready;
void line_draw(void);
void key_poll(void);

/* Bank asks, for the editor: reads the words of a line. `line` is in main
 * memory. Returns 0, or the place after a word that is unknown plus 1. */
void *words_of(void *line);

/* Bank asks: makes the order from the words that were read last. */
void *order_of(void);

/* Bank show: carries out one request. */
typedef struct {
    uint8_t what, a, b, c, d, e, f;
    const char *text;
} request_t;
extern request_t request;
void *show_do(void);
enum { DO_START, DO_ROW, DO_BACK, DO_ON, DO_NEWEST, DO_PLACE, DO_PUT, DO_MOVE, DO_FALL, DO_EAT, DO_GET, DO_DROP, DO_ARM,
       DO_GUARD, DO_BLUSH, DO_BOLT, DO_BOX, DO_FLAG };

/* The start: the loading screen stays until a key, or for some seconds. */
void start_wait(void);

#endif
