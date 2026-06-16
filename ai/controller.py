import paho.mqtt.client as mqtt
import json
from datetime import datetime

def on_connect(client, userdata, flags, rc):
    print("🤖 AI Controller connected — listening for sensor data\n")
    client.subscribe("greenhouse/all")

def on_message(client, userdata, msg):
    d = json.loads(msg.payload.decode())
    temp, humidity, soil = d["temperature"], d["humidity"], d["soil"]

    print(f"[{datetime.now().strftime('%H:%M:%S')}]  Temp {temp}°C | Humidity {humidity}% | Soil {soil}%")

    if temp > 32:
        print("  ⚠️  CRITICAL HEAT  → Fan ON at full speed")
    elif temp > 30:
        print("  🌀 Warm            → Fan ON")
    else:
        print("  ✅ Temperature     → All good")

    if soil < 40:
        print("  💧 DRY SOIL        → Pump ON now")
    elif soil < 50:
        print("  🔶 Soil low        → Pump ON soon")
    else:
        print("  ✅ Soil moisture   → All good")

    if humidity < 50:
        print("  💨 LOW HUMIDITY    → Fogger ON")
    elif humidity > 85:
        print("  ⚠️  HIGH HUMIDITY  → Increase ventilation")
    else:
        print("  ✅ Humidity        → All good")
    print()

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect("test.mosquitto.org", 1883, 60)
client.loop_forever()