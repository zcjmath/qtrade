# 数据模型设计：AI驱动A股量化交易系统

**阶段**: Phase 1 - 数据模型设计
**日期**: 2025-12-19
**数据库**: MySQL 8.0+
**ORM**: SQLAlchemy 2.0+

## 概述

本文档定义A股量化交易系统的MySQL数据库表结构。系统采用7张核心表存储股票基础信息、历史交易数据、基本面数据、新闻数据、交易信号、北向资金流向和行业指数数据。

**设计原则**:
1. 遵循第三范式,避免数据冗余
2. 使用复合索引优化查询性能
3. 使用InnoDB引擎支持事务和外键
4. 使用`DECIMAL`类型存储金融数据避免浮点误差
5. 使用`TINYINT`类型存储枚举值(替代ENUM,更灵活,便于扩展)

---

## 表1: stocks (股票基础信息表)

### 用途
存储A股股票的基础信息,包括股票代码、名称、所属行业、上市日期等。

### 表结构

| 字段名        | 数据类型           | 约束          | 说明                        |
|---------------|-------------------|---------------|----------------------------|
| id            | INT               | PRIMARY KEY, AUTO_INCREMENT | 主键ID       |
| stock_code    | VARCHAR(10)       | UNIQUE, NOT NULL | 股票代码(如600519)        |
| stock_name    | VARCHAR(50)       | NOT NULL      | 股票名称(如贵州茅台)        |
| industry      | VARCHAR(50)       | NULL          | 所属行业(申万一级行业分类)   |
| listing_date  | DATE              | NULL          | 上市日期                    |
| created_at    | DATETIME          | DEFAULT CURRENT_TIMESTAMP | 创建时间       |
| updated_at    | DATETIME          | DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

### 索引
- PRIMARY KEY: `id`
- UNIQUE INDEX: `idx_stock_code` ON `stock_code`
- INDEX: `idx_industry` ON `industry` (用于行业筛选)

### SQLAlchemy模型示例

```python
from sqlalchemy import Column, Integer, String, Date, DateTime, func
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Stock(Base):
    __tablename__ = 'stocks'

    id = Column(Integer, primary_key=True, autoincrement=True)
    stock_code = Column(String(10), unique=True, nullable=False, index=True)
    stock_name = Column(String(50), nullable=False)
    industry = Column(String(50), nullable=True, index=True)
    listing_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
```

### 示例数据

```sql
INSERT INTO stocks (stock_code, stock_name, industry, listing_date) VALUES
('600519', '贵州茅台', '食品饮料', '2001-08-27'),
('000858', '五粮液', '食品饮料', '1998-04-27'),
('600036', '招商银行', '银行', '2002-04-09');
```

---

## 表2: daily_data (日线交易数据表)

### 用途
存储股票每日的开高低收价格、成交量、成交额等交易数据。支持前复权处理。

### 表结构

| 字段名        | 数据类型           | 约束          | 说明                        |
|---------------|-------------------|---------------|----------------------------|
| id            | BIGINT            | PRIMARY KEY, AUTO_INCREMENT | 主键ID       |
| stock_code    | VARCHAR(10)       | NOT NULL      | 股票代码,外键关联stocks.stock_code |
| trade_date    | DATE              | NOT NULL      | 交易日期                    |
| open_price    | DECIMAL(10,2)     | NULL          | 开盘价(前复权)              |
| close_price   | DECIMAL(10,2)     | NULL          | 收盘价(前复权)              |
| high_price    | DECIMAL(10,2)     | NULL          | 最高价(前复权)              |
| low_price     | DECIMAL(10,2)     | NULL          | 最低价(前复权)              |
| volume        | BIGINT            | NULL          | 成交量(手)                  |
| amount        | DECIMAL(18,2)     | NULL          | 成交额(元)                  |
| turnover_rate | DECIMAL(8,4)      | NULL          | 换手率(%)                   |
| created_at    | DATETIME          | DEFAULT CURRENT_TIMESTAMP | 创建时间       |

### 索引
- PRIMARY KEY: `id`
- UNIQUE INDEX: `idx_stock_date` ON `(stock_code, trade_date)` (防止重复数据)
- INDEX: `idx_trade_date` ON `trade_date` (用于按日期查询)

### 外键约束
- FOREIGN KEY `fk_stock_code` REFERENCES `stocks(stock_code)` ON DELETE CASCADE

### SQLAlchemy模型示例

```python
class DailyData(Base):
    __tablename__ = 'daily_data'

    id = Column(Integer, primary_key=True, autoincrement=True)
    stock_code = Column(String(10), ForeignKey('stocks.stock_code', ondelete='CASCADE'), nullable=False)
    trade_date = Column(Date, nullable=False, index=True)
    open_price = Column(DECIMAL(10, 2), nullable=True)
    close_price = Column(DECIMAL(10, 2), nullable=True)
    high_price = Column(DECIMAL(10, 2), nullable=True)
    low_price = Column(DECIMAL(10, 2), nullable=True)
    volume = Column(BigInteger, nullable=True)
    amount = Column(DECIMAL(18, 2), nullable=True)
    turnover_rate = Column(DECIMAL(8, 4), nullable=True)
    created_at = Column(DateTime, default=func.now())

    __table_args__ = (
        Index('idx_stock_date', 'stock_code', 'trade_date', unique=True),
    )
```

### 示例数据

```sql
INSERT INTO daily_data (stock_code, trade_date, open_price, close_price, high_price, low_price, volume, amount) VALUES
('600519', '2025-12-18', 1850.00, 1865.50, 1870.00, 1845.00, 1250000, 2325625000.00),
('600519', '2025-12-17', 1840.00, 1850.00, 1855.00, 1838.00, 1180000, 2180900000.00);
```

---

## 表3: fundamentals (基本面数据表)

### 用途
存储上市公司的基本面财务数据,包括ROE、营收增长率、毛利率、研发费用等核心指标。

### 表结构

| 字段名             | 数据类型           | 约束          | 说明                        |
|-------------------|-------------------|---------------|----------------------------|
| id                | BIGINT            | PRIMARY KEY, AUTO_INCREMENT | 主键ID       |
| stock_code        | VARCHAR(10)       | NOT NULL      | 股票代码,外键关联stocks.stock_code |
| report_period     | VARCHAR(10)       | NOT NULL      | 报告期(如2024Q3)            |
| roe               | DECIMAL(8,4)      | NULL          | 净资产收益率ROE(%)          |
| revenue           | DECIMAL(18,2)     | NULL          | 营业收入(万元)              |
| revenue_growth    | DECIMAL(8,4)      | NULL          | 营收同比增长率(%)           |
| net_profit        | DECIMAL(18,2)     | NULL          | 净利润(万元)                |
| gross_margin      | DECIMAL(8,4)      | NULL          | 毛利率(%)                   |
| rd_expense        | DECIMAL(18,2)     | NULL          | 研发费用(万元)              |
| rd_expense_ratio  | DECIMAL(8,4)      | NULL          | 研发费用占营收比例(%)       |
| patent_count      | INT               | NULL          | 专利数量                    |
| esg_score         | DECIMAL(5,2)      | NULL          | ESG评分(0-100)              |
| created_at        | DATETIME          | DEFAULT CURRENT_TIMESTAMP | 创建时间       |

### 索引
- PRIMARY KEY: `id`
- UNIQUE INDEX: `idx_stock_period` ON `(stock_code, report_period)` (防止重复数据)
- INDEX: `idx_report_period` ON `report_period`

### 外键约束
- FOREIGN KEY `fk_stock_code` REFERENCES `stocks(stock_code)` ON DELETE CASCADE

### SQLAlchemy模型示例

```python
class Fundamentals(Base):
    __tablename__ = 'fundamentals'

    id = Column(Integer, primary_key=True, autoincrement=True)
    stock_code = Column(String(10), ForeignKey('stocks.stock_code', ondelete='CASCADE'), nullable=False)
    report_period = Column(String(10), nullable=False)
    roe = Column(DECIMAL(8, 4), nullable=True)
    revenue = Column(DECIMAL(18, 2), nullable=True)
    revenue_growth = Column(DECIMAL(8, 4), nullable=True)
    net_profit = Column(DECIMAL(18, 2), nullable=True)
    gross_margin = Column(DECIMAL(8, 4), nullable=True)
    rd_expense = Column(DECIMAL(18, 2), nullable=True)
    rd_expense_ratio = Column(DECIMAL(8, 4), nullable=True)
    patent_count = Column(Integer, nullable=True)
    esg_score = Column(DECIMAL(5, 2), nullable=True)
    created_at = Column(DateTime, default=func.now())

    __table_args__ = (
        Index('idx_stock_period', 'stock_code', 'report_period', unique=True),
    )
```

---

## 表4: news (新闻数据表)

### 用途
存储与股票相关的财经新闻,包含情绪标签(利好/利空/中性)和情绪得分。

### 表结构

| 字段名           | 数据类型           | 约束          | 说明                        |
|-----------------|-------------------|---------------|----------------------------|
| id              | BIGINT            | PRIMARY KEY, AUTO_INCREMENT | 主键ID       |
| stock_code      | VARCHAR(10)       | NOT NULL      | 股票代码,外键关联stocks.stock_code |
| title           | VARCHAR(200)      | NOT NULL      | 新闻标题                    |
| content_summary | TEXT              | NULL          | 新闻摘要                    |
| publish_time    | DATETIME          | NOT NULL      | 发布时间                    |
| source          | VARCHAR(50)       | NULL          | 新闻来源(如财联社)          |
| sentiment_label | TINYINT           | DEFAULT 2     | 情绪标签(1=利好,2=中性,3=利空) |
| sentiment_score | DECIMAL(3,2)      | NULL          | 情绪得分(0-1)               |
| keywords        | VARCHAR(200)      | NULL          | 关键词(逗号分隔)            |
| created_at      | DATETIME          | DEFAULT CURRENT_TIMESTAMP | 创建时间       |

### 索引
- PRIMARY KEY: `id`
- INDEX: `idx_stock_publish` ON `(stock_code, publish_time)` (用于按股票和时间查询)
- INDEX: `idx_sentiment` ON `sentiment_label` (用于情绪筛选)

### 外键约束
- FOREIGN KEY `fk_stock_code` REFERENCES `stocks(stock_code)` ON DELETE CASCADE

### SQLAlchemy模型示例

```python
from sqlalchemy import SmallInteger

# 情绪标签常量定义
class SentimentLabel:
    POSITIVE = 1  # 利好
    NEUTRAL = 2   # 中性
    NEGATIVE = 3  # 利空

class News(Base):
    __tablename__ = 'news'

    id = Column(Integer, primary_key=True, autoincrement=True)
    stock_code = Column(String(10), ForeignKey('stocks.stock_code', ondelete='CASCADE'), nullable=False)
    title = Column(String(200), nullable=False)
    content_summary = Column(Text, nullable=True)
    publish_time = Column(DateTime, nullable=False, index=True)
    source = Column(String(50), nullable=True)
    sentiment_label = Column(SmallInteger, default=SentimentLabel.NEUTRAL, index=True, comment='情绪标签: 1=利好,2=中性,3=利空')
    sentiment_score = Column(DECIMAL(3, 2), nullable=True)
    keywords = Column(String(200), nullable=True)
    created_at = Column(DateTime, default=func.now())

    __table_args__ = (
        Index('idx_stock_publish', 'stock_code', 'publish_time'),
    )
```

---

## 表5: signals (交易信号表)

### 用途
存储系统计算的短期/中期/长期交易信号值和综合信号值,以及对应的交易建议。

### 表结构

| 字段名             | 数据类型           | 约束          | 说明                        |
|-------------------|-------------------|---------------|----------------------------|
| id                | BIGINT            | PRIMARY KEY, AUTO_INCREMENT | 主键ID       |
| stock_code        | VARCHAR(10)       | NOT NULL      | 股票代码,外键关联stocks.stock_code |
| signal_date       | DATE              | NOT NULL      | 信号计算日期                |
| short_signal      | DECIMAL(4,3)      | NULL          | 短期信号值(0-1)             |
| mid_signal        | DECIMAL(4,3)      | NULL          | 中期信号值(0-1)             |
| long_signal       | DECIMAL(4,3)      | NULL          | 长期信号值(0-1)             |
| combined_signal   | DECIMAL(4,3)      | NULL          | 综合信号值(0-1)             |
| recommendation    | TINYINT           | NULL          | 交易建议(1=买入,2=持有,3=卖出) |
| created_at        | DATETIME          | DEFAULT CURRENT_TIMESTAMP | 创建时间       |

### 索引
- PRIMARY KEY: `id`
- UNIQUE INDEX: `idx_stock_signal_date` ON `(stock_code, signal_date)` (防止重复数据)
- INDEX: `idx_combined_signal` ON `combined_signal` (用于信号值筛选)
- INDEX: `idx_recommendation` ON `recommendation` (用于建议筛选)

### 外键约束
- FOREIGN KEY `fk_stock_code` REFERENCES `stocks(stock_code)` ON DELETE CASCADE

### SQLAlchemy模型示例

```python
from sqlalchemy import SmallInteger

# 交易建议常量定义
class Recommendation:
    BUY = 1     # 买入
    HOLD = 2    # 持有
    SELL = 3    # 卖出

class Signal(Base):
    __tablename__ = 'signals'

    id = Column(Integer, primary_key=True, autoincrement=True)
    stock_code = Column(String(10), ForeignKey('stocks.stock_code', ondelete='CASCADE'), nullable=False)
    signal_date = Column(Date, nullable=False)
    short_signal = Column(DECIMAL(4, 3), nullable=True)
    mid_signal = Column(DECIMAL(4, 3), nullable=True)
    long_signal = Column(DECIMAL(4, 3), nullable=True)
    combined_signal = Column(DECIMAL(4, 3), nullable=True, index=True)
    recommendation = Column(SmallInteger, nullable=True, index=True, comment='交易建议: 1=买入,2=持有,3=卖出')
    created_at = Column(DateTime, default=func.now())

    __table_args__ = (
        Index('idx_stock_signal_date', 'stock_code', 'signal_date', unique=True),
    )
```

---

## 表6: northbound_flow (北向资金流向表)

### 用途
存储通过沪深港通进入A股的境外资金(北向资金)的每日流入流出数据。

### 表结构

| 字段名        | 数据类型           | 约束          | 说明                        |
|---------------|-------------------|---------------|----------------------------|
| id            | BIGINT            | PRIMARY KEY, AUTO_INCREMENT | 主键ID       |
| stock_code    | VARCHAR(10)       | NOT NULL      | 股票代码,外键关联stocks.stock_code |
| flow_date     | DATE              | NOT NULL      | 资金流向日期                |
| net_inflow    | DECIMAL(18,2)     | NULL          | 净流入金额(万元,正数为流入,负数为流出) |
| buy_amount    | DECIMAL(18,2)     | NULL          | 买入金额(万元)              |
| sell_amount   | DECIMAL(18,2)     | NULL          | 卖出金额(万元)              |
| created_at    | DATETIME          | DEFAULT CURRENT_TIMESTAMP | 创建时间       |

### 索引
- PRIMARY KEY: `id`
- UNIQUE INDEX: `idx_stock_flow_date` ON `(stock_code, flow_date)` (防止重复数据)
- INDEX: `idx_flow_date` ON `flow_date`

### 外键约束
- FOREIGN KEY `fk_stock_code` REFERENCES `stocks(stock_code)` ON DELETE CASCADE

### SQLAlchemy模型示例

```python
class NorthboundFlow(Base):
    __tablename__ = 'northbound_flow'

    id = Column(Integer, primary_key=True, autoincrement=True)
    stock_code = Column(String(10), ForeignKey('stocks.stock_code', ondelete='CASCADE'), nullable=False)
    flow_date = Column(Date, nullable=False)
    net_inflow = Column(DECIMAL(18, 2), nullable=True)
    buy_amount = Column(DECIMAL(18, 2), nullable=True)
    sell_amount = Column(DECIMAL(18, 2), nullable=True)
    created_at = Column(DateTime, default=func.now())

    __table_args__ = (
        Index('idx_stock_flow_date', 'stock_code', 'flow_date', unique=True),
    )
```

---

## 表7: industry_index (行业指数表)

### 用途
存储申万一级行业指数的每日涨跌幅数据,用于计算行业景气度。

### 表结构

| 字段名        | 数据类型           | 约束          | 说明                        |
|---------------|-------------------|---------------|----------------------------|
| id            | BIGINT            | PRIMARY KEY, AUTO_INCREMENT | 主键ID       |
| industry_name | VARCHAR(50)       | NOT NULL      | 行业名称(如半导体、新能源)  |
| index_date    | DATE              | NOT NULL      | 指数日期                    |
| index_value   | DECIMAL(10,2)     | NULL          | 指数点位                    |
| change_pct    | DECIMAL(8,4)      | NULL          | 涨跌幅(%)                   |
| created_at    | DATETIME          | DEFAULT CURRENT_TIMESTAMP | 创建时间       |

### 索引
- PRIMARY KEY: `id`
- UNIQUE INDEX: `idx_industry_date` ON `(industry_name, index_date)` (防止重复数据)
- INDEX: `idx_industry_name` ON `industry_name`

### SQLAlchemy模型示例

```python
class IndustryIndex(Base):
    __tablename__ = 'industry_index'

    id = Column(Integer, primary_key=True, autoincrement=True)
    industry_name = Column(String(50), nullable=False, index=True)
    index_date = Column(Date, nullable=False)
    index_value = Column(DECIMAL(10, 2), nullable=True)
    change_pct = Column(DECIMAL(8, 4), nullable=True)
    created_at = Column(DateTime, default=func.now())

    __table_args__ = (
        Index('idx_industry_date', 'industry_name', 'index_date', unique=True),
    )
```

---

## 数据关系图 (ER Diagram)

```
stocks (1) ──┬── (*) daily_data
             ├── (*) fundamentals
             ├── (*) news
             ├── (*) signals
             ├── (*) northbound_flow
             └── (通过industry字段关联) industry_index
```

**说明**:
- `stocks`表是核心主表,其他6张表通过`stock_code`外键关联
- `industry_index`通过`stocks.industry`字段间接关联(非强制外键)

---

## 数据库初始化SQL

```sql
-- 创建数据库
CREATE DATABASE IF NOT EXISTS qtrade_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE qtrade_db;

-- 表1: stocks
CREATE TABLE stocks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    stock_code VARCHAR(10) UNIQUE NOT NULL,
    stock_name VARCHAR(50) NOT NULL,
    industry VARCHAR(50) NULL,
    listing_date DATE NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_stock_code (stock_code),
    INDEX idx_industry (industry)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 表2: daily_data
CREATE TABLE daily_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    stock_code VARCHAR(10) NOT NULL,
    trade_date DATE NOT NULL,
    open_price DECIMAL(10,2) NULL,
    close_price DECIMAL(10,2) NULL,
    high_price DECIMAL(10,2) NULL,
    low_price DECIMAL(10,2) NULL,
    volume BIGINT NULL,
    amount DECIMAL(18,2) NULL,
    turnover_rate DECIMAL(8,4) NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE INDEX idx_stock_date (stock_code, trade_date),
    INDEX idx_trade_date (trade_date),
    FOREIGN KEY fk_stock_code (stock_code) REFERENCES stocks(stock_code) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 其他表类似结构,详见上述定义...
```

---

## 数据迁移策略

使用Alembic管理数据库版本:

```bash
# 初始化Alembic
alembic init sql/migrations

# 生成迁移文件
alembic revision --autogenerate -m "创建初始表结构"

# 执行迁移
alembic upgrade head

# 回滚迁移
alembic downgrade -1
```

---

## 性能优化建议

1. **分区策略**: `daily_data`、`signals`表可按`trade_date/signal_date`年份分区,提升历史数据查询性能
2. **批量插入**: 使用`INSERT INTO ... VALUES (...), (...)`批量插入,减少数据库往返
3. **连接池**: 配置SQLAlchemy连接池(`pool_size=5, max_overflow=10`)
4. **只读副本**: 如需扩展,可配置MySQL主从复制,读操作走从库
5. **定期归档**: 超过3年的历史数据可归档到冷存储(如Parquet文件)

---

## 数据完整性约束

1. **外键级联删除**: 删除`stocks`记录时,自动删除关联的历史数据
2. **唯一索引**: 防止重复数据插入(`stock_code + date`组合唯一)
3. **NOT NULL约束**: 关键字段(如`stock_code`、日期)不允许为空
4. **TINYINT范围约束**: 使用应用层常量类(如`SentimentLabel`、`Recommendation`)约束枚举值,避免ENUM类型的扩展限制
5. **CHECK约束**: 可添加以下约束确保数据有效性
   - `CHECK(combined_signal >= 0 AND combined_signal <= 1)` - 信号值在0-1范围
   - `CHECK(sentiment_label IN (1, 2, 3))` - 情绪标签有效值
   - `CHECK(recommendation IN (1, 2, 3))` - 交易建议有效值

---

**下一步**: 生成API契约文档(`contracts/`)和快速入门指南(`quickstart.md`)。
