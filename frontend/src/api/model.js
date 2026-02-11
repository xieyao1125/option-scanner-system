import request from './request'

// 获取所有分析模型
export const getModels = (params) => {
  return request({
    url: '/analysis-models/',
    method: 'get',
    params
  })
}

// 获取单个模型
export const getModel = (id) => {
  return request({
    url: `/analysis-models/${id}`,
    method: 'get'
  })
}

// 创建模型
export const createModel = (data) => {
  return request({
    url: '/analysis-models/',
    method: 'post',
    data
  })
}

// 更新模型
export const updateModel = (id, data) => {
  return request({
    url: `/analysis-models/${id}`,
    method: 'put',
    data
  })
}

// 删除模型
export const deleteModel = (id) => {
  return request({
    url: `/analysis-models/${id}`,
    method: 'delete'
  })
}

// 分析股票
export const analyzeStock = (data) => {
  return request({
    url: '/analysis-models/analyze',
    method: 'post',
    data
  })
}
