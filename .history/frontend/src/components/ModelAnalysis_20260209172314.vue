<template>
  <div class="model-analysis">
    <div class="analysis-header">
      <h3>预测模型</h3>
      <el-button type="primary" @click="showConfigDialog = true">
        <el-icon><Plus /></el-icon>
        配置模型
      </el-button>
    </div>
    
    <!-- 模型列表 -->
    <div class="model-list">
      <el-card
        v-for="model in models"
        :key="model.id"
        class="model-card"
        :class="{ active: selectedModelId === model.id }"
        @click="selectModel(model.id)"
      >
        <div class="model-info">
          <h4>{{ model.name }}</h4>
          <p>{{ model.description }}</p>
          <div class="model-meta">
            <el-tag size="small">
              {{ Object.keys(model.weights).length }} 个指标
            </el-tag>
          </div>
        </div>
        <div class="model-actions">
          <el-button
            size="small"
            text
            @click.stop="editModel(model)"
          >
            编辑
          </el-button>
          <el-button
            size="small"
            text
            type="danger"
            @click.stop="deleteModel(model.id)"
          >
            删除
          </el-button>
        </div>
      </el-card>
      
      <el-empty v-if="!models.length" description="暂无模型，请先配置模型" />
    </div>
    
    <!-- 分析结果 -->
    <div v-if="analysisResult" class="analysis-result">
      <div class="score-section">
        <div class="score-card">
          <div class="score-value">{{ analysisResult.score }}</div>
          <div class="score-label">综合评分</div>
        </div>
        
        <div class="recommendation-card" :class="recommendationClass">
          <div class="recommendation-icon">
            <el-icon v-if="recommendationClass === 'strong-buy'"><TrendCharts /></el-icon>
            <el-icon v-else-if="recommendationClass === 'buy'"><Top /></el-icon>
            <el-icon v-else-if="recommendationClass === 'sell'"><Bottom /></el-icon>
            <el-icon v-else><Warning /></el-icon>
          </div>
          <div class="recommendation-text">{{ analysisResult.recommendation }}</div>
        </div>
      </div>
      
      <!-- 详细分析 -->
      <div class="details-section">
        <h4>详细分析</h4>
        
        <div class="indicator-details">
          <div
            v-for="(indicator, key) in analysisResult.details.indicators"
            :key="key"
            class="indicator-item"
          >
            <div class="indicator-header">
              <span class="indicator-name">{{ getIndicatorName(key) }}</span>
              <span class="indicator-value">{{ formatValue(key, indicator.value) }}</span>
            </div>
            
            <div class="indicator-score">
              <el-progress
                :percentage="(indicator.score / 10) * 100"
                :color="getScoreColor(indicator.score)"
                :show-text="false"
              />
              <span class="score-text">{{ indicator.score.toFixed(1) }}/10</span>
            </div>
            
            <div class="indicator-comment">
              <el-icon><InfoFilled /></el-icon>
              {{ indicator.comment }}
            </div>
            
            <div class="indicator-weight">
              权重: {{ (indicator.weight * 100).toFixed(0) }}%
            </div>
          </div>
        </div>
        
        <!-- 总结 -->
        <div class="summary-section">
          <h5>分析总结</h5>
          <ul>
            <li v-for="(item, index) in analysisResult.details.summary" :key="index">
              {{ item }}
            </li>
          </ul>
        </div>
      </div>
    </div>
    
    <div v-else-if="selectedModelId" class="no-result">
      <el-button type="primary" @click="analyzeStock" :loading="analyzing">
        开始分析
      </el-button>
    </div>
    
    <!-- 模型配置对话框 -->
    <model-config-dialog
      v-model="showConfigDialog"
      :edit-model="editingModel"
      @save="handleModelSaved"
    />
  </div>
</template>

<script>
import { Plus, TrendCharts, Top, Bottom, Warning, InfoFilled } from '@element-plus/icons-vue'
import ModelConfigDialog from './ModelConfigDialog.vue'
import { getModels, deleteModel as deleteModelApi, analyzeStock as analyzeStockApi } from '@/api/model'

export default {
  name: 'ModelAnalysis',
  components: {
    ModelConfigDialog,
    Plus,
    TrendCharts,
    Top,
    Bottom,
    Warning,
    InfoFilled
  },
  props: {
    symbol: {
      type: String,
      required: true
    }
  },
  data() {
    return {
      models: [],
      selectedModelId: null,
      analysisResult: null,
      analyzing: false,
      showConfigDialog: false,
      editingModel: null
    }
  },
  computed: {
    recommendationClass() {
      if (!this.analysisResult) return ''
      const rec = this.analysisResult.recommendation
      if (rec === '强烈买入') return 'strong-buy'
      if (rec === '买入') return 'buy'
      if (rec === '卖出') return 'sell'
      if (rec === '强烈卖出') return 'strong-sell'
      return ''
    }
  },
  async mounted() {
    await this.loadModels()
  },
  methods: {
    async loadModels() {
      try {
        const response = await getModels()
        this.models = response
      } catch (error) {
        console.error('加载模型列表失败:', error)
        this.$message.error('加载模型列表失败')
      }
    },
    
    selectModel(modelId) {
      this.selectedModelId = modelId
      this.analysisResult = null
    },
    
    async analyzeStock() {
      if (!this.selectedModelId) {
        this.$message.warning('请先选择一个模型')
        return
      }
      
      this.analyzing = true
      try {
        const response = await analyzeStockApi({
          model_id: this.selectedModelId,
          symbol: this.symbol
        })
        this.analysisResult = response.data
      } catch (error) {
        console.error('分析失败:', error)
        this.$message.error('分析失败')
      } finally {
        this.analyzing = false
      }
    },
    
    editModel(model) {
      this.editingModel = model
      this.showConfigDialog = true
    },
    
    async deleteModel(modelId) {
      try {
        await this.$confirm('确定要删除这个模型吗？', '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })
        
        await deleteModelApi(modelId)
        this.$message.success('删除成功')
        await this.loadModels()
        
        if (this.selectedModelId === modelId) {
          this.selectedModelId = null
          this.analysisResult = null
        }
      } catch (error) {
        if (error !== 'cancel') {
          console.error('删除模型失败:', error)
          this.$message.error('删除模型失败')
        }
      }
    },
    
    async handleModelSaved() {
      this.editingModel = null
      await this.loadModels()
    },
    
    getIndicatorName(key) {
      const names = {
        pe_ttm_ratio: '市盈率(TTM)',
        pb_ratio: '市净率',
        change_rate: '涨跌幅',
        volume_ratio: '量比',
        capital_flow: '资金流向',
        last_done: '最新价',
        dividend_ratio_ttm: '股息率(TTM)'
      }
      return names[key] || key
    },
    
    formatValue(key, value) {
      if (key === 'change_rate') {
        return `${value > 0 ? '+' : ''}${value.toFixed(2)}%`
      }
      if (typeof value === 'number') {
        return value.toFixed(2)
      }
      return value
    },
    
    getScoreColor(score) {
      if (score >= 8) return '#10b981'
      if (score >= 6) return '#3b82f6'
      if (score >= 4) return '#f59e0b'
      return '#ef4444'
    }
  }
}
</script>

<style scoped lang="scss">
.model-analysis {
  background: #252836;
  border-radius: 12px;
  padding: 20px;
}

.analysis-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  
  h3 {
    margin: 0;
    color: #fff;
    font-size: 20px;
  }
}

.model-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 15px;
  margin-bottom: 30px;
}

.model-card {
  cursor: pointer;
  transition: all 0.3s;
  background: #1a1d29;
  border: 2px solid transparent;
  
  &:hover {
    border-color: #3b82f6;
    transform: translateY(-2px);
  }
  
  &.active {
    border-color: #3b82f6;
    background: rgba(59, 130, 246, 0.1);
  }
  
  :deep(.el-card__body) {
    padding: 15px;
  }
}

.model-info {
  h4 {
    margin: 0 0 8px 0;
    color: #fff;
    font-size: 16px;
  }
  
  p {
    margin: 0 0 10px 0;
    color: #8392A5;
    font-size: 14px;
    line-height: 1.5;
  }
}

.model-meta {
  margin-bottom: 10px;
}

.model-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
}

.analysis-result {
  margin-top: 30px;
}

.score-section {
  display: flex;
  gap: 20px;
  margin-bottom: 30px;
}

.score-card {
  flex: 1;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  padding: 30px;
  text-align: center;
  color: #fff;
  
  .score-value {
    font-size: 64px;
    font-weight: bold;
    line-height: 1;
    margin-bottom: 10px;
  }
  
  .score-label {
    font-size: 18px;
    opacity: 0.9;
  }
}

.recommendation-card {
  flex: 1;
  border-radius: 12px;
  padding: 30px;
  text-align: center;
  color: #fff;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 15px;
  
  &.strong-buy {
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
  }
  
  &.buy {
    background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
  }
  
  &.sell {
    background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
  }
  
  &.strong-sell {
    background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  }
  
  .recommendation-icon {
    font-size: 48px;
  }
  
  .recommendation-text {
    font-size: 28px;
    font-weight: bold;
  }
}

.details-section {
  background: #1a1d29;
  border-radius: 12px;
  padding: 20px;
  
  h4 {
    margin: 0 0 20px 0;
    color: #fff;
    font-size: 18px;
  }
}

.indicator-details {
  display: grid;
  gap: 20px;
  margin-bottom: 30px;
}

.indicator-item {
  background: #252836;
  border-radius: 8px;
  padding: 15px;
}

.indicator-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  
  .indicator-name {
    color: #fff;
    font-size: 16px;
    font-weight: 500;
  }
  
  .indicator-value {
    color: #3b82f6;
    font-size: 18px;
    font-weight: bold;
  }
}

.indicator-score {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
  
  :deep(.el-progress) {
    flex: 1;
  }
  
  .score-text {
    color: #8392A5;
    font-size: 14px;
    min-width: 50px;
    text-align: right;
  }
}

.indicator-comment {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #8392A5;
  font-size: 14px;
  margin-bottom: 8px;
}

.indicator-weight {
  color: #6b7280;
  font-size: 12px;
}

.summary-section {
  border-top: 1px solid #2c2f3a;
  padding-top: 20px;
  
  h5 {
    margin: 0 0 15px 0;
    color: #fff;
    font-size: 16px;
  }
  
  ul {
    margin: 0;
    padding-left: 20px;
    color: #8392A5;
    
    li {
      margin-bottom: 8px;
      line-height: 1.6;
    }
  }
}

.no-result {
  text-align: center;
  padding: 40px;
}
</style>
