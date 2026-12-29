/* Runs the rules on this computer with a list of orders and a pinned seed, and
 * writes what play.py compares. usage: ours TAPE LIST SALT */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "rules.h"
#include "parse.h"

static unsigned char file[60000];
static FILE *list;
static char line[256];
static unsigned count;
static int passes, waiting, next_passes;

void tape(uint16_t at, void *to, uint8_t n) { memcpy(to, file + at, n); }

static void hex(const char *tag, const void *p, int n)
{
    const unsigned char *b = p;
    printf("%s ", tag);
    while (n--) printf("%02x", *b++);
    printf("\n");
}

static void state(void)
{
    int i;
    hex("P", w.person + 1, sizeof(person_t) * PEOPLE);
    hex("M", w.place + 1, sizeof(place_t) * PLACES);
    hex("W", w.word + 1, 300);
    hex("S", standing, 32);
    hex("L", lying, 32);
    printf("A ");
    for (i = 1; i < people; ++i) printf("%02x", present[i]);
    printf("\nH %d fo %d n %u\n", w.here, w.food_out, count);
}

static void finish(void) { printf("DONE\n"); exit(0); }

void think(uint8_t what)
{
    if (what != THINK_PASS) return;
    printf("PASS\n");
    state();
    if (!waiting && passes-- == 0) waiting = 1;
}
uint8_t order_waits(void) { return waiting; }
void order_taken(void) { }
void report(uint8_t what) { asks_do((void *)(uintptr_t)what); }
uint8_t order_read(void)
{
    int k = 0;
    char *p;
    printf("ORDER\n");
    state();
    do {                                /* "P person byte value" and "M place byte value"
                                           "W word weight" and "F food" set up a scene */
        int a, b, c;
        if (!fgets(line, sizeof line, list)) finish();
        if (sscanf(line, "P %d %d %d", &a, &b, &c) == 3) ((unsigned char *)&w.person[a])[b - 1] = c;
        else if (sscanf(line, "M %d %d %d", &a, &b, &c) == 3) ((unsigned char *)&w.place[a])[b - 1] = c;
        else if (sscanf(line, "W %d %d", &a, &b) == 2) w.word[a][1] = b;
        else if (sscanf(line, "F %d", &a) == 1) w.food_out = a;
        else break;
    } while (1);
    printf("CMD %s", line);
    for (p = strtok(line, " \n"); p; p = strtok(0, " \n"), ++k) {
        if (*p == '#') { tokens[k].kind = CLASS_NUMBER; tokens[k].number = atoi(p + 1); tokens[k].word = tokens[k].number >> 8; }
        else if (*p == '+') { next_passes = atoi(p + 1); break; }
        else { tokens[k].word = atoi(p); tokens[k].kind = file[40630 + 11 * (tokens[k].word - 1) + 10]; }
    }
    tokens[k].kind = CLASS_END; tokens[k].word = 0;
    if (next_passes) { waiting = 0; passes = next_passes; next_passes = 0; }
    return parse();
}
void line_out(const char *s) { printf("T %-32s\n", s); }
void shuffle(void) { ++count; seed = count * 40503u + 12345u; }
void pause(uint8_t f) { (void)f; }
void sound(uint8_t n) { (void)n; }
uint8_t game_save(void) { return 1; }
uint8_t game_load(void) { return 0; }
/* The figure commands as the original writes them, but for the scenery. */
#define G(...) { printf("g " __VA_ARGS__); }
void show_place(void) { }
void show_put(uint8_t a, uint8_t x, uint8_t u, uint8_t s) G("2 %d %d %d %d\n", a, x, u, s)
void show_move(uint8_t a, uint8_t x, uint8_t y, uint8_t u, uint8_t s) { (void)s; printf("g 3 %d %d %d %d\n", a, x, y, u); }
void show_fall(uint8_t a, uint8_t x, uint8_t s) G("4 %d %d 0 %d\n", a, x, s)
void show_eat(uint8_t a, uint8_t x, uint8_t g, uint8_t d, uint8_t s)
{
    if (g) printf("g %d %d %d 0 %d\n", d ? 6 : 5, a, x, s); else printf("g %d %d %d\n", d ? 6 : 5, a, x);
}
void show_get(uint8_t a, uint8_t t, uint8_t g, uint8_t x, uint8_t u, uint8_t s)
{
    if (g) printf("g 7 %d %d %d %d %d\n", a, t, x, u, s); else printf("g 7 %d %d\n", a, t);
}
void show_drop(uint8_t a, uint8_t t, uint8_t g, uint8_t x, uint8_t u, uint8_t s)
{
    if (g) printf("g 8 %d %d %d %d %d\n", a, t, x, u, s); else printf("g 8 %d %d\n", a, t);
}
void show_arm(uint8_t a, uint8_t x, uint8_t u) G("%d %d %d\n", u ? 10 : 9, a, x)
void show_guard(uint8_t a, uint8_t p, uint8_t x) G("11 %d %d %d\n", a, p, x)
void show_blush(uint8_t x) G("13 %d\n", x)
void show_bolt(uint8_t l, uint8_t a, uint8_t b) G("17 %d %d %d 1\n", l, a, b)
void show_box(uint8_t v) { (void)v; }
void show_flag(void) G("20\n")

int main(int argc, char **argv)
{
    FILE *f = fopen(argv[1], "rb");
    if (argc < 4 || !f) return 2;
    if (!fread(file, 1, sizeof file, f)) return 2;
    list = fopen(argv[2], "r");
    count = atoi(argv[3]) * 1000;
    if (getenv("H")) file[43769 + 12] = atoi(getenv("H"));
    waiting = 1;
    rules_start();
    for (;;) rules_pass();
}
