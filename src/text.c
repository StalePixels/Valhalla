/* The text that the rules write, piece by piece: the words come from the tape. */
#include "rules/text.h"

#define AT_WORDS 40630U         /* 11 bytes: length, 9 letters, class */

char xs[256];
uint8_t xn;

void add(uint16_t at, uint8_t k)
{
    if (k > 255 - xn)
        k = 255 - xn;
    tape(at, xs + xn, k);
    xn += k;
}

void add_c(char c)
{
    if (xn < 255)
        xs[xn++] = c;
}

void add_number(uint16_t v)
{
    char s[5];
    uint8_t k = 0;

    do {
        s[k++] = '0' + v % 10;
        v /= 10;
    } while (v);
    while (k)
        add_c(s[--k]);
}

uint8_t word_length(uint8_t k)
{
    uint8_t c;

    tape(AT_WORDS - 11 + 11 * (uint16_t)k, &c, 1);
    return c;
}

char word_first(uint8_t k)
{
    char c;

    tape(AT_WORDS - 10 + 11 * (uint16_t)k, &c, 1);
    return c;
}

void add_word(uint8_t k)
{
    uint8_t at = xn;

    add(AT_WORDS - 10 + 11 * (uint16_t)k, word_length(k));
    for (; at < xn; ++at)
        if ((uint8_t)xs[at] == 0x80)
            xs[at] = ' ';
}

/* "the axe", "12 crowns", "Loki" */
void add_the(uint8_t k)
{
    if (k == W_CROWN) {
        add_number(o.crowns);
        add_c(' ');
    } else if (k > PEOPLE && word_first(k) > 'Z')
        add(T_THE);
    add_word(k);
    if (k == W_CROWN)
        add_c('s');
}

/* "an axe", "some wine", "Loki" */
void add_a(uint8_t k)
{
    char c = word_first(k);

    if (k == W_FOOD || k == W_WINE || k == W_LIGHTNING)
        add(T_SOME);
    else if (c > 'Z' && k != YOU)
        add_c('a');
    if (c == 'a' || c == 'e' || c == 'i' || c == 'o')
        add_c('n');
    if (c > 'Z' && k != YOU)
        add_c(' ');
    add_word(k);
}

void add_has(uint8_t k)
{
    add_word(k);
    if (k == YOU)
        add(T_HAVE);
    else
        add(T_HAS);
}

void add_is(uint8_t k)
{
    add_word(k);
    if (k == YOU)
        add(T_ARE);
    else
        add(T_IS);
}

/* Writes the text in rows of at most 32 characters. */
void say(void)
{
    char keep;
    uint8_t k, gap, i;

    xs[xn] = 0;
    while (xn >= 33) {
        gap = 1;
        for (k = 33; k > 1 && xs[k - 1] != ' '; --k)
            ;
        if (k == 1) {
            k = 33;
            gap = 0;
        }
        keep = xs[k - 1];
        xs[k - 1] = 0;
        line_out(xs);
        xs[k - 1] = keep;
        shuffle();
        k = k - 1 + gap;
        xn -= k;
        for (i = 0; i <= xn; ++i)
            xs[i] = xs[i + k];
    }
    line_out(xs);
    shuffle();
    xn = 0;
}

/* A sentence: a full stop, and a capital first. */
void sentence(void)
{
    add_c('.');
    if (xs[0] >= 'a' && xs[0] <= 'z')
        xs[0] -= 32;
    say();
}

void blank(void)
{
    xn = 0;
    say();
}

/* Says what went wrong for person n, with thing t, or on the way `way`. */
void explain(uint8_t k, uint8_t n, uint8_t t, uint8_t way)
{
    xn = 0;
    switch (k) {
    case CANT_CARRY:
        add_word(n);
        add(T_CANTCARRY);
        add_the(t);
        break;
    case NO_ROOM:
        add_has(n);
        add(T_NOROOM);
        add_a(t);
        break;
    case HAS_NOT:
        add_has(n);
        add(T_NO_);
        add_word(t);
        break;
    case STOLEN:
        add(T_STEALS);
        add_the(t);
        break;
    case NOT_A_BOX:
        add_a(o.to);
        add(T_NOTBOX);
        break;
    case NOT_HERE:
        if (t <= PEOPLE) {
            add_word(t);
            add(T_ISNOTHERE);
        } else {
            add(T_THEREISNO);
            add_word(t);
            add(T_HERE);
        }
        break;
    case HAS_ONE:
        add_has(n);
        add_c(' ');
        if (t == W_AXE || t == W_FELSTRONG || t == W_SWORD || t == W_SKALIR)
            add(T_AWEAPON);
        else if (t == W_SHIELD || t == W_SKORNIR)
            add(T_ASHIELD);
        else if (t == W_GRIMNIR || t == W_HELMET)
            add(T_AHELMET);
        add(T_ALREADY);
        break;
    case FEW_CROWNS:
        add_has(n);
        add(T_ONLY);
        add_number((uint16_t)P(n).money_hi << 8 | P(n).money_lo);
        add(T_CROWNS);
        break;
    case NO_CROWNS:
        add_has(n);
        add(T_NOMONEY2);
        break;
    case NO_MONEY_HERE:
        add(T_NOMONHERE);
        break;
    case FEW_CROWNS_HERE:
        add(T_ONLYHERE);
        add_number((uint16_t)HERE.money_hi << 8 | HERE.money_lo);
        add(T_CROWNSHERE);
        break;
    case BLOCKED:
        add(T_THEWAY);
        add_word(way);
        add(T_BLOCKED);
        break;
    case CANT_DO:
        add_a(n);
        add(T_CANT);
        add_word(o.verb);
        add_c(' ');
        if (t == W_CROWN)
            add(T_MONEY);
        else
            add_a(t);
        break;
    }
    sentence();
}
