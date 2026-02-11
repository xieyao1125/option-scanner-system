# Option Scanner System

> 基于长桥 API 的智能期权自动筛选系统

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Vue](https://img.shields.io/badge/Vue-3.3+-green.svg)](https://vuejs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-teal.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 📖 项目概述

Option Scanner System 是一个全自动的期权筛选系统，专注于发现"回调后性价比高的期权"机会。

### 核心价值

- 🎯 **自动化监控**: 无需盯盘，系统自动扫描
- 📊 **智能评分**: 多维度评分算法，精准筛选
- 🔔 **实时通知**: 邮件/Webhook 即时提醒
- 📈 **回测分析**: 验证策略有效性
- ⚡ **高性能**: 异步处理，快速响应

### 工作原理

```
监控股票 → 检测回调 → 筛选期权 → 计算评分 → 发送通知
```

1. **回调检测**: 单日跌幅 ≥4% 或 3日跌幅 ≥8% 或跌破 EMA
2. **期权筛选**: Call 期权，DTE 45-75天，Delta 0.30-0.45
3. **IV 分析**: Black-Scholes 模型计算隐含波动率
4. **智能评分**: Delta、DTE、IV、成交量多维度评分
5. **自动通知**: 高分期权自动推送

## 🚀 快速开始

### 方式一: Docker (推荐)

```bash
# 克隆项目
git clone <repository-url>
cd option-scanner-system

# 一键启动
docker compose up -d

# 访问应用
# 前端: http://localhost:3000
# 后端: http://localhost:8000/docs
```

### 方式二: 手动安装

#### 1. 后端启动

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 填入长桥 API 密钥

# 启动服务
uvicorn app.main:app --reload
```

#### 2. 前端启动

```bash
cd frontend
npm install
npm run dev
```

#### 3. 数据库初始化

```bash
mysql -u root -p < database/init.sql
```

详细步骤请查看 [快速开始指南](QUICKSTART.md)

## 📚 文档

- [快速开始](QUICKSTART.md) - 5分钟快速体验
- [部署指南](DEPLOYMENT.md) - 生产环境部署
- [架构文档](ARCHITECTURE.md) - 系统架构设计
- [功能清单](FEATURES.md) - 完整功能列表
- [项目结构](PROJECT_STRUCTURE.md) - 代码组织结构

## 🎯 核心功能

### 1. 期权监测

- 多股票同时监控
- 自定义筛选条件
- 实时扫描结果
- 详细期权信息展示

### 2. 智能评分

| 维度 | 权重 | 说明 |
|------|------|------|
| Delta | 30% | 越接近 0.4 越好 |
| DTE | 25% | 越接近 60天 越好 |
| IV | 25% | 越低越好 (便宜) |
| 成交量 | 20% | 越高越好 (流动性) |

### 3. 回调检测

- 单日跌幅 ≤ -4%
- 3日累计跌幅 ≤ -8%
- 跌破 EMA20
- 跌破 EMA30

### 4. 通知系统

- 📧 邮件通知 (支持多收件人)
- 🔗 Webhook (企业微信/飞书/自定义)
- ⏰ 定时扫描 (默认 15 分钟)
- 🎚️ 可配置评分阈值

### 5. 回测分析

- 历史数据回测
- 成功率统计
- 收益率分析
- 策略优化建议

## 🛠️ 技术栈

### 后端

- **框架**: FastAPI
- **数据库**: MySQL 8.0
- **ORM**: SQLAlchemy
- **缓存**: Redis
- **任务调度**: APScheduler
- **数据分析**: Pandas, NumPy, SciPy
- **日志**: Loguru

### 前端

- **框架**: Vue 3 (Composition API)
- **构建工具**: Vite
- **UI 组件**: Element Plus
- **路由**: Vue Router
- **状态管理**: Pinia
- **HTTP 客户端**: Axios

### 数据源

- **长桥 OpenAPI**: 股票行情、期权链数据

## 📊 系统架构

```
┌─────────────┐
│   Vue 3     │  前端界面
│  Frontend   │
└──────┬──────┘
       │ HTTP/REST
┌──────▼──────┐
│   FastAPI   │  后端服务
│   Backend   │
└──────┬──────┘
       │
   ┌───┴───┬────────┬─────────┐
   │       │        │         │
┌──▼──┐ ┌─▼──┐  ┌──▼───┐  ┌─▼────┐
│MySQL│ │Redis│ │长桥API│ │SMTP  │
└─────┘ └────┘  └──────┘  └──────┘
```

详细架构请查看 [架构文档](ARCHITECTURE.md)

## 🔧 配置说明

### 长桥 API 配置

1. 访问 [长桥开放平台](https://open.longbridgeapp.com)
2. 创建应用获取密钥
3. 在 `.env` 文件配置:

```env
LONGBRIDGE_APP_KEY=your_app_key
LONGBRIDGE_APP_SECRET=your_app_secret
LONGBRIDGE_ACCESS_TOKEN=your_access_token
```

### 邮件通知配置

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
```

### Webhook 配置

```env
WEBHOOK_ENABLED=True
WEBHOOK_URL=https://your-webhook-url
```

## 📸 界面预览

### 期权监测页面
- 股票选择和筛选参数配置
- 扫描结果表格展示
- 评分可视化

### 回测分析页面
- 时间范围选择
- 统计数据展示
- 交易记录详情

### 系统配置页面
- 股票监控列表管理
- 通知方式配置
- 系统参数设置

## 🎓 使用示例

### 1. 添加监控股票

```python
# 通过 API
POST /api/v1/stocks/
{
  "symbol": "AAPL",
  "name": "Apple Inc.",
  "is_active": true
}
```

### 2. 扫描期权

```python
# 通过 API
POST /api/v1/options/scan
{
  "symbols": ["AAPL", "TSLA"],
  "min_dte": 45,
  "max_dte": 75,
  "min_delta": 0.30,
  "max_delta": 0.45,
  "min_volume": 100,
  "min_open_interest": 500
}
```

### 3. 获取候选期权

```python
# 通过 API
GET /api/v1/options/candidates?limit=50
```

## 🔍 核心算法

### Black-Scholes 期权定价

```python
Call Price = S * N(d1) - K * e^(-rT) * N(d2)
d1 = [ln(S/K) + (r + σ²/2)T] / (σ√T)
d2 = d1 - σ√T
```

### 隐含波动率计算

使用牛顿法反推 IV:

```python
σ_new = σ_old + (Market_Price - BS_Price) / Vega
```

### 评分算法

```python
Score = Σ(维度分数 × 权重)
     = Delta_Score × 0.30
     + DTE_Score × 0.25
     + IV_Score × 0.25
     + Volume_Score × 0.20
```

## 📈 性能指标

- API 响应时间: < 500ms
- 扫描速度: 10 股票/分钟
- 并发支持: 100+ 请求/秒
- 数据库查询: 索引优化，< 100ms

## 🤝 贡献指南

欢迎贡献代码、报告问题或提出建议！

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📝 开发计划

### 短期 (v1.1)
- [ ] 用户认证系统
- [ ] 真实回测引擎
- [ ] 更多技术指标
- [ ] 单元测试覆盖

### 中期 (v1.2)
- [ ] Put 期权支持
- [ ] WebSocket 实时推送
- [ ] 移动端适配
- [ ] 多语言支持

### 长期 (v2.0)
- [ ] 机器学习预测
- [ ] 策略回测平台
- [ ] 社区分享功能
- [ ] 云端部署版本

## ⚠️ 免责声明

本系统仅供学习和研究使用，不构成任何投资建议。

期权交易存在风险，请谨慎决策，自行承担投资风险。

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/) - 现代化的 Python Web 框架
- [Vue.js](https://vuejs.org/) - 渐进式 JavaScript 框架
- [Element Plus](https://element-plus.org/) - Vue 3 UI 组件库
- [长桥证券](https://longbridgeapp.com/) - 提供 OpenAPI 支持

## 📞 联系方式

- 项目主页: [GitHub Repository]
- 问题反馈: [Issues]
- 邮件: your-email@example.com

---

⭐ 如果这个项目对你有帮助，请给个 Star！

Made with ❤️ by Option Scanner Team
