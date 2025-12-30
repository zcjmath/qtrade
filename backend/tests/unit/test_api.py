"""
测试API端点
"""
import pytest
from datetime import date

from app.models.stock import Stock
from app.models.signal import Signal


class TestHealthAPI:
    """测试健康检查API"""

    def test_health_check(self, client):
        """测试健康检查端点"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


class TestStocksAPI:
    """测试股票API"""

    def test_get_stocks_empty(self, client):
        """测试获取空股票列表"""
        response = client.get("/api/v1/stocks")
        assert response.status_code == 200
        data = response.json()
        assert "stocks" in data
        assert isinstance(data["stocks"], list)

    def test_get_stocks_with_data(self, client, db_session):
        """测试获取有数据的股票列表"""
        # 添加测试数据
        stock = Stock(
            stock_code="600519",
            stock_name="贵州茅台",
            industry="白酒"
        )
        db_session.add(stock)

        signal = Signal(
            stock_code="600519",
            signal_date=date.today(),
            short_signal=0.75,
            combined_signal=0.73,
            recommendation=1
        )
        db_session.add(signal)
        db_session.commit()

        response = client.get("/api/v1/stocks")
        assert response.status_code == 200
        data = response.json()
        assert len(data["stocks"]) > 0


class TestVIXAPI:
    """测试VIX API"""

    def test_get_vix(self, client):
        """测试获取VIX值"""
        response = client.get("/api/v1/vix")
        assert response.status_code == 200
        data = response.json()
        assert "vix_value" in data
        assert "status" in data
        assert isinstance(data["vix_value"], (int, float))


class TestSignalsAPI:
    """测试信号API"""

    def test_calculate_signal_no_data(self, client):
        """测试无数据时计算信号"""
        response = client.post(
            "/api/v1/signals/calculate",
            json={"stock_code": "600519"}
        )
        # 应该返回错误，因为没有历史数据
        assert response.status_code in [404, 500, 503]

    def test_get_latest_signal_not_found(self, client):
        """测试获取不存在的信号"""
        response = client.get("/api/v1/signals/600519/latest")
        assert response.status_code == 404

    def test_get_latest_signal_with_data(self, client, db_session):
        """测试获取存在的信号"""
        # 添加测试信号
        signal = Signal(
            stock_code="600519",
            signal_date=date.today(),
            short_signal=0.75,
            combined_signal=0.73,
            recommendation=1
        )
        db_session.add(signal)
        db_session.commit()

        response = client.get("/api/v1/signals/600519/latest")
        assert response.status_code == 200
        data = response.json()
        assert data["stock_code"] == "600519"
        assert "combined_signal" in data
