#pragma once
#include <Arduino.h>
#include <avr/wdt.h>


// set baudrate
const long BAUDRATE = 9600;

// add or remove LDR pins
const int LDR_PINS[] = { A0, A1 };
const int LDR_COUNT = sizeof(LDR_PINS) / sizeof(LDR_PINS[0]);

// set the loop delay
const unsigned long LOOP_DELAY_MS = 500;

// set watchdog timer (WDTO_2S = 2sec countdown)
const int WATCHDOG_TIMEOUT = WDTO_2S;