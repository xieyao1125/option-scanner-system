<template>
  <div class="app-wrapper">
    <!-- 背景渐变 -->
    <div class="background-gradient"></div>
    <div class="background-blur"></div>
    
    <el-container class="app-container">
      <!-- 玻璃态顶部导航 -->
      <el-header class="app-header glass-effect">
        <div class="header-content">
          <div class="logo-section">
            <div class="logo-icon">📊</div>
            <h1 class="logo-text">Option Scanner</h1>
          </div>
          <div class="header-actions">
            <el-button class="glass-button" @click="handleRefresh">
              <el-icon><Refresh /></el-icon>
              <span>刷新</span>
            </el-button>
          </div>
        </div>
      </el-header>
      
      <el-container>
        <!-- 玻璃态侧边栏 -->
        <el-aside width="240px" class="app-aside glass-effect">
          <div class="sidebar-content">
            <el-menu
              :default-active="$route.path"
              router
              class="app-menu"
            >
              <el-menu-item index="/search" class="menu-item-glass">
                <el-icon class="menu-icon"><Search /></el-icon>
                <span class="menu-text">搜索</span>
              </el-menu-item>
              <el-menu-item index="/monitor" class="menu-item-glass">
                <el-icon class="menu-icon"><Monitor /></el-icon>
                <span class="menu-text">期权监测</span>
              </el-menu-item>
              <el-menu-item index="/watchlist" class="menu-item-glass">
                <el-icon class="menu-icon"><Star /></el-icon>
                <span class="menu-text">关注列表</span>
              </el-menu-item>
              <el-menu-item index="/models" class="menu-item-glass">
                <el-icon class="menu-icon"><DataAnalysis /></el-icon>
                <span class="menu-text">模型分析</span>
              </el-menu-item>
              <el-menu-item index="/strategy" class="menu-item-glass">
                <el-icon class="menu-icon"><Document /></el-icon>
                <span class="menu-text">策略</span>
              </el-menu-item>
              <el-menu-item index="/backtest" class="menu-item-glass">
                <el-icon class="menu-icon"><TrendCharts /></el-icon>
                <span class="menu-text">回测分析</span>
              </el-menu-item>
              <el-menu-item index="/config" class="menu-item-glass">
                <el-icon class="menu-icon"><Setting /></el-icon>
                <span class="menu-text">系统配置</span>
              </el-menu-item>
            </el-menu>
          </div>
        </el-aside>
        
        <!-- 主内容区 -->
        <el-main class="app-main">
          <transition name="fade-slide" mode="out-in">
            <router-view />
          </transition>
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

const handleRefresh = () => {
  router.go(0)
}
</script>

<style scoped>
.app-wrapper {
  position: relative;
  width: 100%;
  height: 100vh;
  overflow: hidden;
}

/* 背景渐变 - 更淡的颜色 */
.background-gradient {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, 
    #e0e7ff 0%,   /* 淡紫蓝 */
    #f3e8ff 25%,  /* 淡紫 */
    #fce7f3 50%,  /* 淡粉 */
    #dbeafe 75%,  /* 淡蓝 */
    #e0f2fe 100%  /* 淡青 */
  );
  background-size: 400% 400%;
  animation: gradientShift 15s ease infinite;
  z-index: -2;
}

@keyframes gradientShift {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

.background-blur {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(255, 255, 255, 0.3);
  backdrop-filter: blur(80px);
  z-index: -1;
}

.app-container {
  height: 100vh;
  position: relative;
  z-index: 1;
}

/* 玻璃态效果 - 增强对比度 */
.glass-effect {
  background: rgba(255, 255, 255, 0.7) !important;
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border: 1px solid rgba(255, 255, 255, 0.8);
  box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.1);
}

/* 顶部导航 */
.app-header {
  display: flex;
  align-items: center;
  padding: 0 30px;
  border-bottom: 1px solid rgba(100, 100, 100, 0.15);
  transition: all 0.3s ease;
}

.header-content {
  width: 100%;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.logo-section {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo-icon {
  font-size: 32px;
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-10px); }
}

.logo-text {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: -0.5px;
}

/* 玻璃按钮 */
.glass-button {
  background: rgba(102, 126, 234, 0.15) !important;
  backdrop-filter: blur(10px);
  border: 1px solid rgba(102, 126, 234, 0.3) !important;
  color: #667eea !important;
  padding: 10px 20px;
  border-radius: 12px;
  transition: all 0.3s ease;
  font-weight: 500;
}

.glass-button:hover {
  background: rgba(102, 126, 234, 0.25) !important;
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(102, 126, 234, 0.3);
}

.glass-button:active {
  transform: translateY(0);
}

/* 侧边栏 */
.app-aside {
  border-right: 1px solid rgba(100, 100, 100, 0.15);
  transition: all 0.3s ease;
}

.sidebar-content {
  padding: 20px 10px;
}

.app-menu {
  border: none;
  background: transparent !important;
}

.menu-item-glass {
  margin: 8px 0;
  border-radius: 12px !important;
  background: rgba(102, 126, 234, 0.08) !important;
  border: 1px solid rgba(102, 126, 234, 0.15) !important;
  color: #4a5568 !important;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  overflow: hidden;
  position: relative;
}

.menu-item-glass::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(102, 126, 234, 0.2), transparent);
  transition: left 0.5s;
}

.menu-item-glass:hover::before {
  left: 100%;
}

.menu-item-glass:hover {
  background: rgba(102, 126, 234, 0.15) !important;
  transform: translateX(5px);
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.2);
  color: #667eea !important;
}

.menu-item-glass.is-active {
  background: rgba(102, 126, 234, 0.25) !important;
  border: 1px solid rgba(102, 126, 234, 0.3) !important;
  box-shadow: 0 4px 20px rgba(102, 126, 234, 0.25);
  color: #667eea !important;
  font-weight: 600;
}

.menu-icon {
  font-size: 20px;
  margin-right: 12px;
}

.menu-text {
  font-weight: 500;
  font-size: 15px;
}

/* 主内容区 */
.app-main {
  background: transparent;
  padding: 30px;
  overflow-y: auto;
}

/* 滚动条样式 */
.app-main::-webkit-scrollbar {
  width: 8px;
}

.app-main::-webkit-scrollbar-track {
  background: rgba(100, 100, 100, 0.1);
  border-radius: 10px;
}

.app-main::-webkit-scrollbar-thumb {
  background: rgba(102, 126, 234, 0.3);
  border-radius: 10px;
  transition: background 0.3s;
}

.app-main::-webkit-scrollbar-thumb:hover {
  background: rgba(102, 126, 234, 0.5);
}

/* 页面切换动画 */
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateX(20px);
}

.fade-slide-leave-to {
  opacity: 0;
  transform: translateX(-20px);
}
</style>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, 'PingFang SC', 'Microsoft YaHei', sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* Element Plus 全局样式覆盖 */
.el-card {
  background: rgba(255, 255, 255, 0.7) !important;
  backdrop-filter: blur(20px) saturate(180%);
  border: 1px solid rgba(100, 100, 100, 0.15) !important;
  box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.1) !important;
  border-radius: 16px !important;
  transition: all 0.3s ease;
}

.el-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 40px 0 rgba(31, 38, 135, 0.15) !important;
}

.el-card__header {
  background: rgba(102, 126, 234, 0.05) !important;
  border-bottom: 1px solid rgba(100, 100, 100, 0.1) !important;
  color: #2d3748 !important;
  font-weight: 600;
}

.el-card__body {
  color: #2d3748;
}

.el-table {
  background: rgba(255, 255, 255, 0.5) !important;
  color: #2d3748 !important;
  border-radius: 12px;
  overflow: hidden;
}

.el-table th.el-table__cell {
  background: rgba(102, 126, 234, 0.1) !important;
  color: #2d3748 !important;
  font-weight: 600;
  border-bottom: 1px solid rgba(100, 100, 100, 0.1) !important;
}

.el-table tr {
  background: transparent !important;
}

.el-table--striped .el-table__body tr.el-table__row--striped td.el-table__cell {
  background: rgba(102, 126, 234, 0.03) !important;
}

.el-table__body tr:hover > td {
  background: rgba(102, 126, 234, 0.08) !important;
}

.el-table td.el-table__cell {
  border-bottom: 1px solid rgba(100, 100, 100, 0.05) !important;
  color: #2d3748;
}

.el-button--primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
  border: none !important;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
  transition: all 0.3s ease;
}

.el-button--primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
}

.el-button--default {
  background: rgba(255, 255, 255, 0.7) !important;
  border: 1px solid rgba(100, 100, 100, 0.2) !important;
  color: #4a5568 !important;
  backdrop-filter: blur(10px);
}

.el-button--default:hover {
  background: rgba(255, 255, 255, 0.9) !important;
  border-color: rgba(102, 126, 234, 0.3) !important;
  color: #667eea !important;
}

.el-input__wrapper {
  background: rgba(255, 255, 255, 0.7) !important;
  backdrop-filter: blur(10px);
  border: 1px solid rgba(100, 100, 100, 0.2) !important;
  box-shadow: none !important;
  transition: all 0.3s ease;
}

.el-input__wrapper:hover {
  border-color: rgba(102, 126, 234, 0.4) !important;
}

.el-input__wrapper.is-focus {
  border-color: #667eea !important;
  box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.1) !important;
}

.el-input__inner {
  color: #2d3748 !important;
}

.el-input__inner::placeholder {
  color: #a0aec0 !important;
}

.el-select .el-input.is-focus .el-input__wrapper {
  box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.1) !important;
}

.el-form-item__label {
  color: #2d3748 !important;
  font-weight: 500;
}

.el-tag {
  backdrop-filter: blur(10px);
  border: 1px solid rgba(100, 100, 100, 0.15);
  font-weight: 500;
}

.el-tag--success {
  background: rgba(103, 194, 58, 0.15) !important;
  border-color: rgba(103, 194, 58, 0.3) !important;
  color: #67C23A !important;
}

.el-tag--warning {
  background: rgba(230, 162, 60, 0.15) !important;
  border-color: rgba(230, 162, 60, 0.3) !important;
  color: #E6A23C !important;
}

.el-tag--danger {
  background: rgba(245, 108, 108, 0.15) !important;
  border-color: rgba(245, 108, 108, 0.3) !important;
  color: #F56C6C !important;
}

.el-tag--info {
  background: rgba(144, 147, 153, 0.15) !important;
  border-color: rgba(144, 147, 153, 0.3) !important;
  color: #909399 !important;
}

.el-tag--primary {
  background: rgba(64, 158, 255, 0.15) !important;
  border-color: rgba(64, 158, 255, 0.3) !important;
  color: #409EFF !important;
}

.el-divider {
  border-color: rgba(100, 100, 100, 0.15);
}

.el-empty__description {
  color: #718096;
}

.el-progress__text {
  color: #2d3748 !important;
}

.el-date-editor {
  background: rgba(255, 255, 255, 0.7) !important;
  backdrop-filter: blur(10px);
}

.el-input-number {
  background: rgba(255, 255, 255, 0.7) !important;
}

.el-input-number .el-input__wrapper {
  background: transparent !important;
}

.el-select-dropdown {
  background: rgba(255, 255, 255, 0.95) !important;
  backdrop-filter: blur(20px);
  border: 1px solid rgba(100, 100, 100, 0.15) !important;
  box-shadow: 0 8px 32px rgba(31, 38, 135, 0.15) !important;
}

.el-select-dropdown__item {
  color: #2d3748;
}

.el-select-dropdown__item:hover {
  background: rgba(102, 126, 234, 0.1) !important;
}

.el-select-dropdown__item.selected {
  color: #667eea !important;
  font-weight: 600;
}

.el-popper {
  background: rgba(255, 255, 255, 0.95) !important;
  backdrop-filter: blur(20px);
  border: 1px solid rgba(100, 100, 100, 0.15) !important;
}

.el-message-box {
  background: rgba(255, 255, 255, 0.95) !important;
  backdrop-filter: blur(30px);
  border: 1px solid rgba(100, 100, 100, 0.15) !important;
  box-shadow: 0 8px 32px rgba(31, 38, 135, 0.2) !important;
}

.el-message-box__title {
  color: #2d3748;
}

.el-message-box__content {
  color: #4a5568;
}

.el-message {
  background: rgba(255, 255, 255, 0.95) !important;
  backdrop-filter: blur(20px);
  border: 1px solid rgba(100, 100, 100, 0.15) !important;
  box-shadow: 0 4px 20px rgba(31, 38, 135, 0.15) !important;
}

.el-message__content {
  color: #2d3748;
}
</style>
