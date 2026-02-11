-- 创建数据库
CREATE DATABASE IF NOT EXISTS option_scanner CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE option_scanner;

-- 股票监控表
CREATE TABLE IF NOT EXISTS stocks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL UNIQUE COMMENT '股票代码',
    name VARCHAR(100) COMMENT '股票名称',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用监控',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_symbol (symbol),
    INDEX idx_is_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='股票监控表';

-- 股票价格历史表
CREATE TABLE IF NOT EXISTS stock_prices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL COMMENT '股票代码',
    date DATETIME NOT NULL COMMENT '日期',
    open DECIMAL(10, 2) COMMENT '开盘价',
    high DECIMAL(10, 2) COMMENT '最高价',
    low DECIMAL(10, 2) COMMENT '最低价',
    close DECIMAL(10, 2) COMMENT '收盘价',
    volume BIGINT COMMENT '成交量',
    ema_20 DECIMAL(10, 2) COMMENT '20日EMA',
    ema_30 DECIMAL(10, 2) COMMENT '30日EMA',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol (symbol),
    INDEX idx_date (date),
    UNIQUE KEY uk_symbol_date (symbol, date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='股票价格历史表';

-- 期权快照表
CREATE TABLE IF NOT EXISTS option_snapshots (
    id INT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(50) NOT NULL COMMENT '期权代码',
    underlying_symbol VARCHAR(20) NOT NULL COMMENT '标的股票',
    option_type VARCHAR(10) COMMENT '期权类型 Call/Put',
    strike_price DECIMAL(10, 2) COMMENT '行权价',
    expiry_date DATETIME COMMENT '到期日',
    dte INT COMMENT '距到期天数',
    last_price DECIMAL(10, 4) COMMENT '最新价',
    bid DECIMAL(10, 4) COMMENT '买价',
    ask DECIMAL(10, 4) COMMENT '卖价',
    volume BIGINT COMMENT '成交量',
    open_interest BIGINT COMMENT '持仓量',
    implied_volatility DECIMAL(8, 6) COMMENT '隐含波动率',
    delta DECIMAL(8, 6) COMMENT 'Delta',
    gamma DECIMAL(8, 6) COMMENT 'Gamma',
    theta DECIMAL(8, 6) COMMENT 'Theta',
    vega DECIMAL(8, 6) COMMENT 'Vega',
    score DECIMAL(5, 2) COMMENT '评分',
    snapshot_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '快照时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol (symbol),
    INDEX idx_underlying (underlying_symbol),
    INDEX idx_snapshot_time (snapshot_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='期权快照表';

-- 期权候选表
CREATE TABLE IF NOT EXISTS option_candidates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(50) NOT NULL COMMENT '期权代码',
    underlying_symbol VARCHAR(20) NOT NULL COMMENT '标的股票',
    option_type VARCHAR(10) COMMENT '期权类型',
    strike_price DECIMAL(10, 2) COMMENT '行权价',
    expiry_date DATETIME COMMENT '到期日',
    dte INT COMMENT '距到期天数',
    last_price DECIMAL(10, 4) COMMENT '最新价',
    volume BIGINT COMMENT '成交量',
    open_interest BIGINT COMMENT '持仓量',
    implied_volatility DECIMAL(8, 6) COMMENT '隐含波动率',
    iv_percentile DECIMAL(5, 2) COMMENT 'IV百分位',
    delta DECIMAL(8, 6) COMMENT 'Delta',
    score DECIMAL(5, 2) COMMENT '综合评分',
    trigger_reason TEXT COMMENT '触发原因',
    is_notified BOOLEAN DEFAULT FALSE COMMENT '是否已通知',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol (symbol),
    INDEX idx_underlying (underlying_symbol),
    INDEX idx_created_at (created_at),
    INDEX idx_score (score)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='期权候选表';

-- 系统配置表
CREATE TABLE IF NOT EXISTS system_configs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    `key` VARCHAR(100) NOT NULL UNIQUE COMMENT '配置键',
    value TEXT COMMENT '配置值',
    description VARCHAR(255) COMMENT '描述',
    updated_at VARCHAR(50) COMMENT '更新时间',
    INDEX idx_key (`key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统配置表';

-- 通知配置表
CREATE TABLE IF NOT EXISTS notification_configs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    type VARCHAR(20) NOT NULL COMMENT '通知类型: email/webhook',
    is_enabled BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    config JSON COMMENT '配置详情',
    created_at VARCHAR(50) COMMENT '创建时间',
    INDEX idx_type (type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='通知配置表';

-- 插入默认配置
INSERT INTO system_configs (`key`, value, description) VALUES
('scan_interval', '15', '扫描间隔（分钟）'),
('score_threshold', '70', '通知评分阈值'),
('max_candidates', '5', '每次扫描最大候选数')
ON DUPLICATE KEY UPDATE value=value;

-- 关注股票表
CREATE TABLE IF NOT EXISTS watchlist (
    id INT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL UNIQUE COMMENT '股票代码',
    name_en VARCHAR(100) COMMENT '英文名称',
    name_cn VARCHAR(100) COMMENT '中文名称',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_symbol (symbol),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='关注股票表';

-- 插入示例股票
INSERT INTO stocks (symbol, name, is_active) VALUES
('AAPL', 'Apple Inc.', TRUE),
('TSLA', 'Tesla Inc.', TRUE),
('NVDA', 'NVIDIA Corporation', TRUE)
ON DUPLICATE KEY UPDATE name=name;
