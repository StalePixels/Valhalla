/* Valhalla: start-up. The program runs with interrupts off, at 28 MHz. */
#include <arch/zxn.h>
#include <intrinsic.h>

#include "mem/mem.h"
#include "world.h"
#include "rules/rules.h"

/* The whole tape, for tape(). */
static orig_read_t whole = { 0, 0, TAPE_SIZE, PAGE_TAPE, 0 };

void *rules_run(void);

int main(void)
{
    intrinsic_di();
    ZXN_NEXTREG(REG_TURBO_MODE, 0x03);
    sp_far8(boot_run, SPO_PAGE_BOOT);
    /* boot_run has checked the tape, so only the card can fail here. */
    while (sp_far8_ptr(orig_read, &whole, SPO_PAGE_DISK) != SPO_OK)
        ;
    while (load_group(GROUP_CELLS) != SPO_OK)
        ;
    start_wait();
    request.what = DO_START;
    sp_far16(show_do, SP_BANK16(BANK_SHOW));
    sp_far16(rules_run, SP_BANK16(BANK_RULES));
    return 0;
}
