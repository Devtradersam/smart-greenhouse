import paho.mqtt.client as mqtt
import json, time, random, math, csv, os
from datetime import datetime

BROKER = "test.mosquitto.org"

def simulate_temp(minute):
    base = 27
    cycle = 6 * math.sin((minute / 1440) * 2 * math.pi - math.pi/2)
    return round(base + cycle + random.uniform(-1, 1), 1)

def simulate_humidity(temp):
    base = 70 - (temp - 27) * 0.8
    return round(min(95, max(40, base + random.uniform(-3, 3))), 1)

def simulate_soil():
    return round(random.uniform(30, 80), 1)

client = mqtt.Client()
client.connect(BROKER, 1883, 60)
client.loop_start()

os.makedirs("data", exist_ok=True)
log = f"data/log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

with open(log, 'w', newline='') as f:
    csv.writer(f).writerow(["timestamp","temperature","humidity","soil","fan","pump"])

print("🌱 Simulator running — sending fake sensor data every 2 seconds")
print(f"📁 Saving to {log}\n")

minute = 0
while True:
    temp     = simulate_temp(minute)
    humidity = simulate_humidity(temp)
    soil     = simulate_soil()
    fan_on   = temp > 30
    pump_on  = soil < 45

    data = {"timestamp": datetime.now().isoformat(),
            "temperature": temp, "humidity": humidity,
            "soil": soil, "fan_on": fan_on, "pump_on": pump_on}

    client.publish("greenhouse/all", json.dumps(data))

    with open(log, 'a', newline='') as f:
        csv.writer(f).writerow([data["timestamp"], temp, humidity, soil, fan_on, pump_on])

    fan  = "🔴 ON " if fan_on  else "⚫ OFF"
    pump = "💧 ON " if pump_on else "⚫ OFF"
    print(f"🌡️  {temp}°C  | 💧 {humidity}%  | 🌱 Soil {soil}%  | Fan {fan} | Pump {pump}")

    minute += 10
    time.sleep(2)