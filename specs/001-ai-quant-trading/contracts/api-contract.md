# API契约文档：AI驱动A股量化交易系统

**版本**: v1
**协议**: HTTP/REST
**基础URL**: `http://localhost:8000/api/v1`
**内容类型**: `application/json`
**字符编码**: `UTF-8`

## 概述

本文档定义FastAPI后端提供的RESTful API契约,供Streamlit前端调用。所有API遵循RESTful设计原则,使用JSON格式传输数据,HTTP状态码表示操作结果。

**认证方式**: 无(单用户本地运行,无需认证)

**数据源说明**:
- 主数据源: Tushare Pro (付费版,需配置`TUSHARE_TOKEN`)
- 备用数据源: AkShare (免费开源,当Tushare不可用时自动降级)
- 数据源切换: 通过环境变量`DATA_SOURCE`配置(默认`tushare`,可选`akshare`)
- 所有API返回的股票数据、行情数据、新闻数据均来自上述数据源,对前端调用方透明

---

## API端点列表

| 端点路径                        | 方法  | 功能描述                      |
|---------------------------------|-------|-------------------------------|
| `/api/v1/stocks`                | GET   | 获取股票列表(含信号值)        |
| `/api/v1/stocks/{stock_code}`   | GET   | 获取股票详情(K线、新闻、指标) |
| `/api/v1/signals/calculate`     | POST  | 计算指定股票的交易信号        |
| `/api/v1/news`                  | GET   | 获取新闻列表                  |
| `/api/v1/backtest`              | POST  | 执行回测                      |
| `/api/v1/vix`                   | GET   | 获取VIX替代指标               |

---

## 1. GET /api/v1/stocks - 获取股票列表

### 请求参数 (Query String)

| 参数名            | 类型    | 必填 | 说明                                  | 示例            |
|-------------------|---------|------|---------------------------------------|-----------------|
| signal_min        | float   | 否   | 综合信号最小值(0-1)                   | 0.6             |
| signal_max        | float   | 否   | 综合信号最大值(0-1)                   | 1.0             |
| industry          | string  | 否   | 行业筛选(多个用逗号分隔)              | 半导体,新能源   |
| sort_by           | string  | 否   | 排序字段(combined_signal/short_signal/mid_signal/long_signal) | combined_signal |
| order             | string  | 否   | 排序方向(asc/desc)                    | desc            |
| limit             | int     | 否   | 返回数量限制                          | 50              |

### 请求示例

```http
GET /api/v1/stocks?signal_min=0.6&industry=半导体&sort_by=combined_signal&order=desc&limit=50
```

### 响应Schema (200 OK)

```json
{
  "status": "success",
  "data": [
    {
      "stock_code": "600519",
      "stock_name": "贵州茅台",
      "industry": "食品饮料",
      "short_signal": 0.72,
      "mid_signal": 0.65,
      "long_signal": 0.88,
      "combined_signal": 0.74,
      "recommendation": "买入",
      "signal_date": "2025-12-18"
    },
    {
      "stock_code": "000858",
      "stock_name": "五粮液",
      "industry": "食品饮料",
      "short_signal": 0.68,
      "mid_signal": 0.58,
      "long_signal": 0.75,
      "combined_signal": 0.66,
      "recommendation": "买入",
      "signal_date": "2025-12-18"
    }
  ],
  "meta": {
    "total": 18,
    "returned": 2
  }
}
```

### 错误响应 (400 Bad Request)

```json
{
  "status": "error",
  "error": "Invalid signal range",
  "detail": "signal_min must be less than signal_max",
  "code": 400
}
```

---

## 2. GET /api/v1/stocks/{stock_code} - 获取股票详情

### 路径参数

| 参数名      | 类型   | 必填 | 说明       | 示例   |
|-------------|--------|------|------------|--------|
| stock_code  | string | 是   | 股票代码   | 600519 |

### 请求参数 (Query String)

| 参数名        | 类型   | 必填 | 说明                      | 示例       |
|---------------|--------|------|---------------------------|------------|
| include_kline | bool   | 否   | 是否包含K线数据(默认true) | true       |
| include_news  | bool   | 否   | 是否包含新闻数据(默认true)| true       |
| kline_days    | int    | 否   | K线数据天数(默认180)      | 180        |

### 请求示例

```http
GET /api/v1/stocks/600519?include_kline=true&include_news=true&kline_days=180
```

### 响应Schema (200 OK)

```json
{
  "status": "success",
  "data": {
    "stock_info": {
      "stock_code": "600519",
      "stock_name": "贵州茅台",
      "industry": "食品饮料",
      "listing_date": "2001-08-27"
    },
    "signals": {
      "short_signal": 0.72,
      "mid_signal": 0.65,
      "long_signal": 0.88,
      "combined_signal": 0.74,
      "recommendation": "买入",
      "signal_date": "2025-12-18"
    },
    "indicators": {
      "short_term": {
        "rsi": 45.0,
        "volume_ratio": 1.80,
        "sentiment_score": 0.67
      },
      "mid_term": {
        "roe": 18.5,
        "revenue_growth": 25.3,
        "northbound_flow_status": "连续3日流入"
      },
      "long_term": {
        "patent_count": 150,
        "rd_expense_ratio": 8.0,
        "esg_score": 75.0
      }
    },
    "kline_data": [
      {
        "date": "2025-12-18",
        "open": 1850.00,
        "close": 1865.50,
        "high": 1870.00,
        "low": 1845.00,
        "volume": 1250000
      }
    ],
    "news": [
      {
        "title": "贵州茅台Q4业绩超预期",
        "publish_time": "2025-12-18T10:30:00",
        "sentiment_label": "利好",
        "sentiment_score": 0.82,
        "keywords": "营收增长,市场份额"
      }
    ]
  }
}
```

### 错误响应 (404 Not Found)

```json
{
  "status": "error",
  "error": "Stock not found",
  "detail": "Stock code 600519 does not exist",
  "code": 404
}
```

---

## 3. POST /api/v1/signals/calculate - 计算交易信号

### 请求Body

```json
{
  "stock_codes": ["600519", "000858"],
  "signal_date": "2025-12-18",
  "recalculate": false
}
```

| 字段名       | 类型     | 必填 | 说明                          |
|--------------|----------|------|-------------------------------|
| stock_codes  | string[] | 是   | 股票代码列表                  |
| signal_date  | string   | 否   | 信号计算日期(默认今日)        |
| recalculate  | bool     | 否   | 是否强制重新计算(默认false)   |

### 响应Schema (200 OK)

```json
{
  "status": "success",
  "data": {
    "signals": [
      {
        "stock_code": "600519",
        "short_signal": 0.72,
        "mid_signal": 0.65,
        "long_signal": 0.88,
        "combined_signal": 0.74,
        "recommendation": "买入"
      }
    ],
    "calculated_at": "2025-12-18T15:30:00"
  }
}
```

---

## 4. GET /api/v1/news - 获取新闻列表

### 请求参数 (Query String)

| 参数名         | 类型   | 必填 | 说明                       | 示例    |
|----------------|--------|------|----------------------------|---------|
| stock_code     | string | 否   | 股票代码                   | 600519  |
| sentiment      | string | 否   | 情绪筛选(利好/利空/中性)   | 利好    |
| days           | int    | 否   | 最近N天新闻(默认30)        | 30      |
| limit          | int    | 否   | 返回数量限制(默认5)        | 5       |

### 请求示例

```http
GET /api/v1/news?stock_code=600519&sentiment=利好&days=30&limit=5
```

### 响应Schema (200 OK)

```json
{
  "status": "success",
  "data": [
    {
      "id": 12345,
      "stock_code": "600519",
      "title": "贵州茅台Q4业绩超预期",
      "content_summary": "贵州茅台发布Q4业绩快报,营收同比增长28%,超市场预期...",
      "publish_time": "2025-12-18T10:30:00",
      "source": "财联社",
      "sentiment_label": "利好",
      "sentiment_score": 0.82,
      "keywords": "营收增长,市场份额"
    }
  ],
  "meta": {
    "total": 15,
    "returned": 5
  }
}
```

---

## 5. POST /api/v1/backtest - 执行回测

### 请求Body

```json
{
  "stock_codes": ["600519", "000858"],
  "start_date": "2023-01-01",
  "end_date": "2025-12-18",
  "signal_threshold": 0.6,
  "holding_days": 5
}
```

| 字段名            | 类型     | 必填 | 说明                          |
|-------------------|----------|------|-------------------------------|
| stock_codes       | string[] | 是   | 回测股票列表                  |
| start_date        | string   | 是   | 回测开始日期                  |
| end_date          | string   | 是   | 回测结束日期                  |
| signal_threshold  | float    | 否   | 买入信号阈值(默认0.6)         |
| holding_days      | int      | 否   | 持仓天数(默认5)               |

### 响应Schema (200 OK)

```json
{
  "status": "success",
  "data": {
    "backtest_period": {
      "start": "2023-01-01",
      "end": "2025-12-18",
      "total_days": 730
    },
    "performance": {
      "win_rate": 0.58,
      "sharpe_ratio": 1.2,
      "max_drawdown": 0.25,
      "total_return": 0.35,
      "total_trades": 120
    },
    "equity_curve": [
      {"date": "2023-01-01", "cumulative_return": 1.0},
      {"date": "2023-01-05", "cumulative_return": 1.02}
    ]
  }
}
```

---

## 6. GET /api/v1/vix - 获取VIX替代指标

### 请求参数
无

### 响应Schema (200 OK)

```json
{
  "status": "success",
  "data": {
    "vix_proxy": 32.5,
    "threshold": 30.0,
    "risk_level": "高",
    "warning": "市场波动率过高,建议暂停交易",
    "calculated_at": "2025-12-18T15:00:00"
  }
}
```

---

## 通用响应格式

### 成功响应 (2xx)

```json
{
  "status": "success",
  "data": { /* 具体数据 */ },
  "meta": { /* 元数据(可选) */ }
}
```

### 错误响应 (4xx/5xx)

```json
{
  "status": "error",
  "error": "错误类型(简短描述)",
  "detail": "详细错误信息",
  "code": 400
}
```

### HTTP状态码

| 状态码 | 说明                 | 示例场景                   |
|--------|----------------------|----------------------------|
| 200    | 请求成功             | 正常返回数据               |
| 400    | 请求参数错误         | 信号范围无效               |
| 404    | 资源不存在           | 股票代码不存在             |
| 500    | 服务器内部错误       | 数据库连接失败             |

---

## 数据类型定义

### StockListItem

```python
{
  "stock_code": str,          # 股票代码
  "stock_name": str,          # 股票名称
  "industry": str,            # 所属行业
  "short_signal": float,      # 短期信号(0-1)
  "mid_signal": float,        # 中期信号(0-1)
  "long_signal": float,       # 长期信号(0-1)
  "combined_signal": float,   # 综合信号(0-1)
  "recommendation": str,      # 交易建议(买入/持有/卖出)
  "signal_date": str          # 信号日期(YYYY-MM-DD)
}
```

### KlineData

```python
{
  "date": str,                # 交易日期(YYYY-MM-DD)
  "open": float,              # 开盘价
  "close": float,             # 收盘价
  "high": float,              # 最高价
  "low": float,               # 最低价
  "volume": int               # 成交量(手)
}
```

### NewsItem

```python
{
  "id": int,                  # 新闻ID
  "stock_code": str,          # 股票代码
  "title": str,               # 新闻标题
  "content_summary": str,     # 新闻摘要
  "publish_time": str,        # 发布时间(ISO 8601)
  "source": str,              # 新闻来源
  "sentiment_label": str,     # 情绪标签(利好/利空/中性)
  "sentiment_score": float,   # 情绪得分(0-1)
  "keywords": str             # 关键词(逗号分隔)
}
```

---

## 枚举值映射说明

为避免MySQL ENUM类型的扩展限制,系统使用TINYINT存储枚举值,API响应时自动转换为中文字符串:

**交易建议(recommendation)**:
- `1` → "买入"
- `2` → "持有"
- `3` → "卖出"

**情绪标签(sentiment_label)**:
- `1` → "利好"
- `2` → "中性"
- `3` → "利空"

所有API响应中的`recommendation`和`sentiment_label`字段均为中文字符串,内部存储为整数。

---

## Pydantic Schema示例

以下是后端`backend/schemas/stock.py`中的Pydantic模型示例:

```python
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date, datetime
from enum import Enum

# API层枚举类型定义(用于类型安全和验证)
class RecommendationEnum(str, Enum):
    """交易建议枚举"""
    BUY = "买入"
    HOLD = "持有"
    SELL = "卖出"

class SentimentEnum(str, Enum):
    """情绪标签枚举"""
    POSITIVE = "利好"
    NEUTRAL = "中性"
    NEGATIVE = "利空"

class StockListRequest(BaseModel):
    signal_min: Optional[float] = Field(None, ge=0.0, le=1.0)
    signal_max: Optional[float] = Field(None, ge=0.0, le=1.0)
    industry: Optional[str] = None
    sort_by: Optional[str] = Field("combined_signal", regex="^(combined_signal|short_signal|mid_signal|long_signal)$")
    order: Optional[str] = Field("desc", regex="^(asc|desc)$")
    limit: Optional[int] = Field(50, ge=1, le=100)

class StockListItem(BaseModel):
    stock_code: str
    stock_name: str
    industry: Optional[str]
    short_signal: Optional[float]
    mid_signal: Optional[float]
    long_signal: Optional[float]
    combined_signal: Optional[float]
    recommendation: Optional[RecommendationEnum]  # 枚举类型,自动验证
    signal_date: date

class StockListResponse(BaseModel):
    status: str = "success"
    data: List[StockListItem]
    meta: dict

class ErrorResponse(BaseModel):
    status: str = "error"
    error: str
    detail: str
    code: int
```

### ORM模型层的枚举映射

在`backend/models/`中的SQLAlchemy ORM模型使用TINYINT存储枚举值,需要建立与API层Enum的映射关系:

```python
# backend/models/signal.py
from sqlalchemy import Column, Integer, String, Date, SmallInteger, DECIMAL
from backend.schemas.stock import RecommendationEnum

# 枚举值映射器
class RecommendationMapper:
    """交易建议的数据库整数与API枚举之间的映射"""

    # 数据库值 -> API枚举
    DB_TO_ENUM = {
        1: RecommendationEnum.BUY,
        2: RecommendationEnum.HOLD,
        3: RecommendationEnum.SELL,
    }

    # API枚举 -> 数据库值
    ENUM_TO_DB = {
        RecommendationEnum.BUY: 1,
        RecommendationEnum.HOLD: 2,
        RecommendationEnum.SELL: 3,
    }

    @classmethod
    def to_enum(cls, db_value: int) -> RecommendationEnum:
        """将数据库整数转换为API枚举"""
        return cls.DB_TO_ENUM.get(db_value, RecommendationEnum.HOLD)

    @classmethod
    def to_db(cls, enum_value: RecommendationEnum) -> int:
        """将API枚举转换为数据库整数"""
        return cls.ENUM_TO_DB.get(enum_value, 2)

class Signal(Base):
    __tablename__ = 'signals'

    id = Column(Integer, primary_key=True)
    stock_code = Column(String(10), nullable=False)
    signal_date = Column(Date, nullable=False)
    combined_signal = Column(DECIMAL(4, 3), nullable=True)
    recommendation = Column(SmallInteger, nullable=True, comment='1=买入,2=持有,3=卖出')

    def to_dict(self):
        """转换为字典,自动映射枚举"""
        return {
            'stock_code': self.stock_code,
            'signal_date': self.signal_date,
            'combined_signal': float(self.combined_signal) if self.combined_signal else None,
            'recommendation': RecommendationMapper.to_enum(self.recommendation) if self.recommendation else None,
        }
```

同样,`News`模型也需要`SentimentMapper`:

```python
# backend/models/news.py
from backend.schemas.stock import SentimentEnum

class SentimentMapper:
    """情绪标签的数据库整数与API枚举之间的映射"""

    DB_TO_ENUM = {
        1: SentimentEnum.POSITIVE,
        2: SentimentEnum.NEUTRAL,
        3: SentimentEnum.NEGATIVE,
    }

    ENUM_TO_DB = {
        SentimentEnum.POSITIVE: 1,
        SentimentEnum.NEUTRAL: 2,
        SentimentEnum.NEGATIVE: 3,
    }

    @classmethod
    def to_enum(cls, db_value: int) -> SentimentEnum:
        return cls.DB_TO_ENUM.get(db_value, SentimentEnum.NEUTRAL)

    @classmethod
    def to_db(cls, enum_value: SentimentEnum) -> int:
        return cls.ENUM_TO_DB.get(enum_value, 2)
```

---

## 前端调用示例

以下是`frontend/services/api_client.py`中的调用示例:

```python
import httpx
from typing import List, Dict, Optional

class APIClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.client = httpx.Client(timeout=10.0)

    def get_stocks(
        self,
        signal_min: Optional[float] = None,
        signal_max: Optional[float] = None,
        industry: Optional[str] = None,
        sort_by: str = "combined_signal",
        order: str = "desc",
        limit: int = 50
    ) -> Dict:
        """获取股票列表"""
        params = {
            "signal_min": signal_min,
            "signal_max": signal_max,
            "industry": industry,
            "sort_by": sort_by,
            "order": order,
            "limit": limit
        }
        # 移除None值
        params = {k: v for k, v in params.items() if v is not None}

        response = self.client.get(f"{self.base_url}/api/v1/stocks", params=params)
        response.raise_for_status()
        return response.json()

    def get_stock_detail(self, stock_code: str) -> Dict:
        """获取股票详情"""
        response = self.client.get(f"{self.base_url}/api/v1/stocks/{stock_code}")
        response.raise_for_status()
        return response.json()
```

---

**下一步**: 生成`quickstart.md`快速入门指南,包含环境搭建、数据库初始化、API启动和前端运行完整流程。
