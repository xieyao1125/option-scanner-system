import request from './request'

// 获取所有字典类别
export const getCategories = () => {
  return request({
    url: '/dictionaries/categories',
    method: 'get'
  })
}

// 获取指定类别的字典
export const getDictionaryByCategory = (category, params) => {
  return request({
    url: `/dictionaries/category/${category}`,
    method: 'get',
    params
  })
}

// 快速查询字典名称
export const lookupName = (category, code) => {
  return request({
    url: `/dictionaries/lookup/${category}/${code}/name`,
    method: 'get'
  })
}

// 批量查询
export const batchLookup = (lookups) => {
  return request({
    url: '/dictionaries/batch-lookup',
    method: 'post',
    data: lookups
  })
}
