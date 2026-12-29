/* The keyboard, and the line that the player types: two rows of 32 characters. */
#include <string.h>
#include <arch/zxn.h>
#include <z80.h>

#include "irq/irq.h"
#include "mem/mem.h"
#include "tilemap/tilemap.h"
#include "world.h"
#include "rules/rules.h"
#include "rules/parse.h"

#define K_EDIT   1
#define K_LAST   2
#define K_LEFT   3
#define K_RIGHT  4
#define K_UP     5
#define K_DOWN   6
#define K_DELETE 7
#define K_BACK   8              /* the text rows: older, newer */
#define K_ON     9
#define K_ENTER  13

#define FIRST    20             /* ticks before a held key repeats */
#define NEXT     3

uint8_t line_ready;

static char line[LINE + 1], last[LINE + 1];
static uint8_t length, cursor, wrong;
static uint8_t held, wait;

/* The keys, five in each half row, from the outside in. */
static const char plain[41] =
    "\0zxcv" "asdfg" "qwert" "12345" "09876" "poiuy" "\rlkjh" " \0mnb";
static const char symbol[41] =
    "\0\0\0?\0" "\0\0\0\0\0" "\0\0\0\0\0" "!\0\0\0\0" "\0\0\0'\0" "\"\0\0\0\0" "\0\0\0-\0" "\0\0.,\0";
static const char caps[41] =
    "\0zxcv" "asdfg" "qwert" "\001\002\0\0\003" "\007\0\004\005\006" "poiuy" "\rlkjh" " \0mnb";

/* The key that is down, or 0. With two keys down there is none. */
static uint8_t key(void)
{
    uint8_t row, bits, i, n = 0, found = 255, shift;
    uint16_t port = 0xFEFE;

    shift = (~z80_inp(0xFEFE) & 1) | (~z80_inp(0x7FFE) & 2);
    for (row = 0; row != 40; row += 5) {
        bits = ~z80_inp(port) & 0x1F;
        port = port << 1 | 0x0100;
        port = (port & 0xFF00) | 0xFE;
        for (i = 0; i != 5; ++i, bits >>= 1)
            if ((bits & 1) && row + i && row + i != 36) {
                found = row + i;
                ++n;
            }
    }
    if (n != 1)
        return 0;
    if (shift == 1)
        return caps[found];
    if (shift == 2) {
        if (found == 10)
            return K_BACK;
        if (found == 5)
            return K_ON;
        return symbol[found];
    }
    return shift ? 0 : plain[found];
}

void line_draw(void)
{
    static char row[33];
    uint8_t r, i, from;

    for (r = 0; r != 2; ++r) {
        from = r * 32;
        memset(row, ' ', 32);
        for (i = 0; i != 32 && from + i < length; ++i)
            row[i] = line[from + i];
        sp_tmap_text(ROW_LINE + r, COL_TEXT, row, A_LINE);
    }
    if (wrong) {                        /* the word that the game does not know */
        for (i = wrong - 1; i && line[i - 1] > 0x40; --i)
            ;
        for (; i < wrong - 1; ++i)
            sp_tmap_attr(ROW_LINE + (i >> 5), COL_TEXT + (i & 31), 1, A_WRONG);
    }
    sp_tmap_attr(ROW_LINE + (cursor >> 5), COL_TEXT + (cursor & 31), 1, A_CURSOR);
}

static void ask_rows(uint8_t what)
{
    request_t keep = request;

    request.what = what;
    sp_far16(show_do, SP_BANK16(BANK_SHOW));
    request = keep;
}

static void enter(void)
{
    uint8_t bad;

    if (!length || line_ready)
        return;
    line[length] = 0;
    ask_rows(DO_NEWEST);
    bad = (uint8_t)(uint16_t)sp_far16_ptr(words_of, line, SP_BANK16(BANK_ASKS));
    if (bad) {
        wrong = bad;
        cursor = bad - 1;
        sound(SOUND_WRONG);
        return;
    }
    strcpy(last, line);
    length = cursor = 0;
    line_ready = 1;
}

/* Reads the keyboard once, and does what the key says. */
void key_poll(void)
{
    uint8_t k = key();

    if (!k) {
        held = 0;
        return;
    }
    if (k == held) {
        if (--wait || k == K_ENTER)
            return;
        wait = NEXT;
    } else {
        held = k;
        wait = FIRST;
    }
    wrong = 0;
    switch (k) {
    case K_EDIT:
        if (length) {
            line[length] = 0;
            strcpy(last, line);
        }
        length = cursor = 0;
        break;
    case K_LAST:
        strcpy(line, last);
        length = cursor = strlen(line);
        break;
    case K_LEFT:
        if (cursor)
            --cursor;
        break;
    case K_RIGHT:
        if (cursor < length)
            ++cursor;
        break;
    case K_UP:
        cursor = cursor > 32 ? cursor - 32 : 0;
        break;
    case K_DOWN:
        cursor = cursor + 32 < length ? cursor + 32 : length;
        break;
    case K_DELETE:
        if (cursor) {
            --cursor;
            memmove(line + cursor, line + cursor + 1, length - cursor);
            --length;
        }
        break;
    case K_BACK:
        ask_rows(DO_BACK);
        break;
    case K_ON:
        ask_rows(DO_ON);
        break;
    case K_ENTER:
        enter();
        break;
    default:
        if (length == LINE)
            return;
        memmove(line + cursor + 1, line + cursor, length - cursor);
        line[cursor++] = k;
        ++length;
        sound(SOUND_KEY);
    }
    line_draw();
}

void start_wait(void)
{
    uint16_t n = 500;

    while (n-- && !key())
        sp_frame_wait(1);
    while (key())
        sp_frame_wait(1);
}
