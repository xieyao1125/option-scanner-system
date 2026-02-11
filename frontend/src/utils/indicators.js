/**
 * 技术指标计算工具
 */

/**
 * 计算简单移动平均线 (SMA)
 */
export function calculateSMA(data, period) {
  const result = []
  for (let i = 0; i < data.length; i++) {
    if (i < period - 1) {
      result.push(null)
      continue
    }
    const sum = data.slice(i - period + 1, i + 1).reduce((a, b) => a + b, 0)
    result.push(sum / period)
  }
  return result
}

/**
 * 计算指数移动平均线 (EMA)
 */
export function calculateEMA(data, period) {
  const k = 2 / (period + 1)
  const result = [data[0]]
  
  for (let i = 1; i < data.length; i++) {
    result.push(data[i] * k + result[i - 1] * (1 - k))
  }
  
  return result
}

/**
 * 计算 RSI (相对强弱指标)
 */
export function calculateRSI(data, period = 14) {
  const changes = []
  for (let i = 1; i < data.length; i++) {
    changes.push(data[i] - data[i - 1])
  }
  
  const gains = changes.map(c => c > 0 ? c : 0)
  const losses = changes.map(c => c < 0 ? -c : 0)
  
  const avgGains = calculateSMA(gains, period)
  const avgLosses = calculateSMA(losses, period)
  
  const rsi = avgGains.map((gain, i) => {
    if (avgLosses[i] === 0) return 100
    const rs = gain / avgLosses[i]
    return 100 - (100 / (1 + rs))
  })
  
  return [null, ...rsi] // 添加第一个null以对齐索引
}

/**
 * 计算 MACD
 */
export function calculateMACD(data, fastPeriod = 12, slowPeriod = 26, signalPeriod = 9) {
  const emaFast = calculateEMA(data, fastPeriod)
  const emaSlow = calculateEMA(data, slowPeriod)
  
  // DIF = EMA(12) - EMA(26)
  const dif = emaFast.map((v, i) => v - emaSlow[i])
  
  // DEA = EMA(DIF, 9)
  const dea = calculateEMA(dif, signalPeriod)
  
  // MACD = (DIF - DEA) * 2
  const macd = dif.map((v, i) => (v - dea[i]) * 2)
  
  return { dif, dea, macd }
}

/**
 * 计算 KDJ
 */
export function calculateKDJ(data, period = 9, k = 3, d = 3) {
  const rsv = []
  
  for (let i = 0; i < data.length; i++) {
    if (i < period - 1) {
      rsv.push(null)
      continue
    }
    
    const slice = data.slice(i - period + 1, i + 1)
    const high = Math.max(...slice.map(item => item.high))
    const low = Math.min(...slice.map(item => item.low))
    const close = data[i].close
    
    if (high === low) {
      rsv.push(50)
    } else {
      rsv.push(((close - low) / (high - low)) * 100)
    }
  }
  
  // K = SMA(RSV, k)
  const kLine = []
  let prevK = 50
  
  for (let i = 0; i < rsv.length; i++) {
    if (rsv[i] === null) {
      kLine.push(null)
      continue
    }
    const currentK = (rsv[i] + (k - 1) * prevK) / k
    kLine.push(currentK)
    prevK = currentK
  }
  
  // D = SMA(K, d)
  const dLine = []
  let prevD = 50
  
  for (let i = 0; i < kLine.length; i++) {
    if (kLine[i] === null) {
      dLine.push(null)
      continue
    }
    const currentD = (kLine[i] + (d - 1) * prevD) / d
    dLine.push(currentD)
    prevD = currentD
  }
  
  // J = 3K - 2D
  const jLine = kLine.map((k, i) => {
    if (k === null || dLine[i] === null) return null
    return 3 * k - 2 * dLine[i]
  })
  
  return { k: kLine, d: dLine, j: jLine }
}

/**
 * 计算布林带 (BOLL)
 */
export function calculateBOLL(data, period = 20, multiplier = 2) {
  const closes = data.map(item => item.close)
  const middle = calculateSMA(closes, period)
  
  const upper = []
  const lower = []
  
  for (let i = 0; i < data.length; i++) {
    if (i < period - 1) {
      upper.push(null)
      lower.push(null)
      continue
    }
    
    const slice = closes.slice(i - period + 1, i + 1)
    const mean = middle[i]
    const variance = slice.reduce((sum, val) => sum + Math.pow(val - mean, 2), 0) / period
    const std = Math.sqrt(variance)
    
    upper.push(mean + multiplier * std)
    lower.push(mean - multiplier * std)
  }
  
  return { upper, middle, lower }
}

/**
 * 计算多条均线
 */
export function calculateMA(data, periods = [5, 10, 20, 30, 60]) {
  const closes = data.map(item => item.close)
  const result = {}
  
  periods.forEach(period => {
    result[`MA${period}`] = calculateSMA(closes, period)
  })
  
  return result
}

/**
 * 格式化指标数据用于图表显示
 */
export function formatIndicatorForChart(indicator, data) {
  switch (indicator) {
    case 'rsi':
      return {
        name: 'RSI',
        data: calculateRSI(data.map(d => d.close))
      }
    
    case 'macd':
      const macd = calculateMACD(data.map(d => d.close))
      return {
        name: 'MACD',
        dif: macd.dif,
        dea: macd.dea,
        macd: macd.macd
      }
    
    case 'kdj':
      const kdj = calculateKDJ(data)
      return {
        name: 'KDJ',
        k: kdj.k,
        d: kdj.d,
        j: kdj.j
      }
    
    case 'boll':
      const boll = calculateBOLL(data)
      return {
        name: 'BOLL',
        upper: boll.upper,
        middle: boll.middle,
        lower: boll.lower
      }
    
    case 'ma':
      return {
        name: 'MA',
        ...calculateMA(data)
      }
    
    default:
      return null
  }
}
