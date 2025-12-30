"""
股票相关的Pydantic Schema定义
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date
from enum import Enum
from ..models.signal import RecommendationEnum


class SentimentEnum(str, Enum):
    """情绪标签枚举"""
    POSITIVE = "利好"
    NEUTRAL = "中性"
    NEGATIVE = "利空"


class StockBase(BaseModel):
    """股票基础Schema"""
    stock_code: str = Field(..., description="股票代码")
    stock_name: str = Field(..., description="股票名称")
    industry: Optional[str] = Field(None, description="所属行业")


class StockCreate(StockBase):
    """创建股票Schema"""
    listing_date: Optional[date] = Field(None, description="上市日期")


class StockListItem(BaseModel):
    """股票列表项Schema"""
    stock_code: str = Field(..., description="股票代码")
    stock_name: str = Field(..., description="股票名称")
    industry: Optional[str] = Field(None, description="所属行业")
    short_signal: Optional[float] = Field(None, description="短期信号值")
    mid_signal: Optional[float] = Field(None, description="中期信号值")
    long_signal: Optional[float] = Field(None, description="长期信号值")
    combined_signal: Optional[float] = Field(None, description="综合信号值")
    recommendation: Optional[RecommendationEnum] = Field(None, description="交易建议")
    signal_date: Optional[date] = Field(None, description="信号计算日期")

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "stock_code": "600519",
                "stock_name": "贵州茅台",
                "industry": "白酒",
                "short_signal": 0.72,
                "mid_signal": 0.65,
                "long_signal": 0.88,
                "combined_signal": 0.74,
                "recommendation": "买入",
                "signal_date": "2025-12-22"
            }
        }
    }


class StockListRequest(BaseModel):
    """股票列表请求Schema"""
    signal_min: float = Field(0.0, ge=0.0, le=1.0, description="最小信号值")
    signal_max: float = Field(1.0, ge=0.0, le=1.0, description="最大信号值")
    industry: Optional[str] = Field(None, description="行业筛选")
    sort_by: str = Field("combined_signal", description="排序字段")
    order: str = Field("desc", description="排序方向: asc/desc")
    limit: int = Field(50, ge=1, le=200, description="返回数量限制")


class StockListResponse(BaseModel):
    """股票列表响应Schema"""
    stocks: List[StockListItem] = Field(..., description="股票列表")
    total: int = Field(..., description="总数量")
    vix_value: Optional[float] = Field(None, description="当前VIX值")

    model_config = {
        "json_schema_extra": {
            "example": {
                "stocks": [
                    {
                        "stock_code": "600519",
                        "stock_name": "贵州茅台",
                        "industry": "白酒",
                        "short_signal": 0.72,
                        "mid_signal": 0.65,
                        "long_signal": 0.88,
                        "combined_signal": 0.74,
                        "recommendation": "买入",
                        "signal_date": "2025-12-22"
                    }
                ],
                "total": 50,
                "vix_value": 28.5
            }
        }
    }


class VIXResponse(BaseModel):
    """VIX响应Schema"""
    vix_value: float = Field(..., description="VIX指数值")
    status: str = Field(..., description="市场状态: normal/warning/danger")
    message: str = Field(..., description="风险提示信息")
    calculation_time: str = Field(..., description="计算时间")

    model_config = {
        "json_schema_extra": {
            "example": {
                "vix_value": 32.5,
                "status": "danger",
                "message": "⚠️ 市场波动率过高 (VIX: 32.5) | 建议暂停交易",
                "calculation_time": "2025-12-22 15:00:00"
            }
        }
    }


class KlineData(BaseModel):
    """K线数据Schema"""
    trade_date: str = Field(..., description="交易日期")
    open_price: float = Field(..., description="开盘价")
    close_price: float = Field(..., description="收盘价")
    high_price: float = Field(..., description="最高价")
    low_price: float = Field(..., description="最低价")
    volume: float = Field(..., description="成交量")
    amount: Optional[float] = Field(None, description="成交额")

    model_config = {
        "json_schema_extra": {
            "example": {
                "trade_date": "2025-12-22",
                "open_price": 1650.50,
                "close_price": 1680.00,
                "high_price": 1695.00,
                "low_price": 1645.00,
                "volume": 1250000,
                "amount": 2100000000
            }
        }
    }


class NewsItem(BaseModel):
    """新闻项Schema"""
    title: str = Field(..., description="新闻标题")
    publish_time: str = Field(..., description="发布时间")
    sentiment_label: SentimentEnum = Field(..., description="情绪标签")
    sentiment_score: float = Field(..., description="情绪得分")
    content: Optional[str] = Field(None, description="新闻内容")

    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "公司业绩持续增长，市场前景广阔",
                "publish_time": "2025-12-22 10:30:00",
                "sentiment_label": "利好",
                "sentiment_score": 0.85,
                "content": "..."
            }
        }
    }


class IndicatorCard(BaseModel):
    """指标卡片Schema"""
    name: str = Field(..., description="指标名称")
    value: str = Field(..., description="指标值")
    description: str = Field(..., description="指标描述")
    trend: Optional[str] = Field(None, description="趋势：up/down/stable")

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "RSI",
                "value": "65.8",
                "description": "相对强弱指标，14日均值",
                "trend": "up"
            }
        }
    }


class StockDetailResponse(BaseModel):
    """股票详情响应Schema"""
    stock_code: str = Field(..., description="股票代码")
    stock_name: str = Field(..., description="股票名称")
    industry: Optional[str] = Field(None, description="所属行业")
    kline_data: List[KlineData] = Field(..., description="K线数据（近6个月）")
    news: List[NewsItem] = Field(..., description="相关新闻（最近5条）")
    indicators: List[IndicatorCard] = Field(..., description="技术指标卡片")

    model_config = {
        "json_schema_extra": {
            "example": {
                "stock_code": "600519",
                "stock_name": "贵州茅台",
                "industry": "白酒",
                "kline_data": [],
                "news": [],
                "indicators": [
                    {
                        "name": "RSI",
                        "value": "65.8",
                        "description": "相对强弱指标",
                        "trend": "up"
                    },
                    {
                        "name": "ROE",
                        "value": "28.5%",
                        "description": "净资产收益率",
                        "trend": "stable"
                    }
                ]
            }
        }
    }
