/* From the letters of a line to words of the game. A word can be shortened, or
 * have a letter wrong, and the game still knows it. */
#include <string.h>
#include "../rules/rules.h"
#include "../rules/parse.h"

#define AT_WORDS 40630U

token_t tokens[TOKENS + 1];

static char typed[LINE + 3];            /* one word in small letters, then zeros */
static uint8_t kind;

/* How the letters of an entry and of the typed word go together. Returns the
 * number of typed letters that fit, with 128 when all of both do, or 0. */
static uint8_t fits(const char *entry, uint8_t length, uint8_t len, uint8_t best)
{
    uint8_t i = 0, j = 0, h = 0, wrong = 0, back = 0, one = 0, two = 0;
    char c;

    while (i != len) {
        if (i >= length || j >= length)
            return best < i ? i : 0;
        c = entry[j] | 0x20;
        if (c == typed[h]) {
            ++i;
            ++h;
            ++j;
            continue;
        }
        if (!j)
            return 0;
        if (!wrong) {                   /* a letter is missing */
            wrong = 1;
            ++j;
            continue;
        }
        if (i && !back) {               /* two letters changed places */
            back = 1;
            if (c == typed[h - 1]) {
                ++j;
                continue;
            }
        }
        if (!one) {                     /* a letter too many. The original stays on */
            one = 1;                    /* the letter that fits, and so do we */
            if (c == typed[++h]) {
                ++i;
                ++j;
                continue;
            }
        }
        if (two)
            return 0;
        two = 1;
        if (c != typed[++h])
            return 0;
        ++i;
        ++j;
    }
    if (i == length)
        return wrong ? i : i | 128;
    return best < i ? i : 0;
}

/* The number of the word in typed[], or 0. */
static uint8_t look_up(uint8_t len)
{
    char entry[11];
    uint8_t k, r, best = 0, found = 0;
    uint16_t at = AT_WORDS;

    for (k = 1; k; ++k, at += 11) {
        tape(at, entry, 11);
        if (!entry[0] || (entry[1] | 0x20) != typed[0])
            continue;
        r = fits(entry + 1, entry[0], len, best);
        if (r) {
            best = r & 127;
            found = k;
            kind = entry[10];
            if (r & 128)
                return k;
        }
    }
    return (best > len ? best - len : len - best) < 3 ? found : 0;
}

uint8_t words(const char *line, uint8_t *bad)
{
    token_t *to = tokens;
    uint8_t len = 0, i, k, number = 0;
    uint16_t v = 0;
    char c;

    for (i = 0;; ++i) {
        c = line[i];
        if ((uint8_t)c > 0x40) {
            if (number) {
                number = 0;
                to->kind = CLASS_NUMBER;
                to->word = v >> 8;
                to->number = v;
                v = 0;
                ++to;
            }
            if (!len)
                memset(typed, 0, sizeof typed);
            typed[len++] = c | 0x20;
            continue;
        }
        if (c >= '0' && c <= '9') {
            number = 1;
            v = v * 10 + (c - '0');
        }
        if (len) {
            k = look_up(len);
            if (!k) {
                *bad = i;
                return 0;
            }
            to->word = k;
            to->kind = kind;
            if (to < tokens + TOKENS - 1)
                ++to;
            len = 0;
        }
        if (!c)
            break;
    }
    if (number) {
        to->kind = CLASS_NUMBER;
        to->word = v >> 8;
        to->number = v;
        ++to;
    }
    to->kind = CLASS_END;
    to->word = 0;
    return 1;
}
