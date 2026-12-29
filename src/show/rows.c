/* The panel under the picture: the tilemap, its font, and the rows of text. */
#include <string.h>
#include <arch/zxn.h>

#include "tilemap/tilemap.h"
#include "palette/palette.h"
#include "show.h"
#include "panel.h"

#define KEPT 64                 /* rows that the player can read again */
#define NEW  3                  /* the newest rows are bright */

static char rows[KEPT][33];
static uint8_t newest, count, back;

/* The Spectrum's letters from the ROM, with a colour for each row and a shadow. */
static void font(void)
{
    static uint8_t shape[768];
    uint8_t *to = TILES + 32 * 32;
    const uint8_t *from = shape;
    uint8_t n, y, x, bits, above, two;

    sp_font_rom_copy(shape - 256);
    for (n = 96; n; --n) {
        above = 0;
        for (y = 0; y != 8; ++y) {
            bits = *from++;
            for (x = 0; x != 4; ++x) {
                two = bits & 0x80 ? (y + 1) << 4 : above & 0x80 ? 0x90 : 0;
                two |= bits & 0x40 ? y + 1 : above & 0x40 ? 9 : 0;
                *to++ = two;
                bits <<= 2;
                above <<= 2;
            }
            above = from[-1] >> 1;
        }
    }
}

static void wood(uint8_t row, uint8_t left, uint8_t right)
{
    uint8_t x;

    for (x = 0; x != 40; ++x)
        sp_tmap_blank(row, x, 1, x & 1 ? right : left, A_WOOD);
}

void panel_start(void)
{
    uint8_t y;

    sp_pal_9bit_load(RPC_SELECT_TILEMAP_PALETTE_0, 0, panel_colours, sizeof(panel_colours) / 2);
    memset(TILE_MAP, 0, 0x2000);
    memcpy(TILES, panel_tiles, sizeof panel_tiles);
    font();
    sp_tmap_transparency_set(15);
    ZXN_WRITE_REG(REG_ULA_CONTROL, 0x80);
    ZXN_WRITE_REG(REG_FALLBACK_COLOR, 0);
    sp_tmap_setup(TILE_MAP, 0x60, 0x6C, 0, 0);
    for (y = 0; y != ROW_TEXT; ++y)
        sp_tmap_blank(y, 0, 40, T_NONE, A_WOOD);
    for (y = ROW_TEXT; y != ROW_FOOT; ++y) {
        wood(y, T_PLANK, T_PLANK + 1);
        sp_tmap_blank(y, COL_TEXT - 1, 1, T_LEFT, A_WOOD);
        sp_tmap_blank(y, COL_TEXT + 32, 1, T_RIGHT, A_WOOD);
        sp_tmap_blank(y, COL_TEXT, 32, ' ', y >= ROW_LINE ? A_LINE : A_BRIGHT);
    }
    wood(ROW_FOOT, T_KNOT, T_KNOT + 1);
    ZXN_WRITE_REG(REG_TILEMAP_CONTROL, RTC_ENABLE_TILEMAP);
    line_draw();
}

static void draw(void)
{
    uint8_t y, n;

    for (y = 0; y != TEXT_ROWS; ++y) {
        n = back + TEXT_ROWS - 1 - y;
        if (n < count)
            sp_tmap_text(ROW_TEXT + y, COL_TEXT, rows[(newest - n) & (KEPT - 1)], n < NEW ? A_BRIGHT : A_DIM);
        else
            sp_tmap_blank(ROW_TEXT + y, COL_TEXT, 32, ' ', A_BRIGHT);
    }
}

void row_add(const char *s)
{
    uint8_t n;
    char *to;

    newest = (newest + 1) & (KEPT - 1);
    to = rows[newest];
    for (n = 0; n != 32 && s[n]; ++n)
        to[n] = s[n];
    memset(to + n, ' ', 32 - n);
    to[32] = 0;
    if (count != KEPT)
        ++count;
    if (back && back + TEXT_ROWS < count)
        ++back;                         /* what the player reads stays in place */
    draw();
}

void rows_back(void)
{
    if (back + TEXT_ROWS < count) {
        ++back;
        draw();
    }
}

void rows_on(void)
{
    if (back) {
        --back;
        draw();
    }
}

void rows_newest(void)
{
    if (back) {
        back = 0;
        draw();
    }
}
