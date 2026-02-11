-- 分析模型表初始化
CREATE TABLE IF NOT EXISTS analysis_models (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    name VARCHAR(100) NOT NULL COMMENT '模型名称',
    description TEXT COMMENT '模型描述',
    parameters JSON NOT NULL COMMENT '模型参数配置',
    weights JSON NOT NULL COMMENT '参数权重配置',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    user_id INT COMMENT '用户ID',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_user_id (user_id),
    INDEX idx_is_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='分析模型表';

-- 插入示例模型
INSERT INTO analysis_models (name, description, parameters, weights) VALUES
(
    '价值投资模型',
    '基于PE、PB等估值指标的价值投资模型',
    JSON_OBJECT(
        'calc_indexes', JSON_ARRAY(1, 3, 12, 13, 14),
        'capital_distribution', true
    ),
    JSON_OBJECT(
        'pe_ttm_ratio', 0.3,
        'pb_ratio', 0.3,
        'change_rate', 0.2,
        'capital_flow', 0.2
    )
),
(
    '趋势跟踪模型',
    '基于价格趋势和成交量的趋势跟踪模型',
    JSON_OBJECT(
        'calc_indexes', JSON_ARRAY(1, 3, 4, 11, 15, 16),
        'candlestick', JSON_OBJECT('period', 'day', 'count', 20)
    ),
    JSON_OBJECT(
        'change_rate', 0.4,
        'volume_ratio', 0.3,
        'five_day_change_rate', 0.3
    )
),
(
    '综合评分模型',
    '综合考虑估值、趋势、资金等多个维度的综合模型',
    JSON_OBJECT(
        'calc_indexes', JSON_ARRAY(1, 3, 4, 11, 12, 13, 15),
        'capital_distribution', true,
        'candlestick', JSON_OBJECT('period', 'day', 'count', 10)
    ),
    JSON_OBJECT(
        'pe_ttm_ratio', 0.2,
        'pb_ratio', 0.15,
        'change_rate', 0.2,
        'volume_ratio', 0.15,
        'capital_flow', 0.3
    )
);
