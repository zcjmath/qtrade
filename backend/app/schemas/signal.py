"""
信号相关的Pydantic Schema定义
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date


class FilterRequest(BaseModel):
    """筛选请求Schema"""
    signal_min: Optional[float] = Field(0.0, ge=0.0, le=1.0, description="最小信号值")
    signal_max: Optional[float] = Field(1.0, ge=0.0, le=1.0, description="最大信号值")
    industry: Optional[str] = Field(None, description="行业筛选")
    sort_by: Optional[str] = Field("combined_signal", description="排序字段")
    order: Optional[str] = Field("desc", description="排序方向")

    model_config = {
        "json_schema_extra": {
            "example": {
                "signal_min": 0.6,
                "signal_max": 1.0,
                "industry": "半导体",
                "sort_by": "combined_signal",
                "order": "desc"
            }
        }
    }


class SignalCalculationRequest(BaseModel):
    """信号计算请求Schema"""
    stock_code: str = Field(..., description="股票代码")
    calculation_date: Optional[date] = Field(None, description="计算日期，默认为今日")

    model_config = {
        "json_schema_extra": {
            "example": {
                "stock_code": "600519",
                "calculation_date": "2025-12-22"
            }
        }
    }


class SignalCalculationResponse(BaseModel):
    """信号计算响应Schema"""
    stock_code: str = Field(..., description="股票代码")
    signal_date: date = Field(..., description="信号日期")
    short_signal: Optional[float] = Field(None, description="短期信号值")
    mid_signal: Optional[float] = Field(None, description="中期信号值")
    long_signal: Optional[float] = Field(None, description="长期信号值")
    combined_signal: Optional[float] = Field(None, description="综合信号值")
    recommendation: str = Field(..., description="交易建议")

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "stock_code": "600519",
                "signal_date": "2025-12-22",
                "short_signal": 0.72,
                "mid_signal": 0.65,
                "long_signal": 0.88,
                "combined_signal": 0.74,
                "recommendation": "买入"
            }
        }
    }
