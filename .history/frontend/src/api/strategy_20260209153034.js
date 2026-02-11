/**
 * 策略管理 API
 */
import request from './request'

/**
 * 获取策略列表
 * @param {Object} params - 查询参数
 * @param {number} params.page - 页码
 * @param {number} params.page_size - 每页数量
 * @param {string} params.keyword - 搜索关键词
 */
export function getStrategyList(params) {
  return request({
    url: '/strategies',
    method: 'get',
    params
  })
}

/**
 * 获取策略详情
 * @param {number} id - 策略ID
 */
export function getStrategy(id) {
  return request({
    url: `/strategies/${id}`,
    method: 'get'
  })
}

/**
 * 创建策略
 * @param {Object} data - 策略数据
 * @param {string} data.name - 策略名称
 * @param {string} data.code - 策略代码
 * @param {string} data.description - 策略描述
 */
export function createStrategy(data) {
  return request({
    url: '/strategies',
    method: 'post',
    data
  })
}

/**
 * 更新策略
 * @param {number} id - 策略ID
 * @param {Object} data - 策略数据
 */
export function updateStrategy(id, data) {
  return request({
    url: `/strategies/${id}`,
    method: 'put',
    data
  })
}

/**
 * 删除策略
 * @param {number} id - 策略ID
 */
export function deleteStrategy(id) {
  return request({
    url: `/strategies/${id}`,
    method: 'delete'
  })
}

/**
 * 执行策略
 * @param {Object} data - 执行参数
 * @param {number} data.strategy_id - 策略ID
 * @param {Object} data.context - 执行上下文
 */
export function executeStrategy(data) {
  return request({
    url: '/strategies/execute',
    method: 'post',
    data
  })
}

/**
 * 获取可用变量
 */
export function getAvailableVariables() {
  return request({
    url: '/strategies/variables/available',
    method: 'get'
  })
}
