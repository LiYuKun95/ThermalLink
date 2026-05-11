# Quick Start Guide

This guide helps you run the OpenThermalNet simulator to see OTP in action.

---

## Prerequisites

- Docker and Docker Compose installed
- Git installed
- Terminal/Command line access

---

## Quick Start

```bash
# Clone the repository
git clone https://github.com/OpenThermalNet/OpenThermalNet.git
cd OpenThermalNet

# Start the simulation environment
docker compose up -d

# Check running containers
docker compose ps
```

Expected output:
```
NAME                 STATUS    PORTS
otn-mosquitto        running   1883/tcp, 9001/tcp
otn-heatpump-sim     running
otn-price-sim        running
otn-dashboard        running   0.0.0.0:8080->80/tcp
```

---

## Access the Dashboard

Open your browser and navigate to:

```
http://localhost:8080
```

You should see:
- Real-time heat pump telemetry
- Simulated electricity prices
- Thermal storage status
- Control buttons

---

## Test the Protocol

### Subscribe to Telemetry

```bash
# Subscribe to all L1 telemetry messages
docker exec -it otn-mosquitto mosquitto_sub -h localhost -t "otn/+/L1/telemetry" -v

# Expected output:
# otn/home/hp_001/L1/telemetry {"otp_version":"0.1","layer":"L1",...}
```

### Send a Control Command

```bash
# Set target temperature to 50°C
docker exec -it otn-mosquitto mosquitto_pub -h localhost \
  -t "otn/home/hp_001/L1/command" \
  -m '{
    "otp_version": "0.1",
    "layer": "L1",
    "msg_type": "command",
    "payload": {
      "command": "set_parameters",
      "params": {
        "target_temp_c": 50
      }
    }
  }'
```

### Subscribe to Price Data

```bash
# Subscribe to electricity price updates
docker exec -it otn-mosquitto mosquitto_sub -h localhost -t "otn/grid/price/L4/telemetry" -v
```

---

## Understanding the Simulation

### Simulated Devices

| Device | MQTT Topic | Description |
|--------|------------|-------------|
| Heat Pump | `otn/home/hp_001/...` | Air-source heat pump |
| Thermal Storage | `otn/home/ts_001/...` | 200L water tank |
| Price Feed | `otn/grid/price/...` | Dynamic electricity pricing |

### Simulation Speed

The simulation runs at 60x real-time by default:
- 1 second real = 1 minute simulated
- Full day cycle in 24 minutes

Change speed with:
```bash
docker compose down
SIMULATION_SPEED=120 docker compose up -d  # 120x speed
```

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Docker Compose                            │
│                                                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  Mosquitto  │  │  Simulator  │  │  Dashboard  │         │
│  │   (MQTT)    │◄─┤  (Devices)  │──►│   (Web)     │         │
│  │   :1883     │  │             │  │    :8080    │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
│         ▲                                                   │
│         │ OTP Messages                                      │
│         ▼                                                   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              Your Application                        │   │
│  │  (Subscribe to topics, send commands, build logic)   │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## Next Steps

1. **Explore the Protocol** — Read [OTP v0.1 Specification](../protocol/otp-v0.1.md)
2. **Build Your Own Simulator** — Use the simulator as a template
3. **Integrate with Real Devices** — See [Compatibility Guide](COMPATIBILITY.md)
4. **Join the Community** — Participate in GitHub Discussions

---

## Troubleshooting

### Container won't start

```bash
# Check logs
docker compose logs mosquitto
docker compose logs simulator-heatpump

# Restart
docker compose restart
```

### Can't connect to MQTT

```bash
# Verify Mosquitto is running
docker compose ps mosquitto

# Test connection
docker exec -it otn-mosquitto mosquitto_sub -h localhost -t "#" -v
```

### Dashboard not loading

```bash
# Check dashboard logs
docker compose logs dashboard

# Rebuild dashboard
docker compose up -d --build dashboard
```

---

## Clean Up

```bash
# Stop all containers
docker compose down

# Remove volumes
docker compose down -v

# Remove images
docker compose down --rmi all
```

---

**Document Version**: v1.0
