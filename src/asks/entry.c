/* The words of a line, for the editor and for the rules. */
#include "../rules/rules.h"
#include "../rules/parse.h"
#include "../world.h"

void *words_of(void *line)
{
    uint8_t bad;

    return (void *)(uint16_t)(words(line, &bad) ? 0 : bad + 1);
}

void *order_of(void)
{
    return (void *)(uint16_t)parse();
}
