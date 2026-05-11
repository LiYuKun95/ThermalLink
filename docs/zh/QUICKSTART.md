# 快速开始指南

本指南帮助您运行 ThermalLink 模拟器，体验 OTP 的实际效果。

---

## 前置条件

- 已安装 Docker 和 Docker Compose
- 已安装 Git
- 终端/命令行访问权限

---

## 快速开始

```bash
# 克隆仓库
git clone https://github.com/yourusername/ThermalLink.git
cd ThermalLink

# 启动模拟环境
docker compose up -d

# 检查运行中的容器
docker compose ps
```

预期输出：
```
NAME                 STATUS    PORTS
otn-mosquitto        running   1883/tcp, 9001/tcp
otn-heatpump-sim     running
otn-price-sim        running
otn-dashboard        running   0.0.0.0:8080->80/tcp
```

---

## 访问仪表盘

打开浏览器并访问：

```
http://localhost:8080
```

您将看到：
- 实时热泵遥测数据
- 模拟电价
- 热储能状态
- 控制按钮

---

## 测试协议

### 订阅遥测数据

```bash
# 订阅所有 L1 遥测消息
docker exec -it otn-mosquitto mosquitto_sub -h localhost -t "otn/+/L1/telemetry" -v

# 预期输出：
# otn/home/hp_001/L1/telemetry {"otp_version":"0.1","layer":"L1",...}
```

### 发送控制命令

```bash
# 设置目标温度为 50°C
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

### 订阅价格数据

```bash
# 订阅电价更新
docker exec -it otn-mosquitto mosquitto_sub -h localhost -t "otn/grid/price/L4/telemetry" -v
```

---

## 理解模拟

### 模拟设备

| 设备 | MQTT 主题 | 描述 |
|------|-----------|------|
| 热泵 | `otn/home/hp_001/...` | 空气源热泵 |
| 热储能 | `otn/home/ts_001/...` | 200L 水箱 |
| 价格源 | `otn/grid/price/...` | 动态电价 |

### 模拟速度

模拟默认以 60 倍实时速度运行：
- 1 秒真实时间 = 1 分钟模拟时间
- 完整的一天周期在 24 分钟内完成

更改速度：
```bash
docker compose down
SIMULATION_SPEED=120 docker compose up -d  # 120 倍速度
```

---

## 架构概览

```
┌─────────────────────────────────────────────────────────────┐
│                    Docker Compose                            │
│                                                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  Mosquitto  │  │  模拟器     │  │  仪表盘     │         │
│  │   (MQTT)    │◄─┤  (设备)     │──►│   (Web)     │         │
│  │   :1883     │  │             │  │    :8080    │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
│         ▲                                                   │
│         │ OTP 消息                                          │
│         ▼                                                   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              您的应用                                │   │
│  │  (订阅主题、发送命令、构建逻辑)                       │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## 下一步

1. **探索协议** — 阅读 [OTP v0.1 规范](../../protocol/otp-v0.1.md)
2. **构建自己的模拟器** — 使用模拟器作为模板
3. **集成真实设备** — 参见 [兼容性指南](COMPATIBILITY.md)
4. **加入社区** — 参与 GitHub Discussions

---

## 故障排除

### 容器无法启动

```bash
# 检查日志
docker compose logs mosquitto
docker compose logs simulator-heatpump

# 重启
docker compose restart
```

### 无法连接 MQTT

```bash
# 验证 Mosquitto 是否运行
docker compose ps mosquitto

# 测试连接
docker exec -it otn-mosquitto mosquitto_sub -h localhost -t "#" -v
```

### 仪表盘无法加载

```bash
# 检查仪表盘日志
docker compose logs dashboard

# 重新构建仪表盘
docker compose up -d --build dashboard
```

---

## 清理

```bash
# 停止所有容器
docker compose down

# 删除卷
docker compose down -v

# 删除镜像
docker compose down --rmi all
```

---

**文档版本**: v1.0
