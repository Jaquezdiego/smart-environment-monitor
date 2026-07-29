import serial
import time
import re
from datetime import datetime
from cs50 import SQL

db = SQL("sqlite:///readings.db")

PORT = "/dev/cu.usbmodem1301"
BAUD_RATE = 9600

arduino = serial.Serial(PORT, BAUD_RATE)
time.sleep(2)

def categorize_light(value):
    if value <= 300:
        return "Dark"
    elif value <= 700:
        return "Dim"
    else:
        return "Bright"

def categorize_humidity(value):
    if value <= 30:
        return "Low"
    elif value <= 60:
        return "Normal"
    else:
        return "High"

def categorize_temp(value):
    if value < 18:
        return "Cold"
    elif value <= 26:
        return "Comfortable"
    else:
        return "Hot"

print("Reading from Arduino and logging to database... (Ctrl+C to stop)")

while True:
    if arduino.in_waiting > 0:
        line = arduino.readline().decode("utf-8").strip()

        # Skip failed DHT reads
        if "failed" in line.lower():
            continue

        # Parse the line: "Light: 342  Humidity: 45.00%  Temp: 23.00C"
        match = re.search(
            r"Light:\s*(\d+)\s*Humidity:\s*([\d.]+)%\s*Temp:\s*([\d.]+)C",
            line
        )

        if not match:
            continue  # skip malformed lines

        light_value = int(match.group(1))
        humidity_value = float(match.group(2))
        temp_value = float(match.group(3))

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        db.execute(
            "INSERT INTO readings (sensor_type, raw_value, category, timestamp) VALUES (?, ?, ?, ?)",
            "light", light_value, categorize_light(light_value), timestamp
        )
        db.execute(
            "INSERT INTO readings (sensor_type, raw_value, category, timestamp) VALUES (?, ?, ?, ?)",
            "humidity", humidity_value, categorize_humidity(humidity_value), timestamp
        )
        db.execute(
            "INSERT INTO readings (sensor_type, raw_value, category, timestamp) VALUES (?, ?, ?, ?)",
            "temperature", temp_value, categorize_temp(temp_value), timestamp
        )

        print(f"Logged @ {timestamp} — Light: {light_value} ({categorize_light(light_value)}), "
              f"Humidity: {humidity_value}% ({categorize_humidity(humidity_value)}), "
              f"Temp: {temp_value}C ({categorize_temp(temp_value)})")
