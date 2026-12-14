#include "fault_commands.h"
#include <Arduino.h>


void fault_commands_poll() {
    while (Serial.available() > 0) {
        char c = Serial.read();

        if (c == 'h') {
        Serial.println("# hanging now");
        while (true) {}
        }
    }
}