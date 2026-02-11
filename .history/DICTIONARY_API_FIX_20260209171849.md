# 字典 API 路由问题修复

## 🐛 问题描述

访问 `/api/v1/dictionaries/category/Period` 接口时报错：

```
Input should be a valid integer, unable to parse string as an integer
```

## 🔍 问题原因

FastAPI 的路由匹配是按照定义顺序进行的。原来的路由定义顺序：

```python
@router.get("/{category}/{code}")  # 定义在前
@router.get("/category/{category}")  # 定义在后
```

当访问 `/category/Period` 时，FastAPI 首先匹配到 `/{category}/{code}` 路由，将：
- `category` 参数解析为 "category"
- `code` 参数解析为 "Period"（期望是整数，导致报错）

## ✅ 解决方案

调整路由定义顺序，将更具体的路由放在前面：

```python
@router.get("/category/{category}")  # 更具体，放在前面
@router.get("/{category}/{code}")    # 更通用，放在后面
```

这样 FastAPI 会先尝试匹配 `/category/{category}`，如果不匹配才会尝试 `/{category}/{code}`。

## 📝 修改的文件

- `backend/app/api/v1/endpoints/dictionaries.py`

## 🧪 测试验证

### 1. 获取所有类别
```bash
curl http://localhost:8000/api/v1/dictionaries/categories
```

**响应：**
```json
["AdjustType","Board","CalcIndex","Period","SubType","TradeSession","TradeStatus"]
```

### 2. 获取 Period 类别的所有数据
```bash
curl http://localhost:8000/api/v1/dictionaries/category/Period
```

**响应：** ✅ 返回 18 条 Period 数据

### 3. 获取单个字典项
```bash
curl http://localhost:8000/api/v1/dictionaries/Period/1
```

**响应：** ✅ 返回 Period 类别 code=1 的数据（一分钟）

## 📊 可用的字典类别

| 类别 | 说明 | 数量 |
|------|------|------|
| AdjustType | 复权类型 | 3 |
| Board | 板块 | 24 |
| CalcIndex | 计算指标 | 40 |
| Period | 时间周期 | 18 |
| SubType | 订阅类型 | 5 |
| TradeSession | 交易时段 | 4 |
| TradeStatus | 交易状态 | 11 |

## 🎯 Period 类别数据示例

| Code | 名称 | 描述 | Protobuf名称 |
|------|------|------|--------------|
| 1 | 一分钟 | 1分钟K线 | ONE_MINUTE |
| 5 | 五分钟 | 5分钟K线 | FIVE_MINUTE |
| 15 | 十五分钟 | 15分钟K线 | FIFTEEN_MINUTE |
| 30 | 三十分钟 | 30分钟K线 | THIRTY_MINUTE |
| 60 | 六十分钟 | 60分钟K线 | SIXTY_MINUTE |
| 1000 | 日K | 日K线 | DAY |
| 2000 | 周K | 周K线 | WEEK |
| 3000 | 月K | 月K线 | MONTH |
| 4000 | 年K | 年K线 | YEAR |

## 🔧 FastAPI 路由匹配规则

### 匹配优先级（从高到低）

1. **精确路径** - `/users/me`
2. **带前缀的路径参数** - `/category/{name}`
3. **通用路径参数** - `/{category}/{code}`
4. **通配符** - `/{path:path}`

### 最佳实践

- 将更具体的路由定义在前面
- 将更通用的路由定义在后面
- 使用路径前缀区分不同类型的路由
- 避免路由歧义

## ✅ 修复完成

接口现在可以正常工作：
- ✅ `/api/v1/dictionaries/categories` - 获取所有类别
- ✅ `/api/v1/dictionaries/category/{category}` - 获取指定类别的所有数据
- ✅ `/api/v1/dictionaries/{category}/{code}` - 获取单个字典项
- ✅ `/api/v1/dictionaries/` - 查询字典数据（支持多条件）

所有接口测试通过！🎉
