import request from './request'

// 获取股票实时价格
export const getStockPrice = (symbol) => {
  return request({
    url: `/stocks/${symbol}/price`,
    method: 'get'
  })
}

// 获取股票K线数据
export const getCandlesticks = (symbol, params) => {
  return request({
    url: `/stocks/${symbol}/candlesticks`,
    method: 'get',
    params
  })
}

// 获取计算指标
export const getCalcIndicators = (symbols, calcIndex) => {
  return request({
    url: '/stocks/calc-indicators',
    method: 'post',
    data: {
      symbols,
      calc_index: calcIndex
    }
  })
}

// 获取资金分布
export const getCapitalDistribution = (symbol) => {
  return request({
    url: `/stocks/${symbol}/capital-distribution`,
    method: 'get'
  })
}

// 获取盘口数据
export const getStockDepth = (symbol) => {
  return request({
    url: `/stocks/${symbol}/depth`,
    method: 'get'
  })
}

// 获取成交明细
export const getStockTrades = (symbol, count = 100) => {
  return request({
    url: `/stocks/${symbol}/trades`,
    method: 'get',
    params: { count }
  })
}

// 获取分时数据
export const getIntraday = (symbol) => {
  return request({
    url: `/stocks/${symbol}/intraday`,
    method: 'get'
  })
}

// 获取股票列表
export const getStocks = (params) => {
  return request({
    url: '/stocks',
    method: 'get',
    params
  })
}

// 创建股票
export const createStock = (data) => {
  return request({
    url: '/stocks',
    method: 'post',
    data
  })
}

// 删除股票
export const deleteStock = (id) => {
  return request({
    url: `/stocks/${id}`,
    method: 'delete'
  })
}
