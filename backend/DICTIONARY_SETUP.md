## 行情命名词典系统 - 快速设置指南

## 📋 概述

行情命名词典系统用于管理所有行情相关的枚举和常量定义，包括：
- 交易状态 (TradeStatus)
- 交易时段 (TradeSession)
- K线周期 (Period)
- 复权类型 (AdjustType)
- 订阅类型 (SubType)
- 计算指标 (CalcIndex)
- 标的板块 (Board)

---

## 🚀 快速开始

### 1. 初始化数据库

```bash
cd backend
python init_dictionaries.py
```

**输出示例**:
```
============================================================
初始化行情命名词典数据
============================================================

✓ 字典数据初始化完成

字典数据统计:
--------------------------------------------------
  AdjustType                3 条
  Board                    24 条
  CalcIndex                40 条
  Period                   18 条
  SubType                   5 条
  TradeSession              4 条
  TradeStatus              11 条
--------------------------------------------------
  总计                    105 条

✓ 初始化成功!
```

### 2. 测试 API

```bash
python test_dictionaries.py
```

### 3. 查看 API 文档

访问 Swagger UI:
```
http://localhost:8000/docs
```

在 "dictionaries" 标签下查看所有字典 API。

---

## 📡 API 使用示例

### 获取所有交易状态

```bash
curl "http://localhost:8000/api/v1/dictionaries/category/TradeStatus"
```

### 获取所有计算指标

```bash
curl "http://localhost:8000/api/v1/dictionaries/category/CalcIndex"
```

### 查询单个字典项

```bash
curl "http://localhost:8000/api/v1/dictionaries/lookup/TradeStatus/0/name"
```

### 批量查询

```bash
curl -X POST "http://localhost:8000/api/v1/dictionaries/batch-lookup" \
  -H "Content-Type: application/json" \
  -d '[
    {"category": "TradeStatus", "code": 0},
    {"category": "Period", "code": 1000}
  ]'
```

---

## 🐍 Python 代码示例

### 方式 1: 直接调用 API

```python
import requests

# 获取交易状态字典
response = requests.get(
    "http://localhost:8000/api/v1/dictionaries/category/TradeStatus"
)
trade_statuses = response.json()

# 创建映射
status_map = {item['code']: item['name'] for item in trade_statuses}
print(status_map[0])  # 输出: 正常交易
```

### 方式 2: 使用字典服务（推荐）

```python
from app.services.dictionary_service import dictionary_service
from app.core.database import get_db

# 初始化（应用启动时执行一次）
db = next(get_db())
dictionary_service.load_cache(db)

# 使用缓存查询（快速）
name = dictionary_service.get_name("TradeStatus", 0)
print(name)  # 输出: 正常交易

# 获取完整字典对象
dictionary = dictionary_service.get_dictionary("Period", 1000)
print(dictionary.name)  # 输出: 日K线
print(dictionary.description)  # 输出: 日K线

# 获取整个类别
calc_indexes = dictionary_service.get_category("CalcIndex")
for item in calc_indexes:
    print(f"{item.code}: {item.name}")
```

---

## 📊 字典类别说明

### 1. TradeStatus - 交易状态

用于标识股票的交易状态。

**常用值**:
- 0: 正常交易
- 1: 停牌
- 2: 退市

**使用场景**:
```python
# 在显示股票信息时
trade_status_name = dictionary_service.get_name("TradeStatus", stock.trade_status)
print(f"交易状态: {trade_status_name}")
```

### 2. Period - K线周期

用于指定 K 线的时间周期。

**常用值**:
- 1: 一分钟
- 5: 五分钟
- 15: 十五分钟
- 60: 六十分钟
- 1000: 日K线
- 2000: 周K线
- 3000: 月K线

**使用场景**:
```python
# 在 K 线查询时
period_name = dictionary_service.get_name("Period", period_code)
print(f"K线周期: {period_name}")
```

### 3. CalcIndex - 计算指标

用于指定要获取的计算指标。

**常用值**:
- 1: 最新价
- 3: 涨跌幅
- 4: 成交量
- 13: 市盈率(TTM)
- 14: 市净率

**使用场景**:
```python
# 在股票筛选时
calc_indexes = [1, 3, 4, 13, 14]  # 最新价、涨跌幅、成交量、PE、PB

# 显示指标名称
for code in calc_indexes:
    name = dictionary_service.get_name("CalcIndex", code)
    print(f"指标 {code}: {name}")
```

---

## 🔧 在现有代码中集成

### 1. 在应用启动时加载缓存

编辑 `backend/app/main.py`:

```python
from app.services.dictionary_service import dictionary_service
from app.core.database import get_db

@app.on_event("startup")
async def startup_event():
    """启动事件"""
    logger.info(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} 启动中...")
    
    # 加载字典缓存
    try:
        db = next(get_db())
        dictionary_service.load_cache(db)
        logger.info("✓ 字典缓存加载完成")
    except Exception as e:
        logger.error(f"加载字典缓存失败: {e}")
```

### 2. 在 API 响应中添加字典名称

```python
from app.services.dictionary_service import dictionary_service

@router.get("/{symbol}/candlesticks")
async def get_candlesticks(symbol: str, period: int):
    # 获取 K 线数据
    data = await longbridge_client.get_candlesticks(symbol, period, ...)
    
    # 添加周期名称
    period_name = dictionary_service.get_name("Period", period)
    data["period_name"] = period_name
    
    return data
```

### 3. 在前端显示时使用

```javascript
// 前端调用 API 获取字典
async function getTradeStatusName(code) {
  const response = await fetch(
    `/api/v1/dictionaries/lookup/TradeStatus/${code}/name`
  )
  const data = await response.json()
  return data.name
}

// 使用
const statusName = await getTradeStatusName(0)
console.log(statusName)  // 输出: 正常交易
```

---

## 📝 数据维护

### 添加新的字典项

```python
import requests

new_item = {
    "category": "TradeStatus",
    "code": 11,
    "name": "新状态",
    "description": "新的交易状态",
    "protobuf_name": "NEW_STATUS",
    "is_active": True,
    "sort_order": 11
}

response = requests.post(
    "http://localhost:8000/api/v1/dictionaries/",
    json=new_item
)
```

### 更新字典项

```python
update_data = {
    "description": "更新后的描述"
}

response = requests.put(
    f"http://localhost:8000/api/v1/dictionaries/{dictionary_id}",
    json=update_data
)
```

### 禁用字典项（软删除）

```python
update_data = {
    "is_active": False
}

response = requests.put(
    f"http://localhost:8000/api/v1/dictionaries/{dictionary_id}",
    json=update_data
)
```

---

## 🔍 故障排查

### 问题 1: 初始化失败

**错误**: `数据库连接失败`

**解决**:
1. 检查 `.env` 文件中的数据库配置
2. 确保 MySQL 服务已启动
3. 确保数据库已创建

### 问题 2: 查询返回空

**错误**: `未找到类别为 XXX 的字典数据`

**解决**:
1. 确认已运行 `init_dictionaries.py`
2. 检查数据库中是否有数据：
   ```sql
   SELECT COUNT(*) FROM dictionaries;
   ```

### 问题 3: 缓存未生效

**错误**: 查询很慢

**解决**:
1. 确认已在应用启动时调用 `dictionary_service.load_cache(db)`
2. 检查缓存状态：
   ```python
   stats = dictionary_service.get_cache_stats()
   print(stats)
   ```

---

## 📚 相关文档

- [DICTIONARY_API.md](../DICTIONARY_API.md) - 完整 API 文档
- [Swagger UI](http://localhost:8000/docs) - 交互式 API 文档

---

**版本**: v1.0.0  
**更新日期**: 2026-01-07
