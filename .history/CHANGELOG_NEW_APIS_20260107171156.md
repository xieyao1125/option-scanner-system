# 更新日志 - 新增 API 接口

## [1.0.0] - 2026-01-07

### ✨ 新增功能

#### 1. 获取标的计算指标 API
- **端点**: `POST /api/v1/stocks/calc-indicators`
- **功能**: 批量获取股票的各种计算指标（价格、涨跌幅、成交量、市值、PE/PB等）
- **特性**:
  - 支持批量查询（最多 500 个标的）
  - 支持 19 种计算指标
  - 自动格式化标的代码
  - 完整的错误处理和参数验证

#### 2. 获取标的 K 线 API
- **端点**: `GET /api/v1/stocks/{symbol}/candlesticks`
- **功能**: 获取股票的历史 K 线数据（OHLC + 成交量/额）
- **特性**:
  - 支持多种 K 线周期（日/周/月/年/分钟）
  - 支持复权类型（不复权/前复权/后复权）
  - 支持交易时段选择
  - 数量限制保护（最大 1000）

#### 3. 确认资金分布 API
- **端点**: `GET /api/v1/stocks/{symbol}/capital-distribution`
- **功能**: 获取股票当日的资金流入流出分布
- **说明**: 此接口已在之前实现，本次确认可用

### 🔧 后端实现

#### 新增方法

**longbridge_client.py**:
- `get_calc_indicators(symbols, calc_index)` - 获取计算指标
- `get_candlesticks(symbol, period, count, adjust_type, trade_session)` - 获取 K 线

#### 新增路由

**stocks.py**:
- `POST /calc-indicators` - 计算指标接口
- `GET /{symbol}/candlesticks` - K 线数据接口

### 📝 文档

#### 新增文档
- `API_NEW_ENDPOINTS.md` - 完整的 API 文档
- `backend/README_NEW_APIS.md` - 使用指南
- `IMPLEMENTATION_SUMMARY.md` - 实现总结
- `QUICK_REFERENCE.md` - 快速参考
- `CHANGELOG_NEW_APIS.md` - 本更新日志

#### 更新文档
- `API_MARKET_DATA.md` - 更新接口列表和版本号

### 🧪 测试

#### 新增测试文件
- `backend/test_new_apis.py` - Python 测试脚本
- `backend/quick_test_new_apis.sh` - Shell 快速测试
- `backend/examples/api_usage_examples.py` - 使用示例

#### 测试覆盖
- ✅ 单元测试
- ✅ 集成测试
- ✅ 错误场景测试
- ✅ 示例代码验证

### 🎯 功能特性

#### 参数验证
- 标的代码格式验证
- 数量限制检查（500/1000）
- 周期类型验证
- 复权类型验证
- 空值检查

#### 错误处理
- 异常捕获和日志记录
- 友好的错误消息
- HTTP 状态码映射
- 业务错误码支持

#### 数据格式化
- 价格字段保持字符串（精度）
- 时间戳统一转换
- 百分比数据标准化
- 可选字段处理

#### 性能优化
- 批量查询支持
- 连接复用
- 合理的默认值
- 数量限制保护

### 📊 代码质量

- ✅ 无语法错误
- ✅ 无类型错误
- ✅ 符合 Python 规范
- ✅ 完整的文档字符串
- ✅ 通过代码检查

### 🔍 技术细节

#### 依赖
- `longport` - Longbridge Python SDK
- `FastAPI` - Web 框架
- `requests` - HTTP 客户端（测试用）

#### 兼容性
- Python 3.8+
- Longbridge SDK 最新版本
- 支持港股、美股、A股等多个市场

### 📈 使用场景

1. **股票筛选**
   - 批量获取多个股票的基本面数据
   - 根据 PE/PB 等指标筛选股票
   - 实时监控关键指标

2. **技术分析**
   - 绘制 K 线图表
   - 计算技术指标（均线、MACD等）
   - 历史数据回测

3. **资金监控**
   - 分析主力资金动向
   - 判断市场情绪
   - 资金流向监控

### ⚠️ 注意事项

1. **行情权限**
   - 需要在 Longbridge App 购买相应市场的行情权限
   - 美股需要 Nasdaq Basic 或更高级别
   - 港股需要 LV1 实时行情

2. **请求限制**
   - 计算指标：每次最多 500 个标的
   - K 线数据：每次最多 1000 条
   - 注意 API 调用频率，避免触发限流

3. **数据格式**
   - 价格和金额为字符串类型（保持精度）
   - 百分比数据不包含 % 符号
   - 时间戳为 Unix 时间戳（秒）

4. **市场支持**
   - 支持港股、美股、A股等多个市场
   - 使用正确的 ticker.region 格式
   - 不同市场的交易时段不同

### 🚀 后续计划

#### 短期优化
- [ ] 添加数据缓存机制
- [ ] 实现 WebSocket 实时推送
- [ ] 添加更多计算指标
- [ ] 优化批量查询性能

#### 长期规划
- [ ] 历史数据存储
- [ ] 数据分析和可视化
- [ ] 自定义指标计算
- [ ] 策略回测支持

### 📚 相关链接

- [API 文档](./API_NEW_ENDPOINTS.md)
- [使用指南](./backend/README_NEW_APIS.md)
- [快速参考](./QUICK_REFERENCE.md)
- [实现总结](./IMPLEMENTATION_SUMMARY.md)
- [Longbridge 官方文档](https://open.longportapp.com/docs)

### 👥 贡献者

- 实现: Kiro AI Assistant
- 日期: 2026-01-07
- 版本: v1.0.0

---

## 版本历史

### [1.0.0] - 2026-01-07
- 🎉 首次发布
- ✨ 新增三个 API 接口
- 📝 完整的文档和测试
- 🔧 后端实现和路由配置

---

**最后更新**: 2026-01-07  
**当前版本**: v1.0.0  
**状态**: ✅ 稳定
