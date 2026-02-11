# 新增 API 端点文档

本文档描述了新增的三个 Longbridge API 端点。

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
| calc_index | int32[] | 是 | 计算指标列表，例如：[1,2,3,4,5] |

### 计算指标说明

| 编号 | 字段名 | 说明 |
|------|--------|------|
| 1 | last_done | 最新价 |
| 2 | prev_close | 昨收价 |
| 3 | change_val | 涨跌额 |
| 4 | change_rate | 涨跌幅 (%) |
| 5 | volume | 成交量 |
| 6 | turnover | 成交额 |
| 7 | ytd_change_rate | 年初至今涨幅 (%) |
| 8 | turnover_rate | 换手率 (%) |
| 9 | total_market_value | 总市值 |
| 10 | capital_flow | 流入资金 |
| 11 | amplitude | 振幅 (%) |
| 12 | volume_ratio | 量比 |
| 13 | pe_ttm_ratio | 市盈率 (TTM) |
| 14 | pb_ratio | 市净率 |
| 15 | dividend_ratio_ttm | 股息率 (TTM) |
| 16 | five_day_change_rate | 五日涨幅 (%) |
| 17 | ten_day_change_rate | 十日涨幅 (%) |
| 18 | half_year_change_rate | 半年涨幅 (%) |
| 19 | five_minutes_change_rate | 五分钟涨幅 (%) |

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
  },
  {
    "symbol": "700.HK",
    "last_done": "335.800",
    "change_val": "3.400",
    "change_rate": "1.02",
    "volume": 27288328,
    "turnover": "9166022626.000",
    "pe_ttm_ratio": "18.45",
    "pb_ratio": "3.21"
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
| period | string | 否 | day | K 线周期：day, week, month, year, min_1, min_5, min_15, min_30, min_60 |
| count | int | 否 | 100 | 数据数量，最大 1000 |
| adjust_type | string | 否 | no_adjust | 复权类型：no_adjust, forward, backward |
| trade_session | int | 否 | 0 | 交易时段：0-盘中，100-所有（盘前+盘中+盘后+夜盘） |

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

---

## 相关文档

- [Longbridge API 文档](https://open.longportapp.com/docs)
- [获取标的计算指标](https://open.longportapp.com/docs/quote/pull/calc-index)
- [获取标的 K 线](https://open.longportapp.com/docs/quote/pull/candlestick)
- [获取标的当日资金分布](https://open.longportapp.com/docs/quote/pull/capital-distribution)
