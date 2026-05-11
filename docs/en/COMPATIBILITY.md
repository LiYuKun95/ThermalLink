# Compatibility Guide

> How OTP integrates with existing protocols and systems

---

## Philosophy

OTP is designed as a **unified abstraction layer**, not a replacement for existing protocols.

**Key Insight:** The energy industry has billions of dollars invested in Modbus, BACnet, and KNX infrastructure. Asking them to "rip and replace" is unrealistic. OTP's value is in **unifying** these disparate systems, not replacing them.

---

## Protocol Compatibility Matrix

| Protocol | Status | Integration Method | Complexity |
|----------|--------|-------------------|------------|
| **Modbus RTU** | Supported | Modbus-to-OTP gateway | Medium |
| **Modbus TCP** | Supported | Modbus-to-OTP gateway | Low |
| **BACnet/IP** | Supported | BACnet-to-OTP adapter | Medium |
| **BACnet MS/TP** | Supported | BACnet-to-OTP adapter | Medium |
| **KNX** | Supported | KNX-to-OTP bridge | Medium |
| **Matter** | Complementary | Shared device model | Low |
| **MQTT** | Native | OTP over MQTT | None |
| **OPC-UA** | Supported | OPC-UA-to-OTP translator | Medium |
| **Echonet Lite** | Planned | Echonet-to-OTP adapter | Medium |
| **OCPP** | Complementary | Separate protocol | N/A |

---

## Modbus Integration

### Overview

Modbus is the most common protocol for industrial heat pumps and HVAC systems.

### Integration Architecture

```
┌─────────────┐    Modbus RTU     ┌──────────────┐    OTP/MQTT    ┌──────────────┐
│  Heat Pump  │ ────────────────→ │  Modbus-to-  │ ─────────────→ │    Edge      │
│  (Modbus)   │    RS485          │  OTP Gateway │                │  Controller  │
└─────────────┘                   └──────────────┘                └──────────────┘
```

### Modbus Register Mapping

| Modbus Register | OTP Field | Example |
|-----------------|-----------|---------|
| Holding Register 40001 | `status` | 1=running, 0=stopped |
| Holding Register 40002 | `mode` | 1=heating, 2=cooling |
| Holding Register 40003 | `target_temp_c` | 45 |
| Input Register 30001 | `temperatures.outlet_c` | 45.2 (÷10) |
| Input Register 30002 | `temperatures.inlet_c` | 38.1 (÷10) |
| Input Register 30003 | `temperatures.ambient_c` | 8.5 (÷10) |
| Input Register 30004 | `power.electrical_kw` | 2.8 (÷100) |

### Example Gateway Configuration

```yaml
# modbus-gateway.yaml
device_id: hp_001
modbus:
  type: rtu
  port: /dev/ttyUSB0
  baudrate: 9600
  parity: none
  slave_id: 1

mapping:
  - modbus_register: 40001
    otp_field: status
    type: enum
    values: {0: "stopped", 1: "running"}
    
  - modbus_register: 30001
    otp_field: temperatures.outlet_c
    type: int16
    scale: 0.1
    
  - modbus_register: 30004
    otp_field: power.electrical_kw
    type: uint16
    scale: 0.01

mqtt:
  broker: mqtt://localhost:1883
  topic_prefix: otn/home/hp_001
```

---

## BACnet Integration

### Overview

BACnet is the standard protocol for building automation systems (BAS).

### Integration Architecture

```
┌─────────────┐    BACnet/IP     ┌──────────────┐    OTP/MQTT    ┌──────────────┐
│  BAS System │ ───────────────→ │  BACnet-to-  │ ─────────────→ │    Edge      │
│             │    UDP 47808     │  OTP Adapter │                │  Controller  │
└─────────────┘                   └──────────────┘                └──────────────┘
```

### BACnet Object Mapping

| BACnet Object | OTP Equivalent |
|---------------|----------------|
| Analog Input (AI) | `telemetry` sensor values |
| Analog Output (AO) | `command` setpoints |
| Analog Value (AV) | Configuration parameters |
| Binary Input (BI) | `telemetry` status flags |
| Binary Output (BO) | `command` on/off |
| Multi-state Input | `telemetry` mode/status |
| Multi-state Output | `command` mode selection |

### Example BACnet-to-OTP Mapping

```yaml
# bacnet-adapter.yaml
device_id: bacnet_controller_001
bacnet:
  device_id: 1234
  port: 47808
  
objects:
  - bacnet_type: analog_input
    instance: 1
    name: "Supply Air Temp"
    otp_field: temperatures.outlet_c
    
  - bacnet_type: analog_output
    instance: 1
    name: "Setpoint"
    otp_field: target_temp_c
    
  - bacnet_type: multi_state_output
    instance: 1
    name: "Mode"
    otp_field: mode
    states: ["off", "heating", "cooling"]
```

---

## KNX Integration

### Overview

KNX is common in European building automation, especially for residential.

### Integration Architecture

```
┌─────────────┐    KNX/TP        ┌──────────────┐    OTP/MQTT    ┌──────────────┐
│  KNX Device │ ───────────────→ │   KNX-to-OTP │ ─────────────→ │    Edge      │
│             │    Twisted Pair  │    Bridge    │                │  Controller  │
└─────────────┘                   └──────────────┘                └──────────────┘
```

### KNX Group Address Mapping

| KNX Group Address | DPT | OTP Field |
|-------------------|-----|-----------|
| 1/1/1 | DPT 1.001 (Switch) | `status` |
| 1/2/1 | DPT 5.001 (Percentage) | `power_level_percent` |
| 1/3/1 | DPT 9.001 (Temperature) | `temperatures.outlet_c` |
| 1/3/2 | DPT 9.001 (Temperature) | `temperatures.ambient_c` |
| 1/4/1 | DPT 9.001 (Temperature) | `target_temp_c` |

---

## Matter Integration

### Relationship

Matter and OTP are **complementary**, not competing:

| Aspect | Matter | OTP |
|--------|--------|-----|
| Focus | Smart home devices | Energy devices |
| Device Types | Lights, locks, sensors | Heat pumps, storage, EV |
| Energy Features | Basic | Advanced |
| Scheduling | Simple | AI-optimized |
| Grid Integration | None | Native |

### Integration Strategy

1. **Shared Device Model** — OTP can reference Matter device IDs
2. **Bridged Devices** — Matter devices can be exposed via OTP
3. **Separate Controllers** — Matter controller + OTP controller can coexist

```
┌─────────────────────────────────────────────────────────┐
│                    Home Network                          │
│                                                         │
│  ┌─────────────┐           ┌─────────────┐             │
│  │   Matter    │           │    OTP      │             │
│  │ Controller  │           │ Controller  │             │
│  └──────┬──────┘           └──────┬──────┘             │
│         │                         │                     │
│         │    Matter Protocol      │    OTP Protocol    │
│         │                         │                     │
│  ┌──────▼──────┐           ┌──────▼──────┐             │
│  │ Smart Light │           │  Heat Pump  │             │
│  │   (Matter)  │           │   (OTP)     │             │
│  └─────────────┘           └─────────────┘             │
└─────────────────────────────────────────────────────────┘
```

---

## Home Assistant Integration

### Integration Component

OTP provides a Home Assistant integration component:

```yaml
# configuration.yaml
otp:
  broker: mqtt://localhost:1883
  domain: home_001
  
  devices:
    - device_id: hp_001
      name: "Living Room Heat Pump"
      
    - device_id: ts_001
      name: "Hot Water Tank"
```

### Entity Mapping

| OTP Device | Home Assistant Entity |
|------------|----------------------|
| `status` | `sensor.heat_pump_status` |
| `temperatures.outlet_c` | `sensor.heat_pump_outlet_temp` |
| `target_temp_c` | `number.heat_pump_target_temp` |
| `mode` | `select.heat_pump_mode` |
| `power.electrical_kw` | `sensor.heat_pump_power` |

---

## OPC-UA Integration

### Overview

OPC-UA is common in industrial settings and large commercial buildings.

### Integration Architecture

```
┌─────────────┐    OPC-UA        ┌──────────────┐    OTP/MQTT    ┌──────────────┐
│  SCADA/DCS  │ ───────────────→ │  OPC-UA-to-  │ ─────────────→ │    Edge      │
│   System    │    TCP 4840      │ OTP Translator│               │  Controller  │
└─────────────┘                   └──────────────┘                └──────────────┘
```

### OPC-UA Node Mapping

| OPC-UA Node | OTP Field |
|-------------|-----------|
| `ns=2;s=HeatPump.Status` | `status` |
| `ns=2;s=HeatPump.Mode` | `mode` |
| `ns=2;s=HeatPump.Temperature.Outlet` | `temperatures.outlet_c` |
| `ns=2;s=HeatPump.Power.Electrical` | `power.electrical_kw` |

---

## Gateway Implementation Guidelines

### Minimum Requirements

| Requirement | Specification |
|-------------|---------------|
| Latency | <500ms for telemetry |
| Reliability | 99.9% uptime |
| Buffering | 1000 messages minimum |
| Security | TLS 1.3 for cloud, local encryption optional |

### Recommended Hardware

| Scale | Hardware |
|-------|----------|
| Home | Raspberry Pi 4 / ESP32 |
| Commercial | Industrial PC (IPC) |
| Industrial | Dedicated gateway appliance |

### Data Flow

```
Legacy Device → Protocol Adapter → OTP Translator → MQTT Broker → Edge Controller
     │                │                  │               │              │
     └────────────────┴──────────────────┴───────────────┴──────────────┘
                              Buffer & Retry on Failure
```

---

## Migration Strategy

### Phase 1: Coexistence

- Deploy OTP gateway alongside existing system
- OTP reads from legacy devices (read-only)
- No changes to existing control logic

### Phase 2: Parallel Control

- OTP can send commands to legacy devices
- Existing system remains primary
- OTP provides optimization suggestions

### Phase 3: Primary Control

- OTP becomes primary control system
- Legacy system as backup
- Gradual transition per device

### Phase 4: Legacy Retirement

- Legacy system retired
- Full OTP control
- Devices upgraded to native OTP (optional)

---

## Testing & Certification

### Compatibility Test Suite

| Test | Description |
|------|-------------|
| Protocol Compliance | Verify message format |
| Latency Test | Measure response times |
| Stress Test | High message volume |
| Failover Test | Gateway failure scenarios |
| Security Test | Encryption and authentication |

### Certification Levels

| Level | Requirements |
|-------|--------------|
| Basic | Message format compliance |
| Standard | + Latency requirements |
| Advanced | + Security requirements |
| Certified | + Full test suite passed |

---

**Document Version**: v1.0  
**Last Updated**: 2025-05-09
