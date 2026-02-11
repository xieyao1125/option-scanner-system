# 股票详情页安装指南

## 📦 依赖安装

### 前端依赖

股票详情页需要以下额外的 npm 包：

#### ECharts (图表库)
用于渲染K线图和技术指标图表。

```bash
cd frontend
npm install echarts
```

**版本**: ^6.0.0

### 完整依赖列表

```json
{
  "dependencies": {
    "vue": "^3.3.11",
    "vue-router": "^4.2.5",
    "pinia": "^2.1.7",
    "axios": "^1.6.2",
    "element-plus": "^2.4.4",
    "@element-plus/icons-vue": "^2.3.1",
    "dayjs": "^1.11.10",
    "echarts": "^6.0.0"          // ← 新增
  }
}
```

---

## 🚀 完整安装步骤

### 1. 安装前端依赖

```bash
cd frontend
npm install
```

这将自动安装所有依赖，包括 echarts。

### 2. 初始化数据库

```bash
cd backend
mysql -u root -p option_scanner < ../database/init_analysis_models.sql
```

### 3. 启动后端服务

```bash
cd backend
uvicorn app.main:app --reload
```

### 4. 启动前端服务

```bash
cd frontend
npm run dev
```

### 5. 访问应用

打开浏览器访问: `http://localhost:3000`

---

## 🔍 验证安装

### 检查 ECharts 是否安装成功

```bash
cd frontend
npm list echarts
```

应该看到：
```
option-scanner-frontend@1.0.0
└── echarts@6.0.0
```

### 检查前端服务

访问 `http://localhost:3000/watchlist`，点击任意股票，应该能看到：
- ✅ K线图正常显示
- ✅ 技术指标图表正常显示
- ✅ 无控制台错误

---

## ❗ 常见问题

### Q1: 提示 "Failed to resolve import echarts"

**原因**: echarts 未安装

**解决**:
```bash
cd frontend
npm install echarts
```

### Q2: K线图不显示

**可能原因**:
1. echarts 未正确安装
2. 后端 API 未启动
3. 数据获取失败

**解决步骤**:
1. 检查浏览器控制台错误
2. 验证 echarts 已安装: `npm list echarts`
3. 确认后端服务运行: `http://localhost:8000/docs`
4. 检查网络请求是否成功

### Q3: npm install 失败

**解决**:
```bash
# 清除缓存
npm cache clean --force

# 删除 node_modules 和 package-lock.json
rm -rf node_modules package-lock.json

# 重新安装
npm install
```

### Q4: 版本冲突

**解决**:
```bash
# 使用指定版本
npm install echarts@6.0.0
```

---

## 📚 ECharts 使用说明

### 在组件中导入

```javascript
import * as echarts from 'echarts'
```

### 初始化图表

```javascript
const chart = echarts.init(container, 'dark')
```

### 设置选项

```javascript
chart.setOption({
  // 图表配置
})
```

### 响应式调整

```javascript
window.addEventListener('resize', () => {
  chart.resize()
})
```

### 销毁图表

```javascript
chart.dispose()
```

---

## 🔗 相关资源

- [ECharts 官方文档](https://echarts.apache.org/zh/index.html)
- [ECharts 示例](https://echarts.apache.org/examples/zh/index.html)
- [Vue 3 文档](https://cn.vuejs.org/)
- [Element Plus 文档](https://element-plus.org/zh-CN/)

---

## ✅ 安装检查清单

- [ ] Node.js 16+ 已安装
- [ ] npm 已安装
- [ ] 前端依赖已安装 (`npm install`)
- [ ] echarts 已安装 (`npm list echarts`)
- [ ] 后端服务已启动
- [ ] 前端服务已启动
- [ ] 数据库已初始化
- [ ] 页面可以正常访问
- [ ] K线图正常显示
- [ ] 技术指标正常显示

---

**更新日期**: 2026-01-08  
**版本**: v1.0.0
