/* The state that more than one bank reads, luck, and what a place is like. */
#include "rules/rules.h"

#define AT_SPECIAL 46362U       /* 9 bytes for each special place */

world_t w;
uint8_t standing[COLUMNS], lying[COLUMNS], turned[COLUMNS];
uint8_t present[COLUMNS + 1], people;
uint8_t box, box_x, box_open;
special_t special;
uint8_t is_special, land_here;
uint8_t ways[8], hard_ways[8];
order_t o;
uint16_t seed;

/* ---- Random numbers: the sequence of the Spectrum's ROM ---- */

void step(void)
{
    uint32_t v = 75UL * ((uint32_t)seed + 1);

    v = (v & 0xffff) - (v >> 16);
    if (v & 0x80000000UL)
        v += 65537UL;
    seed = (uint16_t)(v - 1);
}

uint16_t rnd(uint16_t k)
{
    step();
    return (uint16_t)(((uint32_t)seed * k) >> 16);
}

/* True when a random number is below a / b. */
uint8_t chance(uint8_t a, uint8_t b)
{
    step();
    return (uint32_t)seed * b < (uint32_t)a << 16;
}

/* True when a random number is above a / b. */
uint8_t above(uint8_t a, uint8_t b)
{
    step();
    return (uint32_t)seed * b > (uint32_t)a << 16;
}

/* ---- Places ---- */

static void ways_of(uint8_t v, uint8_t *to)
{
    uint8_t i;

    for (i = 0; i < 8; ++i, v <<= 1)
        to[i] = v >> 7;
}

static uint8_t land_of(uint8_t p, uint8_t otherwise)
{
    uint8_t v = w.place[p].land;

    if (v > 128)
        tape(AT_SPECIAL + 9 * (uint16_t)(v - 129), &v, 1);
    return v ? v : otherwise;
}

/* What place p is like: special, land_here and the ways out. */
void study(uint8_t p)
{
    uint8_t v = w.place[p].land;

    is_special = v > 128;
    ways_of(w.place[p].exits, ways);
    if (is_special) {
        tape(AT_SPECIAL + 9 * (uint16_t)(v - 129), &special, 9);
        ways_of(special.exits, hard_ways);
    }
    land_here = land_of(p, 3);
}

/* ---- Columns ---- */

uint8_t ahead(uint8_t at, uint8_t right)
{
    if (right)
        return at + 1;
    return at - 1;
}

uint8_t beside(uint8_t at, uint8_t from)
{
    if (from < at)
        return at - 1;
    if (from > at)
        return at + 1;
    return at;
}
