#include <Arduino.h>
#include "config.h"
#include "src/fdir/watchdog.h"
#include "src/fault_commands.h"


void setup() {
  Serial.begin(BAUDRATE);
  Serial.println("# boot");

  watchdog_begin();
}


void loop() {
  watchdog_kick();
  fault_commands_poll();
 

  // loop over the LDR list and read values
  for (int i = 0; i < LDR_COUNT; i++) {
    int ldr = analogRead(LDR_PINS[i]);

    if (i > 0) {
      Serial.print(',');
    }

    Serial.print(ldr);
  }


  Serial.println();
  delay(LOOP_DELAY_MS);
}
