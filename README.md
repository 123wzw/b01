# 分布式温室环境监控系统

一个完整的分布式温室环境监控系统，包含后端API、前端管理后台和LoRa传感器模拟程序。

## 系统架构

- **前端**: Vue 3 + Vite + Chart.js
- **后端**: Python Flask + SQLAlchemy
- **数据库**: SQLite
- **传感器**: LoRa 模拟程序

## 功能特性

### 📊 实时数据看板
- 显示实时温度、湿度、光照强度
- 显示传感器ID和更新时间
- 自动刷新数据（每30秒）

### 📈 历史数据分析
- 时间范围选择：最近24小时、7天、30天
- 数据类型筛选：温度、湿度、光照强度
- 折线图可视化展示数据变化趋势
- 数据统计摘要（数据点数、时间范围）

### 📡 设备状态监控
- LoRa网关在线状态显示
- 5个传感器在线状态显示
- 网关连接传感器数量统计
- 最后心跳时间显示

### ⚙️ 网关配置管理
- 可修改传感器上报间隔（30秒至1小时）
- 可修改网关心跳间隔（30秒至10分钟）
- 配置动态生效（传感器10秒内应用新配置）
- 配置保存状态反馈

### 后端API
- `GET /api/v1/sensor/data` - 获取传感器历史数据
- `GET /api/v1/sensor/latest` - 获取最新传感器数据
- `GET /api/v1/sensor/history` - 按时间范围查询历史数据
- `GET /api/v1/gateway/status` - 获取网关状态
- `POST /api/v1/gateway/status` - 更新网关状态
- `GET /api/v1/gateway/config` - 获取网关配置
- `POST /api/v1/gateway/config` - 更新网关配置
- 支持并发请求处理

### 数据库
- 传感器数据表：传感器ID、数据类型、数值、上报时间
- 网关状态表：网关ID、在线状态、最后心跳时间、传感器数量
- 网关配置表：上报间隔配置、自动更新时间戳

## 项目结构

```
b01/
├── backend/              # 后端Flask API
│   ├── app.py          # 主应用文件
│   ├── models.py       # 数据库模型
│   └── requirements.txt # Python依赖
├── frontend/            # 前端Vue 3应用
│   ├── src/
│   │   ├── App.vue    # 主组件（实时数据+历史图表+配置）
│   │   ├── main.js    # 入口文件
│   │   └── style.css  # 样式文件
│   ├── index.html      # HTML模板
│   ├── package.json    # Node依赖
│   └── vite.config.js  # Vite配置
└── lora-simulator/      # LoRa传感器模拟
    ├── simulator.py    # 模拟程序（支持动态配置）
    └── requirements.txt # Python依赖
```

## 快速开始

### 1. 安装依赖并启动后端API

```bash
cd backend
pip install flask flask-cors flask-sqlalchemy
python app.py
```

后端将在 `http://localhost:5000` 启动

**数据库自动初始化：**
- 首次启动自动创建所有数据表
- 自动生成默认网关配置
- 自动生成7天历史测试数据（便于演示）

### 2. 启动前端应用

```bash
cd frontend
npm install
npm run dev
```

前端将在 `http://localhost:5173` 启动

### 3. 启动LoRa传感器模拟（可选）

```bash
cd lora-simulator
pip install requests
python simulator.py
```

**模拟程序特性：**
- 5个传感器并发发送数据
- 自动获取网关配置（每10秒刷新）
- 配置变更时自动调整上报频率
- 详细日志输出便于调试

## API接口说明

### 传感器数据接口

**POST /api/v1/sensor/data**
- 接收传感器上报的环境数据
- 请求体示例：
```json
{
  "sensor_id": "sensor-001",
  "data_type": "temperature",
  "value": 25.5
}
```

**GET /api/v1/sensor/data**
- 获取传感器历史数据
- 查询参数：
  - `limit`: 返回数据条数（默认100）
  - `sensor_id`: 按传感器ID过滤
  - `data_type`: 按数据类型过滤

**GET /api/v1/sensor/latest**
- 获取各类型传感器的最新数据

**GET /api/v1/sensor/history**
- 按时间范围查询历史数据
- 查询参数：
  - `time_range`: 24h / 7d / 30d
  - `sensor_id`: 按传感器ID过滤（可选）
  - `data_type`: 按数据类型过滤（可选）
- 返回数据按类型聚合，便于前端图表展示

### 网关状态接口

**POST /api/v1/gateway/status**
- 更新网关在线状态
- 请求体示例：
```json
{
  "gateway_id": "lora-gateway-001",
  "is_online": true,
  "sensors_count": 5
}
```

**GET /api/v1/gateway/status**
- 获取所有网关的状态信息

### 网关配置接口

**GET /api/v1/gateway/config**
- 获取指定网关的配置信息
- 查询参数：`gateway_id`（默认：lora-gateway-001）

**POST /api/v1/gateway/config**
- 更新网关配置
- 请求体示例：
```json
{
  "gateway_id": "lora-gateway-001",
  "sensor_interval": 300,
  "report_interval": 60
}
```
- `sensor_interval`: 传感器数据上报间隔（秒）
- `report_interval`: 网关心跳上报间隔（秒）

## 数据类型说明

| 类型 | 单位 | 范围 | 说明 |
|------|------|------|------|
| temperature | °C | 20-35 | 环境温度 |
| humidity | % | 40-80 | 相对湿度 |
| light | Lux | 1000-10000 | 光照强度 |

## 技术亮点

1. **并发处理**: Flask多线程模式支持5个传感器同时上报数据
2. **实时更新**: 前端每30秒自动刷新数据，提供实时监控体验
3. **响应式设计**: 适配不同屏幕尺寸，移动端友好
4. **数据持久化**: SQLite存储所有历史数据，支持多时间范围查询
5. **动态配置**: 网关配置实时生效，无需重启传感器程序
6. **数据可视化**: 使用Chart.js实现漂亮的折线图，支持多维度数据展示
7. **模块化架构**: 前后端分离，易于维护和扩展

## 前端界面说明

### 数据卡片
- 🌡️ 温度卡片：红色渐变图标，显示当前温度值
- 💧 湿度卡片：蓝色渐变图标，显示当前湿度值  
- ☀️ 光照强度卡片：黄色渐变图标，显示当前光照值

### 历史图表区域
- 时间范围选择器：快速切换24小时/7天/30天视图
- 数据类型筛选器：可单独查看某一数据类型
- 三条折线图：分别展示温度、湿度、光照强度变化趋势
- 数据摘要栏：显示数据点数和当前时间范围

### 设备状态列表
- LoRa网关：紫色渐变背景高亮显示
- 状态指示器：绿色圆点表示在线，红色表示离线
- 传感器列表：显示5个传感器的类型和在线状态

### 网关配置区域
- 下拉选择器：快速选择预定义的时间间隔
- 保存按钮：一键应用新配置
- 当前配置显示：展示传感器上报间隔、网关心跳间隔、最后更新时间
- 操作反馈：配置保存成功/失败的消息提示

## 注意事项

- 确保Python版本 >= 3.7
- 确保Node.js版本 >= 16
- 启动顺序：先启动后端API，再启动前端和传感器模拟程序
- Windows系统如遇到PowerShell执行策略问题，请使用CMD或修改执行策略
- 首次启动后端会自动生成7天历史测试数据，便于功能演示
- 修改网关配置后，传感器模拟程序会在10秒内自动应用新配置
