/* The world of the game and its rules. Nothing here draws or reads a key: the
 * rules call the functions under "The outside", which the program supplies. */
#ifndef RULES_H
#define RULES_H

#include <stdint.h>

#define PEOPLE 39
#define THINGS 100
#define PLACES 81
#define COLUMNS 32
#define IN_BOX 255              /* the column of a thing in the chest or cupboard */

/* Numbers of the game's words. A thing, a person and a verb are words. */
#define YOU 1
#define MARY 23
#define KLEPTO 24
#define W_AXE 63
#define W_FELSTRONG 64
#define W_SHIELD 65
#define W_LIGHTNING 66
#define W_SWORD 67
#define W_CHEST 68
#define W_SKALIR 69
#define W_WINE 70
#define W_SKORNIR 72
#define W_CUPBOARD 73
#define W_KEY 80
#define W_GRIMNIR 82
#define W_HELMET 83
#define W_RING 85
#define W_FIREBALL 87
#define W_NORTH 88
#define W_NORTHWEST 95
#define W_FOOD 96
#define W_CROWN 97
#define W_ME 99
#define V_GO 101
#define V_GET 103
#define V_TAKE 104
#define V_ATTACK 106
#define V_DROP 108
#define V_THROW 109
#define V_PUT 112
#define V_DRINK 114
#define V_GIVE 115
#define V_SELL 117
#define V_EAT 118

/* A person: the original's record of 20 bytes. */
typedef struct {
    uint8_t has[12];            /* weapon, shield, helmet, then nine things */
    uint8_t place, x;
    uint8_t money_hi, money_lo;
    uint8_t nature;             /* side, 0 evil to 15 good, and a second value */
    uint8_t vigour;             /* the greatest strength / 16, and a second value */
    uint8_t mood;               /* courage, and how much the person moves about */
    uint8_t strength;
} person_t;

/* A place: the original's record of 18 bytes. */
typedef struct {
    uint8_t land, exits, ring;
    uint8_t money_hi, money_lo;
    struct { uint8_t thing, x; } has[6];
    uint8_t scenery;
} place_t;

/* A special place: 9 bytes. */
typedef struct {
    uint8_t land, name, need, forbid, exits, scenery[4];
} special_t;

/* What the player or somebody else wants to do. */
typedef struct {
    uint8_t who, verb, what, with, from, to, in_return;
    uint16_t crowns;
    uint8_t command;            /* a command to the program, such as PAUSE */
} order_t;

/* Everything that a saved game keeps, in one block. */
typedef struct {
    char mark[8];
    person_t person[PEOPLE + 1];        /* from 1 */
    uint8_t word[THINGS + 1][3];        /* place that it haunts, weight, price */
    place_t place[PLACES + 1];
    uint8_t faces[PEOPLE + 1];          /* 1: to the right */
    uint8_t look[PEOPLE + 1][4];        /* how each figure is drawn */
    uint8_t here, before;
    uint8_t food_out;                   /* food and wine in the world */
    uint8_t last_asked, bargaining, buys, pays_with, seller, helped, last_strength;
    uint16_t offered;
} world_t;

extern world_t w;
extern uint8_t standing[COLUMNS];       /* the person in each column */
extern uint8_t lying[COLUMNS], turned[COLUMNS]; /* the thing in each column, and its side */
extern uint8_t present[COLUMNS + 1], people;    /* who takes part, in the order of coming */
extern uint8_t box, box_x, box_open;    /* the chest or cupboard here, or 0 */
extern special_t special;
extern uint8_t is_special, land_here;
extern order_t o;
extern uint16_t seed;

void rules_start(void);         /* a new game, or the game that was loaded */
void rules_pass(void);          /* one pass: the world acts, then the player's order */

/* Main memory, state.c. */
extern uint8_t ways[8], hard_ways[8];   /* the ways out: n ne e se s sw w nw */
uint16_t rnd(uint16_t k);               /* 0 to k - 1 */
uint8_t chance(uint8_t a, uint8_t b);   /* a random number is below a / b */
uint8_t above(uint8_t a, uint8_t b);
void step(void);                        /* the next number, in seed */
uint8_t ahead(uint8_t at, uint8_t right);        /* the next column on that side */
uint8_t beside(uint8_t at, uint8_t from);        /* the column next to `at`, on the side of `from` */
void study(uint8_t p);                  /* sets special, land_here and the ways for place p */

#define P(i) (w.person[i])
#define HERE (w.place[w.here])
#define FULL(i) (P(i).vigour | 15)

/* What the player can ask, asks.c. The numbers are those of the words. */
enum { ASK_BELONGINGS = 136, ASK_WHO = 138, ASK_WHAT = 143, ASK_WHERE = 144, ASK_HELP = 145, ASK_HOW = 146,
       ASK_HERE = 200, ASK_WEAK };
void *asks_do(void *what);

/* ---- The outside ---- */
void tape(uint16_t at, void *to, uint8_t n);    /* bytes of the player's file */
uint8_t order_waits(void);      /* the player has typed a line */
void order_taken(void);
uint8_t order_read(void);       /* the line as an order in o. Returns 0 or an error */
void report(uint8_t what);      /* calls asks_do */
void line_out(const char *s);   /* one row of text, 32 characters at most */
void shuffle(void);             /* a new seed from the clock */
void think(uint8_t what);       /* the time that a thought takes */
void pause(uint8_t frames);
void sound(uint8_t n);
uint8_t game_save(void);
uint8_t game_load(void);

enum { SOUND_HOP, SOUND_CLASH, SOUND_LID, SOUND_DEATH, SOUND_KEY, SOUND_WRONG };
enum { THINK_PASS, THINK_WORLD, THINK_ACT, THINK_COME, THINK_COMPANY, THINK_ORDER };

/* What the figures do. x is a column, side 1 is to the right, up 1 is a hand high. */
void show_place(void);                          /* the picture of w.here */
void show_put(uint8_t who, uint8_t x, uint8_t up, uint8_t side);        /* on or off */
void show_move(uint8_t who, uint8_t x1, uint8_t x2, uint8_t up, uint8_t side);
void show_fall(uint8_t who, uint8_t x, uint8_t side);                   /* on or off */
void show_eat(uint8_t who, uint8_t x, uint8_t from_ground, uint8_t drink, uint8_t side);
void show_get(uint8_t who, uint8_t thing, uint8_t from_ground, uint8_t x, uint8_t up, uint8_t side);
void show_drop(uint8_t who, uint8_t thing, uint8_t to_ground, uint8_t x, uint8_t up, uint8_t side);
void show_arm(uint8_t who, uint8_t x, uint8_t up);
void show_guard(uint8_t who, uint8_t pose, uint8_t x);
void show_blush(uint8_t x);
void show_bolt(uint8_t lightning, uint8_t x1, uint8_t x2);
void show_box(uint8_t open);
void show_flag(void);

#endif
