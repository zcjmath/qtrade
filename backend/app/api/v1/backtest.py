"""
回测API路由
提供策略回测功能的HTTP接口
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ...database import get_db
from ...services.backtest_service import BacktestService
from ...schemas.backtest import (
    BacktestRequest,
    BacktestResponse,
    BacktestTradesRequest,
    BacktestTradesResponse,
    TradeRecord
)

router = APIRouter()


@router.post("/backtest", response_model=BacktestResponse)
def run_backtest(
    request: BacktestRequest,
    db: Session = Depends(get_db)
):
    """
    运行回测

    参数:
    - stock_codes: 股票代码列表
    - start_date: 回测开始日期
    - end_date: 回测结束日期
    - signal_threshold: 信号阈值(默认0.6)
    - holding_days: 持仓天数(默认5)
    - initial_capital: 初始资金(默认100000)

    返回:
    - 回测结果,包含胜率、夏普比率、最大回撤等指标
    """
    try:
        backtest_service = BacktestService(db)
        result = backtest_service.run_backtest(
            stock_codes=request.stock_codes,
            start_date=request.start_date,
            end_date=request.end_date,
            signal_threshold=request.signal_threshold,
            holding_days=request.holding_days,
            initial_capital=request.initial_capital
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"回测失败: {str(e)}")


@router.post("/backtest/trades", response_model=BacktestTradesResponse)
def get_backtest_trades(
    request: BacktestTradesRequest,
    db: Session = Depends(get_db)
):
    """
    获取回测交易明细

    参数:
    - stock_codes: 股票代码列表
    - start_date: 开始日期
    - end_date: 结束日期
    - signal_threshold: 信号阈值
    - holding_days: 持仓天数
    - limit: 返回记录数(默认50)

    返回:
    - 交易记录列表
    """
    try:
        backtest_service = BacktestService(db)
        trades = backtest_service.get_backtest_trades(
            stock_codes=request.stock_codes,
            start_date=request.start_date,
            end_date=request.end_date,
            signal_threshold=request.signal_threshold,
            holding_days=request.holding_days,
            limit=request.limit
        )
        return {
            "trades": trades,
            "total": len(trades)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取交易明细失败: {str(e)}")
