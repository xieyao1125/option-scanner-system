import request from './request'

// 搜索股票
export const searchStocks = (symbols) => {
  return request({
    url: '/watchlist/search',
    method: 'post',
    data: symbols
  })
}

// 获取关注列表
export const getWatchlist = () => {
  return request({
    url: '/watchlist/',
    method: 'get'
  })
}

// 获取关注列表（包含价格）
export const getWatchlistWithPrices = () => {
  return request({
    url: '/watchlist/with-prices',
    method: 'get'
  })
}

// 添加到关注列表
export const addToWatchlist = (data) => {
  return request({
    url: '/watchlist/',
    method: 'post',
    data
  })
}

// 从关注列表移除
export const removeFromWatchlist = (id) => {
  return request({
    url: `/watchlist/${id}`,
    method: 'delete'
  })
}
