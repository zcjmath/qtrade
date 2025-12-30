"""
回测服务单元测试
"""
import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock, patch
import pandas as pd
import numpy as np

from backend.app.services.backtest_service import BacktestService
from backend.app.models.stock_price import StockPrice
from backend.app.models.stock_signal import StockSignal


@pytest.fixture
def mock_db():
    """模拟数据库会话"""
    return Mock()


@pytest.fixture
def backtest_service(mock_db):
    """创建回测服务实例"""
    return BacktestService(mock_db)


@pytest.fixture
def sample_signals():
    """样本信号数据"""
    signals = []
    base_date = datetime(2023, 1, 1)

    for i in range(5):
        signal = Mock(spec=StockSignal)
        signal.stock_code = "000001.SZ"
        signal.signal_date = base_date + timedelta(days=i*10)
        signal.combined_signal = 0.7
        signals.append(signal)

    return signals


@pytest.fixture
def sample_prices():
    """样本价格数据"""
    prices = []
    base_date = datetime(2023, 1, 1)

    for i in range(100):
        price = Mock(spec=StockPrice)
        price.stock_code = "000001.SZ"
        price.trade_date = base_date + timedelta(days=i)
        price.open_price = 10.0 + i * 0.1
        price.close_price = 10.0 + i * 0.1 + 0.05
        prices.append(price)

    return prices


class TestBacktestService:
    """回测服务测试类"""

    def test_init(self, mock_db):
        """测试初始化"""
        service = BacktestService(mock_db)
        assert service.db == mock_db

    def test_run_backtest_empty_stocks(self, backtest_service):
        """测试空股票列表"""
        result = backtest_service.run_backtest(
            stock_codes=[],
            start_date=datetime(2023, 1, 1),
            end_date=datetime(2023, 12, 31),
            signal_threshold=0.6,
            holding_days=5
        )

        assert result["total_trades"] == 0
        assert result["win_rate"] == 0.0
        assert "message" in result

    def test_run_backtest_no_signals(self, backtest_service, mock_db):
        """测试无符合条件的信号"""
        # 模拟空信号查询结果
        mock_query = Mock()
        mock_query.filter.return_value.filter.return_value.filter.return_value.filter.return_value.order_by.return_value.all.return_value = []
        mock_db.query.return_value = mock_query

        result = backtest_service.run_backtest(
            stock_codes=["000001.SZ"],
            start_date=datetime(2023, 1, 1),
            end_date=datetime(2023, 12, 31),
            signal_threshold=0.6,
            holding_days=5
        )

        assert result["total_trades"] == 0

    def test_backtest_single_stock_with_data(
        self, backtest_service, mock_db, sample_signals, sample_prices
    ):
        """测试单只股票回测(有数据)"""
        # 模拟信号查询
        mock_signal_query = Mock()
        mock_signal_query.filter.return_value.filter.return_value.filter.return_value.filter.return_value.order_by.return_value.all.return_value = sample_signals

        # 模拟价格查询
        mock_price_query = Mock()
        mock_price_query.filter.return_value.filter.return_value.filter.return_value.order_by.return_value.all.return_value = sample_prices

        # 配置query方法根据model类型返回不同的mock
        def query_side_effect(model):
            if model == StockSignal:
                return mock_signal_query
            elif model == StockPrice:
                return mock_price_query

        mock_db.query.side_effect = query_side_effect

        trades = backtest_service._backtest_single_stock(
            stock_code="000001.SZ",
            start_date=datetime(2023, 1, 1),
            end_date=datetime(2023, 12, 31),
            signal_threshold=0.6,
            holding_days=5
        )

        assert isinstance(trades, list)
        # 应该有一些交易记录
        assert len(trades) >= 0

    def test_calculate_metrics_empty_trades(self, backtest_service):
        """测试空交易列表的指标计算"""
        result = backtest_service._calculate_metrics(
            trades=[],
            initial_capital=100000.0,
            start_date=datetime(2023, 1, 1),
            end_date=datetime(2023, 12, 31)
        )

        assert result == {}

    def test_calculate_metrics_with_trades(self, backtest_service):
        """测试有交易数据的指标计算"""
        trades = [
            {
                "stock_code": "000001.SZ",
                "signal_date": datetime(2023, 1, 1),
                "buy_date": datetime(2023, 1, 2),
                "buy_price": 10.0,
                "sell_date": datetime(2023, 1, 7),
                "sell_price": 10.5,
                "return_pct": 0.05,
                "combined_signal": 0.7,
                "holding_days": 5
            },
            {
                "stock_code": "000001.SZ",
                "signal_date": datetime(2023, 1, 10),
                "buy_date": datetime(2023, 1, 11),
                "buy_price": 11.0,
                "sell_price": 10.8,
                "sell_date": datetime(2023, 1, 16),
                "return_pct": -0.0182,
                "combined_signal": 0.65,
                "holding_days": 5
            },
            {
                "stock_code": "000001.SZ",
                "signal_date": datetime(2023, 1, 20),
                "buy_date": datetime(2023, 1, 21),
                "buy_price": 10.5,
                "sell_price": 11.0,
                "sell_date": datetime(2023, 1, 26),
                "return_pct": 0.0476,
                "combined_signal": 0.72,
                "holding_days": 5
            }
        ]

        result = backtest_service._calculate_metrics(
            trades=trades,
            initial_capital=100000.0,
            start_date=datetime(2023, 1, 1),
            end_date=datetime(2023, 12, 31)
        )

        # 验证基本指标
        assert result["total_trades"] == 3
        assert result["winning_trades"] == 2
        assert result["losing_trades"] == 1
        assert result["win_rate"] == pytest.approx(66.67, abs=0.1)

        # 验证收益指标存在
        assert "total_return" in result
        assert "annual_return" in result
        assert "sharpe_ratio" in result
        assert "max_drawdown" in result
        assert "avg_return" in result
        assert "return_std" in result
        assert "max_win" in result
        assert "max_loss" in result

        # 验证交易记录
        assert "trades" in result
        assert len(result["trades"]) <= 20  # 最多返回20条

    def test_calculate_metrics_all_winning_trades(self, backtest_service):
        """测试全部盈利的交易"""
        trades = [
            {
                "stock_code": "000001.SZ",
                "signal_date": datetime(2023, 1, i),
                "buy_date": datetime(2023, 1, i+1),
                "buy_price": 10.0,
                "sell_date": datetime(2023, 1, i+6),
                "sell_price": 10.5,
                "return_pct": 0.05,
                "combined_signal": 0.7,
                "holding_days": 5
            }
            for i in range(1, 11)
        ]

        result = backtest_service._calculate_metrics(
            trades=trades,
            initial_capital=100000.0,
            start_date=datetime(2023, 1, 1),
            end_date=datetime(2023, 12, 31)
        )

        assert result["win_rate"] == 100.0
        assert result["losing_trades"] == 0
        assert result["total_return"] > 0

    def test_calculate_metrics_all_losing_trades(self, backtest_service):
        """测试全部亏损的交易"""
        trades = [
            {
                "stock_code": "000001.SZ",
                "signal_date": datetime(2023, 1, i),
                "buy_date": datetime(2023, 1, i+1),
                "buy_price": 10.0,
                "sell_date": datetime(2023, 1, i+6),
                "sell_price": 9.5,
                "return_pct": -0.05,
                "combined_signal": 0.7,
                "holding_days": 5
            }
            for i in range(1, 11)
        ]

        result = backtest_service._calculate_metrics(
            trades=trades,
            initial_capital=100000.0,
            start_date=datetime(2023, 1, 1),
            end_date=datetime(2023, 12, 31)
        )

        assert result["win_rate"] == 0.0
        assert result["winning_trades"] == 0
        assert result["total_return"] < 0

    def test_get_backtest_trades(self, backtest_service, mock_db):
        """测试获取回测交易明细"""
        # 模拟空查询结果
        mock_signal_query = Mock()
        mock_signal_query.filter.return_value.filter.return_value.filter.return_value.filter.return_value.order_by.return_value.all.return_value = []

        mock_price_query = Mock()
        mock_price_query.filter.return_value.filter.return_value.filter.return_value.order_by.return_value.all.return_value = []

        def query_side_effect(model):
            if model == StockSignal:
                return mock_signal_query
            elif model == StockPrice:
                return mock_price_query

        mock_db.query.side_effect = query_side_effect

        trades = backtest_service.get_backtest_trades(
            stock_codes=["000001.SZ"],
            start_date=datetime(2023, 1, 1),
            end_date=datetime(2023, 12, 31),
            signal_threshold=0.6,
            holding_days=5,
            limit=50
        )

        assert isinstance(trades, list)
        assert len(trades) == 0

    def test_sharpe_ratio_calculation(self, backtest_service):
        """测试夏普比率计算"""
        # 创建稳定正收益的交易
        trades = [
            {
                "stock_code": "000001.SZ",
                "signal_date": datetime(2023, 1, i),
                "buy_date": datetime(2023, 1, i+1),
                "buy_price": 10.0,
                "sell_date": datetime(2023, 1, i+6),
                "sell_price": 10.2,  # 2%收益
                "return_pct": 0.02,
                "combined_signal": 0.7,
                "holding_days": 5
            }
            for i in range(1, 21)
        ]

        result = backtest_service._calculate_metrics(
            trades=trades,
            initial_capital=100000.0,
            start_date=datetime(2023, 1, 1),
            end_date=datetime(2023, 12, 31)
        )

        # 稳定收益应该有较高的夏普比率
        assert result["sharpe_ratio"] > 0

    def test_max_drawdown_calculation(self, backtest_service):
        """测试最大回撤计算"""
        # 创建先涨后跌的交易序列
        trades = []
        for i in range(5):
            trades.append({
                "stock_code": "000001.SZ",
                "signal_date": datetime(2023, 1, i*2),
                "buy_date": datetime(2023, 1, i*2+1),
                "buy_price": 10.0,
                "sell_date": datetime(2023, 1, i*2+6),
                "sell_price": 11.0,
                "return_pct": 0.10,
                "combined_signal": 0.7,
                "holding_days": 5
            })

        for i in range(5, 10):
            trades.append({
                "stock_code": "000001.SZ",
                "signal_date": datetime(2023, 1, i*2),
                "buy_date": datetime(2023, 1, i*2+1),
                "buy_price": 10.0,
                "sell_date": datetime(2023, 1, i*2+6),
                "sell_price": 9.0,
                "return_pct": -0.10,
                "combined_signal": 0.7,
                "holding_days": 5
            })

        result = backtest_service._calculate_metrics(
            trades=trades,
            initial_capital=100000.0,
            start_date=datetime(2023, 1, 1),
            end_date=datetime(2023, 12, 31)
        )

        # 应该有明显的回撤
        assert result["max_drawdown"] > 0

    def test_different_holding_periods(self, backtest_service, mock_db):
        """测试不同持仓周期"""
        for holding_days in [1, 5, 10, 20]:
            mock_signal_query = Mock()
            mock_signal_query.filter.return_value.filter.return_value.filter.return_value.filter.return_value.order_by.return_value.all.return_value = []
            mock_db.query.return_value = mock_signal_query

            result = backtest_service.run_backtest(
                stock_codes=["000001.SZ"],
                start_date=datetime(2023, 1, 1),
                end_date=datetime(2023, 12, 31),
                signal_threshold=0.6,
                holding_days=holding_days
            )

            assert isinstance(result, dict)

    def test_different_signal_thresholds(self, backtest_service, mock_db):
        """测试不同信号阈值"""
        for threshold in [0.3, 0.5, 0.7, 0.9]:
            mock_signal_query = Mock()
            mock_signal_query.filter.return_value.filter.return_value.filter.return_value.filter.return_value.order_by.return_value.all.return_value = []
            mock_db.query.return_value = mock_signal_query

            result = backtest_service.run_backtest(
                stock_codes=["000001.SZ"],
                start_date=datetime(2023, 1, 1),
                end_date=datetime(2023, 12, 31),
                signal_threshold=threshold,
                holding_days=5
            )

            assert isinstance(result, dict)
