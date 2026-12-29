/* The rules: who does what, what comes of it, and what the rows of text say.
 * docs/map.md has them in words. Every random number of the original is taken
 * here too, also where it cannot matter, because each one moves the sequence. */
#include <string.h>
#include "rules.h"
#include "text.h"

/* Tables in the player's file. */
#define AT_WORDS3 43461U        /* 3 bytes for each word */
#define AT_PEOPLE 43769U        /* 20 bytes for each person */
#define AT_PLACES 44557U        /* 18 bytes for each place */
#define AT_FACES 46021U         /* 5 bytes for each person, the third is the side */
#define AT_LOOKS 13459U         /* 5 bytes for each person: number, then the looks */


static uint8_t n, t, e;                 /* who acts, the thing meant, what went wrong */
static uint8_t x, x1, x2, side, up;
static uint8_t in_box;                  /* the thing is in the open box */
static uint8_t near_by;                 /* columns from the actor to the thing */
static uint8_t asker, agreed, quiet, headed, next;
static uint16_t m;

static void act(void);
static void nearer(void);
static void attack(void);
static void leave(void);
static void come(void);
static void give(void);
static void deal(void);
static void bargain(void);
static void enter_place(void);
static void thief(void);

#define WEIGHT(i) (w.word[i][1])
#define PRICE(i) (w.word[i][2])
#define SIDE_OF(i) (P(i).nature >> 4)

/* ---- Text ---- */

/* "you go", "Loki goes": the verb is a word, or a text at `at` when k is not 0. */
static void add_does(uint8_t who, uint8_t verb, uint16_t at, uint8_t k)
{
    add_word(who);
    add_c(' ');
    if (k)
        add(at, k);
    else
        add_word(verb);
    if (who != YOU) {
        if (!k && verb == V_GO)
            add_c('e');
        add_c('s');
    }
}

static void part(uint8_t k, uint16_t at, uint8_t len)
{
    if (!k)
        return;
    add_c(' ');
    if (len) {
        add(at, len);
        add_c(' ');
    }
    add_the(k);
}

/* The rest of an order: "... the axe with the key to Loki". */
static void add_order(void)
{
    part(o.what, 0, 0);
    part(o.with, T_WITH);
    part(o.from, T_FROM);
    if (o.verb == V_THROW)
        part(o.to, T_AT);
    else if (o.verb == V_PUT)
        part(o.to, T_INW);
    else
        part(o.to, T_TO);
    part(o.in_return, T_FOR);
    sentence();
}

/* "Loki takes the axe." */
static void tell(void)
{
    headed = 1;
    xn = 0;
    add_does(o.who, o.verb, 0, 0);
    add_order();
}

static void refuses(void)
{
    e = 1;
    headed = 0;
    xn = 0;
    add_word(o.who);
    add_c(' ');
    add(T_REFUSES);
    add(T_TO_);
    add_word(o.verb);
    add_order();
}

static void nonsense(void)
{
    e = 1;
    xn = 0;
    add(T_NOSENSE);
    say();
    tell();
}

/* Says what went wrong, unless the others are not to know. */
static void wrong(uint8_t k)
{
    e = k;
    if (quiet)
        return;
    explain(k, n, t, headed);
}

/* ---- People ---- */

static uint8_t apart(uint8_t a, uint8_t b)      /* how different their sides are */
{
    uint8_t i = SIDE_OF(a), j = SIDE_OF(b);

    return i > j ? i - j : j - i;
}

static uint8_t has(uint8_t who, uint8_t thing)
{
    uint8_t i;

    for (i = 0; i < 12; ++i)
        if (P(who).has[i] == thing)
            return 1;
    return 0;
}

static void stronger(uint8_t who)
{
    uint16_t q = P(who).strength + m;

    P(who).strength = q > FULL(who) ? FULL(who) : q;
}

static void weaker(uint8_t who)
{
    P(who).strength = P(who).strength < m ? 0 : P(who).strength - m;
}

static void put_place(uint8_t who, uint8_t place, uint8_t at)
{
    P(who).place = place;
    P(who).x = at;
}

/* 1 weapon, 2 shield, 3 helmet, 0 anything else */
static uint8_t kind_of(uint8_t thing)
{
    switch (thing) {
    case W_AXE: case W_FELSTRONG: case W_SWORD: case W_SKALIR:
        return 1;
    case W_SHIELD: case W_SKORNIR:
        return 2;
    case W_GRIMNIR: case W_HELMET:
        return 3;
    }
    return 0;
}

/* Thing t goes to person n. */
static void take_up(void)
{
    uint8_t j;

    e = 0;
    if (!WEIGHT(t) || (uint16_t)WEIGHT(t) + WEIGHT(n) > P(n).strength) {
        wrong(CANT_CARRY);
        return;
    }
    j = kind_of(t);
    if (j) {
        if (P(n).has[j - 1]) {
            wrong(HAS_ONE);
            return;
        }
    } else {
        for (j = 4; j <= 12 && P(n).has[j - 1]; ++j)
            ;
        if (j > 12) {
            wrong(NO_ROOM);
            return;
        }
    }
    P(n).has[j - 1] = t;
    WEIGHT(n) += WEIGHT(t);
}

/* Thing t goes away from person n. */
static void let_go(void)
{
    uint8_t j;

    e = 0;
    j = kind_of(t);
    if (j) {
        if (P(n).has[j - 1] != t) {
            wrong(HAS_NOT);
            return;
        }
    } else {
        for (j = 4; j <= 12 && P(n).has[j - 1] != t; ++j)
            ;
        if (j > 12) {
            wrong(HAS_NOT);
            return;
        }
    }
    P(n).has[j - 1] = 0;
    WEIGHT(n) -= WEIGHT(t);
}

/* ---- Things and money of the place ---- */

static void put_thing(uint8_t at)       /* thing t, on the ground or in the box */
{
    uint8_t j;

    e = 0;
    for (j = 0; j < 6; ++j)
        if (!HERE.has[j].thing) {
            HERE.has[j].thing = t;
            HERE.has[j].x = at;
            return;
        }
    x = at;
    thief();
}

static void take_thing(uint8_t at)
{
    uint8_t j;
    uint16_t both = (uint16_t)at << 8 | t;

    e = 0;
    for (j = 0; j < 6; ++j) {
        /* WORKAROUND(z88dk or-byte-tests-stale-hl): plain, HERE.has[j].thing == t && HERE.has[j].x == at.
         * The second read is then wrong. */
        if (*(const uint16_t *)&HERE.has[j] == both) {
            HERE.has[j].thing = 0;
            HERE.has[j].x = 0;
            return;
        }
    }
    wrong(NOT_HERE);
}

/* Finds the thing t that is nearest to person n: x, near_by and in_box. */
static void find_thing(void)
{
    uint8_t j, at, distance, me = P(n).x, thing;

    e = 0;
    in_box = 0;
    x = IN_BOX;
    near_by = 32;
    for (j = 0; j < 6; ++j) {
        thing = HERE.has[j].thing;      /* WORKAROUND(z88dk or-byte-tests-stale-hl): plain, at is */
        at = HERE.has[j].x;             /* read after the test. That read is then wrong. */
        if (thing != t)
            continue;
        if (at == IN_BOX && box_open) {
            at = box_x;
            if ((at > me ? at - me : me - at) < near_by)
                in_box = 1;
        }
        distance = at > me ? at - me : me - at;
        if (distance < near_by) {
            x = at;
            near_by = distance;
        }
    }
    if (x == IN_BOX)
        wrong(NOT_HERE);
}

static void set_money(uint8_t *to, uint16_t v)
{
    to[0] = v >> 8;
    to[1] = (uint8_t)v;
}

static uint16_t money(const uint8_t *of)
{
    return (uint16_t)of[0] << 8 | of[1];
}

static void pay_in(void)
{
    set_money(&P(n).money_hi, money(&P(n).money_hi) + m);
}

static void pay_out(void)
{
    uint16_t v = money(&P(n).money_hi);

    e = 0;
    if (!v)
        wrong(NO_CROWNS);
    else if (v >= m)
        set_money(&P(n).money_hi, v - m);
    else if (n == YOU)
        wrong(FEW_CROWNS);
    else
        refuses();
}

static void place_pays(void)
{
    uint16_t v = money(&HERE.money_hi);

    e = 0;
    if (!v)
        wrong(NO_MONEY_HERE);
    else if (v < m)
        wrong(FEW_CROWNS_HERE);
    else
        set_money(&HERE.money_hi, v - m);
}

/* ---- Figures ---- */

/* Column i is taken. The columns outside count as taken. */
static uint8_t taken(int8_t i)
{
    return i < 0 || i >= COLUMNS || standing[i];
}

/* Puts figure or thing k at column at, or takes it off. */
static void put(uint8_t k, uint8_t at, uint8_t dir)
{
    show_put(k, at, up, dir);
    if (at >= COLUMNS)
        return;
    if (k > PEOPLE) {
        lying[at] = lying[at] ? 0 : k;
        turned[at] = dir;
    } else
        standing[at] = standing[at] ? 0 : k;
}

static void go(uint8_t k, uint8_t from, uint8_t to)
{
    if (from == to)
        return;
    show_move(k, from, to, up, from < to);
    if (k > PEOPLE) {
        lying[to] = lying[from];
        turned[to] = turned[from];
        lying[from] = turned[from] = 0;
    } else {
        w.faces[k] = from < to;
        standing[to] = standing[from];
        standing[from] = 0;
    }
}

static void turn(uint8_t who)
{
    n = who;
    x = P(n).x;
    up = 0;
    put(n, x, w.faces[n]);
    w.faces[n] = !w.faces[n];
    put(n, x, w.faces[n]);
}

/* Steps aside: to the first free column at the left, or at the right. */
static void step_left(void)
{
    int8_t j;

    e = 0;
    x1 = P(n).x;
    for (j = (int8_t)x1 - 1; j >= 0 && standing[j]; --j)
        ;
    if (j < 0) {
        e = 1;
        return;
    }
    up = 0;
    P(n).x = x2 = j;
    go(n, x1, x2);
}

static void step_right(void)
{
    uint8_t j;

    e = 0;
    x1 = P(n).x;
    for (j = x1 + 1; j < COLUMNS && standing[j]; ++j)
        ;
    if (j >= COLUMNS) {
        e = 1;
        return;
    }
    up = 0;
    P(n).x = x2 = j;
    go(n, x1, x2);
}

static void wander(void)
{
    if (w.faces[o.who]) {
        step_right();
        if (e)
            step_left();
    } else {
        step_left();
        if (e)
            step_right();
    }
}

/* The end of the row where somebody comes in or goes out: x. */
static void find_edge(uint8_t of)
{
    int8_t d;

    if (of >= 16) {
        x = COLUMNS - 1;
        d = -1;
    } else {
        x = 0;
        d = 1;
    }
    while (standing[x] || x == of || x + 1 == of || x == of + 1)
        x += d;
    side = of > x;
}

static void do_pickup(void)     /* thing t goes from the ground to the hand of n */
{
    uint8_t p = ahead(x, w.faces[n]);

    side = turned[p & 31];
    lying[p & 31] = turned[p & 31] = 0;
    show_get(n, t, 1, x, up, side);
}

static void do_putdown(uint8_t from, uint8_t dir)       /* and back */
{
    uint8_t p = ahead(from, dir);

    lying[p & 31] = t;
    turned[p & 31] = dir;
    show_drop(n, t, 1, from, up, dir);
}

static void fed(uint8_t k)
{
    w.food_out -= k;
    m = k * 32;
    stronger(n);
}

/* ---- Between people ---- */

/* Somebody asks o.who to do it, and o.who may refuse. */
static void ask(void)
{
    uint8_t who;

    e = 0;
    if (agreed || o.who == asker) {
        agreed = 1;
        return;
    }
    who = o.who;
    o.who = asker;
    headed = 0;
    xn = 0;
    add_word(asker);
    add_c(' ');
    add(T_ASK);
    if (asker > YOU)
        add_c('s');
    add_c(' ');
    add_word(who);
    add(T_TO_);
    add_word(o.verb);
    add_order();
    o.who = who;
    agreed = 1;
    pause(32);
    {
        uint8_t a = chance(1, 3), b = above(1, 8);

        if (a || (asker == YOU && who == w.last_asked && b) ||
            2 * apart(asker, who) > 4 + (P(asker).nature & 15)) {
            w.last_asked = who;
            refuses();
            m = 4;
            stronger(n);
            return;
        }
    }
    w.last_asked = who;
}

/* Two people stand face to face: o.who and o.what. */
static void face(void)
{
    int8_t a = P(o.who).x, b = P(o.what).x, c, d;

    d = a - b;
    c = (a + b) >> 1;
    if ((d == 2 || d == -2) && !standing[c] && !lying[c])
        ;
    else {
        c = b;
        d = w.faces[o.what] ? 1 : -1;
        for (;;) {
            if (c + d < 1 || c + d > 30)
                d = -d;
            if ((standing[c] && standing[c] != o.what) || standing[c + d] || lying[c + d] || taken(c + d + d)) {
                c += d;
                continue;
            }
            break;
        }
        up = 0;
        go(o.what, b, c);
        P(o.what).x = b = c;
        c = b + d + d;
        go(o.who, a, c);
        P(o.who).x = a = c;
    }
    if (w.faces[o.who] != (a < b))
        turn(o.who);
    if (w.faces[o.what] != (b < a)) {
        turn(o.what);
        n = o.who;
    }
}

/* ---- Moving from place to place ---- */

/* The place that is in direction k of place `from`: next. */
static void look_ahead(uint8_t k, uint8_t from)
{
    static const int8_t by[8] = { 9, 10, 1, -8, -9, -10, -1, 8 };
    int16_t p = (int16_t)from + by[k - W_NORTH];

    e = 0;
    headed = k;
    if (p < 1 || p > PLACES)
        wrong(BLOCKED);
    else
        next = p;
}

static uint8_t barred(void)
{
    if (special.need > PEOPLE) {
        if (!has(n, special.need))
            return 1;
    } else if (special.need && P(special.need).place != w.here)
        return 1;
    if (special.forbid > PEOPLE)
        return has(n, special.forbid);
    return special.forbid && P(special.forbid).place == w.here;
}

static void may_go(void)
{
    uint8_t k = headed - W_NORTH;

    e = 0;
    if (!ways[k] && (!is_special || !hard_ways[k] || barred()))
        wrong(BLOCKED);
}

static void set_off(void)               /* to place `next` */
{
    tell();
    e = 1;
    if (o.who == YOU) {
        w.before = w.here;
        w.here = next;
        enter_place();
    } else
        leave();
    e = 1;
}

/* Person n goes to person or thing t. */
static void nearer(void)
{
    int8_t d, at, to;

    x1 = P(n).x;
    if (t <= PEOPLE)
        x = P(t).x;
    else {
        find_thing();
        if (e)
            return;
    }
    d = x1 > x ? 1 : -1;
    to = (int8_t)x + d;
    if (to < 0 || to >= COLUMNS || (standing[to] && standing[to] != n)) {
        at = to;
        do {
            at += d;
            if (at < 0 || at >= COLUMNS) {
                d = -d;
                at += d + d;
            }
        } while (standing[at]);
        to = at;
    }
    up = 0;
    x2 = to;
    go(n, x1, x2);
    x = x2;
    put_place(n, w.here, x2);
}

static void do_go(void)
{
    if (o.to && !t) {
        t = o.what = o.to;
        o.to = 0;
    }
    if (!o.what || o.with || o.from || o.to || o.in_return || t > THINGS) {
        nonsense();
        return;
    }
    o.to = t;
    o.what = 0;
    if (t <= PEOPLE && P(t).place != w.here) {
        wrong(NOT_HERE);
        return;
    }
    if (o.to >= 40 && o.to <= 47) {     /* n, ne, e ... are the long words */
        o.to += 48;
        t = o.to;
    }
    ask();
    if (e)
        return;
    if (t >= W_NORTH && t <= W_NORTHWEST) {
        headed = t;
        may_go();
        if (e)
            return;
        look_ahead(t, w.here);
        if (e)
            return;
        set_off();
        return;
    }
    nearer();
}

static void do_jump(void)
{
    if (o.what || o.with || o.from || o.to || o.in_return) {
        nonsense();
        return;
    }
    t = W_RING;
    if (!has(n, t)) {
        wrong(HAS_NOT);
        return;
    }
    ask();
    if (e)
        return;
    if (!HERE.ring) {
        e = 1;
        xn = 0;
        add(T_NORING);
        say();
        return;
    }
    next = HERE.ring;
    set_off();
}

static void leave(void)                 /* person n goes to place `next` */
{
    people = 0;
    x1 = P(n).x;
    find_edge(x1);
    up = 0;
    x2 = x;
    go(n, x1, x2);
    put(n, x, w.faces[n]);
    put_place(n, next, (uint8_t)rnd(COLUMNS));
    xn = 0;
    add_word(n);
    add(T_LEAVES);
    say();
}

static void come(void)                  /* person n arrives */
{
    uint8_t to;

    think(THINK_COME);
    do
        to = (uint8_t)rnd(COLUMNS);
    while (standing[to]);
    if (people)
        present[people++] = n;
    xn = 0;
    add_word(n);
    add(T_ARRIVES);
    say();
    P(n).strength = FULL(n);
    find_edge(to);
    x1 = x;
    x2 = to;
    up = 0;
    put(n, x1, w.faces[n]);
    go(n, x1, x2);
    put_place(n, w.here, x2);
}

static void go_anywhere(void)
{
    do
        next = (uint8_t)rnd(PLACES) + 1;
    while (next == w.here);
    leave();
}

static void die(uint8_t hungry)
{
    static const uint8_t back[3] = { 30, 39, 21 };
    uint8_t j, k, q;

    if (hungry) {
        xn = 0;
        add_does(n, 0, T_DIE);
        add_c(' ');
        add(T_HUNGER);
        sentence();
    }
    people = 0;
    sound(SOUND_DEATH);
    for (j = 4; j <= 12; ++j) {         /* what it had goes all over the world */
        t = P(n).has[j - 1];
        if (!t)
            continue;
        do {
            do
                q = (uint8_t)rnd(PLACES) + 1;
            while (q == w.here);
            for (k = 0; k < 6 && w.place[q].has[k].thing; ++k)
                ;
        } while (k == 6);
        let_go();
        w.place[q].has[k].thing = t;
        w.place[q].has[k].x = (uint8_t)rnd(COLUMNS);
    }
    do
        next = n == YOU ? back[rnd(3)] : (uint8_t)rnd(PLACES) + 1;
    while (next == w.here);
    x = P(n).x;
    up = 0;
    side = w.faces[n];
    put(n, x, side);
    show_fall(n, x, side);
    pause(96);
    m = 1024;
    stronger(n);
    P(n).place = next;
    e = 1;
    if (n == YOU) {
        w.before = 0;
        w.here = next;
        enter_place();
        return;
    }
    show_fall(n, x, side);
}

/* ---- Things ---- */

/* The end of a command that takes, eats or drinks thing t: x is where it was. */
static void reach(void)
{
    uint8_t at = x, held, was, p, near = near_by, inside = in_box, from;

    was = n;
    held = standing[at];
    if (held && held != n) {            /* somebody stands on it and makes room */
        n = held;
        step_left();
        if (e)
            step_right();
        n = was;
    }
    x1 = P(n).x;
    x2 = beside(at, x1);
    if (near > 1 && standing[x2])
        x2 = at;
    up = 0;
    go(n, x1, x2);
    put_place(n, w.here, x2);
    if (x2 != at && (x2 < at) != w.faces[n])
        turn(n);
    take_thing(inside ? IN_BOX : at);
    if (o.verb != V_EAT && o.verb != V_DRINK) {
        take_up();
        if (e) {
            put_thing(inside ? IN_BOX : at);
            e = 1;
            return;
        }
    }
    up = 0;
    held = lying[at];
    from = turned[at];
    if (inside)
        put(t, at, 0);
    if (x2 != at) {
        x = x2;
        if (o.verb == V_EAT || o.verb == V_DRINK) {
            p = ahead(x, w.faces[n]);
            side = turned[p & 31];
            lying[p & 31] = turned[p & 31] = 0;
            show_eat(n, x, 1, o.verb == V_DRINK, side);
            fed(o.verb == V_DRINK ? 1 : 2);
        } else
            do_pickup();
    } else {
        side = turned[at];
        put(t, at, side);
        p = ahead(at, w.faces[n]);
        if (p == 255)
            p = COLUMNS - 1;
        show_put(t, p, 0, side);
        if (o.verb == V_EAT || o.verb == V_DRINK)
            show_eat(n, at, 1, o.verb == V_DRINK, side);
        else
            show_get(n, t, 1, at, 0, side);
    }
    if (inside) {
        lying[at] = held;
        turned[at] = from;
    }
}

static void do_get(void)
{
    if (o.from && o.from == box) {
        if (!box_open) {
            e = 1;
            xn = 0;
            add_the(box);
            add(T_ISSHUT);
            sentence();
            return;
        }
        o.from = 0;
    }
    if (!o.what || o.with || o.from || o.to || o.in_return) {
        nonsense();
        return;
    }
    if (t <= PEOPLE) {
        wrong(CANT_DO);
        return;
    }
    ask();
    if (e)
        return;
    if (t == W_CROWN) {
        m = o.crowns;
        place_pays();
        if (!e)
            pay_in();
        return;
    }
    find_thing();
    if (!e)
        reach();
}

static void do_eat_drink(uint8_t what)
{
    if (!t)
        o.what = t = what;
    if (t != what) {
        wrong(CANT_DO);
        return;
    }
    ask();
    if (e)
        return;
    if (has(n, t)) {
        let_go();
        x = P(n).x;
        show_eat(n, x, 0, what == W_WINE, 0);
        fed(what == W_WINE ? 1 : 2);
        return;
    }
    if (what == W_FOOD)
        agreed = 1;
    do_get();
}

static void do_drop(void)
{
    int8_t d, at;

    if (!o.what || o.with || o.from || o.to || o.in_return) {
        nonsense();
        return;
    }
    ask();
    if (e)
        return;
    if (t == W_CROWN) {
        m = o.crowns;
        pay_out();
        if (!e)
            set_money(&HERE.money_hi, money(&HERE.money_hi) + m);
        return;
    }
    let_go();
    if (e)
        return;
    up = 0;
    for (;;) {
        d = w.faces[n] ? 1 : -1;
        at = (int8_t)P(n).x + d;
        if (at >= 1 && at <= 30)
            break;
        turn(n);
    }
    if (lying[at]) {                    /* goes to where there is room */
        do {
            at += d;
            if (at < 0 || at >= COLUMNS) {
                d = -d;
                at += d + d;
            }
        } while (lying[at] || taken(at - d));
        x1 = P(n).x;
        x2 = at - d;
        go(n, x1, x2);
        put_place(n, w.here, x2);
    }
    do_putdown(P(n).x, w.faces[n]);
    put_thing(at);
}

static void do_put(void)
{
    uint8_t d;

    if (!o.what || !o.to || o.with || o.from || o.in_return) {
        nonsense();
        return;
    }
    if (o.to != W_CHEST && o.to != W_CUPBOARD) {
        wrong(NOT_A_BOX);
        return;
    }
    if (o.what <= PEOPLE || o.what == W_CROWN) {
        wrong(CANT_DO);
        return;
    }
    if (box && !box_open) {
        e = 1;
        xn = 0;
        add_the(o.to);
        add(T_ISSHUT);
        sentence();
        return;
    }
    ask();
    if (e)
        return;
    if (!has(n, o.what)) {
        wrong(HAS_NOT);
        return;
    }
    t = o.to;
    nearer();
    if (e)
        return;
    t = o.what;
    put_thing(IN_BOX);
    if (e)
        return;
    let_go();
    d = w.faces[n];
    show_drop(n, t, 1, P(n).x, 0, d);
    show_put(t, ahead(P(n).x, d), 0, d);
}

static void lid(uint8_t open)
{
    box_open = open;
    nearer();
    sound(SOUND_LID);
    show_box(open);
}

static void do_open(uint8_t open)
{
    if (open) {
        o.with = W_KEY;
        if (!has(n, W_KEY)) {
            t = W_KEY;
            wrong(HAS_NOT);
            return;
        }
    } else if (o.with && o.with != W_KEY) {
        nonsense();
        return;
    }
    o.with = 0;
    if (!o.what || o.from || o.to || o.in_return) {
        nonsense();
        return;
    }
    if (o.what != W_CHEST && o.what != W_CUPBOARD) {
        wrong(CANT_DO);
        return;
    }
    if (o.what != box) {
        wrong(NOT_HERE);
        return;
    }
    xn = 0;
    if (box_open == open) {
        e = 1;
        add_the(box);
        if (open)
            add(T_ISOPEN);
        else
            add(T_ALREADYSHUT);
        sentence();
        return;
    }
    ask();
    if (e)
        return;
    if (open && (35 - (int16_t)(is_special ? w.place[w.here].land - 128 : 0)) * 6 > (int16_t)P(n).strength) {
        e = 1;
        xn = 0;
        add_is(n);
        add(T_NOTSTRONG);
        add_the(box);
        sentence();
        return;
    }
    lid(open);
}

/* ---- Fights ---- */

static void swing(uint8_t who)
{
    uint8_t p, at;

    n = who;
    at = P(who).x;
    p = (uint8_t)rnd(3) + 1;
    show_guard(who, p, at);
    show_put(who, at, 0, w.faces[who]);
    x = ahead(at, w.faces[who]);
    show_put(who, x, 0, w.faces[who]);
    show_arm(who, x, 0);
    sound(SOUND_CLASH);
    show_arm(who, x, 1);
    show_put(who, x, 0, w.faces[who]);
    show_put(who, at, 0, w.faces[who]);
    x = at;
}

static uint16_t weapon(uint8_t k)
{
    return k > 66 ? 80 : k ? 40 : 0;
}

static void attack(void)
{
    uint16_t mine, his, more;
    uint8_t r, win, lose, better;
    int16_t v;

    if (!o.what || o.from || o.to || o.in_return || o.what > PEOPLE) {
        nonsense();
        return;
    }
    if (P(o.what).place != w.here) {
        t = o.what;
        wrong(NOT_HERE);
        return;
    }
    if (o.with && !has(n, o.with)) {
        t = o.with;
        wrong(HAS_NOT);
        return;
    }
    o.verb = V_ATTACK;
    ask();
    if (e)
        return;
    if (asker == YOU) {
        tell();
        if (chance(1, 2)) {             /* a deed for good or for evil */
            v = P(o.who).nature + (SIDE_OF(o.what) < 8 ? 16 : -16);
            if (v > 0 && v < 255)
                P(o.who).nature = v;
        }
    }
    people = 0;
    face();
    if (!P(o.who).has[0] || !P(o.what).has[0] || w.word[o.who][0] >= '9' || w.word[o.what][0] >= '9')
        wander();
    mine = P(o.who).strength + weapon(o.with);
    his = P(o.what).strength + weapon(P(o.what).has[0]);
    better = mine < his ? o.who : o.what;       /* armour counts for one of the two */
    more = (P(better).has[1] ? 32 : 0) + (P(better).has[2] ? 64 : 0);
    if (P(better).has[0]) {
        if (better == o.who)
            mine += more;
        if (better == o.what)
            his += more;
    }
    for (r = 2 + above(1, 2); r; --r) {
        swing(o.who);
        swing(o.what);
    }
    win = o.who;
    lose = o.what;
    if (mine < his) {
        win = o.what;
        lose = o.who;
        m = his - mine;
    } else
        m = mine - his;
    if (m < 20) {
        m = 32;
        weaker(win);
        weaker(lose);
        xn = 0;
        add(T_DRAWN);
        o.who = lose;
        say();
        turn(lose);
        wander();
        wander();
        e = 1;
        return;
    }
    if (lose > YOU && m < 64) {
        m = 32;
        weaker(win);
        m = 64;
        weaker(lose);
        n = lose;
        xn = 0;
        add_does(win, 0, T_DEFEAT);
        add_c(' ');
        add_word(lose);
        sentence();
        go_anywhere();
        e = 1;
        return;
    }
    m = 32;
    weaker(win);
    n = lose;
    xn = 0;
    add_does(win, 0, T_KILL);
    add_c(' ');
    add_word(lose);
    sentence();
    die(0);
    e = 1;
}

static void hurl(void)
{
    int8_t a, at, d;
    uint8_t to, held, was;

    if (!o.what || !o.to || o.with || o.from || o.in_return || o.to == W_CROWN || o.what == W_CROWN) {
        nonsense();
        return;
    }
    let_go();
    if (e)
        return;
    if (o.to <= PEOPLE && P(o.to).place != w.here) {
        take_up();
        t = o.to;
        wrong(NOT_HERE);
        return;
    }
    ask();
    if (e)
        return;
    if (o.to <= PEOPLE)
        x = P(o.to).x;
    else {
        t = o.to;
        find_thing();
        if (e)
            return;
    }
    to = x;
    x1 = P(n).x;
    if ((x1 < to) != w.faces[n])
        turn(n);
    switch (o.what) {
    case W_SWORD: case W_SKALIR: m = 10; break;
    case W_AXE: case W_FELSTRONG: m = 20; break;
    case W_LIGHTNING: m = 30; break;
    case W_FIREBALL: m = 40; break;
    default: m = 2;
    }
    if (o.to <= PEOPLE)
        weaker(n = o.to);
    if (o.what == W_LIGHTNING || o.what == W_FIREBALL) {
        show_bolt(o.what == W_LIGHTNING, x1, to);
        return;
    }
    if (x1 == to || x1 + 1 == to || x1 == to + 1) {
        e = 1;
        xn = 0;
        add_is(o.who);
        add(T_TOOCLOSE);
        add_the(o.what);
        sentence();
        return;
    }
    d = x1 < to ? 1 : -1;
    x = x1;
    t = o.what;
    up = 1;
    lying[(x + d) & 31] = t;
    turned[(x + d) & 31] = d > 0;
    show_drop(o.who, t, 1, x, 1, d > 0);
    x1 = x + d;
    if (!lying[to]) {
        go(t, x1, to);
        sound(SOUND_HOP);
        x = to;
        put(t, x, d > 0);
        up = 0;
        put(t, x, d > 0);
        put_thing(x);
        return;
    }
    a = d;                              /* it bounces to a free column */
    at = to;
    do {
        at += a;
        if (at < 0 || at >= COLUMNS) {
            a = -a - (a > 0 ? 1 : -1);
            continue;
        }
        if (!lying[at])
            break;
        a = -a - (a > 0 ? 1 : -1);
    } while (1);
    side = (int8_t)to < at;
    held = lying[to];
    was = turned[to];
    go(t, x1, to);
    sound(SOUND_HOP);
    go(t, to, at);
    lying[to] = held;
    turned[to] = was;
    x = at;
    put(t, x, side);
    up = 0;
    put(t, x, side);
    put_thing(x);
}

static void do_throw(void)
{
    hurl();
    if (!e && o.to <= PEOPLE) {         /* the other one hits back */
        o.verb = V_ATTACK;
        o.what = o.who;
        o.who = o.to;
        o.to = 0;
        o.with = P(o.who).has[0];
        tell();
        attack();
    }
}

/* ---- Trade ---- */

static void swap_to(void)               /* "give Loki the axe" */
{
    if (t <= PEOPLE && o.to > PEOPLE) {
        t = o.to;
        o.to = o.what;
        o.what = t;
    }
}

static void give(void)
{
    uint8_t what, giver, taker, was;

    swap_to();
    if (!o.what || !o.to || o.what <= PEOPLE || o.to > PEOPLE || o.with || o.from || o.in_return) {
        nonsense();
        return;
    }
    ask();
    if (e)
        return;
    if (t != W_CROWN && !has(n, t)) {
        wrong(HAS_NOT);
        return;
    }
    if (P(o.to).place != w.here) {
        t = o.to;
        wrong(NOT_HERE);
        return;
    }
    what = o.what;
    o.what = o.to;
    face();
    o.what = what;
    giver = o.who;
    taker = o.to;
    o.to = 0;
    o.verb = V_DROP;
    act();
    if (e)
        return;
    o.who = taker;
    o.to = 0;
    o.verb = V_TAKE;
    act();
    if (e) {
        was = quiet;
        quiet = 1;
        o.who = giver;
        act();
        quiet = was;
    }
}

static void clear_order(void)
{
    memset(&o, 0, sizeof o);
}

/* The two sides give each other what they said. */
static void exchange(uint16_t crowns)
{
    uint8_t pays = w.pays_with, buys = w.buys, seller = w.seller;

    xn = 0;
    add_word(seller);
    add(T_ACCEPTS);
    w.bargaining = 0;
    say();
    clear_order();
    o.who = YOU;
    o.what = pays;
    o.to = seller;
    o.crowns = w.offered;
    o.verb = V_GIVE;
    act();
    if (e)
        return;
    o.verb = V_GIVE;
    o.who = seller;
    o.what = buys;
    o.crowns = crowns;
    o.to = YOU;
    act();
    if (e) {
        quiet = 1;
        o.verb = V_GIVE;
        o.who = seller;
        o.to = YOU;
        o.what = pays;
        o.crowns = w.offered;
        act();
        quiet = 0;
    }
}

static void bargain(void)
{
    uint32_t wants = (uint32_t)PRICE(w.buys) * (32 + apart(YOU, w.seller));

    w.bargaining = 1;
    w.offered = 0;
    if (!w.pays_with) {
        xn = 0;
        add(T_MUSTOFFER);
        e = 1;
        say();
        return;
    }
    w.offered = w.pays_with == W_CROWN ? o.crowns : PRICE(w.pays_with);
    if ((uint32_t)w.offered * 32 < wants) {
        e = 1;
        xn = 0;
        add_word(w.seller);
        add(T_SAYS);
        add_the(w.pays_with);
        add(T_NOTENOUGH);
        sentence();
        return;
    }
    exchange(0);
}

/* You want w.buys from w.seller, for w.pays_with. */
static void deal(void)
{
    uint8_t f;

    if (w.seller > PEOPLE || w.buys <= PEOPLE) {
        xn = 0;
        add(T_SILLY);
        e = 1;
        say();
        return;
    }
    if (P(w.seller).place != w.here) {
        t = w.seller;
        wrong(NOT_HERE);
        return;
    }
    if (!has(w.seller, w.buys)) {
        n = w.seller;
        t = w.buys;
        wrong(HAS_NOT);
        return;
    }
    w.last_asked = w.seller;
    f = apart(YOU, w.seller);
    step();
    if ((uint32_t)seed * f > 9UL << 16) {
        e = 1;
        w.bargaining = 0;
        xn = 0;
        add_word(w.seller);
        add(T_NOSELL);
        say();
        return;
    }
    bargain();
}

static void do_offer(void)
{
    if (o.who > YOU) {
        refuses();
        return;
    }
    if (o.what <= PEOPLE && o.to > PEOPLE) {
        t = o.to;
        o.to = o.what;
        o.what = t;
    }
    if (o.with || o.from) {
        nonsense();
        return;
    }
    w.pays_with = o.what;
    if (w.bargaining) {
        if (!o.what) {
            nonsense();
            return;
        }
        xn = 0;
        if (o.to && o.to != w.seller) {
            e = 1;
            add(T_DEALING);
            add_word(w.seller);
            add(T_NOTC);
            add_word(o.to);
            add_c('.');
            say();
            return;
        }
        if (o.in_return && o.in_return != w.buys) {
            e = 1;
            add(T_BUYING);
            add_the(w.buys);
            add(T_NOTC);
            add_the(o.in_return);
            add_c('.');
            say();
            return;
        }
        bargain();
        return;
    }
    if (!o.to) {
        nonsense();
        return;
    }
    if (!o.in_return) {
        give();
        return;
    }
    w.seller = o.to;
    w.buys = o.in_return;
    if (w.buys == W_CROWN) {
        e = 1;
        xn = 0;
        add(T_NOMONEY);
        say();
        return;
    }
    deal();
}

/* o.who buys o.what from you. */
static void sell_to(void)
{
    if (o.from == W_ME || !o.from)
        o.from = YOU;
    ask();
    if (e)
        return;
    if (o.from > YOU) {
        refuses();
        return;
    }
    if (P(o.who).place != w.here) {
        n = o.who;
        wrong(NOT_HERE);
        return;
    }
    if (!has(YOU, t)) {
        n = YOU;
        wrong(HAS_NOT);
        return;
    }
    w.seller = o.who;
    w.buys = W_CROWN;
    w.pays_with = o.what;
    w.offered = 0;
    exchange((uint16_t)PRICE(w.pays_with) * (32 - apart(YOU, w.seller)) >> 5);
}

static void do_buy(void)
{
    if (o.who > YOU) {
        sell_to();
        return;
    }
    if (o.with || o.to || !o.what || !o.from) {
        nonsense();
        return;
    }
    w.buys = o.what;
    w.pays_with = o.in_return;
    w.seller = o.from;
    deal();
}

static void do_sell(void)
{
    if (o.what <= PEOPLE && o.to > PEOPLE) {
        o.what = o.to;
        o.to = t;
        t = o.what;
    }
    if (o.who == o.to || !o.to || o.what <= PEOPLE || o.to > PEOPLE ||
        (o.in_return && o.in_return <= PEOPLE) || o.with || o.from) {
        nonsense();
        return;
    }
    if (o.who == YOU) {
        o.who = o.to;
        o.to = 0;
        o.verb = 116;
        o.from = YOU;
        sell_to();
        return;
    }
    if (o.to != YOU) {
        nonsense();
        return;
    }
    ask();
    if (e)
        return;
    w.buys = o.what;
    w.pays_with = o.in_return;
    w.seller = o.who;
    deal();
}

static void do_summon(void)
{
    e = 1;
    if (!o.what || o.with || o.from || o.to || o.in_return || o.what > PEOPLE) {
        nonsense();
        return;
    }
    if (o.who > YOU) {
        refuses();
        return;
    }
    if (!people || people > 6) {
        xn = 0;
        add(T_SORRY);
        sentence();
        return;
    }
    tell();
    if (P(o.what).place != w.here) {
        n = o.what;
        come();
    }
}

/* Carries out the order in o. e tells how it went. */
static void act(void)
{
    n = o.who;
    t = o.what;
    if (!P(n).strength) {
        die(1);
        return;
    }
    m = 5;
    weaker(n);
    e = 0;
    switch (o.verb) {
    case 101: do_go(); break;
    case 102: do_offer(); break;
    case 103: case 104: do_get(); break;
    case 105: case 106: case 107: attack(); break;
    case 108: do_drop(); break;
    case 109: do_throw(); break;
    case 110: do_jump(); break;
    case 112: do_put(); break;
    case 114: do_eat_drink(W_WINE); break;
    case 115: give(); break;
    case 116: do_buy(); break;
    case 117: do_sell(); break;
    case 118: do_eat_drink(W_FOOD); break;
    case 119: case 123: do_open(1); break;
    case 120: do_summon(); break;
    case 121: case 122: case 124: do_open(0); break;
    }
}

static void hold(void);

static void program_command(uint8_t k)
{
    n = YOU;
    xn = 0;
    switch (k) {
    case 132: step_left(); break;
    case 133: step_right(); break;
    case 134: hold(); break;
    case 135:
        if (game_save()) {
            add(T_SAVED);
            say();
        }
        break;
    case 139:
        if (game_load())
            enter_place();
        break;
    default: report(k);
    }
}

/* Mary comes and hits you for what you typed. */
static void mary(void)
{
    uint8_t d, from, to, me;

    xn = 0;
    n = MARY;
    add(T_MARY);
    say();
    x = P(n).x;
    me = P(YOU).x;
    d = x < me;
    to = ahead(me, !d);
    if (P(n).place != w.here) {
        find_edge(me);
        d = side;
        to = ahead(me, !d);
        up = 0;
        put(n, x, d);
    }
    up = 0;
    from = x;
    if (to < COLUMNS) {
        go(n, from, to);
        x = to;
    }
    show_arm(n, x, 1);
    sound(SOUND_HOP);
    show_arm(n, x, 0);
    show_blush(me);
    go(n, x, from);
    if (P(n).place != w.here)
        put(n, from, !d);
}

/* Reads an order. Returns 0 when there is one to carry out. */
static uint8_t listen(void)
{
    e = order_read();
    order_taken();
    if (o.command) {
        program_command(o.command);
        return 1;
    }
    if (!e) {
        e = o.who == o.what || o.who == o.to || o.who == o.from;
        if (!e)
            return 0;
    }
    if (e == 4) {
        mary();
        return 1;
    }
    xn = 0;
    add(T_WHAT);
    say();
    return 1;
}

static void hold(void)
{
    uint8_t i;

    blank();
    for (i = 0; i < 12; ++i)
        add_c(' ');
    add_word(184);
    say();
    blank();
    add(T_PAUSED);
    say();
    blank();
    while (!order_waits())
        think(THINK_ORDER);
    listen();
}

/* ---- The world ---- */

/* There is no room for thing t at column x: Klepto takes something away. An
 * ordinary thing goes itself. A thing with a name stays, and another one goes. */
static void thief(void)
{
    uint8_t at = x, j, k, from, to, p, been, held;

    people = 0;
    if (word_first(t) <= 'Z') {
        k = t;
        from = at;
        for (j = 0; j < 6; ++j) {
            t = HERE.has[j].thing;
            at = HERE.has[j].x;
            if (t != box && word_first(t) >= 'a')
                break;
        }
        if (j == 6)
            j = 5;
        HERE.has[j].thing = k;
        HERE.has[j].x = from;
    }
    if (at == IN_BOX)
        at = box_x;
    n = KLEPTO;
    x = P(n).x;
    been = P(n).place == w.here;
    if (been)
        to = beside(at, x);
    else {
        find_edge(at);
        to = ahead(at, !side);
        up = 0;
        put(n, x, side);
    }
    to &= 31;
    wrong(STOLEN);
    up = 0;
    from = x;
    held = standing[to];
    go(n, from, to);
    x = to;
    do_pickup();
    go(n, to, from);
    standing[to] = held;
    x = from;
    put(n, x, w.faces[n]);
    show_drop(n, t, 0, x, 0, 0);
    shuffle();
    quiet = 1;
    p = w.here;
    do {                                /* to a place near by with room */
        do
            look_ahead(W_NORTH + (uint8_t)rnd(8), p);
        while (e || next == w.here);
        p = next;
        for (j = 0; j < 6 && w.place[p].has[j].thing; ++j)
            ;
    } while (j == 6);
    do {
        x = (uint8_t)rnd(COLUMNS);
        for (k = 0; k < 6 && w.place[p].has[k].x != x; ++k)
            ;
    } while (k < 6);
    w.place[p].has[j].thing = t;
    w.place[p].has[j].x = x;
    put_place(KLEPTO, p, x);
    quiet = 0;
    e = 1;
}

/* One of the others may come, or do something. */
static void world_acts(void)
{
    uint8_t k, a, b, f, i, thing;

    think(THINK_WORLD);
    n = (uint8_t)rnd(PEOPLE - 1) + 2;
    if (P(n).place != w.here) {
        f = apart(YOU, n);
        step();
        a = (uint32_t)(P(n).mood & 15) << 16 > (uint32_t)seed * 8;
        if ((P(n).place == w.before && a && (f < 5 || f > 11)) || w.word[n][2] == w.here) {
            come();
            return;
        }
    }
    if (!people)
        return;
    think(THINK_ACT);
    clear_order();
    agreed = 1;
    k = people - 1;
    o.who = present[rnd(k) + 1];
    asker = o.who;
    i = (uint8_t)rnd(6);
    o.what = HERE.has[i].thing;
    thing = P(o.who).has[(uint8_t)rnd(9) + 3];
    if (o.what && word_first(o.what) < 'a')
        o.what = 0;
    for (i = 3; i; --i) {
        a = present[rnd(k) + 1];
        b = present[rnd(k) + 1];
        if (a != o.who && b != o.who)
            break;
    }
    if (!i)
        return;
    if (chance(1, 4))
        a = YOU;
    if (apart(o.who, a) > apart(o.who, b)) {
        i = a;
        a = b;
        b = i;
    }
    f = P(o.who).mood >> 4 > 7;
    if (chance(1, 10))
        f = !f;
    i = chance(1, 2);
    if (f && i) {
        asker = present[rnd(k) + 1];
        if (o.who != asker) {
            agreed = 0;
            f = 0;
        }
    }
    if (order_waits())
        return;
    shuffle();
    n = o.who;
    switch (rnd(6)) {
    case 0:
        shuffle();
        if (!chance(1, 2))
            go_anywhere();
        return;
    case 1:
        if (o.who == KLEPTO && (o.what == W_AXE || o.what == W_SWORD))
            return;
        if (!o.what)
            break;
        o.verb = o.what == W_WINE ? V_DRINK : o.what == W_FOOD ? V_EAT : V_GET;
        quiet = o.who == asker;
        act();
        quiet = 0;
        if (!e)
            tell();
        return;
    case 2:
        if (f || !thing)
            break;
        o.verb = V_DROP;
        o.what = thing;
        act();
        if (!e)
            tell();
        return;
    case 3:
        o.what = b;
        if (apart(n, b) < 7 || asker == b)
            break;
        o.verb = V_ATTACK;
        if (o.who == asker) {
            i = above(1, 3);
            if (thing && !i) {
                o.verb = V_THROW;
                o.to = b;
                o.what = thing;
            }
            tell();
        }
        act();
        return;
    case 4:
        o.to = a;
        if (!thing || apart(o.who, a) > 3)
            return;
        o.what = thing;
        o.verb = V_GIVE;
        if (o.who == asker)
            tell();
        act();
        return;
    }
    wander();
}

/* Few people: somebody comes. Many: somebody goes. */
static void company(void)
{
    uint8_t i, j, k, p, from;

    if (!people) {
        think(THINK_COMPANY);
        people = 1;                     /* present[] is in use from entry 1 */
        for (j = 0; j < COLUMNS; ++j) {
            if (standing[j] > YOU)
                present[people++] = standing[j];
            if (order_waits()) {
                people = 0;
                return;
            }
        }
        if (people == 1)
            people = 0;
    }
    k = people ? people - 1 : 0;
    i = chance(1, 2);
    if (i || (k >= 2 && k <= 4))
        return;
    if (k > 4) {
        p = (uint8_t)rnd(11) + 3;
        for (j = 8; j; --j) {
            n = present[rnd(k) + 1];
            if (!((P(n).mood & 15) < p || SIDE_OF(n) > p))
                break;
        }
        from = P(n).place;
        quiet = 1;
        do
            look_ahead(W_NORTH + (uint8_t)rnd(8), from);
        while (e);
        quiet = 0;
        if (from == w.here)
            leave();
        else if (next == w.here)
            come();
        else
            put_place(n, next, (uint8_t)rnd(COLUMNS));
        return;
    }
    if (order_waits())
        return;
    for (j = 9; j; --j) {
        n = (uint8_t)rnd(PEOPLE) + 1;
        if (P(n).place != w.here)
            break;
    }
    if (j)
        come();
}

static void enter_place(void)
{
    uint8_t j, k, at, a, b;

    order_taken();
    people = 0;
    w.helped = w.bargaining = box = box_open = 0;
    put_place(YOU, w.here, (uint8_t)rnd(COLUMNS));
    study(w.here);
    show_place();
    report(ASK_HERE);
    memset(standing, 0, sizeof standing);
    memset(lying, 0, sizeof lying);
    memset(turned, 0, sizeof turned);
    up = 0;
    for (j = 0; j < 6; ++j) {
        for (;;) {
            k = HERE.has[j].thing;
            at = HERE.has[j].x;
            a = above(2, 3);
            if (!k && a && w.food_out < 100) {          /* food or wine */
                b = (uint8_t)rnd(2) + 1;
                HERE.has[j].thing = b == 1 ? W_FOOD : W_WINE;
                HERE.has[j].x = (uint8_t)rnd(COLUMNS);
                w.food_out += b;
                continue;
            }
            if (at == IN_BOX || !lying[at])
                break;
            HERE.has[j].x = (uint8_t)rnd(COLUMNS);
        }
        if (at == IN_BOX)
            continue;
        if (!box && (k == W_CHEST || k == W_CUPBOARD)) {
            box = lying[at] = k;
            box_x = at;
            show_box(0);
            continue;
        }
        if (k)
            put(k, at, above(1, 2));
    }
    for (k = 1; k <= PEOPLE; ++k) {
        if (P(k).place != w.here)
            continue;
        while (standing[P(k).x])
            P(k).x = (uint8_t)rnd(COLUMNS);
        if (k > YOU)
            P(k).strength = FULL(k);
        put(k, P(k).x, w.faces[k]);
    }
    if (!order_waits())
        report(ASK_WHO);
    if (w.here != 80)
        return;
    blank();                            /* VALHALLA: everybody comes to see you */
    for (k = 2; k < PEOPLE - 1; ++k) {
        n = k;
        if (P(n).place != w.here)
            come();
        xn = 0;
        add_word(n);
        add(T_CONGRATS);
        say();
        shuffle();
        go_anywhere();
        if (order_waits())
            break;
    }
    blank();
}

void rules_pass(void)
{
    uint8_t i, now, last;

    think(THINK_PASS);
    shuffle();
    for (i = 10; i && !order_waits(); --i)
        world_acts();
    if (chance(1, 2))
        show_flag();
    company();
    if (!order_waits())
        return;
    e = 0;
    if (listen())
        return;
    if (o.what == W_ME)
        o.what = YOU;
    if (o.to == W_ME)
        o.to = YOU;
    if (o.who == o.what || o.who == o.to || o.who == o.from) {
        xn = 0;
        add(T_WHAT);
        say();
        return;
    }
    n = YOU;
    now = (uint8_t)((uint16_t)P(YOU).strength * 4 / 175);
    last = (uint8_t)((uint16_t)w.last_strength * 4 / 175);
    w.last_strength = P(YOU).strength;
    if (now < last && P(YOU).strength < 87) {
        report(ASK_WEAK);
        w.last_strength = 0;            /* a fault of the original: the next warning is lost */
    }
    if (!o.verb && o.who > PEOPLE) {    /* "north" alone, or an offer alone */
        o.verb = V_GO + w.bargaining;
        o.what = o.who;
        o.who = YOU;
    }
    if (!o.verb)
        return;
    if (o.who > PEOPLE) {
        nonsense();
        return;
    }
    if (o.who > YOU && P(o.who).place != w.here) {
        t = o.who;
        wrong(NOT_HERE);
        return;
    }
    asker = YOU;
    agreed = 0;
    act();
    if (!e) {
        tell();
        people = 0;
    }
}

void rules_start(void)
{
    uint8_t i, b[5];

    memset(&w, 0, sizeof w);
    memcpy(w.mark, "VALHALLA", 8);
    for (i = 0; i < PEOPLE; ++i) {
        tape(AT_PEOPLE + 20 * (uint16_t)i, &P(i + 1), 20);
        tape(AT_FACES + 5 * (uint16_t)i, b, 5);
        w.faces[i + 1] = b[2];
        tape(AT_LOOKS + 1 + 5 * (uint16_t)i, w.look[i + 1], 4);
    }
    for (i = 0; i < PLACES; ++i)
        tape(AT_PLACES + 18 * (uint16_t)i, &w.place[i + 1], 18);
    for (i = 0; i < THINGS; ++i)
        tape(AT_WORDS3 + 3 * (uint16_t)i, w.word[i + 1], 3);
    w.food_out = 230;
    w.last_strength = 255;
    w.helped = 1;
    w.here = w.before = P(YOU).place;
    seed = 737;                         /* you start at column 27 */
    quiet = 0;
    agreed = 0;
    enter_place();
}

/* The game, for ever. */
void *rules_run(void)
{
    rules_start();
    for (;;)
        rules_pass();
}
