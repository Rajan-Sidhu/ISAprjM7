#include <Arduino.h>
#include <Stepper.h>

Stepper motor(2048, 25, 27, 26, 14);

// Start with the motor facing center.
int position = 0;

void goLeft() {
    motor.step(512);
    position = 1;
}

void goRight() {
    motor.step(-512);
    position = -1;
}

void goCenter() {
    if (position == 1) {
        motor.step(-512);  // Left to center
    } else if (position == -1) {
        motor.step(512);   // Right to center
    }

    position = 0;
}

void setup() {
    motor.setSpeed(5);
    delay(3000);

    goLeft();
    delay(5000);

    goCenter();
    delay(2000);

    goRight();
    delay(2000);

    goCenter();
}

void loop() {
}