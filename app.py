from flask import Flask, render_template
from cs50 import SQL

app = Flask(__name__)
db = SQL("sqlite:///readings.db")

ALERT_CATEGORIES = {"Dark", "Low", "High", "Cold", "Hot"}

def is_alert(reading):
    if reading is None:
        return False
    return reading["category"] in ALERT_CATEGORIES

@app.route("/")
def start():
    return render_template("start.html")

@app.route("/dashboard")
def dashboard():
    light = db.execute("SELECT * FROM readings WHERE sensor_type = 'light' ORDER BY id DESC LIMIT 1")
    humidity = db.execute("SELECT * FROM readings WHERE sensor_type = 'humidity' ORDER BY id DESC LIMIT 1")
    temperature = db.execute("SELECT * FROM readings WHERE sensor_type = 'temperature' ORDER BY id DESC LIMIT 1")

    light = light[0] if light else None
    humidity = humidity[0] if humidity else None
    temperature = temperature[0] if temperature else None

    return render_template(
        "index.html",
        light=light,
        humidity=humidity,
        temperature=temperature,
        light_alert=is_alert(light),
        humidity_alert=is_alert(humidity),
        temperature_alert=is_alert(temperature)
    )

@app.route("/trends")
def trends():
    light = db.execute("SELECT * FROM readings WHERE sensor_type = 'light' ORDER BY id DESC LIMIT 50")
    humidity = db.execute("SELECT * FROM readings WHERE sensor_type = 'humidity' ORDER BY id DESC LIMIT 50")
    temperature = db.execute("SELECT * FROM readings WHERE sensor_type = 'temperature' ORDER BY id DESC LIMIT 50")

    light.reverse()
    humidity.reverse()
    temperature.reverse()

    return render_template(
        "history.html",
        light=light,
        humidity=humidity,
        temperature=temperature
    )

if __name__ == "__main__":
    app.run(debug=True)
