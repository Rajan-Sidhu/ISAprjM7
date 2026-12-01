#include <Arduino.h>
#include <HTTPClient.h>
#include <Stepper.h>
#include <WiFi.h>

// 2048 steps is one full turn, so 512 steps is 90 degrees.
const int fullSwing = 512;
const int nudgeSwing = 80;

const char* wifiSsid = "YOUR_WIFI_NAME";
const char* wifiPassword = "YOUR_WIFI_PASSWORD";
const char* swingUrl = "https://rajansidhu-comp4537.duckdns.org/motionfighter/api/v1/games/hardware/swing";

Stepper motor(fullSwing * 4, 25, 27, 26, 14);

// 0 is center, 90 degrees. 1 is left. -1 is right.
int position = 0;

void goLeft() {
    motor.step(fullSwing);
    position = 1;
}

void goRight() {
    motor.step(-fullSwing);
    position = -1;
}

void goCenter() {
    if (position == 1) {
        motor.step(-fullSwing);
    } else if (position == -1) {
        motor.step(fullSwing);
    }
    position = 0;
}

void nudge(int steps) {
    motor.step(steps);
    delay(180);
    motor.step(-steps);
}

void knock(int steps) {
    goCenter();
    motor.step(steps);
    position = steps > 0 ? 1 : -1;
}

void setup() {
    motor.setSpeed(8);
    WiFi.begin(wifiSsid, wifiPassword);
}

void loop() {
    if (WiFi.status() != WL_CONNECTED) {
        delay(500);
        return;
    }

    HTTPClient http;
    http.begin(swingUrl);
    http.setInsecure();
    if (http.GET() == 200) {
        String body = http.getString();
        if (body.indexOf("\"direction\":\"nudge-left\"") >= 0) {
            nudge(nudgeSwing);
        } else if (body.indexOf("\"direction\":\"nudge-right\"") >= 0) {
            nudge(-nudgeSwing);
        } else if (body.indexOf("\"direction\":\"knock-left\"") >= 0) {
            knock(fullSwing);
        } else if (body.indexOf("\"direction\":\"knock-right\"") >= 0) {
            knock(-fullSwing);
        }
    }
    http.end();
    delay(400);
}
