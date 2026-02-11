# 新增 API 端点文档

本文档描述了新增的三个 Longbridge API 端点。所有参数值的定义都可以在字典系统中查找。

## 字典系统

本系统使用字典管理所有枚举和常量定义。可以通过以下方式查询：

- **API 查询**: `GET /api/v1/dictionaries/category/{category}`
- **快速查询**: `GET /api/v1/dictionaries/lookup/{category}/{code}/name`
- **完整文档**: [DICTIONARY_API.md](./DICTIONARY_API.md)

主要字典类别：
- **Period** - K线周期（18种）
- **AdjustType** - 复权类型（3种）
- **TradeSession** - 交易时段（4种）
- **CalcIndex** - 计算指标（40种）
- **TradeStatus** - 交易状态（11种）

---

## 1. 获取标的计算指标

获取股票的各种计算指标，包括价格、涨跌幅、成交量、市值、PE/PB 等。

### 端点
```
POST /api/v1/stocks/calc-indicators
```

### 请求参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| symbols | string[] | 是 | 标的代码列表，使用 ticker.region 格式，例如：["700.HK", "AAPL.US"]<br>每次请求支持传入的标的数量上限是 500 个 |
| calc_index | int32[] | 是 | 计算指标列表，例如：[1,2,3,4,5]<br>详见下方"计算指标说明"或查询字典 CalcIndex |

### 计算指标说明

> 💡 **提示**: 可通过 `GET /api/v1/dictionaries/category/CalcIndex` 查询完整列表

#### 通用指标（所有类型）

| 编号 | 字段名 | 说明 |
|------|--------|------|
| 1 | last_done | 最新价 |
| 2 | change_val | 涨跌额 |
| 3 | change_rate | 涨跌幅 (%) |
| 4 | volume | 成交量 |
| 5 | turnover | 成交额 |

#### 股票指标

| 编号 | 字段名 | 说明 |
|------|--------|------|
| 6 | ytd_change_rate | 年初至今涨幅 (%) |
| 7 | turnover_rate | 换手率 (%) |
| 8 | total_market_value | 总市值 |
| 9 | capital_flow | 流入资金 |
| 10 | amplitude | 振幅 (%) |
| 11 | volume_ratio | 量比 |
| 12 | pe_ttm_ratio | 市盈率 (TTM) |
| 13 | pb_ratio | 市净率 |
| 14 | dividend_ratio_ttm | 股息率 (TTM) |
| 15 | five_day_change_rate | 五日涨幅 (%) |
| 16 | ten_day_change_rate | 十日涨幅 (%) |
| 17 | half_year_change_rate | 半年涨幅 (%) |
| 18 | five_minutes_change_rate | 五分钟涨幅 (%) |

#### 期权/轮证指标

| 编号 | 字段名 | 适用类型 |
|------|--------|----------|
| 19 | expiry_date | 到期日（期权、轮证） |
| 20 | strike_price | 行权价（期权、轮证） |
| 25 | premium | 溢价率（期权、轮证） |
| 27 | implied_volatility | 隐含波动率（期权、轮证） |
| 35 | open_interest | 未平仓数（期权） |
| 36 | delta | Delta（期权） |
| 37 | gamma | Gamma（期权） |
| 38 | theta | Theta（期权） |
| 39 | vega | Vega（期权） |
| 40 | rho | Rho（期权） |

### 请求示例

```bash
curl -X POST "http://localhost:8000/api/v1/stocks/calc-indicators" \
  -H "Content-Type: application/json" \
  -d '{
    "symbols": ["700.HK", "AAPL.US"],
    "calc_index": [1, 2, 3, 4, 5, 6, 13, 14]
  }'
```

### 响应示例

```json
[
  {
    "symbol": "AAPL.US",
    "last_done": "131.880",
    "change_val": "-5.2500",
    "change_rate": "-3.83",
    "volume": 122207099,
    "turnover": "16269088361.000",
    "ytd_change_rate": "-25.63",
    "turnover_rate": "0.76",
    "total_market_value": "2134501670280.00",
    "capital_flow": "14664053535.556",
    "amplitude": "2.74",
    "volume_ratio": "3.22",
    "pe_ttm_ratio": "21.26",
    "pb_ratio": "31.71",
    "dividend_ratio_ttm": "0.64",
    "five_day_change_rate": "-9.76",
    "ten_day_change_rate": "-11.87",
    "half_year_change_rate": "-7.01",
    "five_minutes_change_rate": "0.00"
  }
]
```

---

## 2. 获取标的 K 线

获取股票的历史 K 线数据（OHLC + 成交量/额）。

### 端点
```
GET /api/v1/stocks/{symbol}/candlesticks
```

### 路径参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| symbol | string | 是 | 标的代码，使用 ticker.region 格式，例如：700.HK |

### 查询参数

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| period | string | 否 | day | K线周期，详见下方"K线周期说明"或查询字典 Period |
| count | int | 否 | 100 | 数据数量，最大 1000 |
| adjust_type | string | 否 | no_adjust | 复权类型，详见下方"复权类型说明"或查询字典 AdjustType |
| trade_session | int | 否 | 0 | 交易时段，详见下方"交易时段说明"或查询字典 TradeSession |

### K线周期说明 (Period)

> 💡 **提示**: 可通过 `GET /api/v1/dictionaries/category/Period` 查询完整列表

| 参数值 | 代码 | 说明 |
|--------|------|------|
| min_1 | 1 | 一分钟K线 |
| min_5 | 5 | 五分钟K线 |
| min_15 | 15 | 十五分钟K线 |
| min_30 | 30 | 三十分钟K线 |
| min_60 | 60 | 六十分钟K线 |
| day | 1000 | 日K线 |
| week | 2000 | 周K线 |
| month | 3000 | 月K线 |
| year | 4000 | 年K线 |

### 复权类型说明 (AdjustType)

> 💡 **提示**: 可通过 `GET /api/v1/dictionaries/category/AdjustType` 查询完整列表

| 参数值 | 代码 | 说明 |
|--------|------|------|
| no_adjust | 0 | 不复权 |
| forward | 1 | 前复权 |
| backward | 2 | 后复权 |

### 交易时段说明 (TradeSession)

> 💡 **提示**: 可通过 `GET /api/v1/dictionaries/category/TradeSession` 查询完整列表

| 参数值 | 代码 | 说明 |
|--------|------|------|
| 0 | NORMAL_TRADE | 盘中交易 |
| 1 | PRE_TRADE | 盘前交易 |
| 2 | POST_TRADE | 盘后交易 |
| 3 | OVERNIGHT_TRADE | 夜盘交易 |

### 请求示例

```bash
# 获取日 K 线
curl "http://localhost:8000/api/v1/stocks/700.HK/candlesticks?period=day&count=10"

# 获取 5 分钟 K 线
curl "http://localhost:8000/api/v1/stocks/AAPL.US/candlesticks?period=min_5&count=50"

# 获取前复权周 K 线
curl "http://localhost:8000/api/v1/stocks/TSLA.US/candlesticks?period=week&count=20&adjust_type=forward"
```

### 响应示例

```json
{
  "symbol": "700.HK",
  "candlesticks": [
    {
      "close": "362.000",
      "open": "364.600",
      "low": "361.600",
      "high": "368.800",
      "volume": 10853604,
      "turnover": "3954556819.000",
      "timestamp": 1650384000,
      "trade_session": 0
    },
    {
      "close": "348.000",
      "open": "352.000",
      "low": "343.000",
      "high": "356.200",
      "volume": 25738562,
      "turnover": "8981529950.000",
      "timestamp": 1650470400,
      "trade_session": 0
    }
  ]
}
```

---

## 3. 获取标的当日资金分布

获取股票当日的资金流入流出分布（大单、中单、小单）。

### 端点
```
GET /api/v1/stocks/{symbol}/capital-distribution
```

### 路径参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| symbol | string | 是 | 标的代码，使用 ticker.region 格式，例如：700.HK |

### 请求示例

```bash
curl "http://localhost:8000/api/v1/stocks/700.HK/capital-distribution"
```

### 响应示例

```json
{
  "symbol": "700.HK",
  "timestamp": 1655107800,
  "capital_in": {
    "large": "935389700.000",
    "medium": "2056032380.000",
    "small": "828715920.000"
  },
  "capital_out": {
    "large": "1175331560.000",
    "medium": "2271829740.000",
    "small": "751648940.000"
  }
}
```

### 响应字段说明

| 字段名 | 类型 | 说明 |
|--------|------|------|
| symbol | string | 标的代码 |
| timestamp | int64 | 数据更新时间戳 |
| capital_in | object | 流入资金 |
| capital_in.large | string | 大单流入 |
| capital_in.medium | string | 中单流入 |
| capital_in.small | string | 小单流入 |
| capital_out | object | 流出资金 |
| capital_out.large | string | 大单流出 |
| capital_out.medium | string | 中单流出 |
| capital_out.small | string | 小单流出 |

---

## 字典系统集成

### 查询字典数据

```bash
# 获取所有 K 线周期
curl "http://localhost:8000/api/v1/dictionaries/category/Period"

# 获取所有计算指标
curl "http://localhost:8000/api/v1/dictionaries/category/CalcIndex"

# 快速查询单个字典项
curl "http://localhost:8000/api/v1/dictionaries/lookup/Period/1000/name"
```

### Python 示例

```python
import requests

# 获取 K 线周期字典
response = requests.get(
    "http://localhost:8000/api/v1/dictionaries/category/Period"
)
periods = response.json()

# 创建映射
period_map = {item['code']: item['name'] for item in periods}
print(period_map[1000])  # 输出: 日K线

# 获取计算指标字典
response = requests.get(
    "http://localhost:8000/api/v1/dictionaries/category/CalcIndex"
)
calc_indexes = response.json()

# 筛选股票指标
stock_indexes = [
    item for item in calc_indexes 
    if item['applicable_types'] in ['所有类型', '股票']
]
```

---

## 错误码

所有接口可能返回以下错误码：

| HTTP 状态码 | 业务错误码 | 描述 | 排查建议 |
|------------|-----------|------|---------|
| 400 | - | 无效的请求 | 请求参数有误 |
| 500 | 301600 | 无效的请求 | 请求参数有误或解包失败 |
| 500 | 301602 | 服务端内部错误 | 请重试或联系技术人员处理 |
| 500 | 301603 | 标的无行情 | 标的没有请求的行情数据 |
| 500 | 301604 | 无权限 | 没有获取标的行情的权限 |
| 500 | 301606 | 限流 | 降低请求频次 |
| 500 | 301607 | 接口限制 | 请求的数据数量超限，减少数据数量 |

---

## 测试

运行测试脚本验证 API 功能：

```bash
cd backend
python test_new_apis.py
```

测试脚本会依次测试三个新增的 API 接口，并输出详细的测试结果。

---

## 注意事项

1. **行情权限**：使用这些 API 前，请确保在 Longbridge 开发者中心配置了正确的行情权限
2. **请求限制**：
   - 计算指标接口：每次最多 500 个标的
   - K 线接口：每次最多 1000 条数据
   - 注意 API 调用频率限制，避免触发限流
3. **数据格式**：
   - 百分比数据不包含 % 符号，需要前端自行添加
   - 价格和金额字段为字符串类型，保持精度
   - 时间戳为 Unix 时间戳（秒）
4. **市场支持**：支持港股、美股、A股等多个市场，使用正确的 ticker.region 格式
5. **字典查询**：所有枚举值都可以通过字典系统查询，建议在应用启动时缓存字典数据

---

## 相关文档

- [Longbridge API 文档](https://open.longportapp.com/docs)
- [字典系统文档](./DICTIONARY_API.md)
- [字典快速参考](./DICTIONARY_QUICK_REF.md)
- [获取标的计算指标](https://open.longportapp.com/docs/quote/pull/calc-index)
- [获取标的 K 线](https://open.longportapp.com/docs/quote/pull/candlestick)
- [获取标的当日资金分布](https://open.longportapp.com/docs/quote/pull/capital-distribution)
