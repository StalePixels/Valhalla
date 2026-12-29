/* The way into bank show. */
#include "show.h"

void *show_do(void)
{
    request_t r = request;

    if (r.what != DO_PUT && r.what != DO_FALL)
        figures_settle();
    switch (r.what) {
    case DO_START: panel_start(); figures_start(); break;
    case DO_ROW: row_add(r.text); break;
    case DO_BACK: rows_back(); break;
    case DO_ON: rows_on(); break;
    case DO_NEWEST: rows_newest(); break;
    case DO_PLACE: scene_show(r.a); break;
    case DO_PUT: figure_put(r.a, r.b, r.c, r.d); break;
    case DO_MOVE: figure_move(r.a, r.b, r.c, r.d, r.e); break;
    case DO_FALL: figure_fall(r.a, r.b, r.c); break;
    case DO_EAT: figure_eat(r.a, r.b, r.c, r.d); break;
    case DO_GET: figure_get(r.a, r.b, r.c, r.d); break;
    case DO_DROP: figure_drop(r.a, r.b, r.c, r.d, r.e, r.f); break;
    case DO_ARM: figure_arm(r.a, r.b); break;
    case DO_GUARD: figure_guard(r.a, r.b); break;
    case DO_BLUSH: figure_blush(r.a); break;
    case DO_BOLT: bolt_fly(r.a, r.b, r.c); break;
    case DO_BOX: box_show(r.a); break;
    case DO_FLAG: scene_flag(); break;
    }
    return 0;
}
