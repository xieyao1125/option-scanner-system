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

// 获取股票盘口数据
export const getStockDepth = (symbol) => {
  return request({
    url: `/stocks/${symbol}/depth`,
    method: 'get'
  })
}

// 获取股票成交明细
export const getStockTrades = (symbol, count = 100) => {
  return request({
    url: `/stocks/${symbol}/trades`,
    method: 'get',
    params: { count }
  })
}
