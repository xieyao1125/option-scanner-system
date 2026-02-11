<template>
  <div class="strategy-container">
    <!-- 顶部搜索栏 -->
    <div class="search-bar">
      <el-input
        v-model="searchKeyword"
        placeholder="搜索策略名称或关键词..."
        clearable
        @input="handleSearch"
        class="search-input"
      >
        <template #prefix>
          <el-icon><Search /></el-icon>
        </template>
      </el-input>
      
      <el-button type="primary" @click="handleCreate" class="create-btn">
        <el-icon><Plus /></el-icon>
        新建策略
      </el-button>
    </div>

    <!-- 策略列表 -->
    <div class="strategy-list" v-loading="loading">
      <el-empty v-if="!loading && strategies.length === 0" description="暂无策略" />
      
      <div
        v-for="strategy in strategies"
        :key="strategy.id"
        class="strategy-card"
      >
        <div class="card-header">
          <div class="card-title">
            <el-icon class="title-icon"><Document /></el-icon>
            <span>{{ strategy.name }}</span>
          </div>
          <div class="card-actions">
            <el-button
              type="primary"
              size="small"
              text
              @click="handleEdit(strategy)"
            >
              <el-icon><Edit /></el-icon>
              编辑
            </el-button>
            <el-button
              type="danger"
              size="small"
              text
              @click="handleDelete(strategy)"
            >
              <el-icon><Delete /></el-icon>
              删除
            </el-button>
          </div>
        </div>

        <div class="card-body">
          <div class="strategy-description" v-if="strategy.description">
            {{ strategy.description }}
          </div>
          <div class="strategy-code">
            <pre><code>{{ strategy.code }}</code></pre>
          </div>
        </div>

        <div class="card-footer">
          <div class="footer-info">
            <el-icon><Clock /></el-icon>
            <span>创建时间: {{ formatDate(strategy.created_at) }}</span>
          </div>
          <div class="footer-info" v-if="strategy.updated_at !== strategy.created_at">
            <el-icon><Refresh /></el-icon>
            <span>更新时间: {{ formatDate(strategy.updated_at) }}</span>
          </div>
        </div>
      </div>

      <!-- 加载更多 -->
      <div class="load-more" v-if="hasMore">
        <el-button @click="loadMore" :loading="loadingMore">
          加载更多
        </el-button>
      </div>
    </div>

    <!-- 新增/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="800px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="100px"
      >
        <el-form-item label="策略名称" prop="name">
          <el-input
            v-model="formData.name"
            placeholder="请输入策略名称"
            maxlength="255"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="策略描述" prop="description">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="2"
            placeholder="请输入策略描述（可选）"
          />
        </el-form-item>

        <el-form-item label="策略代码" prop="code">
          <div class="code-editor-wrapper">
            <textarea
              v-model="formData.code"
              class="code-editor"
              placeholder="请输入策略代码..."
              spellcheck="false"
            ></textarea>
            <div class="code-tips">
              <el-alert
                title="可用变量"
                type="info"
                :closable="false"
              >
                <div class="variables-list">
                  <span class="variable-tag">price</span>
                  <span class="variable-tag">open</span>
                  <span class="variable-tag">close</span>
                  <span class="variable-tag">high</span>
                  <span class="variable-tag">low</span>
                  <span class="variable-tag">volume</span>
                  <span class="variable-tag">avgVolume</span>
                  <span class="variable-tag">ma5</span>
                  <span class="variable-tag">ma10</span>
                  <span class="variable-tag">ma20</span>
                  <span class="variable-tag">rsi</span>
                  <span class="variable-tag">macd</span>
                  <span class="variable-tag">kdj_k</span>
                </div>
                <div style="margin-top: 8px; font-size: 12px;">
                  策略必须设置 <code>signal</code> ("BUY"/"SELL"/"HOLD") 和 <code>msg</code> (说明信息)
                </div>
              </el-alert>
            </div>
          </div>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          保存
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Search,
  Plus,
  Edit,
  Delete,
  Document,
  Clock,
  Refresh
} from '@element-plus/icons-vue'
import {
  getStrategyList,
  createStrategy,
  updateStrategy,
  deleteStrategy
} from '@/api/strategy'

// 数据
const loading = ref(false)
const loadingMore = ref(false)
const submitting = ref(false)
const searchKeyword = ref('')
const strategies = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

// 对话框
const dialogVisible = ref(false)
const dialogMode = ref('create') // create | edit
const formRef = ref(null)
const formData = reactive({
  id: null,
  name: '',
  code: '',
  description: ''
})

// 表单验证规则
const formRules = {
  name: [
    { required: true, message: '请输入策略名称', trigger: 'blur' },
    { min: 1, max: 255, message: '长度在 1 到 255 个字符', trigger: 'blur' }
  ],
  code: [
    { required: true, message: '请输入策略代码', trigger: 'blur' }
  ]
}

// 计算属性
const dialogTitle = computed(() => {
  return dialogMode.value === 'create' ? '新建策略' : '编辑策略'
})

const hasMore = computed(() => {
  return strategies.value.length < total.value
})

// 方法
const loadStrategies = async (append = false) => {
  try {
    if (append) {
      loadingMore.value = true
    } else {
      loading.value = true
    }

    const params = {
      page: currentPage.value,
      page_size: pageSize.value
    }

    if (searchKeyword.value) {
      params.keyword = searchKeyword.value
    }

    const response = await getStrategyList(params)
    
    if (append) {
      strategies.value.push(...response.items)
    } else {
      strategies.value = response.items
    }
    
    total.value = response.total

  } catch (error) {
    ElMessage.error('加载策略列表失败: ' + error.message)
  } finally {
    loading.value = false
    loadingMore.value = false
  }
}

const handleSearch = () => {
  currentPage.value = 1
  loadStrategies()
}

const loadMore = () => {
  currentPage.value++
  loadStrategies(true)
}

const handleCreate = () => {
  dialogMode.value = 'create'
  resetForm()
  dialogVisible.value = true
}

const handleEdit = (strategy) => {
  dialogMode.value = 'edit'
  formData.id = strategy.id
  formData.name = strategy.name
  formData.code = strategy.code
  formData.description = strategy.description || ''
  dialogVisible.value = true
}

const handleDelete = async (strategy) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除策略"${strategy.name}"吗？`,
      '删除确认',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await deleteStrategy(strategy.id)
    ElMessage.success('删除成功')
    
    // 重新加载列表
    currentPage.value = 1
    loadStrategies()

  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败: ' + error.message)
    }
  }
}

const handleSubmit = async () => {
  try {
    // 表单验证
    await formRef.value.validate()

    submitting.value = true

    const data = {
      name: formData.name,
      code: formData.code,
      description: formData.description
    }

    if (dialogMode.value === 'create') {
      await createStrategy(data)
      ElMessage.success('创建成功')
    } else {
      await updateStrategy(formData.id, data)
      ElMessage.success('更新成功')
    }

    dialogVisible.value = false
    
    // 重新加载列表
    currentPage.value = 1
    loadStrategies()

  } catch (error) {
    if (error.message) {
      ElMessage.error(error.message)
    }
  } finally {
    submitting.value = false
  }
}

const resetForm = () => {
  formData.id = null
  formData.name = ''
  formData.code = ''
  formData.description = ''
  formRef.value?.clearValidate()
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 生命周期
onMounted(() => {
  loadStrategies()
})
</script>

<style scoped>
.strategy-container {
  padding: 20px;
  background: #f5f7fa;
  min-height: calc(100vh - 60px);
  overflow-y: auto;
}

/* 搜索栏 */
.search-bar {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
  background: white;
  padding: 16px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.search-input {
  flex: 1;
  max-width: 500px;
}

.create-btn {
  white-space: nowrap;
}

/* 策略列表 */
.strategy-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: calc(100vh - 220px);
  overflow-y: auto;
}

/* 策略卡片 */
.strategy-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  overflow: hidden;
  height: 300px;
}

.strategy-card:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
  transform: translateY(-2px);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #ebeef5;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.card-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 600;
}

.title-icon {
  font-size: 18px;
}

.card-actions {
  display: flex;
  gap: 8px;
}

.card-actions .el-button {
  color: white;
}

.card-actions .el-button:hover {
  background: rgba(255, 255, 255, 0.2);
}

.card-body {
  padding: 20px;
}

.strategy-description {
  color: #606266;
  font-size: 14px;
  margin-bottom: 12px;
  line-height: 1.6;
}

.strategy-code {
  background: #f5f7fa;
  border-radius: 6px;
  padding: 12px;
  border: 1px solid #e4e7ed;
}

.strategy-code pre {
  margin: 0;
  font-family: 'Monaco', 'Menlo', 'Consolas', monospace;
  font-size: 13px;
  line-height: 1.6;
  color: #303133;
  white-space: pre-wrap;
  word-wrap: break-word;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  padding: 12px 20px;
  background: #fafafa;
  border-top: 1px solid #ebeef5;
  font-size: 12px;
  color: #909399;
}

.footer-info {
  display: flex;
  align-items: center;
  gap: 4px;
}

/* 加载更多 */
.load-more {
  text-align: center;
  padding: 20px;
}

/* 代码编辑器 */
.code-editor-wrapper {
  width: 100%;
}

.code-editor {
  width: 100%;
  min-height: 300px;
  padding: 12px;
  font-family: 'Monaco', 'Menlo', 'Consolas', monospace;
  font-size: 13px;
  line-height: 1.6;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  resize: vertical;
  background: #f5f7fa;
  color: #303133;
}

.code-editor:focus {
  outline: none;
  border-color: #409eff;
  background: white;
}

.code-tips {
  margin-top: 12px;
}

.variables-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 8px;
}

.variable-tag {
  display: inline-block;
  padding: 2px 8px;
  background: #ecf5ff;
  color: #409eff;
  border-radius: 4px;
  font-size: 12px;
  font-family: 'Monaco', 'Menlo', 'Consolas', monospace;
}

code {
  padding: 2px 6px;
  background: #f5f7fa;
  border-radius: 3px;
  font-family: 'Monaco', 'Menlo', 'Consolas', monospace;
  color: #e83e8c;
}
</style>
