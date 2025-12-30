"""
回测API端点单元测试
"""
import pytest
from datetime import datetime
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient

from backend.app.main import app


@pytest.fixture
def client():
    """创建测试客户端"""
    return TestClient(app)


@pytest.fixture
def sample_backtest_request():
    """样本回测请求"""
    return {
        "stock_codes": ["000001.SZ", "600000.SH"],
        "start_date": "2023-01-01",
        "end_date": "2023-12-31",
        "signal_threshold": 0.6,
        "holding_days": 5,
        "initial_capital": 100000.0
    }


@pytest.fixture
def sample_backtest_response():
    """样本回测响应"""
    return {
        "total_trades": 10,
        "winning_trades": 6,
        "losing_trades": 4,
        "win_rate": 60.0,
        "total_return": 15.5,
        "annual_return": 15.5,
        "sharpe_ratio": 1.2,
        "max_drawdown": 8.5,
        "avg_return": 1.55,
        "return_std": 3.2,
        "max_win": 8.0,
        "max_loss": -5.5,
        "trades": []
    }


class TestBacktestAPI:
    """回测API测试类"""

    @patch('backend.app.api.v1.backtest.BacktestService')
    def test_run_backtest_success(
        self, mock_backtest_service_class, client, sample_backtest_request, sample_backtest_response
    ):
        """测试成功运行回测"""
        # 模拟BacktestService
        mock_service = Mock()
        mock_backtest_service_class.return_value = mock_service
        mock_service.run_backtest.return_value = sample_backtest_response

        response = client.post("/api/v1/backtest", json=sample_backtest_request)

        assert response.status_code == 200
        data = response.json()

        assert data["total_trades"] == 10
        assert data["win_rate"] == 60.0
        assert data["sharpe_ratio"] == 1.2
        assert "trades" in data

    @patch('backend.app.api.v1.backtest.BacktestService')
    def test_run_backtest_no_trades(self, mock_backtest_service_class, client, sample_backtest_request):
        """测试无交易结果的回测"""
        mock_service = Mock()
        mock_backtest_service_class.return_value = mock_service
        mock_service.run_backtest.return_value = {
            "total_trades": 0,
            "win_rate": 0.0,
            "message": "未找到符合条件的交易信号"
        }

        response = client.post("/api/v1/backtest", json=sample_backtest_request)

        assert response.status_code == 200
        data = response.json()
        assert data["total_trades"] == 0

    def test_run_backtest_invalid_date_format(self, client):
        """测试无效的日期格式"""
        invalid_request = {
            "stock_codes": ["000001.SZ"],
            "start_date": "invalid-date",
            "end_date": "2023-12-31",
            "signal_threshold": 0.6,
            "holding_days": 5
        }

        response = client.post("/api/v1/backtest", json=invalid_request)

        # 应该返回422验证错误
        assert response.status_code == 422

    def test_run_backtest_empty_stock_codes(self, client):
        """测试空股票代码列表"""
        invalid_request = {
            "stock_codes": [],
            "start_date": "2023-01-01",
            "end_date": "2023-12-31",
            "signal_threshold": 0.6,
            "holding_days": 5
        }

        response = client.post("/api/v1/backtest", json=invalid_request)

        # 应该返回422验证错误(因为stock_codes不能为空)
        assert response.status_code == 422

    def test_run_backtest_invalid_threshold(self, client):
        """测试无效的信号阈值"""
        invalid_request = {
            "stock_codes": ["000001.SZ"],
            "start_date": "2023-01-01",
            "end_date": "2023-12-31",
            "signal_threshold": 1.5,  # 超出范围
            "holding_days": 5
        }

        response = client.post("/api/v1/backtest", json=invalid_request)

        assert response.status_code == 422

    def test_run_backtest_invalid_holding_days(self, client):
        """测试无效的持仓天数"""
        invalid_request = {
            "stock_codes": ["000001.SZ"],
            "start_date": "2023-01-01",
            "end_date": "2023-12-31",
            "signal_threshold": 0.6,
            "holding_days": 0  # 小于最小值
        }

        response = client.post("/api/v1/backtest", json=invalid_request)

        assert response.status_code == 422

    @patch('backend.app.api.v1.backtest.BacktestService')
    def test_run_backtest_service_exception(
        self, mock_backtest_service_class, client, sample_backtest_request
    ):
        """测试服务层异常"""
        mock_service = Mock()
        mock_backtest_service_class.return_value = mock_service
        mock_service.run_backtest.side_effect = Exception("Database error")

        response = client.post("/api/v1/backtest", json=sample_backtest_request)

        assert response.status_code == 500
        assert "回测失败" in response.json()["detail"]

    @patch('backend.app.api.v1.backtest.BacktestService')
    def test_get_backtest_trades_success(self, mock_backtest_service_class, client):
        """测试成功获取交易明细"""
        mock_service = Mock()
        mock_backtest_service_class.return_value = mock_service

        sample_trades = [
            {
                "stock_code": "000001.SZ",
                "signal_date": "2023-01-01T00:00:00",
                "buy_date": "2023-01-02T00:00:00",
                "buy_price": 10.0,
                "sell_date": "2023-01-07T00:00:00",
                "sell_price": 10.5,
                "return_pct": 0.05,
                "combined_signal": 0.7,
                "holding_days": 5
            }
        ]

        mock_service.get_backtest_trades.return_value = sample_trades

        request_data = {
            "stock_codes": ["000001.SZ"],
            "start_date": "2023-01-01",
            "end_date": "2023-12-31",
            "signal_threshold": 0.6,
            "holding_days": 5,
            "limit": 50
        }

        response = client.post("/api/v1/backtest/trades", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert "trades" in data
        assert "total" in data
        assert data["total"] == 1
        assert len(data["trades"]) == 1

    @patch('backend.app.api.v1.backtest.BacktestService')
    def test_get_backtest_trades_with_limit(self, mock_backtest_service_class, client):
        """测试带限制的交易明细获取"""
        mock_service = Mock()
        mock_backtest_service_class.return_value = mock_service
        mock_service.get_backtest_trades.return_value = []

        request_data = {
            "stock_codes": ["000001.SZ"],
            "start_date": "2023-01-01",
            "end_date": "2023-12-31",
            "limit": 10
        }

        response = client.post("/api/v1/backtest/trades", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0

    @patch('backend.app.api.v1.backtest.BacktestService')
    def test_different_initial_capitals(
        self, mock_backtest_service_class, client, sample_backtest_response
    ):
        """测试不同初始资金"""
        mock_service = Mock()
        mock_backtest_service_class.return_value = mock_service
        mock_service.run_backtest.return_value = sample_backtest_response

        for capital in [50000, 100000, 500000]:
            request_data = {
                "stock_codes": ["000001.SZ"],
                "start_date": "2023-01-01",
                "end_date": "2023-12-31",
                "signal_threshold": 0.6,
                "holding_days": 5,
                "initial_capital": capital
            }

            response = client.post("/api/v1/backtest", json=request_data)
            assert response.status_code == 200

    def test_run_backtest_missing_required_fields(self, client):
        """测试缺少必需字段"""
        incomplete_request = {
            "stock_codes": ["000001.SZ"],
            # 缺少start_date和end_date
            "signal_threshold": 0.6
        }

        response = client.post("/api/v1/backtest", json=incomplete_request)

        assert response.status_code == 422

    @patch('backend.app.api.v1.backtest.BacktestService')
    def test_run_backtest_with_default_values(
        self, mock_backtest_service_class, client, sample_backtest_response
    ):
        """测试使用默认参数值"""
        mock_service = Mock()
        mock_backtest_service_class.return_value = mock_service
        mock_service.run_backtest.return_value = sample_backtest_response

        # 只提供必需字段,其他使用默认值
        minimal_request = {
            "stock_codes": ["000001.SZ"],
            "start_date": "2023-01-01",
            "end_date": "2023-12-31"
        }

        response = client.post("/api/v1/backtest", json=minimal_request)

        assert response.status_code == 200

        # 验证BacktestService被调用时使用了默认值
        call_args = mock_service.run_backtest.call_args
        assert call_args.kwargs.get('signal_threshold', 0.6) == 0.6
        assert call_args.kwargs.get('holding_days', 5) == 5
        assert call_args.kwargs.get('initial_capital', 100000.0) == 100000.0

    @patch('backend.app.api.v1.backtest.BacktestService')
    def test_run_backtest_multiple_stocks(
        self, mock_backtest_service_class, client, sample_backtest_response
    ):
        """测试多只股票回测"""
        mock_service = Mock()
        mock_backtest_service_class.return_value = mock_service
        mock_service.run_backtest.return_value = sample_backtest_response

        request_data = {
            "stock_codes": [
                "000001.SZ", "000002.SZ", "600000.SH", "600036.SH", "601318.SH"
            ],
            "start_date": "2023-01-01",
            "end_date": "2023-12-31",
            "signal_threshold": 0.65,
            "holding_days": 10
        }

        response = client.post("/api/v1/backtest", json=request_data)

        assert response.status_code == 200
        # 验证所有股票代码都被传递
        call_args = mock_service.run_backtest.call_args
        assert len(call_args.kwargs['stock_codes']) == 5
