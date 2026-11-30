#include <Arduino.h>
#include <Stepper.h>

const int stepsPerRevolution = 2048;

Stepper motor(stepsPerRevolution, 25, 27, 26, 14);

void setup() {
    motor.setSpeed(5);
}

void loop() {
    motor.step(512);
    delay(2000);

    motor.step(-512);
    delay(2000);
}