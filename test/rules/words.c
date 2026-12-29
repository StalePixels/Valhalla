/* Prints the words that the game finds in each line of standard input. usage: words TAPE */
#include <stdio.h>
#include <string.h>
#include "rules.h"
#include "parse.h"
static unsigned char file[60000];
void tape(uint16_t at, void *to, uint8_t n) { memcpy(to, file + at, n); }
int main(int argc, char **argv)
{
    char l[128]; uint8_t bad; token_t *t;
    FILE *f = fopen(argv[argc - 1], "rb");
    if (!f || !fread(file, 1, sizeof file, f)) return 2;
    while (fgets(l, sizeof l, stdin)) {
        l[strcspn(l, "\n")] = 0;
        printf("%s =", l);
        if (!words(l, &bad)) printf(" ?%d", bad);
        else for (t = tokens; t->kind; ++t) { if (t->kind == CLASS_NUMBER) printf(" #%d", t->number); else printf(" %d", t->word); }
        printf("\n");
    }
    return 0;
}
