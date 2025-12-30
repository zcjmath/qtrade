"""
回测服务
提供策略回测功能,计算胜率、夏普比率、最大回撤等指标
"""
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
import pandas as pd
import numpy as np
from ..models.daily_data import DailyData
from ..models.signal import Signal


class BacktestService:
    """
    回测服务类
    使用Pandas向量化回测,评估策略有效性
    """

    def __init__(self, db: Session):
        self.db = db

    def run_backtest(
        self,
        stock_codes: List[str],
        start_date: datetime,
        end_date: datetime,
        signal_threshold: float = 0.6,
        holding_days: int = 5,
        initial_capital: float = 100000.0
    ) -> Dict[str, Any]:
        """
        运行回测

        参数:
            stock_codes: 股票代码列表
            start_date: 回测开始日期
            end_date: 回测结束日期
            signal_threshold: 信号阈值(>threshold才买入)
            holding_days: 持仓天数
            initial_capital: 初始资金

        返回:
            回测结果字典,包含胜率、夏普比率、最大回撤等指标
        """
        all_trades = []

        for stock_code in stock_codes:
            trades = self._backtest_single_stock(
                stock_code=stock_code,
                start_date=start_date,
                end_date=end_date,
                signal_threshold=signal_threshold,
                holding_days=holding_days
            )
            all_trades.extend(trades)

        if not all_trades:
            return {
                "total_trades": 0,
                "win_rate": 0.0,
                "sharpe_ratio": 0.0,
                "max_drawdown": 0.0,
                "total_return": 0.0,
                "annual_return": 0.0,
                "message": "未找到符合条件的交易信号"
            }

        # 计算回测指标
        metrics = self._calculate_metrics(
            trades=all_trades,
            initial_capital=initial_capital,
            start_date=start_date,
            end_date=end_date
        )

        return metrics

    def _backtest_single_stock(
        self,
        stock_code: str,
        start_date: datetime,
        end_date: datetime,
        signal_threshold: float,
        holding_days: int
    ) -> List[Dict[str, Any]]:
        """
        对单只股票进行回测

        返回:
            交易记录列表
        """
        # 获取信号数据
        signals = self.db.query(Signal).filter(
            Signal.stock_code == stock_code,
            Signal.signal_date >= start_date,
            Signal.signal_date <= end_date,
            Signal.combined_signal >= signal_threshold
        ).order_by(Signal.signal_date).all()

        if not signals:
            return []

        # 获取价格数据
        prices = self.db.query(DailyData).filter(
            DailyData.stock_code == stock_code,
            DailyData.trade_date >= start_date,
            DailyData.trade_date <= end_date
        ).order_by(DailyData.trade_date).all()

        if not prices:
            return []

        # 转换为DataFrame便于处理
        price_df = pd.DataFrame([{
            'date': p.trade_date,
            'close': float(p.close_price),
            'open': float(p.open_price)
        } for p in prices])
        price_df.set_index('date', inplace=True)

        trades = []

        for signal in signals:
            signal_date = signal.signal_date

            # 找到买入日期(信号日期的下一个交易日)
            future_prices = price_df[price_df.index > signal_date]
            if future_prices.empty:
                continue

            buy_date = future_prices.index[0]
            buy_price = future_prices.iloc[0]['open']  # 使用开盘价买入

            # 计算卖出日期(持仓N天后)
            holding_prices = future_prices[future_prices.index > buy_date]
            if len(holding_prices) < holding_days:
                continue

            sell_date = holding_prices.index[holding_days - 1]
            sell_price = holding_prices.iloc[holding_days - 1]['close']  # 使用收盘价卖出

            # 计算收益率
            return_pct = (sell_price - buy_price) / buy_price

            trades.append({
                'stock_code': stock_code,
                'signal_date': signal_date,
                'buy_date': buy_date,
                'buy_price': buy_price,
                'sell_date': sell_date,
                'sell_price': sell_price,
                'return_pct': return_pct,
                'combined_signal': signal.combined_signal,
                'holding_days': holding_days
            })

        return trades

    def _calculate_metrics(
        self,
        trades: List[Dict[str, Any]],
        initial_capital: float,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, Any]:
        """
        计算回测指标

        返回:
            包含各项指标的字典
        """
        if not trades:
            return {}

        # 转换为DataFrame
        df = pd.DataFrame(trades)

        # 1. 胜率 (Win Rate)
        winning_trades = len(df[df['return_pct'] > 0])
        total_trades = len(df)
        win_rate = winning_trades / total_trades if total_trades > 0 else 0.0

        # 2. 总收益率
        returns = df['return_pct'].values
        cumulative_returns = (1 + returns).cumprod()
        total_return = cumulative_returns[-1] - 1 if len(cumulative_returns) > 0 else 0.0

        # 3. 年化收益率
        days = (end_date - start_date).days
        years = days / 365.0
        annual_return = (1 + total_return) ** (1 / years) - 1 if years > 0 and total_return > -1 else 0.0

        # 4. 夏普比率 (假设无风险利率为3%)
        risk_free_rate = 0.03
        excess_returns = returns - (risk_free_rate / 252)  # 日化无风险利率
        sharpe_ratio = (
            np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(252)
            if len(excess_returns) > 0 and np.std(excess_returns) > 0
            else 0.0
        )

        # 5. 最大回撤 (Maximum Drawdown)
        cumulative_values = initial_capital * (1 + returns).cumprod()
        running_max = np.maximum.accumulate(cumulative_values)
        drawdown = (cumulative_values - running_max) / running_max
        max_drawdown = abs(drawdown.min()) if len(drawdown) > 0 else 0.0

        # 6. 平均收益率
        avg_return = np.mean(returns) if len(returns) > 0 else 0.0

        # 7. 收益标准差(波动率)
        return_std = np.std(returns) if len(returns) > 0 else 0.0

        # 8. 最大单笔收益/损失
        max_win = df['return_pct'].max() if len(df) > 0 else 0.0
        max_loss = df['return_pct'].min() if len(df) > 0 else 0.0

        return {
            "total_trades": total_trades,
            "winning_trades": winning_trades,
            "losing_trades": total_trades - winning_trades,
            "win_rate": round(win_rate * 100, 2),  # 转换为百分比
            "total_return": round(total_return * 100, 2),
            "annual_return": round(annual_return * 100, 2),
            "sharpe_ratio": round(sharpe_ratio, 2),
            "max_drawdown": round(max_drawdown * 100, 2),
            "avg_return": round(avg_return * 100, 2),
            "return_std": round(return_std * 100, 2),
            "max_win": round(max_win * 100, 2),
            "max_loss": round(max_loss * 100, 2),
            "trades": trades[:20]  # 返回前20条交易记录作为样本
        }

    def get_backtest_trades(
        self,
        stock_codes: List[str],
        start_date: datetime,
        end_date: datetime,
        signal_threshold: float = 0.6,
        holding_days: int = 5,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        获取回测交易明细

        返回:
            交易记录列表
        """
        all_trades = []

        for stock_code in stock_codes:
            trades = self._backtest_single_stock(
                stock_code=stock_code,
                start_date=start_date,
                end_date=end_date,
                signal_threshold=signal_threshold,
                holding_days=holding_days
            )
            all_trades.extend(trades)

        # 按信号日期降序排序
        all_trades.sort(key=lambda x: x['signal_date'], reverse=True)

        return all_trades[:limit]
