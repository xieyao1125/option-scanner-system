-- 行情命名词典初始化数据
-- 创建字典表
CREATE TABLE IF NOT EXISTS dictionaries (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    category VARCHAR(50) NOT NULL COMMENT '字典类别',
    code INT NOT NULL COMMENT '代码/ID',
    name VARCHAR(100) NOT NULL COMMENT '名称',
    description VARCHAR(500) COMMENT '描述',
    applicable_types VARCHAR(200) COMMENT '适用的标的类型',
    protobuf_name VARCHAR(100) COMMENT 'Protobuf 枚举名称',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    sort_order INT DEFAULT 0 COMMENT '排序顺序',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_category (category),
    INDEX idx_code (code),
    INDEX idx_category_code (category, code),
    UNIQUE KEY uk_category_code (category, code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='行情命名词典表';

-- 清空现有数据（如果需要重新初始化）
-- TRUNCATE TABLE dictionaries;

-- ========================================
-- 1. TradeStatus - 交易状态
-- ========================================
INSERT INTO dictionaries (category, code, name, description, protobuf_name, sort_order) VALUES
('TradeStatus', 0, '正常交易', '正常交易状态', 'NORMAL', 0),
('TradeStatus', 1, '停牌', '股票停牌', 'HALTED', 1),
('TradeStatus', 2, '退市', '股票已退市', 'DELISTED', 2),
('TradeStatus', 3, '熔断', '触发熔断机制', 'FUSE', 3),
('TradeStatus', 4, '新股待上市', '新股等待上市', 'PREPARE_LIST', 4),
('TradeStatus', 5, '代码变更', '股票代码变更', 'CODE_MOVED', 5),
('TradeStatus', 6, '待开盘', '等待开盘', 'TO_BE_OPENED', 6),
('TradeStatus', 7, '拆合股暂停交易', '因拆合股暂停交易', 'SPLIT_STOCK_HALTS', 7),
('TradeStatus', 8, '已到期', '衍生品已到期', 'EXPIRED', 8),
('TradeStatus', 9, '轮证待上市', '轮证等待上市', 'WARRANT_PREPARE_LIST', 9),
('TradeStatus', 10, '终止交易', '终止交易', 'SUSPEND_TRADE', 10);

-- ========================================
-- 2. TradeSession - 交易时段
-- ========================================
INSERT INTO dictionaries (category, code, name, description, protobuf_name, sort_order) VALUES
('TradeSession', 0, '盘中交易', '正常交易时段', 'NORMAL_TRADE', 0),
('TradeSession', 1, '盘前交易', '盘前交易时段', 'PRE_TRADE', 1),
('TradeSession', 2, '盘后交易', '盘后交易时段', 'POST_TRADE', 2),
('TradeSession', 3, '夜盘交易', '夜盘交易时段', 'OVERNIGHT_TRADE', 3);

-- ========================================
-- 3. Period - K 线周期
-- ========================================
INSERT INTO dictionaries (category, code, name, description, protobuf_name, sort_order) VALUES
('Period', 1, '一分钟', '1分钟K线', 'ONE_MINUTE', 1),
('Period', 2, '两分钟', '2分钟K线', 'TWO_MINUTE', 2),
('Period', 3, '三分钟', '3分钟K线', 'THREE_MINUTE', 3),
('Period', 5, '五分钟', '5分钟K线', 'FIVE_MINUTE', 5),
('Period', 10, '十分钟', '10分钟K线', 'TEN_MINUTE', 10),
('Period', 15, '十五分钟', '15分钟K线', 'FIFTEEN_MINUTE', 15),
('Period', 20, '二十分钟', '20分钟K线', 'TWENTY_MINUTE', 20),
('Period', 30, '三十分钟', '30分钟K线', 'THIRTY_MINUTE', 30),
('Period', 45, '四十五分钟', '45分钟K线', 'FORTY_FIVE_MINUTE', 45),
('Period', 60, '六十分钟', '60分钟K线', 'SIXTY_MINUTE', 60),
('Period', 120, '两小时', '2小时K线', 'TWO_HOUR', 120),
('Period', 180, '三小时', '3小时K线', 'THREE_HOUR', 180),
('Period', 240, '四小时', '4小时K线', 'FOUR_HOUR', 240),
('Period', 1000, '日K线', '日K线', 'DAY', 1000),
('Period', 2000, '周K线', '周K线', 'WEEK', 2000),
('Period', 3000, '月K线', '月K线', 'MONTH', 3000),
('Period', 3500, '季K线', '季K线', 'QUARTER', 3500),
('Period', 4000, '年K线', '年K线', 'YEAR', 4000);

-- ========================================
-- 4. AdjustType - K 线复权类型
-- ========================================
INSERT INTO dictionaries (category, code, name, description, protobuf_name, sort_order) VALUES
('AdjustType', 0, '不复权', '不进行复权处理', 'NO_ADJUST', 0),
('AdjustType', 1, '前复权', '向前复权', 'FORWARD_ADJUST', 1),
('AdjustType', 2, '后复权', '向后复权', 'BACKWARD_ADJUST', 2);

-- ========================================
-- 5. SubType - 订阅数据的类型
-- ========================================
INSERT INTO dictionaries (category, code, name, description, protobuf_name, sort_order) VALUES
('SubType', 0, '未知类型', '未知订阅类型', 'UNKNOWN_TYPE', 0),
('SubType', 1, '价格', '订阅价格数据', 'QUOTE', 1),
('SubType', 2, '买卖盘口', '订阅盘口数据', 'DEPTH', 2),
('SubType', 3, '经纪队列', '订阅经纪队列数据', 'BROKERS', 3),
('SubType', 4, '逐笔明细', '订阅逐笔成交数据', 'TRADE', 4);

-- ========================================
-- 6. CalcIndex - 计算指标
-- ========================================
INSERT INTO dictionaries (category, code, name, description, applicable_types, protobuf_name, sort_order) VALUES
('CalcIndex', 1, '最新价', '最新成交价', '所有类型', 'CALCINDEX_LAST_DONE', 1),
('CalcIndex', 2, '涨跌额', '相对昨收的涨跌额', '所有类型', 'CALCINDEX_CHANGE_VAL', 2),
('CalcIndex', 3, '涨跌幅', '相对昨收的涨跌幅', '所有类型', 'CALCINDEX_CHANGE_RATE', 3),
('CalcIndex', 4, '成交量', '当日成交量', '所有类型', 'CALCINDEX_VOLUME', 4),
('CalcIndex', 5, '成交额', '当日成交额', '所有类型', 'CALCINDEX_TURNOVER', 5),
('CalcIndex', 6, '年初至今涨幅', '从年初至今的涨幅', '股票', 'CALCINDEX_YTD_CHANGE_RATE', 6),
('CalcIndex', 7, '换手率', '成交量/流通股本', '股票', 'CALCINDEX_TURNOVER_RATE', 7),
('CalcIndex', 8, '总市值', '股价 × 总股本', '股票', 'CALCINDEX_TOTAL_MARKET_VALUE', 8),
('CalcIndex', 9, '资金流向', '资金净流入', '股票', 'CALCINDEX_CAPITAL_FLOW', 9),
('CalcIndex', 10, '振幅', '(最高价-最低价)/昨收价', '股票', 'CALCINDEX_AMPLITUDE', 10),
('CalcIndex', 11, '量比', '当前成交量/过去5日平均成交量', '股票', 'CALCINDEX_VOLUME_RATIO', 11),
('CalcIndex', 12, '市盈率(TTM)', '市值/过去12个月净利润', '股票', 'CALCINDEX_PE_TTM_RATIO', 12),
('CalcIndex', 13, '市净率', '市值/净资产', '股票', 'CALCINDEX_PB_RATIO', 13),
('CalcIndex', 14, '股息率(TTM)', '过去12个月股息/股价', '股票', 'CALCINDEX_DIVIDEND_RATIO_TTM', 14),
('CalcIndex', 15, '五日涨幅', '最近5个交易日的涨幅', '股票', 'CALCINDEX_FIVE_DAY_CHANGE_RATE', 15),
('CalcIndex', 16, '十日涨幅', '最近10个交易日的涨幅', '股票', 'CALCINDEX_TEN_DAY_CHANGE_RATE', 16),
('CalcIndex', 17, '半年涨幅', '最近半年的涨幅', '股票', 'CALCINDEX_HALF_YEAR_CHANGE_RATE', 17),
('CalcIndex', 18, '五分钟涨幅', '最近5分钟的涨幅', '股票', 'CALCINDEX_FIVE_MINUTES_CHANGE_RATE', 18),
('CalcIndex', 19, '到期日', '期权/轮证到期日', '期权、轮证', 'CALCINDEX_EXPIRY_DATE', 19),
('CalcIndex', 20, '行权价', '期权/轮证行权价格', '期权、轮证', 'CALCINDEX_STRIKE_PRICE', 20),
('CalcIndex', 21, '上限价', '轮证上限价格', '轮证', 'CALCINDEX_UPPER_STRIKE_PRICE', 21),
('CalcIndex', 22, '下限价', '轮证下限价格', '轮证', 'CALCINDEX_LOWER_STRIKE_PRICE', 22),
('CalcIndex', 23, '街货量', '轮证街货数量', '轮证', 'CALCINDEX_OUTSTANDING_QTY', 23),
('CalcIndex', 24, '街货比', '街货量/发行量', '轮证', 'CALCINDEX_OUTSTANDING_RATIO', 24),
('CalcIndex', 25, '溢价率', '期权/轮证溢价率', '期权、轮证', 'CALCINDEX_PREMIUM', 25),
('CalcIndex', 26, '价内/价外', '轮证价内价外程度', '轮证', 'CALCINDEX_ITM_OTM', 26),
('CalcIndex', 27, '隐含波动率', '期权/轮证隐含波动率', '期权、轮证', 'CALCINDEX_IMPLIED_VOLATILITY', 27),
('CalcIndex', 28, '对冲值', '轮证对冲值(Delta)', '轮证', 'CALCINDEX_WARRANT_DELTA', 28),
('CalcIndex', 29, '收回价', '轮证收回价格', '轮证', 'CALCINDEX_CALL_PRICE', 29),
('CalcIndex', 30, '距收回价', '当前价格距收回价的距离', '轮证', 'CALCINDEX_TO_CALL_PRICE', 30),
('CalcIndex', 31, '有效杠杆', '轮证有效杠杆', '轮证', 'CALCINDEX_EFFECTIVE_LEVERAGE', 31),
('CalcIndex', 32, '杠杆比率', '轮证杠杆比率', '轮证', 'CALCINDEX_LEVERAGE_RATIO', 32),
('CalcIndex', 33, '换股比率', '轮证换股比率', '轮证', 'CALCINDEX_CONVERSION_RATIO', 33),
('CalcIndex', 34, '打和点', '轮证打和点', '轮证', 'CALCINDEX_BALANCE_POINT', 34),
('CalcIndex', 35, '未平仓数', '期权未平仓合约数', '期权', 'CALCINDEX_OPEN_INTEREST', 35),
('CalcIndex', 36, 'Delta', '期权Delta值', '期权', 'CALCINDEX_DELTA', 36),
('CalcIndex', 37, 'Gamma', '期权Gamma值', '期权', 'CALCINDEX_GAMMA', 37),
('CalcIndex', 38, 'Theta', '期权Theta值', '期权', 'CALCINDEX_THETA', 38),
('CalcIndex', 39, 'Vega', '期权Vega值', '期权', 'CALCINDEX_VEGA', 39),
('CalcIndex', 40, 'Rho', '期权Rho值', '期权', 'CALCINDEX_RHO', 40);

-- ========================================
-- 7. Board - 标的板块
-- ========================================
INSERT INTO dictionaries (category, code, name, description, protobuf_name, sort_order) VALUES
('Board', 1, 'USMain', '美股主板', 'US_MAIN', 1),
('Board', 2, 'USPink', '粉单市场', 'US_PINK', 2),
('Board', 3, 'USDJI', '道琼斯指数', 'US_DJI', 3),
('Board', 4, 'USNSDQ', '纳斯达克指数', 'US_NSDQ', 4),
('Board', 5, 'USSector', '美股行业概念', 'US_SECTOR', 5),
('Board', 6, 'USOption', '美股期权', 'US_OPTION', 6),
('Board', 7, 'USOptionS', '美股特殊期权(收盘16:15)', 'US_OPTION_S', 7),
('Board', 8, 'HKEquity', '港股股本证券', 'HK_EQUITY', 8),
('Board', 9, 'HKPreIPO', '港股暗盘', 'HK_PRE_IPO', 9),
('Board', 10, 'HKWarrant', '港股轮证', 'HK_WARRANT', 10),
('Board', 11, 'HKHS', '恒生指数', 'HK_HS', 11),
('Board', 12, 'HKSector', '港股行业概念', 'HK_SECTOR', 12),
('Board', 13, 'SHMainConnect', '上证主板-互联互通', 'SH_MAIN_CONNECT', 13),
('Board', 14, 'SHMainNonConnect', '上证主板-非互联互通', 'SH_MAIN_NON_CONNECT', 14),
('Board', 15, 'SHSTAR', '科创板', 'SH_STAR', 15),
('Board', 16, 'CNIX', '沪深指数', 'CN_IX', 16),
('Board', 17, 'CNSector', '沪深行业概念', 'CN_SECTOR', 17),
('Board', 18, 'SZMainConnect', '深证主板-互联互通', 'SZ_MAIN_CONNECT', 18),
('Board', 19, 'SZMainNonConnect', '深证主板-非互联互通', 'SZ_MAIN_NON_CONNECT', 19),
('Board', 20, 'SZGEMConnect', '创业板-互联互通', 'SZ_GEM_CONNECT', 20),
('Board', 21, 'SZGEMNonConnect', '创业板-非互联互通', 'SZ_GEM_NON_CONNECT', 21),
('Board', 22, 'SGMain', '新加坡主板', 'SG_MAIN', 22),
('Board', 23, 'STI', '新加坡海峡指数', 'STI', 23),
('Board', 24, 'SGSector', '新加坡行业概念', 'SG_SECTOR', 24);

-- 查询统计
SELECT 
    category,
    COUNT(*) as count
FROM dictionaries
GROUP BY category
ORDER BY category;
