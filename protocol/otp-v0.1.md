# Open Thermal Protocol (OTP) v0.1
# 开放热力协议 — 协议草案

> **热能界的 MQTT + Matter + Modbus**
> 统一所有能源设备的通信语言

---

## 1. 协议定位

OTP 是一个开放的、标准化的能源设备通信协议，目标是：

- **统一描述** — 热泵、空调、热水器、储热、电动车、光伏、电网
- **热流可视** — 让热能的流动像数据包一样可追踪、可调度
- **AI原生** — 协议内建AI调度接口，不是事后附加
- **开放免费** — Apache 2.0 许可，任何人均可实现

### 类比理解

| 领域 | 协议 | OTP的类比 |
|-----|------|----------|
| 物联网消息 | MQTT | OTP的传输基础 |
| 智能家居互联 | Matter | OTP的设备互联目标 |
| 工业通信 | Modbus | OTP的设备控制能力 |
| **能源系统** | **OTP** | **统一热能+电能通信** |

---

## 2. 协议架构 — 4层设计

```
┌─────────────────────────────────────────────────────────┐
│                                                         │
│  L4  电网接口层 (Grid Interface Layer)                   │
│      电价 | 需求响应 | 电网状态 | 碳排放                  │
│                                                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  L3  调度层 (Dispatch Layer)                             │
│      AI调度指令 | 优化策略 | 能源优先级 | 时间窗口         │
│                                                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  L2  热流层 (Thermal Flow Layer)                         │
│      热能流动 | 温度 | 流量 | 储热SOC | 热损              │
│                                                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  L1  设备抽象层 (Device Abstraction Layer)               │
│      统一设备描述 | 状态 | 功率 | COP | 能力声明          │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### 层间关系

```
L1 设备抽象层  →  "我是什么，我什么状态"
L2 热流层      →  "热从哪来，到哪去，多少"
L3 调度层      →  "AI决定下一步做什么"
L4 电网接口层  →  "电网现在什么情况"
```

---

## 3. 通用消息格式

所有层的消息共享统一的消息信封：

```json
{
  "otp_version": "0.1",
  "timestamp": "2025-05-09T10:30:00.000Z",
  "message_id": "550e8400-e29b-41d4-a716-446655440000",
  "correlation_id": null,
  "source_id": "hp_001",
  "target_id": "energy_os",
  "layer": "L1",
  "msg_type": "telemetry",
  "ttl_seconds": 60,
  "payload": {
    // 各层具体内容
  }
}
```

### 字段定义

| 字段 | 类型 | 必需 | 说明 |
|-----|------|-----|------|
| `otp_version` | string | 是 | 协议版本号 |
| `timestamp` | string | 是 | ISO 8601 时间戳（UTC） |
| `message_id` | string | 是 | 消息唯一ID（UUID v4） |
| `correlation_id` | string | 否 | 关联ID（请求-响应配对） |
| `source_id` | string | 是 | 发送方ID |
| `target_id` | string | 是 | 接收方ID（`*`表示广播） |
| `layer` | string | 是 | 协议层：`L1`/`L2`/`L3`/`L4` |
| `msg_type` | string | 是 | 消息类型 |
| `ttl_seconds` | int | 否 | 消息生存时间（默认60s） |
| `payload` | object | 是 | 各层具体载荷 |

### 消息类型

| 类型 | 方向 | 说明 |
|-----|------|------|
| `telemetry` | 设备→系统 | 遥测数据上报 |
| `command` | 系统→设备 | 控制指令下发 |
| `response` | 设备→系统 | 指令执行结果 |
| `event` | 双向 | 事件通知 |
| `query` | 系统→设备 | 状态查询 |
| `announce` | 设备→系统 | 设备上线声明 |
| `heartbeat` | 双向 | 心跳 |

---

## 4. 第一层：设备抽象层 (L1)

### 4.1 设计目标

用统一格式描述**任何能源设备**，无论厂商、类型、通信方式。

### 4.2 设备上线声明 (announce)

设备首次接入系统时发送：

```json
{
  "otp_version": "0.1",
  "timestamp": "2025-05-09T10:00:00.000Z",
  "message_id": "...",
  "source_id": "hp_001",
  "target_id": "*",
  "layer": "L1",
  "msg_type": "announce",
  "payload": {
    "device_id": "hp_001",
    "device_type": "air_source_heat_pump",
    "manufacturer": "ExampleCorp",
    "model": "AeroHeat-5000",
    "firmware": "2.1.0",
    "capabilities": {
      "modes": ["heating", "cooling", "dhw"],
      "power_range_kw": {"min": 1.0, "max": 5.0},
      "modulation": true,
      "otp_version_supported": ["0.1"]
    },
    "sensors": ["outlet_temp", "inlet_temp", "ambient_temp", "power", "flow_rate"],
    "actuators": ["power_level", "target_temp", "mode"]
  }
}
```

### 4.3 设备遥测 (telemetry)

#### 4.3.1 热泵遥测 (Heat Pump)

```json
{
  "otp_version": "0.1",
  "timestamp": "2025-05-09T10:30:00.000Z",
  "message_id": "...",
  "source_id": "hp_001",
  "target_id": "*",
  "layer": "L1",
  "msg_type": "telemetry",
  "payload": {
    "device_id": "hp_001",
    "device_type": "air_source_heat_pump",
    "status": "running",
    "mode": "heating",

    "conversion_metrics": {
      "electrical_input_kw": 2.8,
      "thermal_output_kw": 9.5,
      "cop": 3.4,
      "efficiency_percent": 95.2,
      "power_factor": 0.95
    },

    "temperatures": {
      "outlet_c": 45.2,
      "inlet_c": 38.1,
      "ambient_c": 8.5,
      "target_c": 45.0
    },

    "flow": {
      "rate_lpm": 12.5,
      "pressure_bar": 1.8
    },

    "runtime": {
      "total_hours": 1523.5,
      "session_min": 45
    },

    "faults": []
  }
}
```

### 4.4 设备控制指令 (command)

```json
{
  "otp_version": "0.1",
  "timestamp": "2025-05-09T10:30:05.000Z",
  "message_id": "...",
  "correlation_id": "req-001",
  "source_id": "energy_os",
  "target_id": "hp_001",
  "layer": "L1",
  "msg_type": "command",
  "payload": {
    "command": "set_parameters",
    "params": {
      "mode": "heating",
      "target_temp_c": 48.0,
      "power_limit_kw": 3.0,
      "schedule": {
        "enabled": true,
        "start": "2025-05-09T13:00:00Z",
        "end": "2025-05-09T14:30:00Z"
      }
    }
  }
}
```

### 4.5 支持的设备类型

| device_type | 说明 | 典型传感器 |
|-------------|------|-----------|
| `air_source_heat_pump` | 空气源热泵 | 出水/回水/环境温度, 功率, COP |
| `ground_source_heat_pump` | 地源热泵 | 同上 |
| `water_source_heat_pump` | 水源热泵 | 同上 |
| `solar_thermal_collector` | 太阳能集热器 | 集热温度, 流量, 辐射量 |
| `thermal_storage_water` | 水箱储热 | 分层温度, SOC, 热损 |
| `thermal_storage_pcm` | 相变储热 | 温度, 相态, SOC |
| `battery_residential` | 家庭电池 | SOC, SOH, 功率, 电压 |
| `battery_ev` | 电动车电池 | SOC, SOH, 功率, V2G状态 |
| `ev_charger` | 充电桩 | 充电功率, SOC, V2G模式 |
| `pv_inverter` | 光伏逆变器 | 发电功率, 效率 |
| `underfloor_heating` | 地暖 | 供回水温度, 室温 |
| `fan_coil` | 风机盘管 | 风速, 温度 |
| `smart_thermostat` | 智能温控器 | 室温, 湿度, 设定温度 |
| `heat_recovery_ventilation` | 新风热回收 | 进风/排风温度, 热回收效率 |
| `datacenter_waste_heat` | 数据中心余热 | 可用热量, 温度, 持续时间 |
| `industrial_waste_heat` | 工业废热 | 可用热量, 温度, 蒸汽参数 |
| `grid_meter` | 电网电表 | 功率, 电量, 功率因数 |
| `safety_guard` | 安全控制器 | 温度/压力/电流保护状态 |

### 4.6 统一电-热转换参数接口 (conversion_metrics)

所有涉及电能和热能转换的设备（热泵、储热、电池）都使用统一的 `conversion_metrics` 字段：

#### 字段定义

| 字段 | 类型 | 说明 | 适用设备 |
|-----|------|------|---------|
| `electrical_input_kw` | float | 电功率输入 (kW) | 热泵、电池、充电桩 |
| `electrical_output_kw` | float | 电功率输出 (kW) | 电池、光伏 |
| `thermal_input_kw` | float | 热功率输入 (kW) | 储热、热交换器 |
| `thermal_output_kw` | float | 热功率输出 (kW) | 热泵、储热 |
| `cop` | float | 能效比 (热输出/电输入) | 热泵 |
| `efficiency_percent` | float | 转换效率 (%) | 所有设备 |
| `power_factor` | float | 功率因数 | 电气设备 |
| `round_trip_efficiency` | float | 往返效率 (%) | 电池、储热 |

#### 4.6.1 热泵遥测示例

```json
{
  "conversion_metrics": {
    "electrical_input_kw": 2.8,
    "thermal_output_kw": 9.5,
    "cop": 3.4,
    "efficiency_percent": 95.2,
    "power_factor": 0.95
  }
}
```

#### 4.6.2 储热遥测示例

```json
{
  "conversion_metrics": {
    "thermal_input_kw": 5.2,
    "thermal_output_kw": 4.8,
    "efficiency_percent": 92.3,
    "storage_efficiency_percent": 95.0
  }
}
```

#### 4.6.3 电池遥测示例

```json
{
  "conversion_metrics": {
    "electrical_input_kw": 3.5,
    "electrical_output_kw": 0.0,
    "efficiency_percent": 96.0,
    "round_trip_efficiency": 92.0,
    "power_factor": 0.98
  }
}
```

#### 4.6.4 电动车充电桩遥测示例

```json
{
  "conversion_metrics": {
    "electrical_input_kw": 7.2,
    "electrical_output_kw": 0.0,
    "efficiency_percent": 97.5,
    "v2g_capable": true,
    "v2g_mode": "disabled"
  }
}
```

---

## 5. 第二层：热流层 (L2)

### 5.1 设计目标

将整个能源系统视为**热流网络图**，追踪每一股热能的来源、去向和损失。

### 5.2 热流声明 (thermal_flow)

```json
{
  "otp_version": "0.1",
  "timestamp": "2025-05-09T10:30:00.000Z",
  "message_id": "...",
  "source_id": "hp_001",
  "target_id": "*",
  "layer": "L2",
  "msg_type": "telemetry",
  "payload": {
    "flow_id": "flow_hp_to_tank_001",
    "source": "hp_001",
    "target": "ts_001",

    "thermal": {
      "flow_kw": 9.5,
      "temperature_in_c": 45.2,
      "temperature_out_c": 38.1,
      "carrier": "water",
      "flow_rate_lpm": 12.5
    },

    "loss": {
      "pipe_loss_kw": 0.3,
      "loss_percent": 3.2
    },

    "quality": {
      "source_type": "heat_pump",
      "renewable_fraction": 0.71,
      "cop_at_source": 3.4,
      "carbon_intensity_gco2_per_kwh": 85
    }
  }
}
```

### 5.3 储热状态 (storage_status)

```json
{
  "otp_version": "0.1",
  "timestamp": "2025-05-09T10:30:00.000Z",
  "message_id": "...",
  "source_id": "ts_001",
  "target_id": "*",
  "layer": "L2",
  "msg_type": "telemetry",
  "payload": {
    "storage_id": "ts_001",
    "storage_type": "water_tank",
    "capacity_kwh": 50.0,

    "state": {
      "soc_percent": 71.0,
      "stored_energy_kwh": 35.5,
      "charging": false,
      "discharging": true
    },

    "temperatures": {
      "top_c": 65.0,
      "middle_c": 58.0,
      "bottom_c": 45.0,
      "stratification_quality": 0.85
    },

    "thermal": {
      "heat_loss_kw": 0.15,
      "insulation_efficiency": 0.92,
      "estimated_autonomy_hours": 4.2
    },

    "connections": {
      "input_flows": ["flow_hp_to_tank_001"],
      "output_flows": ["flow_tank_to_floor_001"]
    }
  }
}
```

### 5.4 热流网络图 (thermal_graph)

系统级热流拓扑，由Energy OS汇总生成：

```json
{
  "otp_version": "0.1",
  "timestamp": "2025-05-09T10:30:00.000Z",
  "message_id": "...",
  "source_id": "energy_os",
  "target_id": "*",
  "layer": "L2",
  "msg_type": "telemetry",
  "payload": {
    "graph_id": "home_001_thermal_graph",
    "domain": "home_001",

    "nodes": [
      {
        "id": "hp_001",
        "type": "source",
        "device_type": "air_source_heat_pump",
        "current_output_kw": 9.5,
        "max_output_kw": 15.0,
        "cop": 3.4
      },
      {
        "id": "ts_001",
        "type": "storage",
        "device_type": "thermal_storage_water",
        "soc_percent": 71.0,
        "capacity_kwh": 50.0
      },
      {
        "id": "floor_001",
        "type": "demand",
        "device_type": "underfloor_heating",
        "current_demand_kw": 3.5,
        "room_temp_c": 22.5
      },
      {
        "id": "dhw_001",
        "type": "demand",
        "device_type": "domestic_hot_water",
        "current_demand_kw": 2.0,
        "temp_c": 48.0
      }
    ],

    "edges": [
      {
        "from": "hp_001",
        "to": "ts_001",
        "flow_kw": 6.0,
        "loss_kw": 0.2
      },
      {
        "from": "hp_001",
        "to": "floor_001",
        "flow_kw": 3.5,
        "loss_kw": 0.1
      },
      {
        "from": "ts_001",
        "to": "dhw_001",
        "flow_kw": 2.0,
        "loss_kw": 0.05
      }
    ],

    "totals": {
      "total_generation_kw": 9.5,
      "total_demand_kw": 5.5,
      "total_stored_kw": 4.0,
      "total_loss_kw": 0.35,
      "system_efficiency": 0.96
    }
  }
}
```

---

## 6. 第三层：调度层 (L3)

### 6.1 设计目标

AI调度中心向设备下发优化指令，支持预调度和实时调度。

### 6.2 预热/预冷指令 (preheat)

```json
{
  "otp_version": "0.1",
  "timestamp": "2025-05-09T10:30:00.000Z",
  "message_id": "...",
  "source_id": "energy_os",
  "target_id": "hp_001",
  "layer": "L3",
  "msg_type": "command",
  "payload": {
    "command": "preheat",
    "schedule": {
      "start_time": "2025-05-09T13:00:00Z",
      "end_time": "2025-05-09T14:30:00Z",
      "duration_min": 90
    },
    "target": {
      "device_id": "ts_001",
      "target_soc_percent": 90,
      "target_temp_c": 60.0
    },
    "energy_source_priority": [
      "solar",
      "waste_heat",
      "grid"
    ],
    "constraints": {
      "max_power_kw": 4.0,
      "max_cost_per_kwh": 0.35,
      "min_cop": 2.5
    },
    "reason": "price_low_window"
  }
}
```

### 6.3 需求响应指令 (demand_response)

```json
{
  "otp_version": "0.1",
  "timestamp": "2025-05-09T17:00:00.000Z",
  "message_id": "...",
  "source_id": "grid_interface",
  "target_id": "*",
  "layer": "L3",
  "msg_type": "command",
  "payload": {
    "command": "demand_response",
    "event": {
      "id": "dr_20250509_001",
      "level": 2,
      "duration_min": 120,
      "reward_per_kw": 1.50
    },
    "actions": [
      {
        "target_device": "hp_001",
        "action": "reduce_power",
        "max_power_kw": 1.5
      },
      {
        "target_device": "ts_001",
        "action": "discharge",
        "min_soc_percent": 30
      },
      {
        "target_device": "bat_001",
        "action": "discharge_to_grid",
        "max_power_kw": 3.0
      }
    ]
  }
}
```

### 6.4 优化调度计划 (schedule)

24小时滚动优化调度：

```json
{
  "otp_version": "0.1",
  "timestamp": "2025-05-09T00:00:00.000Z",
  "message_id": "...",
  "source_id": "energy_os",
  "target_id": "*",
  "layer": "L3",
  "msg_type": "command",
  "payload": {
    "command": "dispatch_schedule",
    "plan_id": "plan_20250509",
    "horizon_hours": 24,
    "interval_min": 15,

    "schedule": [
      {
        "time": "2025-05-09T00:00:00Z",
        "actions": {
          "hp_001": {"power_kw": 0, "mode": "off"},
          "bat_001": {"power_kw": -0.5, "mode": "discharge"},
          "ts_001": {"charge": false}
        }
      },
      {
        "time": "2025-05-09T02:00:00Z",
        "actions": {
          "hp_001": {"power_kw": 3.0, "mode": "heating", "target_temp_c": 60},
          "bat_001": {"power_kw": 2.0, "mode": "charge"},
          "ts_001": {"charge": true, "target_soc": 90}
        }
      }
    ],

    "predictions": {
      "total_cost_cny": 12.50,
      "total_co2_kg": 8.3,
      "self_consumption_percent": 78.5,
      "comfort_score": 0.95
    }
  }
}
```

---

## 7. 第四层：电网接口层 (L4)

### 7.1 设计目标

对接电网信号：实时电价、需求响应、电网状态、碳排放数据。

### 7.2 实时电价 (electricity_price)

```json
{
  "otp_version": "0.1",
  "timestamp": "2025-05-09T10:30:00.000Z",
  "message_id": "...",
  "source_id": "grid_api",
  "target_id": "*",
  "layer": "L4",
  "msg_type": "telemetry",
  "payload": {
    "price": {
      "current_cny_per_kwh": 0.55,
      "category": "peak",
      "valid_from": "2025-05-09T08:00:00Z",
      "valid_until": "2025-05-09T11:00:00Z"
    },
    "forecast_24h": [
      {"hour": 0, "price": 0.25, "category": "valley"},
      {"hour": 1, "price": 0.22, "category": "valley"},
      {"hour": 8, "price": 0.55, "category": "peak"},
      {"hour": 12, "price": 0.35, "category": "flat"},
      {"hour": 18, "price": 0.85, "category": "critical_peak"},
      {"hour": 22, "price": 0.25, "category": "valley"}
    ],
    "carbon_intensity": {
      "current_gco2_per_kwh": 350,
      "forecast_avg_gco2_per_kwh": 380
    }
  }
}
```

### 7.3 电网状态 (grid_status)

```json
{
  "otp_version": "0.1",
  "timestamp": "2025-05-09T17:00:00.000Z",
  "message_id": "...",
  "source_id": "grid_api",
  "target_id": "*",
  "layer": "L4",
  "msg_type": "event",
  "payload": {
    "grid_status": "high_load",
    "frequency_hz": 49.85,
    "voltage_v": 220,
    "renewable_surplus": false,
    "renewable_fraction": 0.25,
    "demand_response": {
      "active": true,
      "level": 2,
      "max_reduction_kw": 5.0,
      "reward_per_kw": 1.50
    },
    "outage_risk": "low"
  }
}
```

---

## 8. 传输规范

### 8.1 MQTT主题映射

```
otn/{domain}/{device_id}/{layer}/{msg_type}
```

| 示例主题 | 说明 |
|---------|------|
| `otn/home/hp_001/L1/telemetry` | 热泵设备遥测 |
| `otn/home/hp_001/L1/command` | 热泵控制指令 |
| `otn/home/ts_001/L2/telemetry` | 储热状态 |
| `otn/home/*/L2/thermal_graph` | 热流网络图（广播） |
| `otn/home/energy_os/L3/command` | AI调度指令 |
| `otn/home/grid_api/L4/telemetry` | 电价数据 |

### 8.2 QoS策略

| 层 | 消息类型 | QoS | 说明 |
|----|---------|-----|------|
| L1 | telemetry | 0 | 传感器数据，允许丢失 |
| L1 | command | 1 | 控制指令，确保到达 |
| L2 | thermal_flow | 0 | 热流数据，高频更新 |
| L2 | thermal_graph | 0 | 图数据，周期性 |
| L3 | command | 2 | 调度指令，确保送达 |
| L3 | demand_response | 2 | 需求响应，关键操作 |
| L4 | telemetry | 1 | 电价数据，重要 |
| L4 | event | 2 | 电网事件，关键 |

### 8.3 数据频率

| 数据类型 | 推荐频率 | 最大频率 |
|---------|---------|---------|
| 温度传感器 | 10s | 1s |
| 功率数据 | 5s | 1s |
| 热流数据 | 10s | 5s |
| 储热SOC | 30s | 10s |
| 热流网络图 | 60s | 30s |
| 调度计划 | 按需 | 15min |
| 电价数据 | 15min | 5min |
| 电网事件 | 实时 | 实时 |

---

## 9. 安全规范

### 9.1 传输安全

- **强制TLS 1.3** — 所有MQTT连接必须加密
- **双向证书认证 (mTLS)** — 设备和服务器互相验证
- **设备证书** — 每个设备唯一X.509证书

### 9.2 访问控制

| 角色 | L1 | L2 | L3 | L4 |
|-----|----|----|----|----|
| device | 读写自身 | 只读 | 只读 | 只读 |
| edge_controller | 读写本域 | 读写本域 | 只读 | 只读 |
| energy_os | 读写 | 读写 | 读写 | 读写 |
| grid_interface | 只读 | 只读 | 写 | 读写 |
| viewer | 只读 | 只读 | 只读 | 只读 |

---

## 10. 单位与编码规范

### 10.1 强制单位

| 物理量 | 单位 | JSON字段后缀 |
|-------|------|-------------|
| 温度 | 摄氏度 (°C) | `_c` |
| 功率 | 千瓦 (kW) | `_kw` |
| 能量 | 千瓦时 (kWh) | `_kwh` |
| 流量 | 升/分钟 (L/min) | `_lpm` |
| 压力 | 巴 (bar) | `_bar` |
| 电压 | 伏特 (V) | `_v` |
| 电流 | 安培 (A) | `_a` |
| 频率 | 赫兹 (Hz) | `_hz` |
| 百分比 | % | `_percent` |
| 费用 | 元/kWh | `_cny_per_kwh` |
| 碳排放 | gCO2/kWh | `_gco2_per_kwh` |

### 10.2 时间格式

- **强制ISO 8601 UTC** — `2025-05-09T10:30:00.000Z`
- **持续时间** — ISO 8601 Duration — `PT1H30M`（1小时30分钟）

---

## 11. 版本演进

| 版本 | 状态 | 重点 |
|-----|------|------|
| v0.1 | 当前草案 | 4层架构定义、核心数据模型 |
| v0.2 | 规划中 | 热流图查询API、批量操作 |
| v0.3 | 规划中 | V2G/V2H扩展、社区级协议 |
| v1.0 | 目标 | 正式版、认证体系、参考实现 |

---

## 12. 参考实现

最小可运行版本：
- **硬件**: ESP32 + DS18B20 + 继电器
- **传输**: MQTT over WiFi
- **协议层**: L1（设备抽象）+ L4（电价）
- **代码**: 见 `reference-implementation/` 目录

---

**协议版本**: v0.1 (草案)
**发布日期**: 2025-05-09
**许可证**: Apache License 2.0
**维护者**: OpenThermalNet 项目组

---

> **让每一度热都有价值，让每一个设备都能互联。**
