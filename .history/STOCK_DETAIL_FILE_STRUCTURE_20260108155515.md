# 股票详情页文件结构

## 📁 完整文件列表

### 后端文件

```
backend/
├── app/
│   ├── models/
│   │   └── analysis_model.py              ✅ 分析模型数据模型
│   ├── schemas/
│   │   └── analysis_model.py              ✅ 分析模型Schema
│   ├── services/
│   │   └── model_analysis_service.py      ✅ 模型分析服务
│   └── api/
│       └── v1/
│           └── endpoints/
│               └── analysis_models.py     ✅ 模型API端点
└── database/
    └── init_analysis_models.sql           ✅ 数据库初始化脚本
```

### 前端文件

```
frontend/
├── src/
│   ├── api/
│   │   ├── stock.js                       ✅ 股票API服务
│   │   ├── model.js                       ✅ 模型API服务
│   │   └── dictionary.js                  ✅ 字典API服务
│   ├── utils/
│   │   └── indicators.js                  ✅ 技术指标计算工具
│   ├── components/
│   │   ├── CandlestickChart.vue           ✅ K线图组件
│   │   ├── TechnicalIndicators.vue        ✅ 技术指标组件
│   │   ├── ModelConfigDialog.vue          ✅ 模型配置对话框
│   │   └── ModelAnalysis.vue              ✅ 模型分析组件
│   ├── views/
│   │   ├── StockDetail.vue                ✅ 股票详情页主组件
│   │   └── Watchlist.vue                  ✅ 关注列表（已更新）
│   └── router/
│       └── index.js                       ✅ 路由配置（已更新）
└── test_stock_detail.md                   ✅ 测试指南
```

### 文档文件

```
docs/
├── STOCK_DETAIL_IMPLEMENTATION.md         ✅ 完整实现指南
├── STOCK_DETAIL_COMPLETION_SUMMARY.md     ✅ 完成总结
├── QUICK_START_STOCK_DETAIL.md            ✅ 快速启动指南
└── STOCK_DETAIL_FILE_STRUCTURE.md         ✅ 文件结构说明（本文件）
```

---

## 📊 文件统计

### 代码文件
- **后端**: 5 个文件
- **前端**: 11 个文件
- **文档**: 4 个文件
- **总计**: 20 个文件

### 代码行数（估算）
- **后端**: ~800 行
- **前端**: ~2000 行
- **文档**: ~1500 行
- **总计**: ~4300 行

---

## 🔗 文件依赖关系

### 后端依赖

```
analysis_models.py (API)
    ↓
model_analysis_service.py (Service)
    ↓
analysis_model.py (Model) + longbridge_client.py
    ↓
init_analysis_models.sql (Database)
```

### 前端依赖

```
StockDetail.vue (View)
    ↓
├── CandlestickChart.vue
│   ├── stock.js (API)
│   └── dictionary.js (API)
├── TechnicalIndicators.vue
│   └── indicators.js (Utils)
└── ModelAnalysis.vue
    ├── ModelConfigDialog.vue
    │   ├── model.js (API)
    │   └── dictionary.js (API)
    └── model.js (API)
```

---

## 📝 文件说明

### 后端文件详解

#### 1. `backend/app/models/analysis_model.py`
**作用**: 定义分析模型的数据库模型  
**内容**:
- AnalysisModel 类
- 字段: id, name, description, parameters, weights, is_active, user_id, created_at, updated_at
- JSON 字段用于存储参数和权重配置

#### 2. `backend/app/schemas/analysis_model.py`
**作用**: 定义API请求和响应的数据结构  
**内容**:
- AnalysisModelCreate - 创建模型请求
- AnalysisModelUpdate - 更新模型请求
- AnalysisModelResponse - 模型响应
- ModelAnalysisRequest - 分析请求
- ModelAnalysisResponse - 分析结果响应

#### 3. `backend/app/services/model_analysis_service.py`
**作用**: 实现模型分析的核心业务逻辑  
**内容**:
- analyze() - 执行分析
- _fetch_data() - 获取数据
- _calculate_score() - 计算评分
- _score_pe/pb/change_rate/volume_ratio/capital_flow() - 各指标评分
- _generate_recommendation() - 生成建议
- _generate_details() - 生成详细分析

#### 4. `backend/app/api/v1/endpoints/analysis_models.py`
**作用**: 提供模型管理和分析的API端点  
**内容**:
- GET /analysis-models/ - 获取所有模型
- GET /analysis-models/{id} - 获取单个模型
- POST /analysis-models/ - 创建模型
- PUT /analysis-models/{id} - 更新模型
- DELETE /analysis-models/{id} - 删除模型
- POST /analysis-models/analyze - 分析股票

#### 5. `database/init_analysis_models.sql`
**作用**: 初始化数据库表和示例数据  
**内容**:
- 创建 analysis_models 表
- 插入3个示例模型（价值投资、成长投资、技术分析）

### 前端文件详解

#### API服务层

##### 1. `frontend/src/api/stock.js`
**作用**: 封装股票相关API调用  
**内容**:
- getCandlesticks() - 获取K线数据
- getStockPrice() - 获取实时价格
- getCalcIndicators() - 获取计算指标
- getCapitalDistribution() - 获取资金分布

##### 2. `frontend/src/api/model.js`
**作用**: 封装模型相关API调用  
**内容**:
- getModels() - 获取模型列表
- getModel() - 获取单个模型
- createModel() - 创建模型
- updateModel() - 更新模型
- deleteModel() - 删除模型
- analyzeStock() - 分析股票

##### 3. `frontend/src/api/dictionary.js`
**作用**: 封装字典相关API调用  
**内容**:
- getDictionaryByCategory() - 按类别获取字典

#### 工具函数

##### 4. `frontend/src/utils/indicators.js`
**作用**: 计算技术指标  
**内容**:
- calculateRSI() - RSI指标
- calculateEMA() - 指数移动平均
- calculateMACD() - MACD指标
- calculateKDJ() - KDJ指标
- calculateBOLL() - 布林带
- calculateMA() - 移动平均线
- formatIndicatorForChart() - 格式化图表数据

#### 组件层

##### 5. `frontend/src/components/CandlestickChart.vue`
**作用**: K线图展示组件  
**功能**:
- 多周期切换（9种）
- 交易时段切换（4种）
- 实时价格显示
- 涨跌幅标识
- 成交量柱状图
- 交互式图表

##### 6. `frontend/src/components/TechnicalIndicators.vue`
**作用**: 技术指标展示组件  
**功能**:
- RSI指标图表
- MACD指标图表
- KDJ指标图表
- 多指标选择
- 实时计算
- 状态标识

##### 7. `frontend/src/components/ModelConfigDialog.vue`
**作用**: 模型配置对话框  
**功能**:
- 模型信息输入
- 参数选择（从字典）
- 权重配置（滑块）
- 权重归一化
- 表单验证
- 编辑模式

##### 8. `frontend/src/components/ModelAnalysis.vue`
**作用**: 模型分析展示组件  
**功能**:
- 模型列表（卡片）
- 模型选择
- 开始分析
- 评分显示
- 建议显示
- 详细分析
- 模型管理

##### 9. `frontend/src/views/StockDetail.vue`
**作用**: 股票详情页主组件  
**功能**:
- 整合所有子组件
- 返回按钮
- 布局管理
- 数据传递

##### 10. `frontend/src/views/Watchlist.vue`
**作用**: 关注列表页（已更新）  
**更新**:
- 添加点击跳转到详情页
- 传递股票代码和名称

##### 11. `frontend/src/router/index.js`
**作用**: 路由配置（已更新）  
**更新**:
- 添加 /stock/:symbol 路由
- 配置 StockDetail 组件

---

## 🔄 数据流

### 查看K线图
```
用户点击周期按钮
    ↓
CandlestickChart.vue 更新 period
    ↓
调用 stock.js → getCandlesticks()
    ↓
后端 API → longbridge_client.py
    ↓
返回K线数据
    ↓
ECharts 渲染图表
```

### 配置模型
```
用户点击"配置模型"
    ↓
ModelConfigDialog.vue 显示
    ↓
加载字典数据 (dictionary.js)
    ↓
用户选择参数和配置权重
    ↓
调用 model.js → createModel()
    ↓
后端 API → analysis_models.py
    ↓
保存到数据库
    ↓
返回成功，刷新模型列表
```

### 分析股票
```
用户选择模型并点击"开始分析"
    ↓
ModelAnalysis.vue 调用 analyzeStock()
    ↓
model.js → POST /analysis-models/analyze
    ↓
后端 model_analysis_service.py
    ↓
├── 获取计算指标 (longbridge_client)
├── 获取K线数据 (longbridge_client)
└── 获取资金分布 (longbridge_client)
    ↓
计算评分和生成建议
    ↓
返回分析结果
    ↓
ModelAnalysis.vue 显示结果
```

---

## 🎯 关键文件

### 必须理解的文件（优先级高）

1. **`backend/app/services/model_analysis_service.py`**
   - 核心业务逻辑
   - 评分算法
   - 建议生成

2. **`frontend/src/components/CandlestickChart.vue`**
   - K线图实现
   - ECharts配置
   - 交互逻辑

3. **`frontend/src/components/ModelAnalysis.vue`**
   - 模型分析流程
   - 结果展示
   - 用户交互

### 可选理解的文件（优先级中）

4. **`frontend/src/utils/indicators.js`**
   - 技术指标算法
   - 数学计算

5. **`frontend/src/components/ModelConfigDialog.vue`**
   - 表单处理
   - 权重配置

### 辅助文件（优先级低）

6. **API服务文件** (stock.js, model.js, dictionary.js)
   - 简单的HTTP请求封装

7. **路由和导航文件** (router/index.js, Watchlist.vue)
   - 页面跳转逻辑

---

## 📚 学习路径

### 新手入门
1. 阅读 `QUICK_START_STOCK_DETAIL.md`
2. 运行系统并体验功能
3. 查看 `StockDetail.vue` 了解页面结构

### 进阶学习
1. 研究 `CandlestickChart.vue` 学习图表实现
2. 研究 `model_analysis_service.py` 学习评分算法
3. 研究 `indicators.js` 学习技术指标计算

### 高级定制
1. 修改评分规则
2. 添加新的技术指标
3. 优化性能和用户体验

---

## 🔧 维护指南

### 添加新指标
1. 在 `indicators.js` 添加计算函数
2. 在 `TechnicalIndicators.vue` 添加显示逻辑
3. 更新文档

### 修改评分规则
1. 编辑 `model_analysis_service.py` 中的评分函数
2. 测试新规则
3. 更新文档

### 添加新参数
1. 在字典系统添加新参数
2. 在 `ModelConfigDialog.vue` 添加选项
3. 在 `model_analysis_service.py` 添加评分逻辑

---

**版本**: v1.0.0  
**更新日期**: 2026-01-08  
**维护者**: Kiro AI Assistant
