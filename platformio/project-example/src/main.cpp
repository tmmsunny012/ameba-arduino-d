/*
 * Blink example for Realtek AmebaD boards.
 *
 * Toggles the built-in LED on and off every second.
 * LED_BUILTIN is defined per-variant in the Arduino SDK:
 *   - BW16 (RTL8720DN):  PA_14 (green LED)
 *   - AMB21 (RTL8722DM): PA_13 (green LED)
 *   - AMB23 (RTL8722DM): PA_13 (green LED)
 *
 * For WiFi or BLE examples, simply #include <WiFi.h> or <BLEDevice.h>.
 * PlatformIO's Library Dependency Finder will automatically locate them
 * from the SDK's built-in libraries directory.
 */

#include <Arduino.h>

void setup() {
    Serial.begin(115200);
    while (!Serial) {
        ; // Wait for serial port (USB boards)
    }
    Serial.println("AmebaD Blink Example");

    pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
    digitalWrite(LED_BUILTIN, HIGH);
    Serial.println("LED ON");
    delay(1000);

    digitalWrite(LED_BUILTIN, LOW);
    Serial.println("LED OFF");
    delay(1000);
}
