import json
import time
import urllib.request
import serial
SERVER_URL = "https://rajansidhu-comp4537.duckdns.org/motionfighter/api/v1/games/hardware/swing"
SERIAL_PORT = "/dev/cu.usbserial-0001"
BAUD_RATE = 115200


def send_command(esp32, command):
    print(f"Sending to ESP32: {command}")
    esp32.write((command + "\n").encode())

    # Wait for the ESP32 to finish the movement.
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        response = esp32.readline().decode(errors="replace").strip()
        if response:
            print(f"ESP32: {response}")
        if response.startswith("Moved "):
            return True

    print("Timed out waiting for the motor.")
    return False


def main():
    with serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1) as esp32:
        # Opening the serial port may reset the ESP32.
        time.sleep(3)
        print("Bridge running. Press Ctrl+C to stop.")

        while True:
            try:
                with urllib.request.urlopen(SERVER_URL, timeout=10) as response:
                    data = json.load(response)

                swing = data.get("swing")
                if swing:
                    direction = swing.get("direction")
                    print(f"Server command: {direction}")

                    if direction == "knock-left":
                        send_command(esp32, "left")
                    elif direction == "knock-right":
                        send_command(esp32, "right")
                    elif direction == "nudge-left":
                        if send_command(esp32, "left"):
                            send_command(esp32, "center")
                    elif direction == "nudge-right":
                        if send_command(esp32, "right"):
                            send_command(esp32, "center")
                    else:
                        print("Unknown direction:", direction)

            except Exception as error:
                print("Bridge error:", error)
                time.sleep(3)

            time.sleep(0.4)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nBridge stopped.")