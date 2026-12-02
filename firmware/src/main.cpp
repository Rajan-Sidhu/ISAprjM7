#include <Arduino.h>
#include <Stepper.h>

const int stepsPerRevolution = 2048;
const int fullSwing = 512;

Stepper motor(stepsPerRevolution, 25, 27, 26, 14);

// Start with the arm facing down.
// 0 = center, 1 = left, -1 = right.
int position = 0;

void goCenter() {
    if (position == 1) {
        motor.step(-fullSwing);
    } else if (position == -1) {
        motor.step(fullSwing);
    }

    position = 0;
}

void setup() {
    Serial.begin(115200);
    motor.setSpeed(5);

    Serial.println("Ready! Waiting for serial commands.");
}

void loop() {
    if (Serial.available()) {
        String command = Serial.readStringUntil('\n');
        command.trim();

        if (command == "left") {
            goCenter();
            motor.step(fullSwing);
            position = 1;
            Serial.println("Moved left");
        } else if (command == "right") {
            goCenter();
            motor.step(-fullSwing);
            position = -1;
            Serial.println("Moved right");
        } else if (command == "center") {
            goCenter();
            Serial.println("Moved to center");
        } else {
            Serial.println("Unknown command");
        }
    }
}