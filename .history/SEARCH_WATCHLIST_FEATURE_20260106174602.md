# 股票搜索与关注功能

## 功能概述

新增了两个菜单功能：
1. **搜索** - 搜索股票并查看实时价格
2. **关注列表** - 管理已关注的股票

## 功能特性

### 1. 搜索功能 (`/search`)

#### 功能描述
- 支持多个股票代码同时搜索
- 提供常见股票快速选择
- 支持手动输入任意股票代码
- 实时获取股票价格信息
- 一键关注感兴趣的股票

#### 显示字段
- **股票代码** (Symbol)
- **英文名称** (Name EN)
- **中文名称** (Name CN)
- **最新价** (Last Price)
- **昨收价** (Previous Close)
- **开盘价** (Open Price)
- **夜盘价格** (Overnight Price) - 显示盘后或夜盘交易价格

#### 操作
- **关注按钮** - 点击后将股票添加到关注列表
- 已关注的股票会显示"已关注"标签

#### 使用方法
1. 在搜索框中输入股票代码（如 AAPL, TSLA）
2. 可以从下拉列表选择常见股票
3. 支持多选，按回车添加
4. 点击"搜索"按钮
5. 查看搜索结果卡片
6. 点击"关注"按钮添加到关注列表

### 2. 关注列表功能 (`/watchlist`)

#### 功能描述
- 显示所有已关注的股票
- 实时更新价格信息
- 显示涨跌幅和涨跌额
- 支持取消关注
- 支持刷新价格

#### 显示字段
与搜索结果保持一致：
- **股票代码** (Symbol)
- **英文名称** (Name EN)
- **中文名称** (Name CN)
- **最新价** (Last Price)
- **昨收价** (Previous Close)
- **开盘价** (Open Price)
- **夜盘价格** (Overnight Price)

#### 额外显示
- **涨跌额** - 相对昨收价的涨跌金额
- **涨跌幅** - 相对昨收价的涨跌百分比
- 涨跌颜色标识（绿色上涨，红色下跌）

#### 操作
- **刷新按钮** - 刷新所有股票的最新价格
- **取消关注按钮** - 从关注列表中移除股票

#### 使用方法
1. 访问"关注列表"菜单
2. 查看所有已关注股票的实时信息
3. 点击"刷新"更新价格
4. 点击"取消关注"移除不需要的股票

## 数据库设计

### watchlist 表

```sql
CREATE TABLE watchlist (
    id INT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL UNIQUE COMMENT '股票代码',
    name_en VARCHAR(100) COMMENT '英文名称',
    name_cn VARCHAR(100) COMMENT '中文名称',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_symbol (symbol),
    INDEX idx_created_at (created_at)
);
```

## API 接口

### 后端接口

#### 1. 搜索股票
```
POST /api/v1/watchlist/search
Body: ["AAPL", "TSLA", "NVDA"]
```

#### 2. 获取关注列表
```
GET /api/v1/watchlist/
```

#### 3. 获取关注列表（含价格）
```
GET /api/v1/watchlist/with-prices
```

#### 4. 添加到关注列表
```
POST /api/v1/watchlist/
Body: {
  "symbol": "AAPL",
  "name_en": "Apple Inc.",
  "name_cn": "苹果公司"
}
```

#### 5. 取消关注
```
DELETE /api/v1/watchlist/{id}
```

### 前端 API 封装

位置：`frontend/src/api/watchlist.js`

```javascript
import { searchStocks, getWatchlist, getWatchlistWithPrices, 
         addToWatchlist, removeFromWatchlist } from '@/api/watchlist'
```

## 文件结构

### 后端文件
```
backend/
├── app/
│   ├── models/
│   │   └── watchlist.py          # 关注列表数据模型
│   ├── schemas/
│   │   └── watchlist.py          # 关注列表数据验证
│   └── api/v1/endpoints/
│       └── watchlist.py          # 关注列表 API 接口
```

### 前端文件
```
frontend/
├── src/
│   ├── views/
│   │   ├── Search.vue            # 搜索页面
│   │   └── Watchlist.vue         # 关注列表页面
│   ├── api/
│   │   └── watchlist.js          # API 接口封装
│   └── router/
│       └── index.js              # 路由配置（已更新）
```

### 数据库文件
```
database/
└── init.sql                      # 数据库初始化脚本（已更新）
```

## 界面设计

### 设计风格
- 采用卡片式布局展示股票信息
- 玻璃态效果（Glassmorphism）
- 响应式网格布局
- 平滑的动画过渡效果

### 颜色方案
- 主色调：紫蓝渐变 (#667eea - #764ba2)
- 上涨：绿色 (#67C23A)
- 下跌：红色 (#F56C6C)
- 中性：灰色 (#909399)

## 使用示例

### 搜索股票
1. 访问 http://localhost:3000/search
2. 输入 "AAPL, TSLA, NVDA"
3. 点击搜索
4. 查看结果并点击"关注"

### 管理关注列表
1. 访问 http://localhost:3000/watchlist
2. 查看所有已关注股票
3. 点击"刷新"更新价格
4. 点击"取消关注"移除股票

## 注意事项

1. **API 限制**
   - 长桥 API 有调用频率限制
   - 建议不要频繁刷新价格

2. **数据准确性**
   - 价格数据来自长桥 API
   - 夜盘价格可能不是所有股票都有

3. **错误处理**
   - 如果股票代码不存在，会显示基本信息
   - 网络错误会有友好提示

4. **性能优化**
   - 搜索结果使用卡片式布局
   - 支持响应式设计
   - 加载状态有骨架屏提示

## 未来改进

- [ ] 添加股票名称自动补全
- [ ] 支持批量导入关注列表
- [ ] 添加价格预警功能
- [ ] 支持自定义排序
- [ ] 添加股票分组功能
- [ ] 集成更多市场数据（K线图、技术指标等）

## 技术栈

### 后端
- FastAPI
- SQLAlchemy
- Longport SDK
- Pydantic

### 前端
- Vue 3
- Element Plus
- Vue Router
- Axios

## 测试

访问以下 URL 测试功能：
- 搜索页面：http://localhost:3000/search
- 关注列表：http://localhost:3000/watchlist
- API 文档：http://localhost:8000/docs

## 故障排除

### 问题：无法连接数据库
**解决方案**：检查 MySQL 是否运行，确认 `.env` 配置正确

### 问题：长桥 API 调用失败
**解决方案**：检查 API 密钥是否正确，网络是否正常

### 问题：前端无法加载
**解决方案**：确认后端服务运行在 8000 端口，检查代理配置

---

**版本**: 1.0.0  
**更新日期**: 2026-01-06  
**作者**: Option Scanner Team
