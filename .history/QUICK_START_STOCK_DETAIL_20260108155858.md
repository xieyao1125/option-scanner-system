# 股票详情页快速启动指南

## 🚀 5分钟快速启动

### 步骤0: 安装依赖（首次运行）

```bash
cd frontend
npm install
```

这将自动安装所有依赖，包括 echarts（图表库）。

### 步骤1: 初始化数据库（1分钟）

```bash
cd backend
mysql -u root -p option_scanner < ../database/init_analysis_models.sql
```

输入数据库密码后，系统会自动创建 `analysis_models` 表并插入3个示例模型。

### 步骤2: 启动后端服务（1分钟）

```bash
cd backend
uvicorn app.main:app --reload
```

等待看到：
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### 步骤3: 启动前端服务（1分钟）

```bash
cd frontend
npm run dev
```

等待看到：
```
VITE ready in XXX ms
Local: http://localhost:3000/
```

### 步骤4: 访问详情页（2分钟）

1. 打开浏览器访问: `http://localhost:3000/watchlist`
2. 点击任意股票卡片
3. 进入股票详情页

---

## 📱 功能演示

### 查看K线图
1. 页面顶部显示K线图
2. 点击周期按钮切换（日K、周K、月K等）
3. 点击时段按钮切换（盘中、盘前、盘后、夜盘）
4. 鼠标悬停查看详细数据

### 查看技术指标
1. 页面中部显示技术指标
2. 勾选想要查看的指标（RSI、MACD、KDJ）
3. 查看实时计算的指标值和图表

### 使用预测模型
1. 页面底部显示预测模型
2. 点击"配置模型"创建新模型
3. 选择一个模型
4. 点击"开始分析"
5. 查看评分和建议

---

## 🎯 示例模型

系统预置了3个示例模型：

### 1. 价值投资模型
- **参数**: PE、PB、股息率
- **权重**: PE(40%) + PB(40%) + 股息率(20%)
- **适用**: 寻找低估值股票

### 2. 成长投资模型
- **参数**: 涨跌幅、量比、资金流向
- **权重**: 涨跌幅(40%) + 量比(30%) + 资金流向(30%)
- **适用**: 寻找成长性股票

### 3. 技术分析模型
- **参数**: 涨跌幅、量比、PE
- **权重**: 涨跌幅(50%) + 量比(30%) + PE(20%)
- **适用**: 短期交易决策

---

## 🔧 常见问题

### Q: K线图不显示？
**A**: 检查后端服务是否运行，查看浏览器控制台是否有错误。

### Q: 技术指标计算错误？
**A**: 确保K线数据至少有20条，数据不足时指标无法计算。

### Q: 模型分析失败？
**A**: 检查：
1. 模型配置是否正确
2. 股票代码是否有效
3. 后端API是否正常

### Q: 权重总和不为100%？
**A**: 使用滑块调整权重，或点击"归一化"按钮自动调整。

---

## 📊 API端点速查

### 模型管理
```
GET    /api/v1/analysis-models/           # 获取所有模型
GET    /api/v1/analysis-models/{id}       # 获取单个模型
POST   /api/v1/analysis-models/           # 创建模型
PUT    /api/v1/analysis-models/{id}       # 更新模型
DELETE /api/v1/analysis-models/{id}       # 删除模型
```

### 股票分析
```
POST   /api/v1/analysis-models/analyze    # 分析股票
```

### 股票数据
```
GET    /api/v1/stocks/{symbol}/candlesticks      # K线数据
GET    /api/v1/stocks/{symbol}/price             # 实时价格
POST   /api/v1/stocks/calc-indicators            # 计算指标
GET    /api/v1/stocks/{symbol}/capital-distribution  # 资金分布
```

---

## 🎨 快速自定义

### 修改配色
编辑 `frontend/src/components/CandlestickChart.vue`:
```javascript
itemStyle: {
  color: '#ef5350',      // 上涨颜色（红色）
  color0: '#26a69a',     // 下跌颜色（绿色）
}
```

### 添加新指标
1. 在 `frontend/src/utils/indicators.js` 添加计算函数
2. 在 `frontend/src/components/TechnicalIndicators.vue` 添加显示逻辑

### 修改评分规则
编辑 `backend/app/services/model_analysis_service.py`:
```python
def _score_pe(self, pe: float) -> float:
    # 修改PE评分规则
    if pe < 15:
        return 0.9
    # ...
```

---

## 📚 相关文档

- [完整实现指南](./STOCK_DETAIL_IMPLEMENTATION.md)
- [测试指南](./frontend/test_stock_detail.md)
- [完成总结](./STOCK_DETAIL_COMPLETION_SUMMARY.md)
- [API文档](./API_NEW_ENDPOINTS.md)

---

## 💡 提示

1. **首次使用**: 建议先使用示例模型熟悉功能
2. **创建模型**: 权重总和必须为100%
3. **分析结果**: 评分基于实时数据，会随市场变化
4. **性能优化**: 避免同时显示过多技术指标

---

## 🎉 开始使用

现在你可以：
1. ✅ 查看专业的K线图
2. ✅ 分析技术指标
3. ✅ 创建自己的预测模型
4. ✅ 获得投资建议

祝你投资顺利！ 📈
