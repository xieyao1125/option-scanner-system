import request from './request'

export const scanOptions = (data) => {
  return request({
    url: '/options/scan',
    method: 'post',
    data
  })
}

export const getCandidates = (params) => {
  return request({
    url: '/options/candidates',
    method: 'get',
    params
  })
}

export const getCandidate = (id) => {
  return request({
    url: `/options/candidates/${id}`,
    method: 'get'
  })
}
