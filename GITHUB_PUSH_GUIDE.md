# GitHub 推送指南

本指南说明如何将 ThermalLink 项目推送到您的 GitHub 仓库。

---

## 准备工作

### 1. 在 GitHub 上创建新仓库

1. 访问 https://github.com/new
2. 仓库名称填写：`ThermalLink`
3. 选择公开或私有
4. **不要**勾选 "Initialize this repository with a README"
5. 点击 "Create repository"

### 2. 获取仓库 URL

创建后，GitHub 会显示类似以下的命令：

```bash
# HTTPS 方式
git remote add origin https://github.com/YOUR_USERNAME/ThermalLink.git

# 或 SSH 方式
git remote add origin git@github.com:YOUR_USERNAME/ThermalLink.git
```

---

## 推送项目

### 方式一：命令行推送

在项目目录中执行：

```bash
# 进入项目目录
cd /path/to/ThermalLink

# 添加远程仓库（替换 YOUR_USERNAME 为您的 GitHub 用户名）
git remote add origin https://github.com/YOUR_USERNAME/ThermalLink.git

# 推送代码
git branch -M main
git push -u origin main
```

### 方式二：使用 GitHub Desktop

1. 打开 GitHub Desktop
2. File → Add local repository
3. 选择 ThermalLink 文件夹
4. 点击 "Publish repository"

### 方式三：使用 VS Code

1. 打开 ThermalLink 文件夹
2. 点击左侧源代码管理图标
3. 点击 "..." → "Remote" → "Add Remote"
4. 输入 GitHub 仓库 URL
5. 点击 "Publish Branch"

---

## 验证推送

推送完成后，访问：

```
https://github.com/YOUR_USERNAME/ThermalLink
```

您应该能看到所有文件和提交历史。

---

## 项目结构

推送后，您的 GitHub 仓库将包含：

```
ThermalLink/
├── README.md                      # 英文主文档
├── LICENSE                        # Apache 2.0 许可证
├── GOVERNANCE.md                  # 项目治理规范
├── ROADMAP.md                     # 开发路线图
├── docker-compose.yml             # Docker 快速启动
├── GITHUB_PUSH_GUIDE.md           # 本指南
├── protocol/
│   └── otp-v0.1.md               # OTP 协议规范
├── docs/
│   ├── en/                        # 英文文档
│   │   ├── ARCHITECTURE_PRINCIPLES.md
│   │   ├── COMPATIBILITY.md
│   │   ├── ENERGY_OS.md
│   │   ├── NON_GOALS.md
│   │   ├── QUICKSTART.md
│   │   ├── SAFETY_GUARD.md
│   │   └── SYSTEM_ARCHITECTURE.md
│   └── zh/                        # 中文文档
│       ├── README.md
│       ├── ARCHITECTURE_PRINCIPLES.md
│       ├── COMPATIBILITY.md
│       ├── NON_GOALS.md
│       ├── QUICKSTART.md
│       └── SAFETY_GUARD.md
├── simulator/                     # 模拟器代码
│   ├── simulator.py
│   ├── price_simulator.py
│   ├── Dockerfile
│   ├── Dockerfile.price
│   └── mosquitto.conf
└── tools/                         # 工具
    └── otp-cli.py                # OTP CLI 工具
```

---

## 后续步骤

推送完成后，您可以：

1. **设置 GitHub Pages**（可选）
   - Settings → Pages → Source → main branch
   - 可用于展示项目文档

2. **启用 Discussions**（可选）
   - Settings → Features → Discussions
   - 用于技术讨论

3. **添加 Topics**（推荐）
   - 点击仓库页面右侧的齿轮图标
   - 添加：energy, iot, heat-pump, protocol, mqtt

4. **创建 Release**（可选）
   - 右侧 Releases → Create a new release
   - 标记为 v0.1.0-alpha

---

## 故障排除

### 认证问题

如果提示输入密码，使用 Personal Access Token：

1. 访问 https://github.com/settings/tokens
2. 生成新 token（勾选 repo 权限）
3. 使用 token 作为密码

### 推送被拒绝

```bash
# 如果远程仓库已有内容，先拉取
git pull origin main --rebase
git push origin main
```

### 大文件问题

如果遇到大文件推送失败，检查是否有不应提交的文件：

```bash
# 查看大文件
git rev-list --objects --all | git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' | awk '/^blob/ {print $3, $4}' | sort -rn | head -20
```

---

**如有问题，请参考 GitHub 官方文档：**
https://docs.github.com/en/get-started/quickstart
