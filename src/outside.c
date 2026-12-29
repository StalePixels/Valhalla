/* What the rules call in main memory: the tape, time, sound, the saved game, and
 * the way to bank show. */
#include <string.h>
#include <arch/zxn.h>
#include <arch/zxn/esxdos.h>
#include <z80.h>

#include "irq/irq.h"
#include "mem/mem.h"
#include "world.h"
#include "rules/rules.h"

request_t request;

void tape(uint16_t at, void *to, uint8_t n)
{
    ZXN_WRITE_MMU2(PAGE_TAPE + (uint8_t)(at >> 13));
    ZXN_WRITE_MMU3(PAGE_TAPE + 1 + (uint8_t)(at >> 13));
    memcpy(to, WINDOW2 + (at & 0x1FFF), n);
    window_close();
}

/* --- sound: the original's beeper tones, on an AY chip, so the keys still work --- */

#define TONE(hertz) ((uint16_t)(1750000UL / 16 / (hertz)))

static uint8_t sounding;                /* ticks until the tone ends */

static void ay(uint8_t reg, uint8_t value)
{
    z80_outp(0xFFFD, reg);
    z80_outp(0xBFFD, value);
}

static void tone(uint16_t period, uint8_t length)
{
    ay(0, (uint8_t)period);
    ay(1, period >> 8);
    ay(7, 0x3E);                        /* a tone on channel A alone */
    ay(8, 13);
    sounding = length;
}

/* Once in a tick. */
static void sound_step(void)
{
    if (sounding && !--sounding)
        ay(8, 0);
}

/* The game stops for a tone, as the original does. */
static void hold_tone(uint16_t period, uint8_t length)
{
    tone(period, length);
    ticks(length);
}

void sound(uint8_t n)
{
    switch (n) {
    case SOUND_HOP:                     /* 147 Hz, a tenth of a second */
        hold_tone(TONE(147), 5);
        break;
    case SOUND_CLASH:                   /* 262 Hz, one tick */
        hold_tone(TONE(262), 1);
        break;
    case SOUND_LID:                     /* 110 Hz, a twentieth */
        hold_tone(TONE(110), 3);
        break;
    case SOUND_DEATH:                   /* 131 Hz: long, long, short, long */
        hold_tone(TONE(131), 25);
        ticks(2);
        hold_tone(TONE(131), 25);
        ticks(2);
        hold_tone(TONE(131), 8);
        ticks(2);
        hold_tone(TONE(131), 25);
        break;
    case SOUND_KEY:
        if (!sounding)
            tone(TONE(1000), 1);
        break;
    case SOUND_WRONG:
        tone(TONE(400), 5);
        break;
    }
}

/* --- time --- */

static uint16_t clock;
static uint8_t owed;                    /* fifths of a frame at 60 Hz */

void tick(void)
{
    if (sp_video_is_60hz()) {
        owed += 6;
        while (owed >= 5) {
            owed -= 5;
            sp_frame_wait(1);
        }
    } else
        sp_frame_wait(1);
    ++clock;
    sound_step();
    key_poll();
}

/* A new seed. Many can come within one tick, so the line of the beam is in it. */
void shuffle(void)
{
    clock += 0x0100;
    seed = clock ^ (uint16_t)ZXN_READ_REG(REG_ACTIVE_VIDEO_LINE_L) << 5;
}

void ticks(uint16_t n)
{
    while (n--)
        tick();
}

void pause(uint8_t frames)
{
    ticks(frames);
}

/* The time that a thought takes, as in the original. A line of the player ends it. */
void think(uint8_t what)
{
    static const uint8_t frames[] = { 2, 35, 57, 6, 150, 1 };
    uint8_t n = frames[what];

    while (n-- && !line_ready)
        tick();
}

uint8_t order_waits(void)
{
    return line_ready;
}

void order_taken(void)
{
    line_ready = 0;
}

uint8_t order_read(void)
{
    return (uint8_t)(uint16_t)sp_far16(order_of, SP_BANK16(BANK_ASKS));
}

void report(uint8_t what)
{
    sp_far16_ptr(asks_do, (void *)(uint16_t)what, SP_BANK16(BANK_ASKS));
}

/* --- the saved game --- */

static char save_name[] = "VALHALLA.SAV";

uint8_t game_save(void)
{
    uint8_t f, ok;

    f = esxdos_f_open(save_name, ESXDOS_MODE_W | ESXDOS_MODE_CT);
    if (f == 0xFF)
        return 0;
    ok = esxdos_f_write(f, &w, sizeof w) == sizeof w;
    esxdos_f_close(f);
    return ok;
}

/* Reads the size of the file and its mark first, so that a wrong file changes nothing. */
uint8_t game_load(void)
{
    static char mark[8];
    uint8_t f, ok = 0;

    f = esxdos_f_open(save_name, ESXDOS_MODE_R);
    if (f == 0xFF)
        return 0;
    if (esxdos_f_read(f, mark, 8) == 8 && !memcmp(mark, w.mark, 8))
        ok = esxdos_f_read(f, w.mark + 8, sizeof w - 8) == sizeof w - 8;
    esxdos_f_close(f);
    return ok;
}

/* --- to bank show --- */

static void ask_show(uint8_t what)
{
    request.what = what;
    sp_far16(show_do, SP_BANK16(BANK_SHOW));
}

void line_out(const char *s)
{
    static char row[33];

    strncpy(row, s, 32);
    request.text = row;
    ask_show(DO_ROW);
    think(THINK_COME);
}

void show_place(void)
{
    request.a = w.here;
    ask_show(DO_PLACE);
}

void show_put(uint8_t who, uint8_t x, uint8_t up, uint8_t side)
{
    request.a = who;
    request.b = x;
    request.c = up;
    request.d = side;
    ask_show(DO_PUT);
}

void show_move(uint8_t who, uint8_t x1, uint8_t x2, uint8_t up, uint8_t side)
{
    request.a = who;
    request.b = x1;
    request.c = x2;
    request.d = up;
    request.e = side;
    ask_show(DO_MOVE);
}

void show_fall(uint8_t who, uint8_t x, uint8_t side)
{
    request.a = who;
    request.b = x;
    request.c = side;
    ask_show(DO_FALL);
}

void show_eat(uint8_t who, uint8_t x, uint8_t from_ground, uint8_t drink, uint8_t side)
{
    (void)side;
    request.a = who;
    request.b = x;
    request.c = from_ground;
    request.d = drink;
    ask_show(DO_EAT);
}

void show_get(uint8_t who, uint8_t thing, uint8_t from_ground, uint8_t x, uint8_t up, uint8_t side)
{
    (void)up;
    (void)side;
    request.a = who;
    request.b = thing;
    request.c = from_ground;
    request.d = x;
    ask_show(DO_GET);
}

void show_drop(uint8_t who, uint8_t thing, uint8_t to_ground, uint8_t x, uint8_t up, uint8_t side)
{
    request.a = who;
    request.b = thing;
    request.c = to_ground;
    request.d = x;
    request.e = up;
    request.f = side;
    ask_show(DO_DROP);
}

void show_arm(uint8_t who, uint8_t x, uint8_t up)
{
    (void)x;
    request.a = who;
    request.b = up;
    ask_show(DO_ARM);
}

void show_guard(uint8_t who, uint8_t pose, uint8_t x)
{
    (void)x;
    request.a = who;
    request.b = pose;
    ask_show(DO_GUARD);
}

void show_blush(uint8_t x)
{
    request.a = x;
    ask_show(DO_BLUSH);
}

void show_bolt(uint8_t lightning, uint8_t x1, uint8_t x2)
{
    request.a = lightning;
    request.b = x1;
    request.c = x2;
    ask_show(DO_BOLT);
}

void show_box(uint8_t open)
{
    request.a = open;
    ask_show(DO_BOX);
}

void show_flag(void)
{
    ask_show(DO_FLAG);
}
