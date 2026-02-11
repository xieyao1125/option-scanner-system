import request from './request'

export const getStocks = () => {
  return request({
    url: '/stocks/',
    method: 'get'
  })
}

export const createStock = (data) => {
  return request({
    url: '/stocks/',
    method: 'post',
    data
  })
}

export const deleteStock = (id) => {
  return request({
    url: `/stocks/${id}`,
    method: 'delete'
  })
}

export const getStockPrice = (symbol) => {
  return request({
    url: `/stocks/${symbol}/price`,
    method: 'get'
  })
}
