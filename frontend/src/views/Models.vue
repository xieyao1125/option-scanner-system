<template>
  <div class="models-container">
    <el-card class="models-card">
      <template #header>
        <div class="card-header">
          <span class="header-title">📊 模型列表</span>
          <el-button type="primary" @click="showAddDialog = true">
            <el-icon><Plus /></el-icon>
            <span>添加模型</span>
          </el-button>
        </div>
      </template>

      <!-- 模型列表 -->
      <div v-if="models.length > 0" class="model-list">
        <el-card
          v-for="model in models"
          :key="model.id"
          class="model-card"
          shadow="hover"
        >
          <div class="model-content">
            <div class="model-header">
              <h3>{{ model.name }}</h3>
              <el-tag :type="model.is_active ? 'success' : 'info'">
                {{ model.is_active ? '启用' : '禁用' }}
              </el-tag>
            </div>
            
            <p class="model-description">{{ model.description }}</p>
            
            <div class="model-meta">
              <span class="meta-item">
                <el-icon><Calendar /></el-icon>
                创建时间: {{ formatDate(model.created_at) }}
              </span>
            </div>
            
            <div class="model-actions">
              <el-button size="small" @click="viewModel(model)">
                查看详情
              </el-button>
              <el-button size="small" type="primary" @click="editModel(model)">
                编辑
              </el-button>
              <el-button
                size="small"
                :type="model.is_active ? 'warning' : 'success'"
                @click="toggleStatus(model)"
              >
                {{ model.is_active ? '禁用' : '启用' }}
              </el-button>
              <el-popconfirm
                title="确定删除这个模型吗？"
                confirm-button-text="确定"
                cancel-button-text="取消"
                @confirm="deleteModel(model.id)"
              >
                <template #reference>
                  <el-button size="small" type="danger">
                    删除
                  </el-button>
                </template>
              </el-popconfirm>
            </div>
          </div>
        </el-card>
      </div>

      <!-- 空状态 -->
      <el-empty
        v-else
        description="还没有创建任何模型"
        :image-size="200"
      >
        <el-button type="primary" @click="showAddDialog = true">
          <el-icon><Plus /></el-icon>
          <span>创建第一个模型</span>
        </el-button>
      </el-empty>
    </el-card>

    <!-- 添加/编辑模型对话框 -->
    <el-dialog
      v-model="showAddDialog"
      :title="editingModel ? '编辑模型' : '添加模型'"
      width="600px"
    >
      <el-form :model="form" label-width="100px">
        <el-form-item label="模型名称">
          <el-input v-model="form.name" placeholder="请输入模型名称" />
        </el-form-item>
        
        <el-form-item label="模型描述">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="3"
            placeholder="请输入模型描述"
          />
        </el-form-item>
        
        <el-form-item label="状态">
          <el-switch
            v-model="form.is_active"
            active-text="启用"
            inactive-text="禁用"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showAddDialog = false">取消</el-button>
          <el-button type="primary" @click="saveModel">保存</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 查看详情对话框 -->
    <el-dialog
      v-model="showDetailDialog"
      title="模型详情"
      width="700px"
    >
      <div v-if="selectedModel" class="model-detail">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="模型名称">
            {{ selectedModel.name }}
          </el-descriptions-item>
          <el-descriptions-item label="模型描述">
            {{ selectedModel.description }}
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="selectedModel.is_active ? 'success' : 'info'">
              {{ selectedModel.is_active ? '启用' : '禁用' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">
            {{ formatDate(selectedModel.created_at) }}
          </el-descriptions-item>
          <el-descriptions-item label="更新时间">
            {{ formatDate(selectedModel.updated_at) }}
          </el-descriptions-item>
        </el-descriptions>
        
        <div class="detail-note">
          <el-alert
            title="功能开发中"
            type="info"
            description="模型配置和分析功能正在开发中，敬请期待..."
            :closable="false"
            show-icon
          />
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus, Calendar } from '@element-plus/icons-vue'

const models = ref([])
const showAddDialog = ref(false)
const showDetailDialog = ref(false)
const editingModel = ref(null)
const selectedModel = ref(null)

const form = ref({
  name: '',
  description: '',
  is_active: true
})

// 加载模型列表
const loadModels = async () => {
  try {
    // TODO: 调用 API 获取模型列表
    // const response = await getModels()
    // models.value = response.data
    
    // 临时使用模拟数据
    models.value = [
      {
        id: 1,
        name: '价值投资模型',
        description: '基于PE、PB等估值指标的价值投资模型',
        is_active: true,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString()
      },
      {
        id: 2,
        name: '成长投资模型',
        description: '关注成长性指标的投资模型',
        is_active: true,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString()
      }
    ]
  } catch (error) {
    console.error('加载模型列表失败:', error)
    ElMessage.error('加载模型列表失败')
  }
}

// 查看模型详情
const viewModel = (model) => {
  selectedModel.value = model
  showDetailDialog.value = true
}

// 编辑模型
const editModel = (model) => {
  editingModel.value = model
  form.value = {
    name: model.name,
    description: model.description,
    is_active: model.is_active
  }
  showAddDialog.value = true
}

// 保存模型
const saveModel = async () => {
  try {
    if (!form.value.name) {
      ElMessage.warning('请输入模型名称')
      return
    }
    
    // TODO: 调用 API 保存模型
    if (editingModel.value) {
      // 更新模型
      ElMessage.success('模型更新成功')
    } else {
      // 创建模型
      ElMessage.success('模型创建成功')
    }
    
    showAddDialog.value = false
    editingModel.value = null
    form.value = {
      name: '',
      description: '',
      is_active: true
    }
    
    await loadModels()
  } catch (error) {
    console.error('保存模型失败:', error)
    ElMessage.error('保存模型失败')
  }
}

// 切换状态
const toggleStatus = async (model) => {
  try {
    // TODO: 调用 API 更新状态
    model.is_active = !model.is_active
    ElMessage.success(`模型已${model.is_active ? '启用' : '禁用'}`)
  } catch (error) {
    console.error('更新状态失败:', error)
    ElMessage.error('更新状态失败')
  }
}

// 删除模型
const deleteModel = async (id) => {
  try {
    // TODO: 调用 API 删除模型
    models.value = models.value.filter(m => m.id !== id)
    ElMessage.success('模型删除成功')
  } catch (error) {
    console.error('删除模型失败:', error)
    ElMessage.error('删除模型失败')
  }
}

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

onMounted(() => {
  loadModels()
})
</script>

<style scoped>
.models-container {
  width: 100%;
}

.models-card {
  min-height: 400px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-title {
  font-size: 20px;
  font-weight: 600;
  color: #2d3748;
}

.model-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
}

.model-card {
  transition: all 0.3s ease;
}

.model-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.1);
}

.model-content {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.model-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  
  h3 {
    margin: 0;
    font-size: 18px;
    font-weight: 600;
    color: #2d3748;
  }
}

.model-description {
  margin: 0;
  color: #718096;
  font-size: 14px;
  line-height: 1.6;
  min-height: 40px;
}

.model-meta {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding-top: 10px;
  border-top: 1px solid #e2e8f0;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #718096;
}

.model-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.model-detail {
  .detail-note {
    margin-top: 20px;
  }
}
</style>
