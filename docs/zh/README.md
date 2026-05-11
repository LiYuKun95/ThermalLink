# ThermalLink

**开放热力协议 — 能源设备统一抽象层**

[![状态](https://img.shields.io/badge/状态-研究%2F架构设计阶段-yellow.svg)]()
[![许可证](https://img.shields.io/badge/许可证-Apache%202.0-blue.svg)](../../LICENSE)
[![协议](https://img.shields.io/badge/协议-OTP%20v0.1--草案-orange.svg)](../../protocol/otp-v0.1.md)

> **让热能像数据一样被智能调度、共享与优化。**

[English](../../README.md) | 中文

---

## 项目状态

**当前阶段：研究与架构设计**

| 组件 | 状态 | 说明 |
|------|------|------|
| 协议规范 (OTP v0.1) | 草案 | 4层架构已定义 |
| 架构设计 | 完成 | 6大核心模块已设计 |
| 参考实现 | 进行中 | 模拟器可用 |
| 生产就绪 | 否 | 仅研究阶段 |

这**不是**一个生产就绪的系统。我们在实现之前先定义协议和架构。

---

## 什么是 ThermalLink？

ThermalLink 定义了 **OTP（开放热力协议）**——一个统一抽象层，实现以下设备的互操作：

- 热泵（空气源、地源、水源）
- 热储能（水箱、相变材料、地下储热）
- 电池和电动车充电桩（V2G/V2H）
- 太阳能热利用和光伏系统
- 建筑终端（地暖、风机盘管、生活热水）
- 电网接口（实时电价、需求响应）

**可以这样理解 OTP：**
- **热能界的 MQTT** — 热流的统一消息传递
- **能源设备的 Matter** — 跨厂商互操作
- **现代版的 Modbus** — 但原生支持AI调度

### 核心差异化

我们**不是**在构建另一个智能温控器或能源管理产品。

我们**是在定义一个开放协议**——任何厂商都可以实现，任何研究者都可以扩展，任何建筑都可以采用——就像 MQTT 成为物联网消息传递的事实标准一样。

---

## 架构原则

| 原则 | 说明 |
|------|------|
| **边缘优先** | 核心调度在本地运行；云端可选 |
| **断网可用** | 系统在无网络时继续运行 |
| **开放互操作** | 兼容 Modbus、BACnet、KNX、Matter、MQTT |
| **安全优先于优化** | 安全控制器独立于AI |
| **用户可接管** | 用户随时可以手动控制 |
| **协议优先于产品** | 定义标准，而非实现 |

详见 [架构原则](ARCHITECTURE_PRINCIPLES.md)。

---

## 协议概述 (OTP v0.1)

OTP 采用 **4层架构**：

```
┌─────────────────────────────────────────────────────────┐
│  L4: 电网接口层                                           │
│      实时电价 | 需求响应 | 电网状态                        │
├─────────────────────────────────────────────────────────┤
│  L3: 调度层                                               │
│      AI调度指令 | 优化策略                                │
├─────────────────────────────────────────────────────────┤
│  L2: 热流层                                               │
│      热流追踪 | 储热SOC | 温度                            │
├─────────────────────────────────────────────────────────┤
│  L1: 设备抽象层                                           │
│      统一设备描述 | 状态 | 功率 | COP                      │
└─────────────────────────────────────────────────────────┘
```

**示例 — 热泵遥测数据 (L1)：**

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

详见 [OTP v0.1 规范](../../protocol/otp-v0.1.md)。

---

## 安全控制器

**安全控制器是一个独立于 AI 调度的安全逻辑层，拥有最高控制优先级。**

| 保护类型 | 触发条件 | 动作 | 响应时间 |
|----------|----------|------|----------|
| 超温保护 | 出水温度 > 70°C | 切断热泵电源 | <100ms |
| 防冻保护 | 环境温度 < 3°C | 启动电加热器 | <500ms |
| 超压保护 | 压力 > 3 bar | 关闭阀门 + 报警 | <100ms |
| 过流保护 | 电流 > 额定值 120% | 切断负载 | <50ms |
| 通信超时 | 主控制器离线 > 60s | 进入安全模式 | <1s |

详见 [安全控制器](SAFETY_GUARD.md)。

---

## 与现有标准的兼容性

OTP 设计为**统一抽象层**，而非替代现有协议：

| 协议 | 关系 | 集成方式 |
|------|------|----------|
| **Modbus RTU/TCP** | 兼容 | Modbus-to-OTP 网关 |
| **BACnet** | 兼容 | BACnet-to-OTP 适配器 |
| **KNX** | 兼容 | KNX-to-OTP 桥接器 |
| **Matter** | 互补 | 共享设备模型 |
| **MQTT** | 传输层 | OTP 消息通过 MQTT 传输 |

详见 [兼容性指南](COMPATIBILITY.md)。

---

## 范围与非目标

### 当前范围（第一阶段）

- 建筑级热能调度
- 热泵、热水器、热储能
- 动态电价集成
- 基础AI辅助优化

### 非目标（我们不做的）

| 不在范围内 | 原因 |
|------------|------|
| 发电控制 | 专注需求侧 |
| 电力交易 | 监管复杂 |
| 电网级调度 | 专注建筑/社区规模 |

详见 [非目标](NON_GOALS.md)。

---

## 快速开始

### 前置条件

- Docker 和 Docker Compose
- Git

### 运行模拟器

```bash
# 克隆仓库
git clone https://github.com/yourusername/ThermalLink.git
cd ThermalLink

# 启动模拟环境
docker compose up -d

# 查看仪表盘
open http://localhost:8080
```

### 使用 CLI 工具

```bash
# 发送控制命令
python tools/otp-cli.py command --device hp_001 --set-target 50

# 订阅遥测数据
python tools/otp-cli.py subscribe --topic "otn/home/+/L1/telemetry"

# 检查设备状态
python tools/otp-cli.py status --device hp_001
```

详见 [快速开始指南](QUICKSTART.md)。

---

## 文档导航

| 文档 | 说明 |
|------|------|
| [OTP v0.1 规范](../../protocol/otp-v0.1.md) | 协议规范 |
| [架构原则](ARCHITECTURE_PRINCIPLES.md) | 设计原则 |
| [安全控制器](SAFETY_GUARD.md) | 安全逻辑层 |
| [系统架构](SYSTEM_ARCHITECTURE.md) | 技术架构 |
| [Energy OS 模块](ENERGY_OS.md) | AI调度模块 |
| [兼容性指南](COMPATIBILITY.md) | 与现有协议集成 |
| [非目标](NON_GOALS.md) | 边界范围 |
| [路线图](../../ROADMAP.md) | 开发时间线 |

---

## 贡献

我们欢迎以下领域的贡献：

- **协议审查** — 审查和改进 OTP 规范
- **兼容性适配器** — 构建 Modbus/BACnet/KNX 网关
- **参考实现** — 贡献边缘控制器固件
- **文档** — 改进文档和翻译

详见 [GOVERNANCE.md](../../GOVERNANCE.md)。

---

## 许可证

Apache License 2.0 — 商业友好、专利保护、生态友好。

---

## 社区

- **GitHub Issues**: 错误报告和功能请求
- **GitHub Discussions**: 技术讨论

---

> **ThermalLink — 定义下一代能源互操作标准。**
