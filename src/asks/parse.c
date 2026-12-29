/* The grammar of a line: [who] verb [what] [to whom] [with, from, to, for ...]. */
#include <string.h>
#include "../rules/rules.h"
#include "../rules/parse.h"

#define L_WITH 0x99
#define L_TO 0x9a
#define L_FROM 0x9b

static const token_t *at;
static uint8_t before;

/* The next word that means something. */
static uint8_t next(uint8_t was)
{
    while (at->kind == CLASS_IDLE || at->word == 255)
        ++at;
    before = was;
    return at->kind;
}

uint8_t parse(void)
{
    uint8_t kind, link, word = 0;
    uint8_t *to;

    memset(&o, 0, sizeof o);
    at = tokens;
    for (;;) {
        kind = next(word);
        if (kind == CLASS_END)
            break;
        word = at->word;
        if (kind == CLASS_NUMBER) {
            if ((o.crowns & 255) & (o.crowns >> 8))
                return 1;
            o.crowns = at->number;
            word = W_CROWN;
            kind = CLASS_THING;
        } else if (word == W_CROWN) {
            ++at;
            if (before == W_CROWN)      /* "10 crowns": the number has said it */
                continue;
            return 3;
        }
        ++at;
        switch (kind) {
        case CLASS_THING:
            if (!o.verb) {
                if (o.who)
                    return 5;
                o.who = word;
            } else if (!o.what)
                o.what = word;
            else if (!o.to)
                o.to = word;
            else
                return 1;
            break;
        case CLASS_VERB:
            if (o.verb)
                return 1;
            o.verb = word;
            break;
        case CLASS_LINK:
            link = word;
            kind = next(word);
            if (kind == CLASS_END)
                return 2;
            word = at->word;
            to = &o.in_return;
            if (link == L_WITH && o.verb != 116 && o.verb != V_SELL)
                to = &o.with;
            else if (link == L_FROM)
                to = &o.from;
            else if (link == L_TO)
                to = &o.to;
            if (kind == CLASS_NUMBER && to == &o.in_return) {
                if ((o.crowns & 255) & (o.crowns >> 8))
                    return 1;
                o.crowns = at->number;
                word = W_CROWN;
                kind = CLASS_THING;
            }
            ++at;
            *to = word;
            if (kind != CLASS_THING)
                return 6;
            break;
        case CLASS_COMMAND:
            o.command = word;
            return 0;
        case CLASS_RUDE:
            return 4;
        }
    }
    if (!o.who)
        o.who = YOU;
    return 0;
}
