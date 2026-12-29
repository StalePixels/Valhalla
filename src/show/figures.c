/* People and things as hardware sprites.
 *
 * A figure is put together from cells of 8 x 8, by the original's own tables:
 * the body of its type, its arms and legs, and what it carries. The cells have
 * a mask with a material for each pixel, and every figure on the screen has a
 * palette of its own. The finished pictures of a figure, standing and for each
 * step of its walk, stay in one page of RAM and go to pattern RAM when it moves. */
#include <string.h>
#include <arch/zxn.h>

#include "irq/irq.h"
#include "palette/palette.h"
#include "sprite/sprite.h"
#include "show.h"
#include "cells.h"
#include "colours.h"
#include "../rules/rules.h"

#define CLEAR    3                      /* the transparent value */
#define EDGE     0                      /* the dark line around a figure */

#define WIDE     48                     /* a figure is 3 x 2 sprites */
#define HIGH     32
#define ORIGIN   20                     /* its own column begins here */
#define GROUND   30                     /* and its feet are in this row */

#define TILES_OF 6
#define PICTURE  768                    /* six 4-bit tiles */
#define USED     7680                   /* after ten pictures: the tiles in use */
#define LYING    9                      /* the picture for what is not a walk */
#define PALETTES 13                     /* for figures; 13 is for things, 14 for the box */

/* The original's tables of the seven bodies. */
static const uint16_t bodies[7] = {
    CODE_AT(0xE7E2), CODE_AT(0xE80E), CODE_AT(0xE82B), CODE_AT(0xE858), CODE_AT(0xE875), CODE_AT(0xE88A), CODE_AT(0xE89A)
};
static const uint8_t first_cell[7] = { C_MAN, C_DWARF, C_DRAGON, C_GIANT, C_WOLF, C_SNAKE, C_RAVEN };
static const uint8_t first_dead[7] = { C_DEAD_MAN, C_DEAD_DWARF, C_DEAD_DRAGON, C_DEAD_GIANT, C_DEAD_WOLF, C_DEAD_SNAKE, C_DEAD_RAVEN };
static const uint8_t dead_cells[7] = { 3, 2, 4, 3, 2, 2, 2 };
static const uint8_t steps_of[7] = { 8, 6, 2, 6, 5, 7, 4 };

typedef struct {
    uint8_t who;                        /* 0: free */
    uint8_t side, up;
    uint8_t lying;
    int16_t x;                          /* of its column, in pixels */
    uint16_t made;                      /* a bit for each finished picture */
} figure_t;

typedef struct {
    uint8_t thing, x, up, side;
} thing_t;

static figure_t figures[FIGURES];
static thing_t things[THING_MAX];

static uint8_t canvas[(WIDE + 2) * (HIGH + 2)];
#define ROW_LENGTH (WIDE + 2)

/* What eats or drinks has more cells for a moment. */
static uint8_t extra_kind, extra_step;

/* ---- Cells ---- */

/* Copies a cell, its lowest row at y, to a field with rows of `wide` bytes. */
static void cell_put(uint8_t *field, uint8_t wide, uint8_t cell, uint8_t mirror)
{
    static uint8_t c[64];
    const uint8_t *from = c;
    uint8_t *to;
    uint8_t x, y, v;

    ZXN_WRITE_MMU3(PAGE_CELLS + (cell >> 7));
    memcpy(c, WINDOW3 + (uint16_t)(cell & 127) * 64, 64);
    window_close();
    for (y = 8; y; --y) {
        to = field;
        if (mirror) {
            to += 7;
            for (x = 8; x; --x, --to) {
                v = *from++;
                if (v != 0xE3)
                    *to = v;
            }
        } else
            for (x = 8; x; --x, ++to) {
                v = *from++;
                if (v != 0xE3)
                    *to = v;
            }
        field += wide;
    }
}

static void canvas_cell(uint8_t cell, int8_t dx, uint8_t row, uint8_t mirror)
{
    cell_put(canvas + (uint16_t)(GROUND - 6 - row * 8) * ROW_LENGTH + 1 + ORIGIN + dx, ROW_LENGTH, cell, mirror);
}

/* A place in the original's tables: 3 bits of row, then 3 bits of column with a sign. */
static int8_t across(uint8_t p, uint8_t mirror)
{
    int8_t dx = (p >> 1) & 0x38;

    return (p >> 7) != mirror ? -dx : dx;
}

/* ---- Tiles ---- */

uint8_t tile_now[256];

void tile_clear(uint8_t with)
{
    memset(tile_now, with, 256);
}

void tile_cell(uint8_t cell, uint8_t x, uint8_t y, uint8_t mirror)
{
    cell_put(tile_now + (uint16_t)(y - 7) * 16 + x, 16, cell, mirror);
}

void tile_send(uint8_t pattern, uint8_t edge)
{
    static uint8_t packed[128];
    const uint8_t *p = tile_now, *above = tile_now;
    uint8_t i = 0, a, x, y;

    for (y = 0; y != 16; ++y)
        for (x = 0; x != 16; ++x, ++p) {
            a = *p;
            if (edge && a == CLEAR &&
                ((x && p[-1] != CLEAR) || (x != 15 && p[1] != CLEAR) || (y && *above != CLEAR) || (y != 15 && p[16] != CLEAR)))
                a = EDGE;
            if (y)
                ++above;
            if (x & 1)
                packed[i++] |= a;
            else
                packed[i] = a << 4;
        }
    sp_spr_4bpp_pattern_upload(pattern, 1, packed);
}

/* ---- The picture of a figure ---- */

/* The body, arms and legs. step 0 stands, and from 1 it walks. */
static void body(const uint8_t *look, uint8_t step, uint8_t side)
{
    static uint8_t t[64];
    const uint8_t *p = t;
    uint8_t type = look[0] >> 1, base = first_cell[type], turn, n, i, flags, c, wears = look[1], mirror;
    uint16_t limbs = look[2] | (uint16_t)(look[3] & 0x3F) << 8;

    tape(bodies[type], t, 64);
    turn = (p[0] & 1) != side;
    n = p[1];
    p += 2 + 2 * n;
    while (*p) {
        flags = *p;
        i = (flags & 3) == 1 ? 3 : 5;
        c = 1;
        if (flags & 0x80) {
            c = limbs & 1;
            limbs >>= 1;
        }
        if (c && (step ? !(flags & 0x20) : flags & 0x10)) {
            if (!step || i == 3)
                c = p[2];
            else
                c = p[3] + (step - 1) % ((p[4] >> 4) + 1);
            canvas_cell(base + c, across(p[1], turn), p[1] & 7, turn);
        }
        p += i;
    }
    for (i = 0, p = t + 2; i != n; ++i, p += 2, wears >>= 1)
        if (wears & 1) {
            tape(CODE_AT(0xEB8C) + p[1], &mirror, 1);
            canvas_cell(C_THING + p[1], across(p[0], turn), p[0] & 7, (mirror & 1) != side);
        }
}

static void dead(uint8_t type, uint8_t side)
{
    uint8_t i;
    int8_t dx = type == 2 ? -8 : 0;

    for (i = 0; i != dead_cells[type]; ++i, dx += 8)
        canvas_cell(first_dead[type] + i, side ? -dx : dx, 0, side);
}

/* The hand with food or wine on its way to the mouth. */
static void mouthful(uint8_t side)
{
    uint16_t at = extra_kind == C_EAT ? CODE_AT(0xFA1A) : CODE_AT(0xFA6B);
    uint8_t n = extra_kind == C_EAT ? 8 : 9, i, head[2];

    for (i = 0; i != n; ++i, at += 10) {
        tape(at, head, 2);
        if ((head[0] & 15) == extra_step)
            canvas_cell(extra_kind + i, across(head[1], side), head[1] & 7, side);
    }
}

/* Is the pixel under p beside one of the figure? */
static uint8_t bounded(const uint8_t *p)
{
    return p[0] != CLEAR || p[ROW_LENGTH - 1] != CLEAR || p[ROW_LENGTH + 1] != CLEAR || p[2 * ROW_LENGTH] != CLEAR;
}

/* Packs the canvas into six tiles with a dark edge, in the figure's page. */
static void finish(uint8_t slot, uint8_t picture)
{
    uint8_t *to;
    const uint8_t *p;                   /* the pixel above the one that is packed */
    uint8_t n, x, y, a, b, used = 0, any;

    ZXN_WRITE_MMU2(PAGE_FIGURES + slot);
    to = WINDOW2 + (uint16_t)picture * PICTURE;
    for (n = 0; n != TILES_OF; ++n) {
        p = canvas + 1 + (n % 3) * 16;
        if (n >= 3)
            p += 16 * ROW_LENGTH;
        any = 0;
        for (y = 16; y; --y) {
            for (x = 8; x; --x) {
                a = p[ROW_LENGTH];
                if (a == CLEAR && bounded(p))
                    a = EDGE;
                ++p;
                b = p[ROW_LENGTH];
                if (b == CLEAR && bounded(p))
                    b = EDGE;
                ++p;
                a = a << 4 | b;
                if (a != (CLEAR << 4 | CLEAR))
                    any = 1;
                *to++ = a;
            }
            p += ROW_LENGTH - 16;
        }
        used = used >> 1 | (any ? 0x20 : 0);
    }
    WINDOW2[USED + picture] = used;
    window_close();
}

/* Shows figure `slot` with a picture: 0 stands, 1 to 8 walk, LYING is made each time. */
static void draw(uint8_t slot, uint8_t picture)
{
    figure_t *f = figures + slot;
    const uint8_t *look = w.look[f->who];
    uint8_t n, used, flags, sprite = slot * TILES_OF;
    int16_t x;
    uint8_t y;

    if (picture == LYING || !(f->made & 1U << picture)) {
        memset(canvas, CLEAR, sizeof canvas);
        if (f->lying)
            dead(look[0] >> 1, f->side);
        else {
            body(look, picture == LYING ? 0 : picture, f->side);
            if (picture == LYING)
                mouthful(f->side);
        }
        finish(slot, picture);
        if (picture != LYING)
            f->made |= 1U << picture;
    }
    ZXN_WRITE_MMU2(PAGE_FIGURES + slot);
    used = WINDOW2[USED + picture];
    sp_spr_4bpp_pattern_upload(sprite, TILES_OF, WINDOW2 + (uint16_t)picture * PICTURE);
    window_close();
    y = FEET - GROUND - (f->up ? 8 : 0);
    for (n = 0; n != TILES_OF; ++n, used >>= 1) {
        x = X0 + f->x - ORIGIN + (n % 3) * 16;
        flags = SP_SPR_PALETTE(slot % PALETTES);
        if ((used & 1) && x > -16 && x < 320)
            flags |= SP_SPR_VISIBLE;
        sp_spr_attr5_set(sprite + n, x & 511, n >= 3 ? y + 16 : y, sprite + n, flags, SP_SPR_4BPP);
    }
}

/* The figure that was taken away last. It stays on the screen until the next
 * request, so that one that turns or falls does not blink. */
static uint8_t leaving = FIGURES;

void figures_settle(void)
{
    uint8_t n;

    if (leaving == FIGURES)
        return;
    for (n = 0; n != TILES_OF; ++n)
        sp_spr_attr5_set(leaving * TILES_OF + n, 0, 0, 0, 0, SP_SPR_4BPP);
    figures[leaving].who = 0;
    leaving = FIGURES;
}

/* The slot of a person, or FIGURES. */
static uint8_t slot_of(uint8_t who)
{
    uint8_t i;

    for (i = 0; i != FIGURES && figures[i].who != who; ++i)
        ;
    return i;
}

static void colour(uint8_t slot, const uint8_t *from)
{
    sp_pal_9bit_load(RPC_SELECT_SPRITES_PALETTE_0, slot % PALETTES * 16, from, 16);
}

/* Draws again after a change of what the figure wears. */
static void changed(uint8_t slot)
{
    figures[slot].made = 0;
    draw(slot, 0);
}

/* ---- Things on the ground ---- */

/* All swords look the same, and so do all axes, shields, helmets, rings and keys. */
static uint8_t same_as(uint8_t thing)
{
    switch (thing) {
    case W_FELSTRONG: return W_AXE;
    case W_SKALIR: return W_SWORD;
    case W_SKORNIR: return W_SHIELD;
    case W_GRIMNIR: return W_HELMET;
    case 78: return W_RING;
    case 79: return W_KEY;
    }
    return thing;
}

static void thing_draw(uint8_t i)
{
    thing_t *t = things + i;
    uint8_t n = 0, code = 0;

    if (t->thing) {
        for (n = 0; n != 17; ++n) {
            tape(CODE_AT(0xEB8C) + n, &code, 1);
            if (!code || (code & 0xFE) == (uint8_t)(same_as(t->thing) - 62) << 1)
                break;
        }
        if (n == 17)
            code = 0;
    }
    if (!code) {                        /* the original has no picture of a rock, for one */
        sp_spr_attr5_set(S_THINGS + i, 0, 0, 0, 0, SP_SPR_4BPP);
        return;
    }
    tile_clear(CLEAR);
    tile_cell(C_THING + n, 4, 11, (code & 1) != t->side);
    tile_send(S_THINGS + i, 1);
    sp_spr_attr5_set(S_THINGS + i, X0 - 4 + (uint16_t)t->x * 8, FEET - 11 - t->up * 8, S_THINGS + i,
                     SP_SPR_VISIBLE | SP_SPR_PALETTE(13), SP_SPR_4BPP);
}

static thing_t *thing_at(uint8_t thing, uint8_t x)
{
    uint8_t i;

    for (i = 0; i != THING_MAX; ++i)
        if (things[i].thing == thing && (!thing || things[i].x == x))
            return things + i;
    return 0;
}

static void thing_off(uint8_t thing, uint8_t x)
{
    thing_t *t = thing_at(thing, x);

    if (t) {
        t->thing = 0;
        thing_draw(t - things);
    }
}

static void thing_on(uint8_t thing, uint8_t x, uint8_t up, uint8_t side)
{
    thing_t *t = thing_at(0, 0);

    if (!t || x >= COLUMNS)
        return;
    t->thing = thing;
    t->x = x;
    t->up = up;
    t->side = side;
    thing_draw(t - things);
}

/* ---- Requests ---- */

void figures_start(void)
{
    sp_spr_layers_set(RSLS_SPRITES_VISIBLE | RSLS_SPRITES_OVER_BORDER | RSLS_LAYER_PRIORITY_SLU | 0x40);
    sp_spr_transparency_set(0xE3);
    colour(13, colours[0]);
    sp_pal_9bit_load(RPC_SELECT_SPRITES_PALETTE_0, 13 * 16, colours[0], 16);
    sp_pal_9bit_load(RPC_SELECT_SPRITES_PALETTE_0, 14 * 16, colours[0], 16);
    figures_clear();
}

void figures_clear(void)
{
    uint8_t i;

    memset(figures, 0, sizeof figures);
    leaving = FIGURES;
    memset(things, 0, sizeof things);
    for (i = 0; i != 128; ++i)
        sp_spr_attr5_set(i, 0, 0, 0, 0, SP_SPR_4BPP);
}

void figure_put(uint8_t who, uint8_t x, uint8_t up, uint8_t side)
{
    uint8_t slot;
    figure_t *f;

    if (who > PEOPLE) {
        if (thing_at(who, x))
            thing_off(who, x);
        else
            thing_on(who, x, up, side);
        return;
    }
    slot = slot_of(who);
    if (slot != FIGURES && slot != leaving) {
        figures_settle();
        leaving = slot;
        return;
    }
    if (slot == FIGURES) {
        figures_settle();
        slot = slot_of(0);
        if (slot == FIGURES)
            return;
    }
    leaving = FIGURES;
    f = figures + slot;
    memset(f, 0, sizeof *f);
    f->who = who;
    f->x = (int16_t)(int8_t)x * 8;
    f->up = up;
    f->side = side;
    colour(slot, colours[who]);
    draw(slot, 0);
}

static void thing_move(uint8_t thing, uint8_t x1, uint8_t x2)
{
    thing_t *t = thing_at(thing, x1);
    uint8_t n = (x1 > x2 ? x1 - x2 : x2 - x1) * 8, i;
    uint16_t x = X0 - 4 + (uint16_t)x1 * 8;

    if (!t)
        return;
    i = S_THINGS + (t - things);
    for (; n; --n) {
        x = x1 < x2 ? x + 1 : x - 1;
        if (!(n & 1))
            tick();
        sp_spr_attr5_set(i, x, FEET - 11 - t->up * 8, i, SP_SPR_VISIBLE | SP_SPR_PALETTE(13), SP_SPR_4BPP);
    }
    t->x = x2;
    thing_draw(t - things);
}

void figure_move(uint8_t who, uint8_t x1, uint8_t x2, uint8_t up, uint8_t side)
{
    uint8_t slot, n, step = 0, steps, pace, type;
    uint8_t owed = 0;
    figure_t *f;

    if (who > PEOPLE) {
        thing_move(who, x1, x2);
        return;
    }
    slot = slot_of(who);
    if (slot == FIGURES)
        return;
    f = figures + slot;
    if (f->side != side) {
        f->side = side;
        f->made = 0;
    }
    f->up = up;
    f->x = (int16_t)x1 * 8;
    type = w.look[who][0] >> 1;
    steps = steps_of[type];
    if (type == 0 && (w.look[who][2] & 0x10))
        steps = 5;                      /* a skirt */
    pace = type == 2 ? 76 : w.look[who][3] & 0x80 ? 50 : 38;    /* tenths of a tick for a pixel */
    for (n = (x1 > x2 ? x1 - x2 : x2 - x1) * 8; n; --n) {
        for (owed += pace; owed >= 10; owed -= 10)
            tick();
        f->x += side ? 1 : -1;
        draw(slot, 1 + step);
        if (++step == steps)
            step = 0;
    }
    draw(slot, 0);
}

void figure_fall(uint8_t who, uint8_t x, uint8_t side)
{
    uint8_t slot = slot_of(who);

    if (slot != FIGURES && slot != leaving) {
        leaving = slot;
        return;
    }
    figure_put(who, x, 0, side);
    slot = slot_of(who);
    if (slot == FIGURES)
        return;
    figures[slot].lying = 1;
    changed(slot);
}

void figure_eat(uint8_t who, uint8_t x, uint8_t from_ground, uint8_t drink)
{
    uint8_t slot = slot_of(who);

    if (from_ground)
        thing_off(drink ? W_WINE : W_FOOD, ahead(x, w.faces[who]));
    if (slot == FIGURES || w.look[who][0] >> 1)
        return;
    extra_kind = drink ? C_DRINK : C_EAT;
    for (extra_step = 0; extra_step != (drink ? 4 : 5); ++extra_step) {
        draw(slot, LYING);
        ticks(12);
    }
    draw(slot, 0);
}

/* The changes in what a figure shows, from the original's table of its type: the
 * thing, a bit of what it wears, limbs that show, limbs that hide. */
static uint8_t worn(uint8_t type, uint8_t thing, uint8_t *entry)
{
    uint16_t at = type == 0 ? CODE_AT(0xEB9D) : type == 1 || type == 3 ? CODE_AT(0xEBAE) : 0;

    if (!at)
        return 0;
    for (;; at += 4) {
        tape(at, entry, 4);
        if (!entry[0])
            return 0;
        if (entry[0] == same_as(thing) - 62)
            return 1;
    }
}

void figure_get(uint8_t who, uint8_t thing, uint8_t from_ground, uint8_t x)
{
    uint8_t slot = slot_of(who), entry[4];
    uint8_t *look = w.look[who];

    if (from_ground)
        thing_off(thing, ahead(x, w.faces[who]));
    if (worn(look[0] >> 1, thing, entry)) {
        look[1] |= entry[1];
        look[2] = (look[2] | entry[2]) & ~entry[3];
        if (slot != FIGURES)
            changed(slot);
    }
    ticks(4);
}

void figure_drop(uint8_t who, uint8_t thing, uint8_t to_ground, uint8_t x, uint8_t up, uint8_t side)
{
    uint8_t slot = slot_of(who), entry[4], type;
    uint8_t *look = w.look[who];

    type = look[0] >> 1;
    if (worn(type, thing, entry)) {
        if (entry[2] || entry[3]) {     /* a weapon: in whatever way it is held */
            look[1] &= type ? 0xC0 : 0x05;
            look[2] = (look[2] | entry[3]) & ~entry[2];
        } else
            look[1] &= ~entry[1];
        if (slot != FIGURES)
            changed(slot);
    }
    if (to_ground)
        thing_on(thing, ahead(x, side), up, side);
    ticks(4);
}

void figure_arm(uint8_t who, uint8_t up)
{
    uint8_t *look = w.look[who];
    uint8_t slot = slot_of(who);

    if (look[0] >> 1 == 0)
        look[2] = (look[2] & 0xF6) | (up ? 8 : 1);
    else if (look[0] >> 1 == 1)
        look[2] = (look[2] & 0xFC) | (up ? 2 : 1);
    if (slot != FIGURES)
        changed(slot);
    ticks(3);
}

/* The weapon in one of three ways: high, level or low. */
void figure_guard(uint8_t who, uint8_t pose)
{
    static const uint8_t ways[4][4] = { { 0x52, 0x40, 0x02, 0x10 }, { 0xA8, 0x80, 0x08, 0x20 }, { 0x15, 0x10, 0x01, 0x04 }, { 0x2A, 0x20, 0x02, 0x08 } };
    uint8_t *look = w.look[who];
    uint8_t slot = slot_of(who), i = look[0] >> 1 ? 2 : 0, end = i + 2;

    for (; i != end; ++i)
        if (look[1] & ways[i][0])
            look[1] = (look[1] & ~ways[i][0]) | ways[i][pose];
    if (slot != FIGURES)
        changed(slot);
    ticks(4);
}

/* Everybody in column x turns red with shame. */
void figure_blush(uint8_t x)
{
    static const uint8_t shame[3][2] = { { 0xE2, 1 }, { 0x03, 1 }, { 0xE0, 0 } };
    static uint8_t one[32];
    uint8_t i, n, k;

    for (k = 0; k != 4; ++k) {
        for (n = 0; n != 32; n += 2)
            if (k != 3) {
                one[n] = shame[k][0];
                one[n + 1] = shame[k][1];
            }
        for (i = 0; i != FIGURES; ++i)
            if (figures[i].who && figures[i].x == (int16_t)x * 8)
                colour(i, k == 3 ? colours[figures[i].who] : one);
        ticks(k == 3 ? 1 : 15);
    }
}

void bolt_fly(uint8_t lightning, uint8_t x1, uint8_t x2)
{
    uint8_t n = (x1 > x2 ? x1 - x2 : x2 - x1) * 4;
    uint16_t x = X0 - 4 + (uint16_t)x1 * 8;

    tile_clear(CLEAR);
    tile_cell(C_BOLT + lightning, 4, 11, x1 > x2);
    tile_send(S_BOLT, 1);
    for (; n; --n) {
        x = x1 < x2 ? x + 2 : x - 2;
        tick();
        sp_spr_attr5_set(S_BOLT, x, FEET - 11 - 8, S_BOLT, SP_SPR_VISIBLE | SP_SPR_PALETTE(13), SP_SPR_4BPP);
    }
    sp_spr_attr5_set(S_BOLT, 0, 0, 0, 0, SP_SPR_4BPP);
}

/* The chest on the ground, or the cupboard on the wall. */
void box_show(uint8_t open)
{
    static const uint8_t shut_cell[4] = { C_SHUT0, C_SHUT1, C_SHUT2, C_SHUT3 };
    static const uint8_t open_cell[4] = { C_OPEN0, C_OPEN1, C_OPEN2, C_OPEN3 };
    /* the cells of each kind: their places in the tile, 1 is right and 2 is above */
    static const uint8_t shut_place[4][2] = { { 2, 0 }, { 2, 0 }, { 2, 0 }, { 0, 0 } };
    static const uint8_t open_place[4][4] = { { 2, 0, 1, 1 }, { 2, 3, 0, 1 }, { 2, 0, 1, 1 }, { 0, 1, 1, 1 } };
    static const uint8_t shut_count[4] = { 2, 2, 2, 1 }, open_count[4] = { 3, 4, 3, 2 };
    uint8_t kind = box_style(w.here), i, n, c, p, y;

    if (w.here == 72)
        kind = 0;
    tile_clear(CLEAR);
    if (box == W_CHEST) {
        memset(tile_now + 128, EDGE, 128);
        for (i = 0; i != 2; ++i)
            tile_cell((open ? C_CHEST_OPEN : C_CHEST) + i, i * 8, 15, 0);
        y = (uint8_t)(FEET - 15);
    } else {
        n = open ? open_count[kind] : shut_count[kind];
        for (i = 0; i != n; ++i) {
            c = open ? open_cell[kind] + i : shut_cell[kind] + i;
            p = open ? open_place[kind][i] : shut_place[kind][i];
            if (!(p & 2)) {
                uint8_t r;

                for (r = 8; r != 16; ++r)
                    memset(tile_now + (uint16_t)r * 16 + (p & 1) * 8, EDGE, 8);
            }
            tile_cell(c, (p & 1) * 8, p & 2 ? 7 : 15, 0);
        }
        y = (uint8_t)(FEET - 39);
    }
    tile_send(S_BOX, 0);
    sp_spr_attr5_set(S_BOX, X0 + (uint16_t)(box_x & 0xFE) * 8, y, S_BOX, SP_SPR_VISIBLE | SP_SPR_PALETTE(14), SP_SPR_4BPP);
}
