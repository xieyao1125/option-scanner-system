<template>
  <div class="config-container">
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card class="glass-card">
          <template #header>
            <div class="card-header">
              <el-icon class="header-icon"><List /></el-icon>
              <span>股票监控列表</span>
              <el-button type="primary" size="small" @click="showAddStock = true" class="add-button">
                <el-icon><Plus /></el-icon>
                添加股票
              </el-button>
            </div>
          </template>
          
          <el-table :data="stocks" stripe class="glass-table">
            <el-table-column prop="symbol" label="代码" width="100">
              <template #default="{ row }">
                <span class="symbol-text">{{ row.symbol }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="name" label="名称">
              <template #default="{ row }">
                <span class="name-text">{{ row.name }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="is_active" label="状态" width="80">
              <template #default="{ row }">
                <el-tag :type="row.is_active ? 'success' : 'info'" effect="dark" class="status-tag">
                  {{ row.is_active ? '启用' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="100">
              <template #default="{ row }">
                <el-button type="danger" size="small" @click="handleDeleteStock(row.id)" class="delete-button">
                  <el-icon><Delete /></el-icon>
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      
      <el-col :span="12">
        <el-card class="glass-card">
          <template #header>
            <div class="card-header">
              <el-icon class="header-icon"><Bell /></el-icon>
              <span>通知配置</span>
              <el-button type="primary" size="small" @click="showAddNotification = true" class="add-button">
                <el-icon><Plus /></el-icon>
                添加通知
              </el-button>
            </div>
          </template>
          
          <el-table :data="notifications" stripe class="glass-table">
            <el-table-column prop="type" label="类型" width="100">
              <template #default="{ row }">
                <el-tag :type="row.type === 'email' ? 'primary' : 'success'" effect="dark">
                  {{ row.type === 'email' ? '📧 邮件' : '🔗 Webhook' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="配置">
              <template #default="{ row }">
                <div v-if="row.type === 'email'" class="config-text">
                  {{ row.config.recipients?.join(', ') }}
                </div>
                <div v-else-if="row.type === 'webhook'" class="config-text">
                  {{ row.config.url }}
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="is_enabled" label="状态" width="80">
              <template #default="{ row }">
                <el-switch v-model="row.is_enabled" @change="handleToggleNotification(row)" />
              </template>
            </el-table-column>
            <el-table-column label="操作" width="100">
              <template #default="{ row }">
                <el-button type="danger" size="small" @click="handleDeleteNotification(row.id)" class="delete-button">
                  <el-icon><Delete /></el-icon>
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 添加股票对话框 -->
    <el-dialog v-model="showAddStock" title="添加股票" width="500px" class="glass-dialog">
      <el-form :model="stockForm" label-width="100px">
        <el-form-item label="股票代码">
          <el-input v-model="stockForm.symbol" placeholder="例如: AAPL">
            <template #prefix>
              <el-icon><TrendCharts /></el-icon>
            </template>
          </el-input>
        </el-form-item>
        <el-form-item label="股票名称">
          <el-input v-model="stockForm.name" placeholder="例如: Apple Inc.">
            <template #prefix>
              <el-icon><Document /></el-icon>
            </template>
          </el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddStock = false" class="dialog-button">取消</el-button>
        <el-button type="primary" @click="handleAddStock" class="dialog-button">确定</el-button>
      </template>
    </el-dialog>
    
    <!-- 添加通知对话框 -->
    <el-dialog v-model="showAddNotification" title="添加通知" width="600px" class="glass-dialog">
      <el-form :model="notificationForm" label-width="100px">
        <el-form-item label="通知类型">
          <el-radio-group v-model="notificationForm.type" class="radio-group">
            <el-radio label="email" border>📧 邮件</el-radio>
            <el-radio label="webhook" border>🔗 Webhook</el-radio>
          </el-radio-group>
        </el-form-item>
        
        <template v-if="notificationForm.type === 'email'">
          <el-form-item label="收件人">
            <el-select
              v-model="notificationForm.config.recipients"
              multiple
              filterable
              allow-create
              placeholder="输入邮箱地址"
              style="width: 100%"
            >
              <template #prefix>
                <el-icon><Message /></el-icon>
              </template>
            </el-select>
          </el-form-item>
        </template>
        
        <template v-else-if="notificationForm.type === 'webhook'">
          <el-form-item label="Webhook URL">
            <el-input v-model="notificationForm.config.url" placeholder="https://...">
              <template #prefix>
                <el-icon><Link /></el-icon>
              </template>
            </el-input>
          </el-form-item>
        </template>
      </el-form>
      <template #footer>
        <el-button @click="showAddNotification = false" class="dialog-button">取消</el-button>
        <el-button type="primary" @click="handleAddNotification" class="dialog-button">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getStocks, createStock, deleteStock } from '@/api/stock'
import {
  getNotificationConfigs,
  createNotificationConfig,
  updateNotificationConfig,
  deleteNotificationConfig
} from '@/api/config'

const stocks = ref([])
const notifications = ref([])
const showAddStock = ref(false)
const showAddNotification = ref(false)

const stockForm = ref({
  symbol: '',
  name: '',
  is_active: true
})

const notificationForm = ref({
  type: 'email',
  is_enabled: true,
  config: {
    recipients: [],
    url: ''
  }
})

const loadStocks = async () => {
  try {
    stocks.value = await getStocks()
  } catch (error) {
    console.error(error)
  }
}

const loadNotifications = async () => {
  try {
    notifications.value = await getNotificationConfigs()
  } catch (error) {
    console.error(error)
  }
}

const handleAddStock = async () => {
  if (!stockForm.value.symbol) {
    ElMessage.warning('请输入股票代码')
    return
  }
  
  try {
    await createStock(stockForm.value)
    ElMessage.success('添加成功')
    showAddStock.value = false
    stockForm.value = { symbol: '', name: '', is_active: true }
    loadStocks()
  } catch (error) {
    console.error(error)
  }
}

const handleDeleteStock = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个股票吗？', '提示', {
      type: 'warning',
      confirmButtonText: '确定',
      cancelButtonText: '取消'
    })
    await deleteStock(id)
    ElMessage.success('删除成功')
    loadStocks()
  } catch (error) {
    if (error !== 'cancel') {
      console.error(error)
    }
  }
}

const handleAddNotification = async () => {
  try {
    await createNotificationConfig(notificationForm.value)
    ElMessage.success('添加成功')
    showAddNotification.value = false
    notificationForm.value = {
      type: 'email',
      is_enabled: true,
      config: { recipients: [], url: '' }
    }
    loadNotifications()
  } catch (error) {
    console.error(error)
  }
}

const handleToggleNotification = async (row) => {
  try {
    await updateNotificationConfig(row.id, row)
    ElMessage.success('更新成功')
  } catch (error) {
    console.error(error)
  }
}

const handleDeleteNotification = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个通知配置吗？', '提示', {
      type: 'warning',
      confirmButtonText: '确定',
      cancelButtonText: '取消'
    })
    await deleteNotificationConfig(id)
    ElMessage.success('删除成功')
    loadNotifications()
  } catch (error) {
    if (error !== 'cancel') {
      console.error(error)
    }
  }
}

onMounted(() => {
  loadStocks()
  loadNotifications()
})
</script>

<style scoped>
.config-container {
  max-width: 1600px;
  margin: 0 auto;
  animation: fadeIn 0.5s ease;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.glass-card {
  animation: slideUp 0.6s cubic-bezier(0.4, 0, 0.2, 1);
  height: 100%;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.card-header {
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 600;
  font-size: 16px;
  color: #2d3748;
}

.header-icon {
  font-size: 20px;
  color: #667eea;
}

.add-button {
  margin-left: auto;
  border-radius: 10px;
  font-weight: 600;
  transition: all 0.3s ease;
}

.add-button:hover {
  transform: translateY(-2px);
}

.symbol-text {
  font-weight: 700;
  color: #409EFF;
  font-family: 'Monaco', 'Courier New', monospace;
  font-size: 15px;
}

.name-text {
  color: #4a5568;
  font-weight: 500;
}

.config-text {
  color: #718096;
  font-size: 13px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.status-tag {
  font-weight: 600;
}

.delete-button {
  background: rgba(245, 108, 108, 0.2) !important;
  border: 1px solid rgba(245, 108, 108, 0.4) !important;
  color: #F56C6C !important;
  transition: all 0.3s ease;
}

.delete-button:hover {
  background: rgba(245, 108, 108, 0.3) !important;
  transform: scale(1.1);
}

.radio-group {
  display: flex;
  gap: 10px;
}

:deep(.el-radio.is-bordered) {
  background: rgba(255, 255, 255, 0.5);
  border: 1px solid rgba(100, 100, 100, 0.2);
  color: #4a5568;
  transition: all 0.3s ease;
}

:deep(.el-radio.is-bordered:hover) {
  background: rgba(255, 255, 255, 0.7);
  border-color: rgba(102, 126, 234, 0.4);
  transform: translateY(-2px);
}

:deep(.el-radio.is-bordered.is-checked) {
  background: rgba(102, 126, 234, 0.15);
  border-color: #667eea;
  color: #667eea;
}

.dialog-button {
  min-width: 100px;
  border-radius: 10px;
  font-weight: 600;
}

:deep(.el-dialog) {
  background: rgba(255, 255, 255, 0.95) !important;
  backdrop-filter: blur(30px) saturate(180%);
  border: 1px solid rgba(100, 100, 100, 0.15);
  box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.2);
  border-radius: 20px;
}

:deep(.el-dialog__header) {
  border-bottom: 1px solid rgba(100, 100, 100, 0.1);
  padding: 20px;
}

:deep(.el-dialog__title) {
  color: #2d3748;
  font-weight: 600;
  font-size: 18px;
}

:deep(.el-dialog__body) {
  padding: 30px 20px;
}

:deep(.el-dialog__footer) {
  border-top: 1px solid rgba(100, 100, 100, 0.1);
  padding: 15px 20px;
}

:deep(.el-switch.is-checked .el-switch__core) {
  background-color: #67C23A !important;
}

:deep(.el-switch__core) {
  background: rgba(100, 100, 100, 0.2);
  border: 1px solid rgba(100, 100, 100, 0.3);
}
</style>
