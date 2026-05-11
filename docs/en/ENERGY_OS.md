# Energy OS — AI能源操作系统
# 模块化架构设计 v1.0

> 整个系统的"大脑" — 微服务化 + 模块化设计

---

## 1. 设计哲学

Energy OS 采用**微服务化 + 模块化**架构，核心原则：

- **核心极简** — 核心模块只做最基础的事，复杂功能通过插件扩展
- **模块独立** — 每个模块可独立部署、升级、替换
- **断网可用** — 边缘控制器可在断网时独立运行基本调度
- **安全兜底** — Safety Controller独立于AI，拥有最高控制权

```
┌──────────────────────────────────────────────────────────────┐
│                       Energy OS                              │
│                                                              │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐               │
│  │   CORE     │ │   CORE     │ │   CORE     │    核心模块    │
│  │ Device Mgr │ │Thermal Grph│ │   Safety   │   (必须)      │
│  └────────────┘ └────────────┘ └────────────┘               │
│                                                              │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐               │
│  │   CORE     │ │   CORE     │ │   CORE     │    核心模块    │
│  │ Predictive │ │  Energy    │ │   Grid     │   (必须)      │
│  │    AI      │ │ Optimizer  │ │ Interface  │               │
│  └────────────┘ └────────────┘ └────────────┘               │
│                                                              │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐               │
│  │  PLUGIN    │ │  PLUGIN    │ │  PLUGIN    │    插件模块    │
│  │   V2G/V2H  │ │  PV Mgmt   │ │  DHW Mgmt  │   (可选)      │
│  └────────────┘ └────────────┘ └────────────┘               │
│                                                              │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐               │
│  │  PLUGIN    │ │  PLUGIN    │ │  PLUGIN    │    插件模块    │
│  │ Community  │ │  Carbon    │ │   User     │   (可选)      │
│  │  Sharing   │ │  Tracking  │ │  Behavior  │               │
│  └────────────┘ └────────────┘ └────────────┘               │
└──────────────────────────────────────────────────────────────┘
```

---

## 2. 模块一：Device Manager（设备管理器）

### 2.1 职责

- 设备发现与注册
- 设备状态同步
- 在线/离线检测
- 设备能力查询
- 固件版本管理
- 类似 Home Assistant 的设备管理能力

### 2.2 架构

```
┌──────────────────────────────────────────┐
│           Device Manager                  │
│                                          │
│  ┌──────────────┐  ┌──────────────┐     │
│  │ Device       │  │ Device       │     │
│  │ Registry     │  │ Monitor      │     │
│  │              │  │              │     │
│  │ - 设备注册表  │  │ - 心跳检测    │     │
│  │ - 能力声明    │  │ - 在线状态    │     │
│  │ - 配置存储    │  │ - 健康检查    │     │
│  └──────────────┘  └──────────────┘     │
│                                          │
│  ┌──────────────┐  ┌──────────────┐     │
│  │ Protocol     │  │ Firmware     │     │
│  │ Adapter      │  │ Manager      │     │
│  │              │  │              │     │
│  │ - OTP翻译    │  │ - OTA升级     │     │
│  │ - Modbus网关 │  │ - 版本管理    │     │
│  │ - 老设备适配  │  │ - 回滚机制    │     │
│  └──────────────┘  └──────────────┘     │
└──────────────────────────────────────────┘
```

### 2.3 核心接口

```python
class DeviceManager:
    """设备管理器核心接口"""
    
    async def register_device(self, device_info: DeviceInfo) -> Device:
        """注册新设备"""
        
    async def get_device(self, device_id: str) -> Device:
        """获取设备信息"""
        
    async def list_devices(self, domain: str, type: str = None) -> List[Device]:
        """列出设备"""
        
    async def get_device_status(self, device_id: str) -> DeviceStatus:
        """获取设备实时状态"""
        
    async def send_command(self, device_id: str, command: dict) -> CommandResponse:
        """发送控制指令"""
        
    async def check_health(self, device_id: str) -> HealthStatus:
        """健康检查"""
        
    async def update_firmware(self, device_id: str, version: str) -> UpdateStatus:
        """固件升级"""
```

### 2.4 设备注册表数据模型

```json
{
  "device_id": "hp_001",
  "device_type": "air_source_heat_pump",
  "domain": "home_001",
  "registered_at": "2025-05-09T10:00:00Z",
  "last_seen": "2025-05-09T10:30:00Z",
  "status": "online",
  "capabilities": {
    "modes": ["heating", "cooling"],
    "power_range_kw": {"min": 1.0, "max": 5.0},
    "otp_version": "0.1"
  },
  "firmware": {
    "current": "2.1.0",
    "latest": "2.2.0",
    "auto_update": false
  },
  "location": {
    "building": "home_001",
    "room": "utility_room",
    "gps": null
  }
}
```

---

## 3. 模块二：Thermal Graph Engine（热流图引擎）⭐ 核心创新

### 3.1 职责

这是整个系统的**核心创新**。将能源系统建模为**热流网络图**，计算：
- 最优热流路径
- 热损失估算
- 储能优先级
- 系统级效率

### 3.2 核心概念

将整个能源系统抽象为**有向加权图**：

```
节点 (Node) = 热源 / 储热 / 需求 / 汇点
边 (Edge) = 管道 / 热交换器 / 传热路径
权重 (Weight) = 热损 / 效率 / 距离 / 成本
```

### 3.3 热流图模型

```
                    ┌──────────────┐
                    │  数据中心余热  │ (source)
                    │  120kW可用    │
                    └──────┬───────┘
                           │ 38°C
                           │ loss: 2%
                    ┌──────▼───────┐
                    │  热交换器     │ (junction)
                    └──────┬───────┘
                           │ 35°C
                    ┌──────▼───────┐
                    │  社区储热     │ (storage)
                    │  5000kWh     │
                    │  SOC: 65%    │
                    └──┬───────┬───┘
                       │       │
                  loss:3%  loss:5%
                       │       │
              ┌────────▼┐  ┌──▼────────┐
              │ 家庭 A  │  │  家庭 B    │ (demand)
              │ 3kW需求 │  │  4kW需求   │
              └─────────┘  └───────────┘
```

### 3.4 核心算法

```python
class ThermalGraphEngine:
    """热流图引擎核心接口"""
    
    def __init__(self):
        self.graph = DiGraph()  # 有向加权图
        self.nodes: Dict[str, ThermalNode] = {}
        self.edges: Dict[str, ThermalEdge] = {}
    
    def add_source(self, node_id: str, max_output_kw: float,
                   cop: float, carbon_intensity: float):
        """添加热源节点"""
        
    def add_storage(self, node_id: str, capacity_kwh: float,
                   soc_percent: float, loss_rate_kw: float):
        """添加储热节点"""
        
    def add_demand(self, node_id: str, demand_kw: float,
                   priority: int, comfort_temp_c: float):
        """添加需求节点"""
        
    def add_edge(self, from_id: str, to_id: str,
                 loss_percent: float, max_flow_kw: float):
        """添加热流路径"""
    
    def compute_optimal_flow(self) -> FlowPlan:
        """
        计算最优热流分配
        
        目标：在满足所有需求的前提下，最小化总成本
        约束：热源出力上限、储热SOC范围、管道容量
        
        返回：每个边的推荐流量
        """
        
    def estimate_losses(self, flow_plan: FlowPlan) -> LossReport:
        """估算热损失"""
        
    def compute_system_efficiency(self) -> float:
        """计算系统总效率"""
        
    def simulate_scenario(self, scenario: dict) -> SimulationResult:
        """模拟假设场景（如：热泵故障、余热中断）"""
```

### 3.5 优化目标

```python
@dataclass
class OptimizationObjective:
    """多目标优化"""
    minimize_cost: bool = True          # 最小化电费
    minimize_carbon: bool = True        # 最小化碳排放
    maximize_cop: bool = True           # 最大化COP
    maximize_self_consumption: bool = True  # 最大化自消纳
    minimize_waste_heat: bool = True    # 最小化废热排放
    
    # 权重（可配置）
    weights: dict = field(default_factory=lambda: {
        "cost": 0.3,
        "carbon": 0.3,
        "cop": 0.2,
        "self_consumption": 0.1,
        "waste_heat": 0.1
    })
```

---

## 4. 模块三：Predictive AI Engine（预测引擎）

### 4.1 职责

为优化调度提供**未来信息**，减少不确定性：

| 预测类型 | 输入 | 输出 | 精度目标 |
|---------|------|------|---------|
| 天气预测 | 气象API | 温度、辐射、风速 | 24h: 90%+ |
| 电价预测 | 历史电价、电网通知 | 未来24-48h电价 | 85%+ |
| 热负荷预测 | 天气、历史、用户行为 | 未来24h热需求 | 85%+ |
| 光伏预测 | 天气、历史发电 | 未来24h光伏出力 | 80%+ |
| 用户行为 | 历史模式、日历 | 在家概率、用水模式 | 75%+ |

### 4.2 架构

```
┌──────────────────────────────────────────┐
│         Predictive AI Engine              │
│                                          │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ │
│  │ Weather  │ │ Price    │ │ Load     │ │
│  │ Forecaster│ │ Forecaster│ │ Forecaster│ │
│  │          │ │          │ │          │ │
│  │ 气象API  │ │ 电网API  │ │ 历史数据 │ │
│  │ 物理模型 │ │ 时序模型 │ │ 传热模型 │ │
│  └──────────┘ └──────────┘ └──────────┘ │
│                                          │
│  ┌──────────┐ ┌──────────┐              │
│  │ PV       │ │ User     │              │
│  │ Forecaster│ │ Behavior │              │
│  │          │ │ Learner  │              │
│  │ 天气+历史│ │ 模式识别 │              │
│  └──────────┘ └──────────┘              │
│                                          │
│  ┌──────────────────────────────────┐    │
│  │     Model Management             │    │
│  │  - 模型版本管理                   │    │
│  │  - 在线学习/更新                  │    │
│  │  - 精度监控与告警                 │    │
│  │  - A/B测试                       │    │
│  └──────────────────────────────────┘    │
└──────────────────────────────────────────┘
```

### 4.3 预测数据输出格式

```json
{
  "forecast_id": "fc_20250509_00",
  "generated_at": "2025-05-09T00:00:00Z",
  "horizon_hours": 24,
  "interval_min": 15,

  "weather": {
    "hourly": [
      {"time": "2025-05-09T00:00:00Z", "temp_c": 12.5, "solar_wm2": 0, "wind_ms": 2.1},
      {"time": "2025-05-09T12:00:00Z", "temp_c": 22.0, "solar_wm2": 650, "wind_ms": 3.5}
    ]
  },

  "electricity_price": {
    "hourly": [
      {"time": "2025-05-09T00:00:00Z", "price_cny_kwh": 0.25, "category": "valley"},
      {"time": "2025-05-09T18:00:00Z", "price_cny_kwh": 0.85, "category": "critical_peak"}
    ]
  },

  "thermal_demand": {
    "hourly": [
      {"time": "2025-05-09T06:00:00Z", "heating_kw": 5.2, "dhw_kw": 1.5},
      {"time": "2025-05-09T14:00:00Z", "heating_kw": 0.0, "dhw_kw": 0.5}
    ]
  },

  "pv_generation": {
    "hourly": [
      {"time": "2025-05-09T10:00:00Z", "power_kw": 4.2},
      {"time": "2025-05-09T12:00:00Z", "power_kw": 5.0}
    ]
  },

  "confidence": {
    "weather": 0.92,
    "price": 0.88,
    "demand": 0.85,
    "pv": 0.80
  }
}
```

---

## 5. 模块四：Energy Optimizer（能源优化器）

### 5.1 职责

系统的**决策核心**，基于预测数据和热流图，做出最优调度决策：

- 什么时候储热？
- 什么时候停止热泵？
- 是否调用V2H？
- 如何响应电网需求？
- 如何在多热源间切换？

### 5.2 决策流程

```
┌─────────────┐
│  输入数据    │
│  - 预测数据  │
│  - 当前状态  │
│  - 用户偏好  │
│  - 电网信号  │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ 约束条件     │
│  - 舒适温度  │
│  - SOC范围   │
│  - 功率限制  │
│  - 安全限制  │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ 优化求解     │
│  - 热流图    │
│  - 多目标优化│
│  - 滚动规划  │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ 调度计划     │
│  - 24h计划   │
│  - 实时调整  │
│  - 应急响应  │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ 指令下发     │
│  → Device Mgr│
│  → Safety    │
└─────────────┘
```

### 5.3 核心接口

```python
class EnergyOptimizer:
    """能源优化器核心接口"""
    
    def optimize(self, 
                 forecast: Forecast,
                 current_state: SystemState,
                 constraints: UserConstraints,
                 grid_signal: GridSignal) -> DispatchPlan:
        """
        执行一次优化计算
        
        返回：未来24小时的调度计划
        """
    
    def reoptimize(self, trigger: str) -> DispatchPlan:
        """
        触发重新优化
        
        触发条件：
        - 预测数据更新
        - 设备状态变化
        - 电网信号变化
        - 用户偏好变更
        """
    
    def handle_demand_response(self, dr_event: DREvent) -> DRAction:
        """处理需求响应事件"""
    
    def handle_device_fault(self, fault: FaultEvent) -> RecoveryPlan:
        """处理设备故障，生成恢复计划"""
```

### 5.4 优化策略示例

**场景：白天光伏过剩**

```json
{
  "scenario": "pv_surplus",
  "conditions": {
    "pv_power_kw": 5.0,
    "home_demand_kw": 1.5,
    "surplus_kw": 3.5,
    "battery_soc": 85,
    "tank_soc": 60
  },
  "actions": [
    {"device": "hp_001", "action": "run", "power_kw": 3.0, "reason": "pv_direct_drive"},
    {"device": "ts_001", "action": "charge", "target_soc": 95, "reason": "store_pv_energy"},
    {"device": "bat_001", "action": "charge", "power_kw": 0.5, "reason": "buffer_remaining"}
  ],
  "expected_benefit": {
    "self_consumption_increase": "+25%",
    "cost_saving_cny": 3.50,
    "co2_saved_kg": 2.1
  }
}
```

**场景：晚高峰**

```json
{
  "scenario": "evening_peak",
  "conditions": {
    "price_cny_kwh": 0.85,
    "tank_soc": 85,
    "battery_soc": 70,
    "home_demand_kw": 4.0
  },
  "actions": [
    {"device": "hp_001", "action": "off", "reason": "high_price_use_storage"},
    {"device": "ts_001", "action": "discharge", "reason": "use_stored_heat"},
    {"device": "bat_001", "action": "discharge", "power_kw": 2.0, "reason": "reduce_grid_import"}
  ],
  "expected_benefit": {
    "grid_import_reduction": "-60%",
    "cost_saving_cny": 5.20,
    "peak_shaving_kw": 2.0
  }
}
```

---

## 6. 模块五：Grid Interface（电网接口）

### 6.1 职责

对接外部电网系统，获取信号并转发需求响应指令：

- 实时电价获取
- 需求响应信号接收
- 电网状态监控
- 碳排放数据获取
- 上网电量计量

### 6.2 支持的电网接口

| 接口类型 | 地区 | 协议 |
|---------|------|------|
| 国家电网 | 中国 | 负控终端 / API |
| 南方电网 | 中国 | 负控终端 / API |
| ENTSO-E | 欧洲 | API |
| OpenADR 2.0 | 国际标准 | XML/REST |
| IEEE 2030.5 | 北美 | REST |
| 自定义分时电价 | 通用 | 配置文件 |

### 6.3 核心接口

```python
class GridInterface:
    """电网接口核心"""
    
    async def get_current_price(self) -> PriceInfo:
        """获取当前电价"""
        
    async def get_price_forecast(self, hours: int = 24) -> List[PricePoint]:
        """获取电价预测"""
        
    async def subscribe_demand_response(self, callback: Callable):
        """订阅需求响应事件"""
        
    async def report_flexibility(self, flexibility: FlexibilityOffer):
        """上报可调节容量"""
        
    async def get_grid_status(self) -> GridStatus:
        """获取电网状态"""
        
    async def get_carbon_intensity(self) -> CarbonInfo:
        """获取碳排放强度"""
```

---

## 7. 模块六：Safety Controller（安全控制器）⭐ 必须独立

### 7.1 设计原则

**安全控制器必须独立于AI和其他所有模块。**

- 独立硬件（独立MCU）
- 独立传感器通道
- 不依赖网络
- 不依赖主控制器
- 硬件级响应 <100ms
- 拥有最高控制优先级

### 7.2 保护功能

| 保护类型 | 触发条件 | 动作 | 响应时间 |
|---------|---------|------|---------|
| 超温保护 | 出水温度 > 70°C | 断开热泵电源 | <100ms |
| 低温保护 | 环境温度 < 3°C | 启动防冻模式 | <500ms |
| 超压保护 | 管道压力 > 3bar | 关闭阀门 + 报警 | <100ms |
| 过流保护 | 电流 > 额定120% | 断开负载 | <50ms |
| 漏电保护 | 漏电电流 > 30mA | 断开总电源 | <30ms |
| 孤岛保护 | 电网断电 | 断开并网开关 | <200ms |
| 通信超时 | 主控失联 > 60s | 进入安全模式 | <1s |
| 传感器故障 | 关键传感器失效 | 安全停机 | <1s |

### 7.3 安全模式

```
正常模式 (NORMAL)
    │
    ├── 传感器异常 → 降级模式 (DEGRADED)
    │                   - 禁用AI调度
    │                   - 使用安全默认值
    │                   - 增加监测频率
    │
    ├── 通信中断 → 自主模式 (AUTONOMOUS)
    │                   - 本地安全控制
    │                   - 维持基本供暖
    │                   - 等待恢复
    │
    └── 严重故障 → 安全停机 (SAFE_SHUTDOWN)
                        - 切断所有电源
                        - 关闭所有阀门
                        - 发送告警
                        - 等待人工介入
```

### 7.4 硬件架构

```
┌──────────────────────────────────────────────────┐
│                  主控制器 (MCU-A)                   │
│  Energy OS / Edge Controller                      │
│  - AI调度、数据处理、网络通信                       │
└──────────────────────┬───────────────────────────┘
                       │ I2C / UART（监控通道）
┌──────────────────────▼───────────────────────────┐
│              安全控制器 (MCU-B) 独立               │
│                                                   │
│  输入（独立传感器通道）：                            │
│  - 温度传感器 x 3（独立1-Wire总线）                 │
│  - 压力传感器（独立ADC）                           │
│  - 电流互感器（独立ADC）                           │
│  - 流量开关（独立GPIO）                            │
│                                                   │
│  输出（直接硬件控制）：                             │
│  - 热泵电源继电器（硬接线）                         │
│  - 电动阀门控制（硬接线）                           │
│  - 总电源接触器（硬接线）                           │
│  - 告警蜂鸣器（硬接线）                             │
│                                                   │
│  看门狗：                                         │
│  - 硬件看门狗定时器                                │
│  - 主控心跳监测                                    │
│  - 自检周期：1s                                   │
└──────────────────────────────────────────────────┘
```

---

## 8. 模块间通信

### 8.1 内部消息总线

所有模块通过内部消息总线通信：

```
┌──────────┐     ┌──────────┐     ┌──────────┐
│ Device   │────→│ Message  │────→│ Thermal  │
│ Manager  │     │  Bus     │     │  Graph   │
└──────────┘     │          │     └──────────┘
                 │ (内部MQTT│
┌──────────┐     │  或gRPC) │     ┌──────────┐
│Predictive│────→│          │────→│ Energy   │
│   AI     │     │          │     │Optimizer │
└──────────┘     └────┬─────┘     └──────────┘
                      │
                 ┌────▼─────┐
                 │  Safety  │  ← 订阅所有消息
                 │Controller│  ← 可随时 veto 任何指令
                 └──────────┘
```

### 8.2 模块依赖关系

```
Device Manager ←── 无依赖（基础模块）
    ↑
    │ 提供设备状态
    │
Thermal Graph ←── 依赖 Device Manager
    ↑
    │ 提供热流图
    │
Predictive AI ←── 无依赖（独立运行）
    ↑
    │ 提供预测数据
    │
Energy Optimizer ←── 依赖 Thermal Graph + Predictive AI + Grid Interface
    ↑
    │ 发送调度指令
    │
Device Manager ←── 接收并执行指令

Safety Controller ←── 独立于所有模块，监听所有消息
```

---

## 9. 部署模式

### 9.1 家庭级部署（最小）

```
单台设备运行所有模块：
┌──────────────────────────┐
│  树莓派 / 工业PC          │
│                          │
│  - Device Manager        │
│  - Thermal Graph (简化)  │
│  - Predictive AI (规则)  │
│  - Energy Optimizer      │
│  - Grid Interface        │
│  - Safety Controller     │ ← 独立MCU
│  - MQTT Broker           │
│  - 时序数据库             │
└──────────────────────────┘
```

### 9.2 社区级部署

```
┌──────────────────────────────────────────┐
│  社区服务器（工业PC / 小型服务器）          │
│                                          │
│  - Device Manager (多家庭)               │
│  - Thermal Graph (完整版)                │
│  - Predictive AI (ML模型)               │
│  - Energy Optimizer (高级优化)           │
│  - Grid Interface                        │
│                                          │
│  每个家庭：                               │
│  - Edge Controller (ESP32/RPi)           │
│  - Safety Controller (独立MCU)           │
└──────────────────────────────────────────┘
```

### 9.3 云端 + 边缘混合部署

```
云端：
  - Predictive AI（需要GPU）
  - 高级优化算法
  - 数据分析
  - 模型训练

边缘：
  - Device Manager
  - Thermal Graph（简化版）
  - Energy Optimizer（规则版）
  - Safety Controller
  - 断网自主运行
```

---

## 10. 技术选型建议

| 组件 | 推荐技术 | 说明 |
|-----|---------|------|
| 消息总线 | MQTT / NATS | 轻量级、高性能 |
| 时序数据库 | TimescaleDB / InfluxDB | 能源数据时序存储 |
| 图计算 | NetworkX / Neo4j | 热流图计算 |
| ML框架 | PyTorch / ONNX Runtime | 预测模型 |
| 容器化 | Docker / K3s | 模块化部署 |
| API网关 | gRPC / REST | 模块间通信 |
| 前端 | Vue.js / React | 管理界面 |

---

**文档版本**: v1.0
**最后更新**: 2025-05-09
**维护者**: OpenThermalNet 项目组
