# Architecture Principles

> The foundational design principles that guide all decisions in OpenThermalNet.

---

## Core Principles

### 1. Edge First

**Core scheduling runs locally. Cloud is optional.**

| Aspect | Edge | Cloud |
|--------|------|-------|
| Real-time control | Required | Not used |
| Basic scheduling | Required | Optional enhancement |
| Safety decisions | Required | Never |
| AI predictions | Optional | Optional |
| Multi-site coordination | N/A | Optional |

**Rationale:**
- Network latency is unacceptable for safety-critical decisions
- Internet connectivity cannot be guaranteed
- Local control provides better privacy
- Reduces cloud dependency and costs

**Implementation:**
- All control loops run on edge controller
- Cloud provides optimization hints, not commands
- Edge can reject cloud suggestions
- Graceful degradation when offline

---

### 2. Offline Capable

**The system must continue to operate without internet connectivity.**

| Scenario | Behavior |
|----------|----------|
| Cloud offline | Local scheduling continues |
| Internet down | All local functions work |
| Grid API unavailable | Use cached/default pricing |
| Weather API down | Use local weather station or defaults |

**Minimum Offline Capability:**
- Maintain comfort temperature
- Basic scheduling (time-based)
- Safety monitoring
- Manual override

**What Requires Internet:**
- Advanced AI predictions
- Multi-site coordination
- Real-time grid pricing
- Remote monitoring

---

### 3. Open Interoperability

**OTP is a unified abstraction layer, not a replacement for existing protocols.**

```
┌─────────────────────────────────────────────────────────┐
│                    OTP Layer                             │
│         (Unified Device Abstraction)                     │
├─────────────────────────────────────────────────────────┤
│  Modbus │ BACnet │ KNX │ Matter │ MQTT │ OPC-UA │ ...   │
│         │        │     │        │      │        │       │
│         │    Existing Protocols    │      │        │    │
└─────────────────────────────────────────────────────────┘
```

**Integration Strategy:**
- **Modbus RTU/TCP** → Modbus-to-OTP gateway
- **BACnet** → BACnet-to-OTP adapter
- **KNX** → KNX-to-OTP bridge
- **Matter** → Shared device model, complementary
- **MQTT** → OTP messages transported over MQTT
- **OPC-UA** → OPC-UA-to-OTP translator

**Why Not Replace:**
- Existing investments in Modbus/BACnet infrastructure
- Certified equipment cannot be changed
- Industry expertise in existing protocols
- Gradual migration is more practical

---

### 4. Safety Before Optimization

**Safety decisions are made by independent hardware, not software.**

```
┌─────────────────────────────────────────────────────────┐
│                 Safety Controller                        │
│              (Independent Hardware MCU)                  │
│                                                         │
│  - Independent sensors (temp, pressure, current)        │
│  - Hardware-level protection (<100ms response)          │
│  - Can veto any AI decision                             │
│  - Works even if main controller crashes                │
│  - Works even if network is down                        │
└─────────────────────────────────────────────────────────┘
                          │
                          │ Can override
                          ▼
┌─────────────────────────────────────────────────────────┐
│                  Main Controller                         │
│              (Energy OS / Edge Controller)              │
│                                                         │
│  - AI scheduling                                        │
│  - Optimization                                         │
│  - Network communication                                │
└─────────────────────────────────────────────────────────┘
```

**Safety Hierarchy:**
1. Hardware safety controller (highest priority)
2. Local safety rules in edge controller
3. Cloud safety recommendations (lowest priority)

**What AI Cannot Override:**
- Temperature limits
- Pressure limits
- Current limits
- Emergency shutdown

---

### 5. Human Override

**Users can always take manual control of their system.**

| Override Type | Mechanism |
|---------------|-----------|
| Physical override | Hardware switch/bypass |
| Local UI override | Touch panel on edge controller |
| Mobile app override | Direct connection to edge |
| Voice command | Local voice processing |

**Override Behavior:**
- Override immediately takes effect
- AI is notified of override
- Override can be time-limited or permanent
- All overrides are logged

**Why This Matters:**
- User trust requires control
- Emergency situations need immediate response
- Some users prefer manual control
- Debugging requires manual testing

---

### 6. Protocol Over Product

**We define the standard, not the implementation.**

| We Define | We Don't Define |
|-----------|-----------------|
| Message formats | Hardware choices |
| State machines | UI/UX design |
| Communication patterns | Business model |
| Minimum requirements | Pricing |
| Compatibility requirements | Vendor relationships |

**Reference Implementation:**
- We provide a reference implementation
- It demonstrates the protocol
- It is not the only implementation
- Others can build better implementations

**Ecosystem Approach:**
- Multiple vendors can implement OTP
- Users can choose their preferred vendor
- Competition improves quality
- Open standard prevents lock-in

---

## Secondary Principles

### 7. Latency Requirements

| Operation | Maximum Latency |
|-----------|-----------------|
| Safety shutdown | <100ms |
| Temperature control | <1s |
| Device status update | <5s |
| Schedule change | <30s |
| AI optimization | <1min |

### 8. Data Locality

| Data Type | Storage Location |
|-----------|------------------|
| Real-time telemetry | Edge |
| Historical data (7 days) | Edge |
| Historical data (>7 days) | Cloud (optional) |
| User preferences | Edge |
| AI models | Edge + Cloud |

### 9. Security by Design

| Layer | Security Measure |
|-------|------------------|
| Physical | Tamper detection, secure boot |
| Network | TLS 1.3, mTLS |
| Application | JWT, RBAC |
| Data | Encryption at rest |

### 10. Graceful Degradation

| Failure Mode | Degraded Behavior |
|--------------|-------------------|
| Cloud offline | Local scheduling only |
| AI model failure | Rule-based fallback |
| Sensor failure | Use redundant sensors or safe defaults |
| Communication failure | Local autonomous operation |
| Partial device failure | Continue with available devices |

---

## Decision Framework

When making architectural decisions, ask:

1. **Edge First?** — Does this require cloud, or can it run locally?
2. **Offline Capable?** — Will this work without internet?
3. **Open Interoperable?** — Does this work with existing protocols?
4. **Safe?** — Is safety compromised? Can safety controller override?
5. **User Controllable?** — Can the user override this decision?
6. **Protocol or Product?** — Are we defining a standard or building a product?

If any answer is "no", reconsider the design.

---

## Anti-Patterns to Avoid

| Anti-Pattern | Why It's Bad |
|--------------|--------------|
| Cloud-required for basic operation | Single point of failure |
| AI can override safety | Dangerous |
| No manual override | User distrust |
| Proprietary extensions | Ecosystem fragmentation |
| Replacing existing protocols | Migration cost too high |
| Assuming perfect network | Unrealistic |
| Ignoring latency requirements | Safety risk |

---

## References

- [Edge Computing Best Practices](https://www.ibm.com/cloud/learn/edge-computing)
- [Safety-Critical Systems Design](https://www.ieee.org/)
- [Matter Design Principles](https://csa-iot.org/all-solutions/matter/)
- [Home Assistant Architecture](https://www.home-assistant.io/docs/architecture/)

---

**Document Version**: v1.0  
**Last Updated**: 2025-05-09
