#include "../../config.h"
#include "watchdog.h"
#include <avr/wdt.h>


void watchdog_begin() {
    wdt_enable(WATCHDOG_TIMEOUT);
}


void watchdog_kick() {
    // reset watchdog countdown
    wdt_reset();
}