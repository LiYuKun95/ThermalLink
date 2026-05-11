#!/usr/bin/env python3
"""
OpenThermalNet Price Simulator
Simulates dynamic electricity pricing for testing OTP protocol
"""

import json
import time
import os
import paho.mqtt.client as mqtt
from datetime import datetime, timezone

MQTT_BROKER = os.getenv('MQTT_BROKER', 'localhost')
MQTT_PORT = int(os.getenv('MQTT_PORT', 1883))

def get_iso_time():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')

def get_price_category(hour):
    """Determine price category based on hour"""
    if 22 <= hour or hour < 6:
        return "valley"
    elif 10 <= hour < 15:
        return "flat"
    elif 18 <= hour < 21:
        return "critical_peak"
    else:
        return "peak"

def get_price(category):
    """Get price based on category (CNY/kWh)"""
    prices = {
        "valley": 0.25,
        "flat": 0.35,
        "peak": 0.55,
        "critical_peak": 0.85
    }
    return prices.get(category, 0.35)

def create_price_message():
    """Create L4 price telemetry message"""
    hour = int(time.time() / 3600) % 24
    category = get_price_category(hour)
    price = get_price(category)
    
    # Generate 24h forecast
    forecast = []
    for h in range(24):
        cat = get_price_category(h)
        forecast.append({
            "hour": h,
            "price": get_price(cat),
            "category": cat
        })
    
    return {
        "otp_version": "0.1",
        "timestamp": get_iso_time(),
        "message_id": f"price_{int(time.time()*1000)}",
        "source_id": "grid_price_api",
        "target_id": "*",
        "layer": "L4",
        "msg_type": "telemetry",
        "payload": {
            "price": {
                "current_cny_per_kwh": price,
                "category": category,
                "valid_from": get_iso_time()
            },
            "forecast_24h": forecast,
            "carbon_intensity": {
                "current_gco2_per_kwh": 350,
                "forecast_avg_gco2_per_kwh": 380
            }
        }
    }

def on_connect(client, userdata, flags, rc):
    print(f"Price simulator connected to MQTT broker (rc={rc})")

def main():
    client = mqtt.Client(client_id="price_simulator")
    client.on_connect = on_connect
    
    print(f"Connecting to {MQTT_BROKER}:{MQTT_PORT}")
    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    client.loop_start()
    
    print("Starting price simulation")
    while True:
        message = create_price_message()
        topic = "otn/grid/price/L4/telemetry"
        client.publish(topic, json.dumps(message))
        print(f"Published price: {message['payload']['price']['current_cny_per_kwh']} CNY/kWh ({message['payload']['price']['category']})")
        time.sleep(60)  # Update every minute

if __name__ == "__main__":
    main()
