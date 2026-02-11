# API 与字典系统集成说明

## 📋 概述

本文档说明如何将 API 接口参数与字典系统集成，实现参数值的统一管理和查询。

---

## 🔄 更新内容

### 1. API 端点参数说明更新

所有接口的参数说明现在都引用字典系统，用户可以通过字典 API 查询完整的参数值列表。

#### 更新的接口

**1. GET /api/v1/stocks/{symbol}/candlesticks**

参数更新：
- `period` - 现在引用字典 **Period**
- `adjust_type` - 现在引用字典 **AdjustType**
- `trade_session` - 现在引用字典 **TradeSession**

**2. POST /api/v1/stocks/calc-indicators**

参数更新：
- `calc_index` - 现在引用字典 **CalcIndex**

### 2. API 文档更新

`API_NEW_ENDPOINTS.md` 已更新，包含：
- 字典系统说明
- 参数值与字典的对应关系
- 字典查询方法
- 完整的参数说明表格

---

## 📖 使用方法

### 方式 1: 查看 API 文档

在 Swagger UI 中查看接口文档，参数说明中包含字典引用：

```
http://localhost:8000/docs
```

### 方式 2: 查询字典 API

通过字典 API 获取完整的参数值列表：

```bash
# 获取 K 线周期列表
curl "http://localhost:8000/api/v1/dictionaries/category/Period"

# 获取计算指标列表
curl "http://localhost:8000/api/v1/dictionaries/category/CalcIndex"

# 获取复权类型列表
curl "http://localhost:8000/api/v1/dictionaries/category/AdjustType"

# 获取交易时段列表
curl "http://localhost:8000/api/v1/dictionaries/category/TradeSession"
```

### 方式 3: 快速查询单个值

```bash
# 查询 Period 1000 的名称
curl "http://localhost:8000/api/v1/dictionaries/lookup/Period/1000/name"
# 返回: {"name": "日K线", "description": "日K线"}

# 查询 CalcIndex 13 的名称
curl "http://localhost:8000/api/v1/dictionaries/lookup/CalcIndex/13/name"
# 返回: {"name": "市净率", "description": "市值/净资产"}
```

---

## 🎯 参数映射关系

### Period - K线周期

| API 参数值 | 字典代码 | 字典名称 |
|-----------|---------|---------|
| min_1 | 1 | 一分钟 |
| min_5 | 5 | 五分钟 |
| min_15 | 15 | 十五分钟 |
| min_30 | 30 | 三十分钟 |
| min_60 | 60 | 六十分钟 |
| day | 1000 | 日K线 |
| week | 2000 | 周K线 |
| month | 3000 | 月K线 |
| year | 4000 | 年K线 |

### AdjustType - 复权类型

| API 参数值 | 字典代码 | 字典名称 |
|-----------|---------|---------|
| no_adjust | 0 | 不复权 |
| forward | 1 | 前复权 |
| backward | 2 | 后复权 |

### TradeSession - 交易时段

| API 参数值 | 字典代码 | 字典名称 |
|-----------|---------|---------|
| 0 | 0 | 盘中交易 |
| 1 | 1 | 盘前交易 |
| 2 | 2 | 盘后交易 |
| 3 | 3 | 夜盘交易 |

### CalcIndex - 计算指标

| 字典代码 | 字典名称 | 适用类型 |
|---------|---------|---------|
| 1 | 最新价 | 所有类型 |
| 2 | 涨跌额 | 所有类型 |
| 3 | 涨跌幅 | 所有类型 |
| 4 | 成交量 | 所有类型 |
| 5 | 成交额 | 所有类型 |
| 6 | 年初至今涨幅 | 股票 |
| 7 | 换手率 | 股票 |
| 8 | 总市值 | 股票 |
| 9 | 资金流向 | 股票 |
| 10 | 振幅 | 股票 |
| 11 | 量比 | 股票 |
| 12 | 市盈率(TTM) | 股票 |
| 13 | 市净率 | 股票 |
| 14 | 股息率(TTM) | 股票 |
| 15-18 | 各种涨幅 | 股票 |
| 19-40 | 期权/轮证指标 | 期权、轮证 |

---

## 💡 前端集成示例

### 1. 动态生成参数选项

```javascript
// 获取 K 线周期选项
async function getPeriodOptions() {
  const response = await fetch('/api/v1/dictionaries/category/Period')
  const periods = await response.json()
  
  return periods.map(item => ({
    value: getPeriodApiValue(item.code),  // 转换为 API 参数值
    label: item.name,
    code: item.code
  }))
}

// 代码到 API 参数值的映射
function getPeriodApiValue(code) {
  const mapping = {
    1: 'min_1',
    5: 'min_5',
    15: 'min_15',
    30: 'min_30',
    60: 'min_60',
    1000: 'day',
    2000: 'week',
    3000: 'month',
    4000: 'year'
  }
  return mapping[code] || 'day'
}

// 使用
const periodOptions = await getPeriodOptions()
// 渲染到下拉框
```

### 2. 显示参数名称

```javascript
// 显示 K 线周期名称
async function displayPeriodName(periodValue) {
  // 从 API 参数值转换为字典代码
  const codeMapping = {
    'min_1': 1,
    'min_5': 5,
    'day': 1000,
    'week': 2000
  }
  
  const code = codeMapping[periodValue]
  
  const response = await fetch(
    `/api/v1/dictionaries/lookup/Period/${code}/name`
  )
  const data = await response.json()
  
  return data.name  // 返回: "日K线"
}
```

### 3. 计算指标选择器

```javascript
// 获取计算指标选项（按类型分组）
async function getCalcIndexOptions() {
  const response = await fetch('/api/v1/dictionaries/category/CalcIndex')
  const indexes = await response.json()
  
  // 按适用类型分组
  const groups = {
    common: [],
    stock: [],
    option: []
  }
  
  indexes.forEach(item => {
    if (item.applicable_types === '所有类型') {
      groups.common.push({
        value: item.code,
        label: item.name,
        description: item.description
      })
    } else if (item.applicable_types === '股票') {
      groups.stock.push({
        value: item.code,
        label: item.name,
        description: item.description
      })
    } else if (item.applicable_types?.includes('期权')) {
      groups.option.push({
        value: item.code,
        label: item.name,
        description: item.description
      })
    }
  })
  
  return groups
}

// 使用
const calcIndexGroups = await getCalcIndexOptions()
// 渲染分组选择器
```

---

## 🔧 后端集成示例

### 1. 参数验证

```python
from app.services.dictionary_service import dictionary_service
from app.core.database import get_db

# 验证 K 线周期是否有效
def validate_period(period: str, db):
    # 获取所有有效的周期
    valid_periods = dictionary_service.get_category("Period", db)
    
    # 转换 API 参数值到字典代码
    period_mapping = {
        'min_1': 1,
        'min_5': 5,
        'day': 1000,
        'week': 2000
    }
    
    code = period_mapping.get(period)
    if not code:
        raise ValueError(f"无效的周期: {period}")
    
    # 检查是否在字典中
    valid_codes = [p.code for p in valid_periods]
    if code not in valid_codes:
        raise ValueError(f"不支持的周期: {period}")
    
    return True
```

### 2. 响应增强

```python
@router.get("/{symbol}/candlesticks")
async def get_candlesticks(symbol: str, period: str, db: Session = Depends(get_db)):
    # 获取 K 线数据
    data = await longbridge_client.get_candlesticks(symbol, period, ...)
    
    # 添加周期名称
    period_mapping = {'day': 1000, 'week': 2000}
    period_code = period_mapping.get(period)
    
    if period_code:
        period_name = dictionary_service.get_name("Period", period_code, db)
        data["period_name"] = period_name
        data["period_description"] = dictionary_service.get_description(
            "Period", period_code, db
        )
    
    return data
```

---

## 📊 优势

### 1. 统一管理

- 所有枚举值集中在字典表中
- 便于维护和更新
- 避免硬编码

### 2. 动态查询

- 前端可以动态获取参数选项
- 支持多语言扩展
- 便于添加新的参数值

### 3. 文档一致性

- API 文档引用字典
- 字典文档详细说明
- 避免文档不一致

### 4. 类型安全

- 参数值有明确定义
- 便于验证
- 减少错误

---

## 🔍 查询示例

### 获取所有字典类别

```bash
curl "http://localhost:8000/api/v1/dictionaries/categories"
```

**响应**:
```json
[
  "TradeStatus",
  "TradeSession",
  "Period",
  "AdjustType",
  "SubType",
  "CalcIndex",
  "Board"
]
```

### 获取 K 线周期列表

```bash
curl "http://localhost:8000/api/v1/dictionaries/category/Period"
```

**响应**:
```json
[
  {
    "id": 1,
    "category": "Period",
    "code": 1,
    "name": "一分钟",
    "description": "1分钟K线",
    "protobuf_name": "ONE_MINUTE"
  },
  {
    "id": 14,
    "category": "Period",
    "code": 1000,
    "name": "日K线",
    "description": "日K线",
    "protobuf_name": "DAY"
  }
]
```

### 批量查询

```bash
curl -X POST "http://localhost:8000/api/v1/dictionaries/batch-lookup" \
  -H "Content-Type: application/json" \
  -d '[
    {"category": "Period", "code": 1000},
    {"category": "CalcIndex", "code": 13}
  ]'
```

**响应**:
```json
[
  {
    "category": "Period",
    "code": 1000,
    "name": "日K线",
    "description": "日K线"
  },
  {
    "category": "CalcIndex",
    "code": 13,
    "name": "市净率",
    "description": "市值/净资产"
  }
]
```

---

## 📚 相关文档

- [API_NEW_ENDPOINTS.md](./API_NEW_ENDPOINTS.md) - 更新后的 API 文档
- [DICTIONARY_API.md](./DICTIONARY_API.md) - 字典系统完整文档
- [DICTIONARY_QUICK_REF.md](./DICTIONARY_QUICK_REF.md) - 字典快速参考

---

**更新日期**: 2026-01-07  
**版本**: v1.0.0
