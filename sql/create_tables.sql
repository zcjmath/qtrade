-- QTrade建表SQL脚本
-- 包含所有业务表的建表语句
-- 生成时间: 2025-12-22

USE qtrade;

-- =====================================================
-- 1. 股票基础信息表 (stocks)
-- =====================================================
CREATE TABLE IF NOT EXISTS `stocks` (
    `id` INT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `stock_code` VARCHAR(10) NOT NULL COMMENT '股票代码，如600519',
    `stock_name` VARCHAR(50) NOT NULL COMMENT '股票名称，如贵州茅台',
    `industry` VARCHAR(50) DEFAULT NULL COMMENT '所属行业，如白酒',
    `listing_date` DATE DEFAULT NULL COMMENT '上市日期',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_stock_code` (`stock_code`),
    KEY `idx_stock_code` (`stock_code`),
    KEY `idx_industry` (`industry`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='股票基础信息表';

-- =====================================================
-- 2. 交易信号表 (signals)
-- =====================================================
CREATE TABLE IF NOT EXISTS `signals` (
    `id` INT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `stock_code` VARCHAR(10) NOT NULL COMMENT '股票代码',
    `signal_date` DATE NOT NULL COMMENT '信号计算日期',
    `short_signal` FLOAT DEFAULT NULL COMMENT '短期信号值(0-3个月)',
    `mid_signal` FLOAT DEFAULT NULL COMMENT '中期信号值(3-12个月)',
    `long_signal` FLOAT DEFAULT NULL COMMENT '长期信号值(1年以上)',
    `combined_signal` FLOAT DEFAULT NULL COMMENT '综合信号值',
    `recommendation` TINYINT DEFAULT NULL COMMENT '交易建议: 1=买入, 2=持有, 3=卖出',
    PRIMARY KEY (`id`),
    KEY `idx_stock_code` (`stock_code`),
    KEY `idx_signal_date` (`signal_date`),
    KEY `idx_stock_date` (`stock_code`, `signal_date`),
    KEY `idx_combined_signal` (`combined_signal`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='交易信号表';

-- =====================================================
-- 3. 日线行情数据表 (daily_data)
-- =====================================================
CREATE TABLE IF NOT EXISTS `daily_data` (
    `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `stock_code` VARCHAR(10) NOT NULL COMMENT '股票代码',
    `trade_date` DATE NOT NULL COMMENT '交易日期',
    `open_price` DECIMAL(10, 2) DEFAULT NULL COMMENT '开盘价',
    `close_price` DECIMAL(10, 2) NOT NULL COMMENT '收盘价',
    `high_price` DECIMAL(10, 2) DEFAULT NULL COMMENT '最高价',
    `low_price` DECIMAL(10, 2) DEFAULT NULL COMMENT '最低价',
    `volume` BIGINT DEFAULT NULL COMMENT '成交量(手)',
    `amount` DECIMAL(20, 2) DEFAULT NULL COMMENT '成交额(元)',
    `change_pct` DECIMAL(10, 4) DEFAULT NULL COMMENT '涨跌幅(%)',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_stock_trade_date` (`stock_code`, `trade_date`),
    KEY `idx_stock_code` (`stock_code`),
    KEY `idx_trade_date` (`trade_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='日线行情数据表';

-- =====================================================
-- 4. 新闻数据表 (news)
-- =====================================================
CREATE TABLE IF NOT EXISTS `news` (
    `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `stock_code` VARCHAR(10) DEFAULT NULL COMMENT '关联股票代码',
    `title` VARCHAR(500) NOT NULL COMMENT '新闻标题',
    `content` TEXT DEFAULT NULL COMMENT '新闻正文',
    `source` VARCHAR(100) DEFAULT NULL COMMENT '新闻来源',
    `publish_time` DATETIME NOT NULL COMMENT '发布时间',
    `sentiment_label` TINYINT DEFAULT NULL COMMENT '情绪标签: 1=利好, 2=中性, 3=利空',
    `sentiment_score` FLOAT DEFAULT NULL COMMENT '情绪得分(0-1)',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (`id`),
    KEY `idx_stock_code` (`stock_code`),
    KEY `idx_publish_time` (`publish_time`),
    KEY `idx_sentiment_label` (`sentiment_label`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='新闻数据表';

-- =====================================================
-- 5. 基本面数据表 (fundamentals)
-- =====================================================
CREATE TABLE IF NOT EXISTS `fundamentals` (
    `id` INT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `stock_code` VARCHAR(10) NOT NULL COMMENT '股票代码',
    `report_date` DATE NOT NULL COMMENT '财报日期',
    `roe` DECIMAL(10, 4) DEFAULT NULL COMMENT 'ROE净资产收益率(%)',
    `revenue` DECIMAL(20, 2) DEFAULT NULL COMMENT '营业收入(元)',
    `revenue_growth` DECIMAL(10, 4) DEFAULT NULL COMMENT '营收增长率(%)',
    `gross_margin` DECIMAL(10, 4) DEFAULT NULL COMMENT '毛利率(%)',
    `net_profit` DECIMAL(20, 2) DEFAULT NULL COMMENT '净利润(元)',
    `net_profit_growth` DECIMAL(10, 4) DEFAULT NULL COMMENT '净利润增长率(%)',
    `patent_count` INT DEFAULT NULL COMMENT '专利数量',
    `rd_expense` DECIMAL(20, 2) DEFAULT NULL COMMENT '研发费用(元)',
    `rd_expense_ratio` DECIMAL(10, 4) DEFAULT NULL COMMENT '研发费用占营收比(%)',
    `esg_score` DECIMAL(10, 2) DEFAULT NULL COMMENT 'ESG评分(0-100)',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_stock_report_date` (`stock_code`, `report_date`),
    KEY `idx_stock_code` (`stock_code`),
    KEY `idx_report_date` (`report_date`),
    KEY `idx_roe` (`roe`),
    KEY `idx_revenue_growth` (`revenue_growth`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='基本面数据表';

-- =====================================================
-- 6. 北向资金流向表 (northbound_flow)
-- =====================================================
CREATE TABLE IF NOT EXISTS `northbound_flow` (
    `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `stock_code` VARCHAR(10) DEFAULT NULL COMMENT '股票代码(NULL表示整体)',
    `flow_date` DATE NOT NULL COMMENT '流向日期',
    `net_inflow_amount` DECIMAL(20, 2) NOT NULL COMMENT '净流入金额(元)',
    `buy_amount` DECIMAL(20, 2) DEFAULT NULL COMMENT '买入金额(元)',
    `sell_amount` DECIMAL(20, 2) DEFAULT NULL COMMENT '卖出金额(元)',
    `hold_amount` DECIMAL(20, 2) DEFAULT NULL COMMENT '持股金额(元)',
    `hold_pct` DECIMAL(10, 4) DEFAULT NULL COMMENT '持股比例(%)',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (`id`),
    KEY `idx_stock_code` (`stock_code`),
    KEY `idx_flow_date` (`flow_date`),
    KEY `idx_stock_flow_date` (`stock_code`, `flow_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='北向资金流向表';

-- =====================================================
-- 7. 行业指数表 (industry_index)
-- =====================================================
CREATE TABLE IF NOT EXISTS `industry_index` (
    `id` INT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `industry_name` VARCHAR(50) NOT NULL COMMENT '行业名称',
    `index_date` DATE NOT NULL COMMENT '指数日期',
    `index_value` DECIMAL(10, 2) NOT NULL COMMENT '指数值',
    `change_pct` DECIMAL(10, 4) DEFAULT NULL COMMENT '涨跌幅(%)',
    `volume` BIGINT DEFAULT NULL COMMENT '成交量(手)',
    `amount` DECIMAL(20, 2) DEFAULT NULL COMMENT '成交额(元)',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_industry_date` (`industry_name`, `index_date`),
    KEY `idx_industry_name` (`industry_name`),
    KEY `idx_index_date` (`index_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='行业指数表';

-- =====================================================
-- 8. VIX数据表 (vix_data)
-- =====================================================
CREATE TABLE IF NOT EXISTS `vix_data` (
    `id` INT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `vix_date` DATE NOT NULL COMMENT 'VIX日期',
    `vix_value` DECIMAL(10, 4) NOT NULL COMMENT 'VIX值',
    `base_index_code` VARCHAR(20) DEFAULT '000001.SH' COMMENT '基准指数代码',
    `calculation_method` VARCHAR(50) DEFAULT '20日波动率' COMMENT '计算方法',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_vix_date` (`vix_date`),
    KEY `idx_vix_date` (`vix_date`),
    KEY `idx_vix_value` (`vix_value`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='VIX波动率指数表';

-- =====================================================
-- 9. 回测结果表 (backtest_results)
-- =====================================================
CREATE TABLE IF NOT EXISTS `backtest_results` (
    `id` INT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `backtest_name` VARCHAR(100) NOT NULL COMMENT '回测名称',
    `strategy_config` JSON DEFAULT NULL COMMENT '策略配置(JSON)',
    `start_date` DATE NOT NULL COMMENT '回测开始日期',
    `end_date` DATE NOT NULL COMMENT '回测结束日期',
    `stock_pool` TEXT DEFAULT NULL COMMENT '股票池(逗号分隔)',
    `total_return` DECIMAL(10, 4) DEFAULT NULL COMMENT '总收益率(%)',
    `annual_return` DECIMAL(10, 4) DEFAULT NULL COMMENT '年化收益率(%)',
    `sharpe_ratio` DECIMAL(10, 4) DEFAULT NULL COMMENT '夏普比率',
    `max_drawdown` DECIMAL(10, 4) DEFAULT NULL COMMENT '最大回撤(%)',
    `win_rate` DECIMAL(10, 4) DEFAULT NULL COMMENT '胜率(%)',
    `trade_count` INT DEFAULT NULL COMMENT '交易次数',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (`id`),
    KEY `idx_backtest_name` (`backtest_name`),
    KEY `idx_start_date` (`start_date`),
    KEY `idx_end_date` (`end_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='回测结果表';

-- =====================================================
-- 10. 回测交易记录表 (backtest_trades)
-- =====================================================
CREATE TABLE IF NOT EXISTS `backtest_trades` (
    `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `backtest_id` INT NOT NULL COMMENT '回测ID',
    `stock_code` VARCHAR(10) NOT NULL COMMENT '股票代码',
    `trade_type` VARCHAR(10) NOT NULL COMMENT '交易类型: BUY/SELL',
    `trade_date` DATE NOT NULL COMMENT '交易日期',
    `trade_price` DECIMAL(10, 2) NOT NULL COMMENT '交易价格',
    `trade_volume` INT NOT NULL COMMENT '交易数量(股)',
    `trade_amount` DECIMAL(20, 2) NOT NULL COMMENT '交易金额(元)',
    `signal_value` FLOAT DEFAULT NULL COMMENT '信号值',
    `holding_days` INT DEFAULT NULL COMMENT '持有天数',
    `profit_loss` DECIMAL(20, 2) DEFAULT NULL COMMENT '盈亏金额(元)',
    `profit_loss_pct` DECIMAL(10, 4) DEFAULT NULL COMMENT '盈亏比例(%)',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (`id`),
    KEY `idx_backtest_id` (`backtest_id`),
    KEY `idx_stock_code` (`stock_code`),
    KEY `idx_trade_date` (`trade_date`),
    CONSTRAINT `fk_backtest_trades_backtest_id` FOREIGN KEY (`backtest_id`) REFERENCES `backtest_results` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='回测交易记录表';

-- =====================================================
-- 11. 数据更新日志表 (data_update_log)
-- =====================================================
CREATE TABLE IF NOT EXISTS `data_update_log` (
    `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `data_type` VARCHAR(50) NOT NULL COMMENT '数据类型: daily_data/news/fundamentals/northbound_flow等',
    `update_date` DATE NOT NULL COMMENT '更新日期',
    `data_source` VARCHAR(50) DEFAULT NULL COMMENT '数据源: tushare/akshare',
    `stock_code` VARCHAR(10) DEFAULT NULL COMMENT '股票代码(可选)',
    `record_count` INT DEFAULT 0 COMMENT '更新记录数',
    `status` VARCHAR(20) DEFAULT 'SUCCESS' COMMENT '状态: SUCCESS/FAILED/PARTIAL',
    `error_message` TEXT DEFAULT NULL COMMENT '错误信息',
    `duration_seconds` INT DEFAULT NULL COMMENT '耗时(秒)',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (`id`),
    KEY `idx_data_type` (`data_type`),
    KEY `idx_update_date` (`update_date`),
    KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='数据更新日志表';

-- =====================================================
-- 初始化测试数据(可选)
-- =====================================================

-- 插入示例股票数据
INSERT INTO `stocks` (`stock_code`, `stock_name`, `industry`, `listing_date`) VALUES
('600519', '贵州茅台', '白酒', '2001-08-27'),
('000858', '五粮液', '白酒', '1998-04-27'),
('000651', '格力电器', '家电', '1996-11-18'),
('300750', '宁德时代', '新能源', '2018-06-11'),
('601318', '中国平安', '保险', '2007-03-01')
ON DUPLICATE KEY UPDATE stock_name = VALUES(stock_name);

-- 提示信息
SELECT '建表脚本执行完成' AS message;
SELECT '请使用Alembic进行数据库迁移管理: alembic upgrade head' AS tip;
