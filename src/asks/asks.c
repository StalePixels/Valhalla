/* What the player can ask: who, what, where, how, help and list. */
#include <string.h>
#include "../rules/text.h"

static uint16_t money(const uint8_t *of)
{
    return (uint16_t)of[0] << 8 | of[1];
}

/* A row with "^name" under each figure or thing. */
static void name_row(uint8_t things)
{
    char row[33];
    uint8_t j, k, end = 0, any = 0, len, at;

    blank();
    memset(row, ' ', 32);
    row[32] = 0;
    for (j = 1; j <= COLUMNS; ++j) {
        k = things ? lying[j - 1] : standing[j - 1];
        if (!k)
            continue;
        any = 1;
        xn = 0;
        add_c('^');
        add_word(k);
        len = xn;
        at = j;
        if (at + len > 33) {
            for (xn = 0; xn < len - 1; ++xn)
                xs[xn] = xs[xn + 1];
            xs[xn] = '^';
            at = j - len + 1;
        }
        if (at < end) {
            char keep[12];

            memcpy(keep, xs, 12);
            memcpy(xs, row, 32);
            xn = 32;
            say();
            memset(row, ' ', 32);
            memcpy(xs, keep, 12);
        }
        memset(row + at - 1, ' ', 33 - at);
        memcpy(row + at - 1, xs, len);
        end = at + len;
    }
    if (end) {
        memcpy(xs, row, 32);
        xn = 32;
        say();
    }
    if (things && box && box_open) {
        xn = 0;
        add(T_INTHE);
        add_word(box);
        k = 0;
        for (j = 0; j < 6; ++j)
            if (HERE.has[j].thing && HERE.has[j].x == IN_BOX) {
                any = k = 1;
                add_c(',');
                add_c(' ');
                add_a(HERE.has[j].thing);
            }
        if (!k)
            add(T_CNOTHING);
        sentence();
    }
    if (!any) {
        xn = 0;
        add(T_EMPTY);
        say();
    }
    blank();
}

static void belongings(uint8_t who)
{
    uint8_t j, any = 0;
    uint16_t v = money(&P(who).money_hi);

    xn = 0;
    add_has(who);
    add_c(' ');
    if (who == YOU)
        xs[0] = 'Y';
    for (j = 0; j < 12; ++j) {
        if (!P(who).has[j])
            continue;
        any = 1;
        add_a(P(who).has[j]);
        add_c(',');
        add_c(' ');
        if (xn > 100)
            say();
    }
    if (v) {
        if (any)
            add(T_AND);
        add_number(v);
        add(T_CROWN);
        if (v > 1)
            add_c('s');
    } else if (any)
        add(T_NOMON);
    else
        add(T_NOTHING);
    add_c('.');
    say();
}

/* "... in Klepto's hall, which is in a cave in Hell." */
static void where(uint8_t p)
{
    uint8_t at = xn;

    if (is_special && special.name && word_length(special.name)) {
        add_word(special.name);
        if (xn - at > 1 && xs[xn - 2] == '\'')
            add(T_HALL);
        add(T_WHICH);
    }
    switch (land_here) {
    case 1: add(T_ICY); break;
    case 2: add(T_MARSH); break;
    case 3: add(T_PLAIN); break;
    case 4: add(T_LAKES); break;
    case 5: add(T_FOREST); break;
    case 6: add(T_MOUNTS); break;
    case 7: add(T_CAVE); break;
    }
    if (land_here < 8)
        add(T_IN);
    if (p <= 45)
        add(T_HELL);
    else if ((p - 1) % 9 > 4)
        add(T_ASGARD);
    else
        add(T_MIDGARD);
    sentence();
}

static void you_are(void)
{
    blank();
    add_is(YOU);
    add(T_IN);
    where(w.here);
}

static uint8_t list_ways(const uint8_t *of)
{
    uint8_t j, last = 0, k = 0;

    for (j = 0; j < 8; ++j)
        if (of[j]) {
            if (last) {
                add_word(last);
                add_c(',');
                add_c(' ');
            }
            last = W_NORTH + j;
            ++k;
        }
    if (k > 1)
        add(T_OR_);
    if (k)
        add_word(last);
    return k;
}

static void tell_ways(void)
{
    you_are();
    add(T_YOUCANGO);
    if (!list_ways(ways)) {
        xn = 0;
        add(T_NOWAY);
    }
    sentence();
    if (HERE.ring) {
        add(T_RINGWAY);
        say();
    }
}

static void help(void)
{
    uint8_t a = above(1, 10), b = above(1, 2);

    xn = 0;
    if ((w.helped && a) || b) {
        add(T_SORRY);
        sentence();
        return;
    }
    w.helped = 1;
    if (is_special && !(special.need && special.forbid)) {
        if (special.need) {
            add(T_YOUNEED);
            if (special.need < PEOPLE) {
                add_word(special.need);
                add(T_SHELP);
            } else {
                add_a(special.need);
                add_c(' ');
            }
        }
        if (special.forbid) {
            xn = 0;
            if (special.forbid > PEOPLE) {
                add(T_MUSTNOT);
                add_a(special.forbid);
                add_c(' ');
            } else {
                add_word(special.forbid);
                add(T_NOTPRESENT);
            }
        }
        if (special.need || special.forbid)
            add(T_IFWISH);
        if (list_ways(hard_ways))
            sentence();
        else
            xn = 0;
    }
    if (people)
        belongings(present[rnd(people - 1) + 1]);
    if (HERE.ring) {
        xn = 0;
        add(T_LEADSTO);
        study(HERE.ring);
        where(HERE.ring);
        study(w.here);
    }
}

static void add_health(void)
{
    uint16_t q = (uint16_t)P(YOU).strength << 2, full = FULL(YOU);

    if (q > 3 * full || q < full)
        add(T_VERY);
    if (q < 2 * full)
        add(T_WEAK);
    else
        add(T_STRONG);
}

void *asks_do(void *what)
{
    xn = 0;
    switch ((uint8_t)(uintptr_t)what) {
    case ASK_BELONGINGS: belongings(YOU); break;
    case ASK_WHO: name_row(0); break;
    case ASK_WHAT: name_row(1); break;
    case ASK_WHERE: tell_ways(); break;
    case ASK_HELP: help(); break;
    case ASK_HERE: you_are(); break;
    case ASK_HOW:
        add_is(YOU);
        add(T_FEELING);
        add_health();
        sentence();
        break;
    case ASK_WEAK:
        add(T_GETTING);
        add_health();
        add(T_NEEDEAT);
        say();
        break;
    }
    return 0;
}
