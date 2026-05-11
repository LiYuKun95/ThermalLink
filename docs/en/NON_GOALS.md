# Non-Goals

> What OpenThermalNet explicitly does NOT aim to do

---

## Why Non-Goals Matter

Defining non-goals is as important as defining goals. Without clear boundaries, projects tend to:
- Expand indefinitely
- Lose focus
- Fail to deliver anything concrete
- Confuse potential adopters

This document defines what OpenThermalNet is **not** trying to accomplish.

---

## Non-Goals Summary

| Non-Goal | Why | Alternative |
|----------|-----|-------------|
| Power generation control | Focus on demand side | Integrate with SCADA systems |
| Electricity trading | Regulatory complexity | Provide price signals only |
| Grid-level dispatch | Different scale | Focus on building/community |
| National energy management | Out of scope | Provide data to grid operators |
| Replacing existing protocols | Impractical | Unify through abstraction |
| Consumer product | Different mission | Enable others to build products |
| Real-time industrial control | Safety requirements | Focus on building automation |
| HVAC design tool | Different expertise | Use existing tools |

---

## Detailed Non-Goals

### 1. Power Generation Control

**We do NOT control:**
- Power plants
- Solar farms
- Wind turbines
- Grid-scale batteries

**Why:**
- Generation control requires different expertise
- Regulatory requirements are different
- Safety standards are more stringent
- Grid operators have specialized systems

**What we DO:**
- Consume price signals from generation
- Respond to grid demand response signals
- Provide load flexibility data

---

### 2. Electricity Trading

**We do NOT provide:**
- Energy trading platform
- P2P electricity marketplace
- Carbon credit trading
- Financial settlement

**Why:**
- Regulatory complexity varies by jurisdiction
- Financial systems require different expertise
- Liability concerns

**What we DO:**
- Provide consumption/production data
- Respond to price signals
- Enable demand response participation

---

### 3. Grid-Level Dispatch

**We do NOT do:**
- Transmission grid optimization
- Regional load balancing
- Frequency regulation
- Voltage control

**Why:**
- Grid operators have specialized systems
- Different time scales (seconds vs minutes)
- Regulatory requirements
- Liability concerns

**What we DO:**
- Building-level optimization
- Community-level coordination
- Demand response at building scale

---

### 4. National Energy Management

**We do NOT target:**
- National grid operators
- Government energy agencies
- Utility-scale systems

**Why:**
- Different scale and requirements
- Existing specialized solutions
- Our focus is on end-users

**What we DO:**
- Building-level systems
- Community/district scale
- Integration with grid signals

---

### 5. Replacing Existing Protocols

**We do NOT aim to:**
- Replace Modbus
- Replace BACnet
- Replace KNX
- Replace Matter
- Replace OPC-UA

**Why:**
- Billions invested in existing infrastructure
- Certified equipment cannot be changed
- Industry expertise exists in current protocols
- Migration cost is prohibitive

**What we DO:**
- Provide unified abstraction layer
- Build gateways to existing protocols
- Enable interoperability between systems

---

### 6. Consumer Product

**We do NOT build:**
- Smart thermostat
- Energy monitor
- Mobile app for end users
- Cloud service for consumers

**Why:**
- Our mission is protocol, not product
- Products require different resources
- We want ecosystem, not monopoly

**What we DO:**
- Define open protocol
- Provide reference implementation
- Enable others to build products

---

### 7. Real-Time Industrial Control

**We do NOT target:**
- Factory automation
- Process control (milliseconds)
- Safety-critical industrial systems
- IEC 61508 SIL-rated systems

**Why:**
- Different safety requirements
- Different latency requirements
- Specialized expertise needed

**What we DO:**
- Building automation (seconds)
- HVAC control
- Thermal energy management

---

### 8. HVAC Design Tool

**We do NOT provide:**
- Heat load calculation
- Equipment sizing
- Duct design
- Piping design

**Why:**
- Existing tools (HAP, Carrier, Trane)
- Different expertise required
- Not our core mission

**What we DO:**
- Control designed systems
- Optimize operation
- Provide performance data

---

## Scope Boundaries

### Time Scale

| Scale | In Scope? |
|-------|-----------|
| Milliseconds | No (industrial control) |
| Seconds | Yes (device control) |
| Minutes | Yes (scheduling) |
| Hours | Yes (optimization) |
| Days | Yes (planning) |
| Seasons | Partial (seasonal storage) |

### Geographic Scale

| Scale | In Scope? |
|-------|-----------|
| Device | Yes |
| Room | Yes |
| Building | Yes (primary focus) |
| Campus/District | Yes |
| City | Partial (future) |
| Region/Country | No |

### Power Scale

| Scale | In Scope? |
|-------|-----------|
| <1 kW | Yes (sensors) |
| 1-10 kW | Yes (residential) |
| 10-100 kW | Yes (commercial) |
| 100 kW - 1 MW | Yes (district) |
| >1 MW | No (utility scale) |

---

## What We Leave to Others

| Area | Who Should Do It |
|------|------------------|
| Hardware manufacturing | HVAC vendors |
| Consumer apps | App developers |
| Cloud hosting | Cloud providers |
| Installation | HVAC contractors |
| Certification | Standards bodies |
| Regulatory compliance | System integrators |
| Financing | Energy service companies |

---

## Future Scope Expansion

These non-goals may be reconsidered in future versions:

| Potential Future Scope | Version | Condition |
|-----------------------|---------|-----------|
| City-scale coordination | v2.0 | If community adoption succeeds |
| V2G integration | v1.5 | If EV adoption justifies |
| Industrial waste heat | v1.5 | If demand exists |
| Carbon tracking | v1.0 | Already partially in scope |

---

## Decision Checklist

Before adding a new feature, ask:

1. **Is it building-level?** — If no, probably out of scope
2. **Is it thermal energy?** — If no, probably out of scope
3. **Is it a protocol concern?** — If no, probably out of scope
4. **Does it help interoperability?** — If no, probably out of scope
5. **Can others implement it?** — If no, probably out of scope

If more than one answer is "no", the feature is likely a non-goal.

---

**Document Version**: v1.0  
**Last Updated**: 2025-05-09
