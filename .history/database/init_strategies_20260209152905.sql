-- 策略配置表
CREATE TABLE IF NOT EXISTS strategies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL COMMENT '策略名称',
    code TEXT NOT NULL COMMENT '策略代码',
    description TEXT COMMENT '策略描述',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_name (name),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='交易策略表';

-- 插入示例策略
INSERT INTO strategies (name, code, description) VALUES 
('均线突破策略', 
'// 均线突破策略
if (close > ma20 && close > ma5 && volume > avgVolume * 1.2) {
    signal = "BUY";
    msg = "价格突破20日均线，且放量，建议买入";
} else if (close < ma20 && close < ma5) {
    signal = "SELL";
    msg = "价格跌破均线，建议卖出";
} else {
    signal = "HOLD";
    msg = "无明确信号，持有观望";
}',
'当价格突破20日均线且放量时买入，跌破时卖出'),

('RSI超买超卖策略',
'// RSI超买超卖策略
if (rsi < 30 && close > ma5) {
    signal = "BUY";
    msg = "RSI超卖区域，且价格在5日均线上方，建议买入";
} else if (rsi > 70) {
    signal = "SELL";
    msg = "RSI超买区域，建议卖出";
} else if (rsi > 50 && rsi < 70) {
    signal = "HOLD";
    msg = "RSI中性区域，持有观望";
} else {
    signal = "HOLD";
    msg = "等待更好的入场时机";
}',
'基于RSI指标的超买超卖策略'),

('放量突破策略',
'// 放量突破策略
const volumeRatio = volume / avgVolume;
const priceChange = (close - open) / open * 100;

if (volumeRatio > 2 && priceChange > 3 && close > high * 0.98) {
    signal = "BUY";
    msg = `放量${volumeRatio.toFixed(2)}倍，涨幅${priceChange.toFixed(2)}%，强势突破`;
} else if (volumeRatio > 2 && priceChange < -3) {
    signal = "SELL";
    msg = `放量下跌${Math.abs(priceChange).toFixed(2)}%，建议离场`;
} else if (volumeRatio < 0.5) {
    signal = "HOLD";
    msg = "成交量萎缩，观望为主";
} else {
    signal = "HOLD";
    msg = "无明确信号";
}',
'基于成交量和价格变化的突破策略');
