// Two LDR light sensors on an Arduino Uno
//
// Wiring (each LDR is a voltage divider):
//   LDR 1: one leg to 5V, other leg to A0; 10k resistor from A0 to GND
//   LDR 2: one leg to 5V, other leg to A1; 10k resistor from A1 to GND
//
// With this wiring, more light = higher reading (0-1023).
//
// Output: one line per reading, "ldr1,ldr2" (e.g. "512,430"),
// so test_inclination.py can parse it easily.

#include <Arduino.h>

const int LDR1_PIN = A0;
const int LDR2_PIN = A1;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int ldr1 = analogRead(LDR1_PIN);
  int ldr2 = analogRead(LDR2_PIN);

  Serial.print(ldr1);
  Serial.print(',');
  Serial.println(ldr2);

  delay(500);
}
