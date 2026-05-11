#!/usr/bin/env python3
"""
ThermalLink Device Simulator
Simulates a heat pump and thermal storage with real-time cost calculation
"""

import json
import time
import random
import os
import paho.mqtt.client as mqtt
from datetime import datetime, timezone

# Configuration from environment
MQTT_BROKER = os.getenv('MQTT_BROKER', 'localhost')
MQTT_PORT = int(os.getenv('MQTT_PORT', 1883))
DEVICE_ID = os.getenv('DEVICE_ID', 'hp_001')
DEVICE_TYPE = os.getenv('DEVICE_TYPE', 'air_source_heat_pump')
SIM_SPEED = int(os.getenv('SIMULATION_SPEED', 60))

# Simulation state
class SimState:
    def __init__(self):
        self.status = "running"
        self.mode = "heating"
        self.target_temp = 45.0
        self.outlet_temp = 45.0
        self.inlet_temp = 38.0
        self.ambient_temp = 8.0
        self.power_kw = 2.8
        self.cop = 3.4
        self.tank_soc = 70.0
        self.tank_temp = 55.0
        
        # Cost tracking
        self.current_price = 0.35  # CNY/kWh
        self.session_energy_kwh = 0.0
        self.session_cost_cny = 0.0
        self.baseline_cost_cny = 0.0  # Without optimization
        self.savings_percent = 0.0
        
        # History for dashboard
        self.cost_history = []
        self.savings_history = []

state = SimState()

def get_iso_time():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')

def create_telemetry():
    """Create L1 telemetry message with conversion_metrics"""
    return {
        "otp_version": "0.1",
        "timestamp": get_iso_time(),
        "message_id": f"msg_{int(time.time()*1000)}",
        "source_id": DEVICE_ID,
        "target_id": "*",
        "layer": "L1",
        "msg_type": "telemetry",
        "payload": {
            "device_id": DEVICE_ID,
            "device_type": DEVICE_TYPE,
            "status": state.status,
            "mode": state.mode,
            "conversion_metrics": {
                "electrical_input_kw": round(state.power_kw, 2),
                "thermal_output_kw": round(state.power_kw * state.cop, 2),
                "cop": round(state.cop, 2),
                "efficiency_percent": 95.2,
                "power_factor": 0.95
            },
            "temperatures": {
                "outlet_c": round(state.outlet_temp, 1),
                "inlet_c": round(state.inlet_temp, 1),
                "ambient_c": round(state.ambient_temp, 1),
                "target_c": round(state.target_temp, 1)
            },
            "cost_tracking": {
                "current_price_cny_per_kwh": state.current_price,
                "session_energy_kwh": round(state.session_energy_kwh, 3),
                "session_cost_cny": round(state.session_cost_cny, 2),
                "baseline_cost_cny": round(state.baseline_cost_cny, 2),
                "savings_percent": round(state.savings_percent, 1)
            },
            "runtime": {
                "total_hours": 1523.5,
                "session_min": 45
            }
        }
    }

def create_storage_telemetry():
    """Create L2 thermal storage telemetry"""
    return {
        "otp_version": "0.1",
        "timestamp": get_iso_time(),
        "message_id": f"msg_ts_{int(time.time()*1000)}",
        "source_id": "ts_001",
        "target_id": "*",
        "layer": "L2",
        "msg_type": "telemetry",
        "payload": {
            "storage_id": "ts_001",
            "storage_type": "water_tank",
            "capacity_kwh": 50.0,
            "state": {
                "soc_percent": round(state.tank_soc, 1),
                "stored_energy_kwh": round(state.tank_soc * 0.5, 1),
                "charging": state.status == "running",
                "discharging": False
            },
            "temperatures": {
                "top_c": round(state.tank_temp + 5, 1),
                "middle_c": round(state.tank_temp, 1),
                "bottom_c": round(state.tank_temp - 10, 1)
            },
            "conversion_metrics": {
                "thermal_input_kw": round(state.power_kw * state.cop * 0.6, 2) if state.status == "running" else 0,
                "thermal_output_kw": round(state.power_kw * state.cop * 0.4, 2) if state.status == "running" else 0,
                "efficiency_percent": 92.3,
                "storage_efficiency_percent": 95.0
            }
        }
    }

def create_cost_summary():
    """Create cost summary for dashboard"""
    return {
        "otp_version": "0.1",
        "timestamp": get_iso_time(),
        "message_id": f"cost_{int(time.time()*1000)}",
        "source_id": "simulator",
        "target_id": "*",
        "layer": "L4",
        "msg_type": "telemetry",
        "payload": {
            "cost_summary": {
                "current_session": {
                    "energy_kwh": round(state.session_energy_kwh, 3),
                    "cost_cny": round(state.session_cost_cny, 2),
                    "avg_price_cny_per_kwh": round(state.session_cost_cny / max(state.session_energy_kwh, 0.001), 4)
                },
                "optimization": {
                    "baseline_cost_cny": round(state.baseline_cost_cny, 2),
                    "actual_cost_cny": round(state.session_cost_cny, 2),
                    "savings_cny": round(state.baseline_cost_cny - state.session_cost_cny, 2),
                    "savings_percent": round(state.savings_percent, 1)
                },
                "current_price": {
                    "price_cny_per_kwh": state.current_price,
                    "category": get_price_category()
                }
            },
            "history_24h": {
                "cost_history": state.cost_history[-100:],
                "savings_history": state.savings_history[-100:]
            }
        }
    }

def get_price_category():
    """Determine price category based on current price"""
    if state.current_price < 0.30:
        return "valley"
    elif state.current_price < 0.45:
        return "flat"
    elif state.current_price < 0.70:
        return "peak"
    else:
        return "critical_peak"

def simulate_step():
    """Simulate one time step with cost calculation"""
    # Ambient temperature varies (simulating day cycle)
    hour = (time.time() / SIM_SPEED) % 24
    state.ambient_temp = 5 + 10 * max(0, (hour - 6) * (18 - hour) / 36)
    
    # COP varies with ambient temperature
    state.cop = 2.5 + (state.ambient_temp - 5) * 0.1
    state.cop = max(2.0, min(4.5, state.cop))
    
    # Simulate price changes (valley at night, peak during day)
    if 22 <= hour or hour < 6:
        state.current_price = 0.25  # Valley
    elif 10 <= hour < 15:
        state.current_price = 0.35  # Flat
    elif 18 <= hour < 21:
        state.current_price = 0.85  # Critical peak
    else:
        state.current_price = 0.55  # Peak
    
    # Heat pump dynamics
    if state.status == "running":
        # Temperature approaches target
        diff = state.target_temp - state.outlet_temp
        state.outlet_temp += diff * 0.05 + random.uniform(-0.1, 0.1)
        state.inlet_temp = state.outlet_temp - 7 + random.uniform(-0.5, 0.5)
        
        # Tank charges
        if state.tank_soc < 95:
            state.tank_soc += 0.2
            state.tank_temp += 0.1
        
        # Cost calculation (5 second interval)
        energy_kwh = state.power_kw * (5 / 3600)  # 5 seconds in hours
        state.session_energy_kwh += energy_kwh
        state.session_cost_cny += energy_kwh * state.current_price
        
        # Baseline cost (assume always running at average price 0.45)
        state.baseline_cost_cny += energy_kwh * 0.45
        
        # Calculate savings
        if state.baseline_cost_cny > 0:
            state.savings_percent = (1 - state.session_cost_cny / state.baseline_cost_cny) * 100
    else:
        # Temperature drifts down
        state.outlet_temp -= 0.1
        state.inlet_temp -= 0.1
        
        # Tank discharges slowly
        if state.tank_soc > 20:
            state.tank_soc -= 0.05
            state.tank_temp -= 0.02
    
    # Record history every minute
    if int(time.time()) % 60 == 0:
        state.cost_history.append({
            "time": get_iso_time(),
            "cost": round(state.session_cost_cny, 2)
        })
        state.savings_history.append({
            "time": get_iso_time(),
            "percent": round(state.savings_percent, 1)
        })

def on_connect(client, userdata, flags, rc):
    print(f"Connected to MQTT broker with result code {rc}")
    client.subscribe(f"otn/home/{DEVICE_ID}/L1/command")
    client.subscribe(f"otn/home/ts_001/L2/command")
    client.subscribe("otn/grid/price/L4/telemetry")

def on_message(client, userdata, msg):
    """Handle incoming commands"""
    try:
        payload = json.loads(msg.payload.decode())
        
        # Handle price updates
        if "price" in msg.topic:
            if "payload" in payload and "price" in payload.get("payload", {}):
                state.current_price = payload["payload"]["price"].get("current_cny_per_kwh", state.current_price)
                print(f"Updated price: {state.current_price} CNY/kWh")
            return
        
        print(f"Received command: {json.dumps(payload, indent=2)}")
        
        if payload.get('layer') == 'L1':
            cmd = payload.get('payload', {}).get('command')
            params = payload.get('payload', {}).get('params', {})
            
            if cmd == 'set_parameters':
                if 'target_temp_c' in params:
                    state.target_temp = params['target_temp_c']
                    print(f"Set target temperature to {state.target_temp}°C")
                if 'mode' in params:
                    state.mode = params['mode']
                    print(f"Set mode to {state.mode}")
            
            elif cmd == 'start':
                state.status = "running"
                print("Heat pump started")
            
            elif cmd == 'stop':
                state.status = "stopped"
                print("Heat pump stopped")
                
    except Exception as e:
        print(f"Error processing message: {e}")

def main():
    client = mqtt.Client(client_id=f"sim_{DEVICE_ID}")
    client.on_connect = on_connect
    client.on_message = on_message
    
    print(f"Connecting to {MQTT_BROKER}:{MQTT_PORT}")
    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    client.loop_start()
    
    print(f"Starting ThermalLink simulation (speed: {SIM_SPEED}x)")
    print("Features: Real-time cost calculation, savings tracking")
    
    while True:
        simulate_step()
        
        # Publish telemetry
        telemetry = create_telemetry()
        topic = f"otn/home/{DEVICE_ID}/L1/telemetry"
        client.publish(topic, json.dumps(telemetry))
        
        # Publish storage telemetry
        storage_telemetry = create_storage_telemetry()
        storage_topic = "otn/home/ts_001/L2/telemetry"
        client.publish(storage_topic, json.dumps(storage_telemetry))
        
        # Publish cost summary for dashboard
        cost_summary = create_cost_summary()
        cost_topic = "otn/home/simulator/L4/telemetry"
        client.publish(cost_topic, json.dumps(cost_summary))
        
        # Print status
        print(f"[{get_iso_time()}] Power: {state.power_kw}kW | COP: {state.cop:.1f} | "
              f"Price: {state.current_price} CNY/kWh | Cost: {state.session_cost_cny:.2f} CNY | "
              f"Savings: {state.savings_percent:.1f}%")
        
        time.sleep(5)

if __name__ == "__main__":
    main()
