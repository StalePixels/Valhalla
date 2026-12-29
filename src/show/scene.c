/* The pictures of the places. They are in the NEX after the program and before
 * the data of SPO/OGE, as tools/scenes.py writes them: for each place a palette
 * of 512 bytes, the lengths of ten zx7 streams, and the streams, one for each 8K
 * page of Layer 2. A table of 82 places of 4 bytes ends them, as offsets from
 * the start of SPO/OGE's data. */
#include <string.h>
#include <arch/zxn.h>
#include <compress/zx7.h>

#include "file/file.h"
#include "irq/irq.h"
#include "layer2/layer2.h"
#include "palette/palette.h"
#include "sprite/sprite.h"
#include "show.h"
#include "cells.h"
#include "places.h"

#define PAGES 10
#define TABLE (4UL * 82)
#define A_FLAG 14               /* the palette of box and flag */

static uint8_t here, on_screen = SPO_PAGE_L2, wave;

uint8_t box_style(uint8_t place)
{
    return places[place][0];
}

/* Reads n bytes of the NEX to a page, 4K at a time. */
static void page_read(uint8_t page, uint16_t n)
{
    uint8_t *to = WINDOW3;
    uint16_t part;

    while (n) {
        part = n > CARD_BUF_SIZE ? CARD_BUF_SIZE : n;
        sp_nex_data_read(CARD_BUF, part);
        ZXN_WRITE_MMU3(page);
        memcpy(to, CARD_BUF, part);
        window_close();
        to += part;
        n -= part;
    }
}

void scene_show(uint8_t place)
{
    static uint16_t length[PAGES];
    static uint32_t at;
    uint8_t i, page;

    figures_clear();
    here = place;
    sp_nex_data_seek((uint16_t)place * 4 - TABLE);
    sp_nex_data_read(&at, 4);
    sp_nex_data_seek(at);
    page_read(PAGE_COLOURS, 512);
    sp_nex_data_read(length, sizeof length);
    page = on_screen == SPO_PAGE_L2 ? PAGE_SHADOW : SPO_PAGE_L2;
    for (i = 0; i != PAGES; ++i) {
        page_read(PAGE_STREAM, length[i]);
        ZXN_WRITE_MMU2(PAGE_STREAM);
        ZXN_WRITE_MMU3(page + i);
        dzx7_standard(WINDOW2, WINDOW3);
        window_close();
        if (i & 1)
            key_poll();
    }
    on_screen = page;
    sp_frame_wait(1);                   /* below the picture: 168 rows end at line 136 */
    ZXN_WRITE_MMU3(PAGE_COLOURS);
    sp_pal_9bit_load(RPC_SELECT_LAYER_2_PALETTE_0, 0, WINDOW3, 0);
    window_close();
    sp_l2_mode_set(SP_L2_MODE_320, 0);
    sp_l2_320_clip_set(0, 319, 0, 167);
    sp_l2_bank_set(page >> 1);
    sp_l2_show();
    wave = 0;
    scene_flag();
}

/* The flags move. */
void scene_flag(void)
{
    const uint8_t *p = places[here] + 1;
    uint8_t i;

    if (!p[0])
        return;
    wave = !wave;
    tile_clear(3);
    tile_cell(C_FLAG + wave, 4, 11, 0);
    tile_send(S_FLAG, 1);
    for (i = 0; i != 2; ++i, p += 2)
        if (p[0])
            sp_spr_attr5_set(S_FLAG + i, X0 + (uint16_t)p[0] * 8 - 11, p[1] - 4, S_FLAG, SP_SPR_VISIBLE | SP_SPR_PALETTE(A_FLAG),
                             SP_SPR_4BPP);
}
