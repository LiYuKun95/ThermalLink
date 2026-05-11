# 兼容性指南

> OTP 如何与现有协议和系统集成

---

## 理念

OTP 被设计为**统一抽象层**，而非现有协议的替代品。

**核心洞察：** 能源行业在 Modbus、BACnet 和 KNX 基础设施上投资了数十亿美元。要求他们"推倒重来"是不现实的。OTP 的价值在于**统一**这些不同的系统，而非替代它们。

---

## 协议兼容性矩阵

| 协议 | 状态 | 集成方式 | 复杂度 |
|------|------|----------|--------|
| **Modbus RTU** | 支持 | Modbus-to-OTP 网关 | 中等 |
| **Modbus TCP** | 支持 | Modbus-to-OTP 网关 | 低 |
| **BACnet/IP** | 支持 | BACnet-to-OTP 适配器 | 中等 |
| **BACnet MS/TP** | 支持 | BACnet-to-OTP 适配器 | 中等 |
| **KNX** | 支持 | KNX-to-OTP 桥接器 | 中等 |
| **Matter** | 互补 | 共享设备模型 | 低 |
| **MQTT** | 原生 | OTP over MQTT | 无 |
| **OPC-UA** | 支持 | OPC-UA-to-OTP 转换器 | 中等 |
| **Echonet Lite** | 计划中 | Echonet-to-OTP 适配器 | 中等 |
| **OCPP** | 互补 | 独立协议 | 不适用 |

---

## Modbus 集成

### 概述

Modbus 是工业热泵和 HVAC 系统最常见的协议。

### 集成架构

```
┌─────────────┐    Modbus RTU     ┌──────────────┐    OTP/MQTT    ┌──────────────┐
│   热泵      │ ────────────────→ │  Modbus-to-  │ ─────────────→ │    边缘      │
│  (Modbus)   │    RS485          │  OTP 网关    │                │  控制器      │
└─────────────┘                   └──────────────┘                └──────────────┘
```

### Modbus 寄存器映射

| Modbus 寄存器 | OTP 字段 | 示例 |
|---------------|----------|------|
| 保持寄存器 40001 | `status` | 1=运行中, 0=停止 |
| 保持寄存器 40002 | `mode` | 1=制热, 2=制冷 |
| 保持寄存器 40003 | `target_temp_c` | 45 |
| 输入寄存器 30001 | `temperatures.outlet_c` | 45.2 (÷10) |
| 输入寄存器 30002 | `temperatures.inlet_c` | 38.1 (÷10) |
| 输入寄存器 30003 | `temperatures.ambient_c` | 8.5 (÷10) |
| 输入寄存器 30004 | `power.electrical_kw` | 2.8 (÷100) |

### 网关配置示例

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

## BACnet 集成

### 概述

BACnet 是楼宇自动化系统（BAS）的标准协议。

### 集成架构

```
┌─────────────┐    BACnet/IP     ┌──────────────┐    OTP/MQTT    ┌──────────────┐
│  BAS 系统   │ ───────────────→ │  BACnet-to-  │ ─────────────→ │    边缘      │
│             │    UDP 47808     │  OTP 适配器  │                │  控制器      │
└─────────────┘                   └──────────────┘                └──────────────┘
```

### BACnet 对象映射

| BACnet 对象 | OTP 等效 |
|-------------|----------|
| 模拟输入 (AI) | `telemetry` 传感器值 |
| 模拟输出 (AO) | `command` 设定点 |
| 模拟值 (AV) | 配置参数 |
| 二进制输入 (BI) | `telemetry` 状态标志 |
| 二进制输出 (BO) | `command` 开关 |
| 多态输入 | `telemetry` 模式/状态 |
| 多态输出 | `command` 模式选择 |

### BACnet-to-OTP 映射示例

```yaml
# bacnet-adapter.yaml
device_id: bacnet_controller_001
bacnet:
  device_id: 1234
  port: 47808
  
objects:
  - bacnet_type: analog_input
    instance: 1
    name: "供水温度"
    otp_field: temperatures.outlet_c
    
  - bacnet_type: analog_output
    instance: 1
    name: "设定点"
    otp_field: target_temp_c
    
  - bacnet_type: multi_state_output
    instance: 1
    name: "模式"
    otp_field: mode
    states: ["关闭", "制热", "制冷"]
```

---

## KNX 集成

### 概述

KNX 在欧洲楼宇自动化中很常见，特别是住宅领域。

### 集成架构

```
┌─────────────┐    KNX/TP        ┌──────────────┐    OTP/MQTT    ┌──────────────┐
│  KNX 设备   │ ───────────────→ │   KNX-to-OTP │ ─────────────→ │    边缘      │
│             │    双绞线        │    桥接器    │                │  控制器      │
└─────────────┘                   └──────────────┘                └──────────────┘
```

### KNX 组地址映射

| KNX 组地址 | DPT | OTP 字段 |
|------------|-----|----------|
| 1/1/1 | DPT 1.001 (开关) | `status` |
| 1/2/1 | DPT 5.001 (百分比) | `power_level_percent` |
| 1/3/1 | DPT 9.001 (温度) | `temperatures.outlet_c` |
| 1/3/2 | DPT 9.001 (温度) | `temperatures.ambient_c` |
| 1/4/1 | DPT 9.001 (温度) | `target_temp_c` |

---

## Matter 集成

### 关系

Matter 和 OTP 是**互补的**，而非竞争：

| 方面 | Matter | OTP |
|------|--------|-----|
| 重点 | 智能家居设备 | 能源设备 |
| 设备类型 | 灯、锁、传感器 | 热泵、储能、电动车 |
| 能源功能 | 基础 | 高级 |
| 调度 | 简单 | AI 优化 |
| 电网集成 | 无 | 原生 |

### 集成策略

1. **共享设备模型** — OTP 可以引用 Matter 设备 ID
2. **桥接设备** — Matter 设备可以通过 OTP 暴露
3. **独立控制器** — Matter 控制器 + OTP 控制器可以共存

```
┌─────────────────────────────────────────────────────────┐
│                    家庭网络                              │
│                                                         │
│  ┌─────────────┐           ┌─────────────┐             │
│  │   Matter    │           │    OTP      │             │
│  │  控制器     │           │  控制器     │             │
│  └──────┬──────┘           └──────┬──────┘             │
│         │                         │                     │
│         │    Matter 协议          │    OTP 协议        │
│         │                         │                     │
│  ┌──────▼──────┐           ┌──────▼──────┐             │
│  │   智能灯    │           │   热泵      │             │
│  │   (Matter)  │           │   (OTP)     │             │
│  └─────────────┘           └─────────────┘             │
└─────────────────────────────────────────────────────────┘
```

---

## Home Assistant 集成

### 集成组件

OTP 提供 Home Assistant 集成组件：

```yaml
# configuration.yaml
otp:
  broker: mqtt://localhost:1883
  domain: home_001
  
  devices:
    - device_id: hp_001
      name: "客厅热泵"
      
    - device_id: ts_001
      name: "热水箱"
```

### 实体映射

| OTP 设备 | Home Assistant 实体 |
|----------|---------------------|
| `status` | `sensor.heat_pump_status` |
| `temperatures.outlet_c` | `sensor.heat_pump_outlet_temp` |
| `target_temp_c` | `number.heat_pump_target_temp` |
| `mode` | `select.heat_pump_mode` |
| `power.electrical_kw` | `sensor.heat_pump_power` |

---

## OPC-UA 集成

### 概述

OPC-UA 在工业环境和大中型商业建筑中很常见。

### 集成架构

```
┌─────────────┐    OPC-UA        ┌──────────────┐    OTP/MQTT    ┌──────────────┐
│  SCADA/DCS  │ ───────────────→ │  OPC-UA-to-  │ ─────────────→ │    边缘      │
│   系统      │    TCP 4840      │ OTP 转换器   │                │  控制器      │
└─────────────┘                   └──────────────┘                └──────────────┘
```

### OPC-UA 节点映射

| OPC-UA 节点 | OTP 字段 |
|-------------|----------|
| `ns=2;s=HeatPump.Status` | `status` |
| `ns=2;s=HeatPump.Mode` | `mode` |
| `ns=2;s=HeatPump.Temperature.Outlet` | `temperatures.outlet_c` |
| `ns=2;s=HeatPump.Power.Electrical` | `power.electrical_kw` |

---

## 网关实现指南

### 最低要求

| 要求 | 规格 |
|------|------|
| 延迟 | 遥测 <500ms |
| 可靠性 | 99.9% 正常运行时间 |
| 缓冲 | 最少 1000 条消息 |
| 安全 | 云端 TLS 1.3，本地加密可选 |

### 推荐硬件

| 规模 | 硬件 |
|------|------|
| 家庭 | 树莓派 4 / ESP32 |
| 商业 | 工业 PC (IPC) |
| 工业 | 专用网关设备 |

### 数据流

```
旧设备 → 协议适配器 → OTP 转换器 → MQTT 代理 → 边缘控制器
   │           │            │            │           │
   └───────────┴────────────┴────────────┴───────────┘
                    故障时缓冲与重试
```

---

## 迁移策略

### 第一阶段：共存

- 在现有系统旁部署 OTP 网关
- OTP 从旧设备读取（只读）
- 不更改现有控制逻辑

### 第二阶段：并行控制

- OTP 可以向旧设备发送命令
- 现有系统保持主控
- OTP 提供优化建议

### 第三阶段：主控

- OTP 成为主控制系统
- 旧系统作为备份
- 按设备逐步过渡

### 第四阶段：旧系统退役

- 旧系统退役
- 完全 OTP 控制
- 设备升级到原生 OTP（可选）

---

## 测试与认证

### 兼容性测试套件

| 测试 | 描述 |
|------|------|
| 协议合规性 | 验证消息格式 |
| 延迟测试 | 测量响应时间 |
| 压力测试 | 高消息量 |
| 故障转移测试 | 网关故障场景 |
| 安全测试 | 加密和认证 |

### 认证级别

| 级别 | 要求 |
|------|------|
| 基础 | 消息格式合规 |
| 标准 | + 延迟要求 |
| 高级 | + 安全要求 |
| 认证 | + 完整测试套件通过 |

---

**文档版本**: v1.0  
**最后更新**: 2025-05-09
