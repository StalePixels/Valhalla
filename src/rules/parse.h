/* From the words of a line to an order. */
#ifndef PARSE_H
#define PARSE_H

#include <stdint.h>

#define CLASS_END 0
#define CLASS_THING 1           /* a person, a thing or a direction */
#define CLASS_VERB 2
#define CLASS_LINK 3            /* with, to, from, for */
#define CLASS_IDLE 5            /* the, a, please ... */
#define CLASS_RUDE 6
#define CLASS_COMMAND 7
#define CLASS_NUMBER 255

typedef struct {
    uint8_t kind, word;
    uint16_t number;
} token_t;

#define LINE 63                 /* the longest line */
#define TOKENS 34

extern token_t tokens[TOKENS + 1];

/* Makes tokens[] from a line. Returns 0 for a word that the game does not know,
 * with the place after it in *bad. */
uint8_t words(const char *line, uint8_t *bad);

/* Makes the order o from tokens[]. Returns 0, or the number of the error: 4 is
 * a rude word, all others are "what?". */
uint8_t parse(void);

#endif
