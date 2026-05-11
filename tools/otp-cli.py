#!/usr/bin/env python3
"""
ThermalLink OTP CLI Tool
Command-line interface for sending and receiving OTP protocol messages

Usage:
    python otp-cli.py subscribe --topic "otn/home/+/L1/telemetry"
    python otp-cli.py command --device hp_001 --set-target 50
    python otp-cli.py status --device hp_001
    python otp-cli.py publish --topic "otn/home/hp_001/L1/command" --file command.json
"""

import argparse
import json
import sys
import time
import uuid
from datetime import datetime, timezone

try:
    import paho.mqtt.client as mqtt
except ImportError:
    print("Error: paho-mqtt not installed. Run: pip install paho-mqtt")
    sys.exit(1)

# Default configuration
DEFAULT_BROKER = "localhost"
DEFAULT_PORT = 1883
DEFAULT_DOMAIN = "home"

def get_iso_time():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')

def generate_message_id():
    return str(uuid.uuid4())

def create_otp_message(layer, msg_type, source_id, target_id, payload):
    """Create a valid OTP message"""
    return {
        "otp_version": "0.1",
        "timestamp": get_iso_time(),
        "message_id": generate_message_id(),
        "source_id": source_id,
        "target_id": target_id,
        "layer": layer,
        "msg_type": msg_type,
        "payload": payload
    }

class OTPClient:
    def __init__(self, broker, port, domain):
        self.broker = broker
        self.port = port
        self.domain = domain
        self.client = mqtt.Client(client_id=f"otp-cli-{generate_message_id()[:8]}")
        self.received_messages = []
        
    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            print(f"✓ Connected to {self.broker}:{self.port}")
        else:
            print(f"✗ Connection failed with code {rc}")
    
    def on_message(self, client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode())
            self.received_messages.append({
                "topic": msg.topic,
                "payload": payload,
                "timestamp": get_iso_time()
            })
            
            # Pretty print
            print(f"\n{'='*60}")
            print(f"Topic: {msg.topic}")
            print(f"Time: {get_iso_time()}")
            print("-" * 60)
            print(json.dumps(payload, indent=2, ensure_ascii=False))
            print("=" * 60)
        except Exception as e:
            print(f"Error parsing message: {e}")
    
    def connect(self):
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        try:
            self.client.connect(self.broker, self.port, 60)
            self.client.loop_start()
            time.sleep(0.5)  # Wait for connection
            return True
        except Exception as e:
            print(f"Connection error: {e}")
            return False
    
    def disconnect(self):
        self.client.loop_stop()
        self.client.disconnect()
    
    def subscribe(self, topic):
        """Subscribe to a topic"""
        self.client.subscribe(topic)
        print(f"✓ Subscribed to: {topic}")
        print("Press Ctrl+C to stop...\n")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\nStopping...")
    
    def publish(self, topic, message):
        """Publish a message"""
        self.client.publish(topic, json.dumps(message, ensure_ascii=False))
        print(f"✓ Published to: {topic}")
        print(f"Message:\n{json.dumps(message, indent=2, ensure_ascii=False)}")
    
    def send_command(self, device_id, command, params, layer="L1"):
        """Send a command to a device"""
        topic = f"otn/{self.domain}/{device_id}/{layer}/command"
        
        payload = {
            "command": command,
            "params": params
        }
        
        message = create_otp_message(
            layer=layer,
            msg_type="command",
            source_id="otp-cli",
            target_id=device_id,
            payload=payload
        )
        
        self.publish(topic, message)
        return message

def cmd_subscribe(args):
    """Subscribe to OTP messages"""
    client = OTPClient(args.broker, args.port, args.domain)
    if not client.connect():
        return
    
    topic = args.topic
    client.subscribe(topic)
    client.disconnect()

def cmd_command(args):
    """Send a command to a device"""
    client = OTPClient(args.broker, args.port, args.domain)
    if not client.connect():
        return
    
    # Build command based on arguments
    command = args.cmd
    params = {}
    
    if args.set_target:
        params["target_temp_c"] = args.set_target
    
    if args.set_mode:
        params["mode"] = args.set_mode
    
    if args.set_power:
        params["power_limit_kw"] = args.set_power
    
    if args.params:
        params.update(json.loads(args.params))
    
    client.send_command(args.device, command, params, args.layer)
    
    time.sleep(0.5)  # Wait for response
    client.disconnect()

def cmd_status(args):
    """Query device status"""
    client = OTPClient(args.broker, args.port, args.domain)
    if not client.connect():
        return
    
    # Subscribe to telemetry first
    topic = f"otn/{args.domain}/{args.device}/L1/telemetry"
    client.client.subscribe(topic)
    print(f"Waiting for status from {args.device}...")
    print("Press Ctrl+C to stop...\n")
    
    try:
        # Wait for one message
        start = time.time()
        while time.time() - start < args.timeout:
            if client.received_messages:
                break
            time.sleep(0.5)
        
        if not client.received_messages:
            print(f"No response from {args.device} within {args.timeout}s")
    except KeyboardInterrupt:
        print("\nStopped.")
    
    client.disconnect()

def cmd_publish(args):
    """Publish a raw message"""
    client = OTPClient(args.broker, args.port, args.domain)
    if not client.connect():
        return
    
    if args.file:
        with open(args.file, 'r') as f:
            message = json.load(f)
    elif args.message:
        message = json.loads(args.message)
    else:
        print("Error: Either --file or --message is required")
        return
    
    client.publish(args.topic, message)
    client.disconnect()

def cmd_template(args):
    """Generate OTP message templates"""
    templates = {
        "telemetry": {
            "otp_version": "0.1",
            "timestamp": get_iso_time(),
            "message_id": generate_message_id(),
            "source_id": "device_001",
            "target_id": "*",
            "layer": "L1",
            "msg_type": "telemetry",
            "payload": {
                "device_id": "device_001",
                "device_type": "air_source_heat_pump",
                "status": "running",
                "conversion_metrics": {
                    "electrical_input_kw": 2.8,
                    "thermal_output_kw": 9.5,
                    "cop": 3.4,
                    "efficiency_percent": 95.2
                }
            }
        },
        "command": {
            "otp_version": "0.1",
            "timestamp": get_iso_time(),
            "message_id": generate_message_id(),
            "source_id": "energy_os",
            "target_id": "device_001",
            "layer": "L1",
            "msg_type": "command",
            "payload": {
                "command": "set_parameters",
                "params": {
                    "target_temp_c": 50,
                    "mode": "heating"
                }
            }
        },
        "price": {
            "otp_version": "0.1",
            "timestamp": get_iso_time(),
            "message_id": generate_message_id(),
            "source_id": "grid_api",
            "target_id": "*",
            "layer": "L4",
            "msg_type": "telemetry",
            "payload": {
                "price": {
                    "current_cny_per_kwh": 0.55,
                    "category": "peak"
                }
            }
        }
    }
    
    if args.type in templates:
        print(json.dumps(templates[args.type], indent=2, ensure_ascii=False))
    else:
        print(f"Available templates: {', '.join(templates.keys())}")

def main():
    parser = argparse.ArgumentParser(
        description="ThermalLink OTP CLI Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Subscribe to all telemetry
  python otp-cli.py subscribe --topic "otn/home/+/L1/telemetry"
  
  # Set target temperature
  python otp-cli.py command --device hp_001 --set-target 50
  
  # Start device
  python otp-cli.py command --device hp_001 --cmd start
  
  # Check device status
  python otp-cli.py status --device hp_001
  
  # Generate message template
  python otp-cli.py template --type telemetry
"""
    )
    
    # Global options
    parser.add_argument("--broker", default=DEFAULT_BROKER, help="MQTT broker address")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="MQTT broker port")
    parser.add_argument("--domain", default=DEFAULT_DOMAIN, help="OTP domain")
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Subscribe command
    sub_subscribe = subparsers.add_parser("subscribe", help="Subscribe to OTP messages")
    sub_subscribe.add_argument("--topic", required=True, help="MQTT topic pattern")
    sub_subscribe.set_defaults(func=cmd_subscribe)
    
    # Command command
    sub_command = subparsers.add_parser("command", help="Send command to device")
    sub_command.add_argument("--device", required=True, help="Target device ID")
    sub_command.add_argument("--cmd", default="set_parameters", help="Command name")
    sub_command.add_argument("--set-target", type=float, help="Set target temperature")
    sub_command.add_argument("--set-mode", choices=["heating", "cooling", "dhw"], help="Set operating mode")
    sub_command.add_argument("--set-power", type=float, help="Set power limit (kW)")
    sub_command.add_argument("--params", help="Additional params as JSON")
    sub_command.add_argument("--layer", default="L1", help="OTP layer")
    sub_command.set_defaults(func=cmd_command)
    
    # Status command
    sub_status = subparsers.add_parser("status", help="Query device status")
    sub_status.add_argument("--device", required=True, help="Device ID")
    sub_status.add_argument("--timeout", type=int, default=10, help="Timeout in seconds")
    sub_status.set_defaults(func=cmd_status)
    
    # Publish command
    sub_publish = subparsers.add_parser("publish", help="Publish raw message")
    sub_publish.add_argument("--topic", required=True, help="MQTT topic")
    sub_publish.add_argument("--message", help="Message as JSON string")
    sub_publish.add_argument("--file", help="Message from JSON file")
    sub_publish.set_defaults(func=cmd_publish)
    
    # Template command
    sub_template = subparsers.add_parser("template", help="Generate message templates")
    sub_template.add_argument("--type", choices=["telemetry", "command", "price"], help="Template type")
    sub_template.set_defaults(func=cmd_template)
    
    args = parser.parse_args()
    
    if args.command is None:
        parser.print_help()
        return
    
    args.func(args)

if __name__ == "__main__":
    main()
