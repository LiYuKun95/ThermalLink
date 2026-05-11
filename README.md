# ThermalLink

**Open Thermal Protocol — A Unified Abstraction Layer for Energy Devices**

[![Status](https://img.shields.io/badge/Status-Research%2FArchitecture%20Phase-yellow.svg)]()
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Protocol](https://img.shields.io/badge/Protocol-OTP%20v0.1--draft-orange.svg)](protocol/otp-v0.1.md)

> **Making thermal energy as intelligently dispatchable, shareable, and optimizable as data.**

[English](README.md) | [中文](docs/zh/README.md)

---

## Project Status

**Current Phase: Research & Architecture Design**

| Component | Status | Notes |
|-----------|--------|-------|
| Protocol Spec (OTP v0.1) | Draft | 4-layer architecture defined |
| Architecture Design | Complete | 6 core modules designed |
| Reference Implementation | In Progress | Simulator available |
| Production Ready | No | Research phase only |

This is **not** a production-ready system. We are defining the protocol and architecture before implementation.

---

## What is ThermalLink?

ThermalLink defines **OTP (Open Thermal Protocol)** — a unified abstraction layer that enables interoperability between:

- Heat pumps (air-source, ground-source, water-source)
- Thermal storage (water tanks, PCM, underground)
- Batteries and EV chargers (V2G/V2H)
- Solar thermal and PV systems
- Building terminals (underfloor heating, fan coils, DHW)
- Grid interfaces (real-time pricing, demand response)

**Think of OTP as:**
- **MQTT for thermal energy** — unified messaging for heat flow
- **Matter for energy devices** — interoperability across vendors
- **Modbus for the modern era** — but with AI-native scheduling

### Key Differentiator

We are **not** building another smart thermostat or energy management product.

We are **defining an open protocol** that any vendor can implement, any researcher can extend, and any building can adopt — similar to how MQTT became the de facto standard for IoT messaging.

---

## Architecture Principles

| Principle | Description |
|-----------|-------------|
| **Edge First** | Core scheduling runs locally; cloud is optional |
| **Offline Capable** | System continues to operate without internet |
| **Open Interoperability** | Compatible with Modbus, BACnet, KNX, Matter, MQTT |
| **Safety Before Optimization** | Safety Guard is independent of AI |
| **Human Override** | Users can always take manual control |
| **Protocol Over Product** | Define the standard, not the implementation |

See [Architecture Principles](docs/en/ARCHITECTURE_PRINCIPLES.md) for details.

---

## Protocol Overview (OTP v0.1)

OTP uses a **4-layer architecture**:

```
┌─────────────────────────────────────────────────────────┐
│  L4: Grid Interface Layer                                │
│      Real-time pricing | Demand response | Grid status   │
├─────────────────────────────────────────────────────────┤
│  L3: Dispatch Layer                                      │
│      AI scheduling commands | Optimization strategies    │
├─────────────────────────────────────────────────────────┤
│  L2: Thermal Flow Layer                                  │
│      Heat flow tracking | Storage SOC | Temperature      │
├─────────────────────────────────────────────────────────┤
│  L1: Device Abstraction Layer                            │
│      Unified device description | Status | Power | COP   │
└─────────────────────────────────────────────────────────┘
```

**Example — Heat Pump Telemetry (L1):**

```json
{
  "otp_version": "0.1",
  "layer": "L1",
  "msg_type": "telemetry",
  "payload": {
    "device_id": "hp_001",
    "device_type": "air_source_heat_pump",
    "status": "running",
    "conversion_metrics": {
      "electrical_input_kw": 2.8,
      "thermal_output_kw": 9.5,
      "cop": 3.4,
      "efficiency_percent": 95.2
    },
    "temperatures": {
      "outlet_c": 45.2,
      "inlet_c": 38.1,
      "ambient_c": 8.5
    }
  }
}
```

See [protocol/otp-v0.1.md](protocol/otp-v0.1.md) for the full specification.

---

## Safety Guard

**Safety Guard is an independent logic layer with priority above all AI scheduling.**

| Protection | Trigger | Action | Response |
|------------|---------|--------|----------|
| Over-temperature | Outlet > 70°C | Cut heat pump power | <100ms |
| Freeze protection | Ambient < 3°C | Start electric heater | <500ms |
| Over-pressure | Pressure > 3 bar | Close valves + alarm | <100ms |
| Over-current | Current > 120% rated | Cut load | <50ms |
| Communication timeout | Main controller offline > 60s | Enter safe mode | <1s |

See [Safety Guard](docs/en/SAFETY_GUARD.md) for details.

---

## Compatibility with Existing Standards

OTP is designed as a **unified abstraction layer**, not a replacement for existing protocols:

| Protocol | Relationship | Integration Method |
|----------|--------------|-------------------|
| **Modbus RTU/TCP** | Compatible | Modbus-to-OTP gateway |
| **BACnet** | Compatible | BACnet-to-OTP adapter |
| **KNX** | Compatible | KNX-to-OTP bridge |
| **Matter** | Complementary | Shared device model |
| **MQTT** | Transport layer | OTP messages over MQTT |

See [Compatibility Guide](docs/en/COMPATIBILITY.md) for integration details.

---

## Scope and Non-Goals

### Current Scope (Phase 1)

- Building-level thermal energy scheduling
- Heat pumps, water heaters, thermal storage
- Dynamic electricity pricing integration
- Basic AI-assisted optimization

### Non-Goals (What we don't do)

| Not in Scope | Why |
|--------------|-----|
| Power generation control | Focus on demand side |
| Electricity trading | Regulatory complexity |
| Grid-level dispatch | Focus on building/community scale |

See [Non-Goals](docs/en/NON_GOALS.md) for the complete list.

---

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Git

### Run the Simulator

```bash
# Clone the repository
git clone https://github.com/yourusername/ThermalLink.git
cd ThermalLink

# Start the simulation environment
docker compose up -d

# View the dashboard
open http://localhost:8080
```

### Use the CLI Tool

```bash
# Send a control command
python tools/otp-cli.py command --device hp_001 --set-target 50

# Subscribe to telemetry
python tools/otp-cli.py subscribe --topic "otn/home/+/L1/telemetry"

# Check device status
python tools/otp-cli.py status --device hp_001
```

See [Quick Start](docs/en/QUICKSTART.md) for detailed instructions.

---

## Documentation

| Document | Description |
|----------|-------------|
| [OTP v0.1 Specification](protocol/otp-v0.1.md) | Protocol specification |
| [Architecture Principles](docs/en/ARCHITECTURE_PRINCIPLES.md) | Design principles |
| [Safety Guard](docs/en/SAFETY_GUARD.md) | Safety logic layer |
| [System Architecture](docs/en/SYSTEM_ARCHITECTURE.md) | Technical architecture |
| [Energy OS Modules](docs/en/ENERGY_OS.md) | AI dispatch modules |
| [Compatibility Guide](docs/en/COMPATIBILITY.md) | Integration with existing protocols |
| [Non-Goals](docs/en/NON_GOALS.md) | Scope boundaries |
| [Roadmap](ROADMAP.md) | Development timeline |

---

## Contributing

We welcome contributions in the following areas:

- **Protocol Review** — Review and improve the OTP specification
- **Compatibility Adapters** — Build Modbus/BACnet/KNX gateways
- **Reference Implementation** — Contribute to edge controller firmware
- **Documentation** — Improve docs and translations

See [GOVERNANCE.md](GOVERNANCE.md) for contribution guidelines.

---

## License

Apache License 2.0 — Commercial-friendly, patent-protected, ecosystem-ready.

---

## Community

- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: Technical discussions

---

> **ThermalLink — Defining the next generation of energy interoperability.**
