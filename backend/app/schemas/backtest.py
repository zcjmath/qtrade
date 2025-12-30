"""
回测相关Schema定义
"""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class BacktestRequest(BaseModel):
    """
    回测请求参数
    """
    stock_codes: List[str] = Field(
        ...,
        description="股票代码列表",
        example=["000001.SZ", "600000.SH"]
    )
    start_date: datetime = Field(
        ...,
        description="回测开始日期",
        example="2023-01-01"
    )
    end_date: datetime = Field(
        ...,
        description="回测结束日期",
        example="2023-12-31"
    )
    signal_threshold: float = Field(
        default=0.6,
        ge=0.0,
        le=1.0,
        description="信号阈值(>threshold才买入)",
        example=0.6
    )
    holding_days: int = Field(
        default=5,
        ge=1,
        le=60,
        description="持仓天数",
        example=5
    )
    initial_capital: float = Field(
        default=100000.0,
        gt=0,
        description="初始资金",
        example=100000.0
    )


class TradeRecord(BaseModel):
    """
    交易记录
    """
    stock_code: str = Field(..., description="股票代码")
    signal_date: datetime = Field(..., description="信号生成日期")
    buy_date: datetime = Field(..., description="买入日期")
    buy_price: float = Field(..., description="买入价格")
    sell_date: datetime = Field(..., description="卖出日期")
    sell_price: float = Field(..., description="卖出价格")
    return_pct: float = Field(..., description="收益率")
    combined_signal: float = Field(..., description="综合信号值")
    holding_days: int = Field(..., description="持仓天数")


class BacktestResponse(BaseModel):
    """
    回测结果响应
    """
    total_trades: int = Field(..., description="总交易次数")
    winning_trades: int = Field(..., description="盈利交易次数")
    losing_trades: int = Field(..., description="亏损交易次数")
    win_rate: float = Field(..., description="胜率(%)")
    total_return: float = Field(..., description="总收益率(%)")
    annual_return: float = Field(..., description="年化收益率(%)")
    sharpe_ratio: float = Field(..., description="夏普比率")
    max_drawdown: float = Field(..., description="最大回撤(%)")
    avg_return: float = Field(..., description="平均收益率(%)")
    return_std: float = Field(..., description="收益标准差(%)")
    max_win: float = Field(..., description="最大单笔收益(%)")
    max_loss: float = Field(..., description="最大单笔损失(%)")
    trades: List[TradeRecord] = Field(
        default_factory=list,
        description="交易记录样本(前20条)"
    )
    message: Optional[str] = Field(None, description="提示信息")


class BacktestTradesRequest(BaseModel):
    """
    获取回测交易明细请求
    """
    stock_codes: List[str] = Field(..., description="股票代码列表")
    start_date: datetime = Field(..., description="开始日期")
    end_date: datetime = Field(..., description="结束日期")
    signal_threshold: float = Field(default=0.6, description="信号阈值")
    holding_days: int = Field(default=5, description="持仓天数")
    limit: int = Field(default=50, ge=1, le=200, description="返回记录数")


class BacktestTradesResponse(BaseModel):
    """
    回测交易明细响应
    """
    trades: List[TradeRecord] = Field(..., description="交易记录列表")
    total: int = Field(..., description="总记录数")
