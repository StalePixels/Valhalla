/* The text on its way to the rows: xn characters in xs. In main memory. */
#ifndef TEXT_H
#define TEXT_H

#include "rules.h"
#include "texts.h"

extern char xs[256];
extern uint8_t xn;

void add(uint16_t at, uint8_t k);       /* k characters of the tape: add(T_THE) */
void add_c(char c);
void add_number(uint16_t v);
void add_word(uint8_t k);
void add_the(uint8_t k);                /* "the axe", "12 crowns", "Loki" */
void add_a(uint8_t k);                  /* "an axe", "some wine", "Loki" */
void add_has(uint8_t k);
void add_is(uint8_t k);
uint8_t word_length(uint8_t k);
char word_first(uint8_t k);
void say(void);                         /* writes it in rows of at most 32 characters */
void sentence(void);                    /* the same, with a full stop, and a capital first */
void blank(void);

/* Errors, by their number in the original. */
enum { NONE, CANT_CARRY, NO_ROOM, HAS_NOT, STOLEN, NOT_A_BOX, NOT_HERE, HAS_ONE, FEW_CROWNS = 9,
       NO_CROWNS, NO_MONEY_HERE = 12, FEW_CROWNS_HERE, BLOCKED, CANT_DO = 17 };
void explain(uint8_t k, uint8_t n, uint8_t t, uint8_t way);

#endif
