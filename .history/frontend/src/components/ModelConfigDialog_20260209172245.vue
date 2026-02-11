<template>
  <el-dialog
    v-model="dialogVisible"
    title="配置分析模型"
    width="700px"
    :before-close="handleClose"
  >
    <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
      <!-- 模型名称 -->
      <el-form-item label="模型名称" prop="name">
        <el-input v-model="form.name" placeholder="请输入模型名称" />
      </el-form-item>
      
      <!-- 模型描述 -->
      <el-form-item label="模型描述" prop="description">
        <el-input
          v-model="form.description"
          type="textarea"
          :rows="3"
          placeholder="请输入模型描述"
        />
      </el-form-item>
      
      <!-- 参数选择 -->
      <el-form-item label="计算指标">
        <el-checkbox-group v-model="selectedCalcIndexes">
          <el-checkbox
            v-for="index in calcIndexOptions"
            :key="index.code"
            :label="index.code"
          >
            {{ index.name_cn }}
          </el-checkbox>
        </el-checkbox-group>
      </el-form-item>
      
      <el-form-item label="其他数据">
        <el-checkbox v-model="useCapitalDistribution">资金分布</el-checkbox>
        <el-checkbox v-model="useCandlestick">K线数据</el-checkbox>
      </el-form-item>
      
      <!-- 权重配置 -->
      <el-divider>权重配置</el-divider>
      
      <div class="weight-config">
        <div
          v-for="param in availableParameters"
          :key="param.key"
          class="weight-item"
        >
          <label>{{ param.label }}</label>
          <el-slider
            v-model="weights[param.key]"
            :min="0"
            :max="100"
            :step="5"
            show-input
            @change="normalizeWeights"
          />
        </div>
        
        <div class="weight-total" :class="{ warning: totalWeight !== 100 }">
          总权重: {{ totalWeight }}%
          <span v-if="totalWeight !== 100" class="warning-text">
            (应为 100%)
          </span>
        </div>
      </div>
    </el-form>
    
    <template #footer>
      <span class="dialog-footer">
        <el-button @click="handleClose">取消</el-button>
        <el-button type="primary" @click="handleSave" :disabled="totalWeight !== 100">
          保存
        </el-button>
      </span>
    </template>
  </el-dialog>
</template>

<script>
import { getDictionaryByCategory } from '@/api/dictionary'
import { createModel, updateModel } from '@/api/model'

export default {
  name: 'ModelConfigDialog',
  props: {
    modelValue: {
      type: Boolean,
      default: false
    },
    editModel: {
      type: Object,
      default: null
    }
  },
  emits: ['update:modelValue', 'save'],
  data() {
    return {
      dialogVisible: false,
      form: {
        name: '',
        description: ''
      },
      rules: {
        name: [
          { required: true, message: '请输入模型名称', trigger: 'blur' }
        ]
      },
      calcIndexOptions: [],
      selectedCalcIndexes: [],
      useCapitalDistribution: false,
      useCandlestick: false,
      weights: {}
    }
  },
  computed: {
    availableParameters() {
      const params = []
      
      // 计算指标参数
      const indexMapping = {
        1: { key: 'last_done', label: '最新价' },
        3: { key: 'change_rate', label: '涨跌幅' },
        12: { key: 'volume_ratio', label: '量比' },
        13: { key: 'pe_ttm_ratio', label: '市盈率(TTM)' },
        14: { key: 'pb_ratio', label: '市净率' },
        15: { key: 'dividend_ratio_ttm', label: '股息率(TTM)' }
      }
      
      this.selectedCalcIndexes.forEach(code => {
        if (indexMapping[code]) {
          params.push(indexMapping[code])
        }
      })
      
      // 资金分布
      if (this.useCapitalDistribution) {
        params.push({ key: 'capital_flow', label: '资金流向' })
      }
      
      return params
    },
    
    totalWeight() {
      return Object.values(this.weights).reduce((sum, val) => sum + val, 0)
    }
  },
  watch: {
    modelValue(val) {
      this.dialogVisible = val
      if (val && this.editModel) {
        this.loadEditModel()
      }
    },
    dialogVisible(val) {
      this.$emit('update:modelValue', val)
    },
    availableParameters: {
      handler(newParams) {
        // 初始化权重
        newParams.forEach(param => {
          if (!(param.key in this.weights)) {
            this.$set(this.weights, param.key, 0)
          }
        })
        
        // 移除不再使用的参数权重
        Object.keys(this.weights).forEach(key => {
          if (!newParams.find(p => p.key === key)) {
            delete this.weights[key]
          }
        })
      },
      deep: true
    }
  },
  async mounted() {
    await this.loadCalcIndexOptions()
  },
  methods: {
    async loadCalcIndexOptions() {
      try {
        const response = await getDictionaryByCategory('CalcIndex')
        // 只显示常用的指标
        const commonIndexes = [1, 3, 12, 13, 14, 15]
        this.calcIndexOptions = response.filter(item =>
          commonIndexes.includes(item.code)
        )
      } catch (error) {
        console.error('加载计算指标选项失败:', error)
        this.$message.error('加载计算指标选项失败')
      }
    },
    
    loadEditModel() {
      this.form.name = this.editModel.name
      this.form.description = this.editModel.description
      
      // 加载参数配置
      const params = this.editModel.parameters
      this.selectedCalcIndexes = params.calc_indexes || []
      this.useCapitalDistribution = params.capital_distribution || false
      this.useCandlestick = !!params.candlestick
      
      // 加载权重配置（转换为百分比）
      const weights = this.editModel.weights
      Object.keys(weights).forEach(key => {
        this.weights[key] = Math.round(weights[key] * 100)
      })
    },
    
    normalizeWeights() {
      // 自动调整权重使总和为100%
      const total = this.totalWeight
      if (total > 0 && total !== 100) {
        const factor = 100 / total
        Object.keys(this.weights).forEach(key => {
          this.weights[key] = Math.round(this.weights[key] * factor)
        })
      }
    },
    
    async handleSave() {
      try {
        await this.$refs.formRef.validate()
        
        if (this.totalWeight !== 100) {
          this.$message.warning('权重总和必须为100%')
          return
        }
        
        // 构建参数配置
        const parameters = {
          calc_indexes: this.selectedCalcIndexes,
          capital_distribution: this.useCapitalDistribution
        }
        
        if (this.useCandlestick) {
          parameters.candlestick = {
            period: 'day',
            count: 20,
            adjust_type: 'no_adjust'
          }
        }
        
        // 构建权重配置（转换为小数）
        const weights = {}
        Object.keys(this.weights).forEach(key => {
          weights[key] = this.weights[key] / 100
        })
        
        const modelData = {
          name: this.form.name,
          description: this.form.description,
          parameters,
          weights
        }
        
        // 保存或更新模型
        if (this.editModel) {
          await updateModel(this.editModel.id, modelData)
          this.$message.success('模型更新成功')
        } else {
          await createModel(modelData)
          this.$message.success('模型创建成功')
        }
        
        this.$emit('save')
        this.handleClose()
      } catch (error) {
        console.error('保存模型失败:', error)
        this.$message.error('保存模型失败')
      }
    },
    
    handleClose() {
      this.$refs.formRef.resetFields()
      this.selectedCalcIndexes = []
      this.useCapitalDistribution = false
      this.useCandlestick = false
      this.weights = {}
      this.dialogVisible = false
    }
  }
}
</script>

<style scoped lang="scss">
.weight-config {
  padding: 15px;
  background: #f5f7fa;
  border-radius: 8px;
}

.weight-item {
  margin-bottom: 20px;
  
  label {
    display: block;
    margin-bottom: 8px;
    color: #606266;
    font-weight: 500;
  }
}

.weight-total {
  margin-top: 20px;
  padding-top: 15px;
  border-top: 2px solid #dcdfe6;
  font-size: 16px;
  font-weight: bold;
  color: #303133;
  
  &.warning {
    color: #e6a23c;
  }
  
  .warning-text {
    margin-left: 10px;
    font-size: 14px;
    color: #f56c6c;
  }
}

:deep(.el-checkbox-group) {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
</style>
