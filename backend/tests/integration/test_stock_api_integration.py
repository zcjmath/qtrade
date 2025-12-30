"""
股票API集成测试
测试股票相关API端点的完整功能，确保所有依赖都正确配置
"""
import pytest
from datetime import date, timedelta
from decimal import Decimal

from app.models.stock import Stock
from app.models.signal import Signal
from app.models.daily_data import DailyData
from app.models.news import News


class TestStockDetailAPIIntegration:
    """测试股票详情API的集成功能"""

    def test_get_stock_detail_not_found(self, client):
        """测试获取不存在的股票详情 - 应返回404"""
        response = client.get("/api/v1/stocks/999999")
        assert response.status_code == 404
        data = response.json()
        assert "error" in data

    def test_get_stock_detail_basic(self, client, db_session):
        """测试获取股票详情 - 仅基本信息"""
        # 添加股票基本信息
        stock = Stock(
            stock_code="000661",
            stock_name="长春高新",
            industry="医药"
        )
        db_session.add(stock)
        db_session.commit()

        response = client.get("/api/v1/stocks/000661")
        assert response.status_code == 200

        data = response.json()
        assert data["stock_code"] == "000661"
        assert data["stock_name"] == "长春高新"
        assert data["industry"] == "医药"
        assert "kline_data" in data
        assert "news" in data
        assert "indicators" in data

    def test_get_stock_detail_with_kline(self, client, db_session):
        """测试获取股票详情 - 包含K线数据"""
        # 添加股票
        stock = Stock(
            stock_code="600519",
            stock_name="贵州茅台",
            industry="白酒"
        )
        db_session.add(stock)

        # 添加K线数据
        today = date.today()
        for i in range(10):
            trade_date = today - timedelta(days=i)
            daily = DailyData(
                id=i + 1,  # 手动设置ID
                stock_code="600519",
                trade_date=trade_date,
                open_price=Decimal("1800.00"),
                close_price=Decimal("1810.00"),
                high_price=Decimal("1820.00"),
                low_price=Decimal("1790.00"),
                volume=10000,
                amount=Decimal("18100000.00"),
                change_pct=Decimal("0.55")
            )
            db_session.add(daily)

        db_session.commit()

        response = client.get("/api/v1/stocks/600519")
        assert response.status_code == 200

        data = response.json()
        assert len(data["kline_data"]) == 10

        # 验证K线数据结构
        kline = data["kline_data"][0]
        assert "trade_date" in kline
        assert "open_price" in kline
        assert "close_price" in kline
        assert "high_price" in kline
        assert "low_price" in kline
        assert "volume" in kline

    def test_get_stock_detail_with_news(self, client, db_session):
        """测试获取股票详情 - 包含新闻数据"""
        # 添加股票
        stock = Stock(
            stock_code="600036",
            stock_name="招商银行",
            industry="银行"
        )
        db_session.add(stock)

        # 添加新闻
        for i in range(3):
            news = News(
                id=i + 1,  # 手动设置ID
                stock_code="600036",
                title=f"测试新闻{i+1}",
                content=f"这是测试新闻内容{i+1}",
                source="测试来源",
                publish_time=date.today(),
                sentiment_score=0.6,
                sentiment_label=1  # 正面
            )
            db_session.add(news)

        db_session.commit()

        response = client.get("/api/v1/stocks/600036")
        assert response.status_code == 200

        data = response.json()
        assert len(data["news"]) == 3

        # 验证新闻数据结构
        news_item = data["news"][0]
        assert "title" in news_item
        assert "publish_time" in news_item
        assert "sentiment_label" in news_item

    def test_get_stock_detail_with_complete_data(self, client, db_session):
        """测试获取股票详情 - 完整数据（股票+K线+新闻）"""
        stock_code = "000002"

        # 添加股票
        stock = Stock(
            stock_code=stock_code,
            stock_name="万科A",
            industry="房地产"
        )
        db_session.add(stock)

        # 添加K线数据（30天）
        today = date.today()
        for i in range(30):
            trade_date = today - timedelta(days=i)
            daily = DailyData(
                id=i + 1,  # 手动设置ID
                stock_code=stock_code,
                trade_date=trade_date,
                open_price=Decimal("10.50"),
                close_price=Decimal("10.60"),
                high_price=Decimal("10.80"),
                low_price=Decimal("10.40"),
                volume=50000 + i * 100,
                amount=Decimal("530000.00"),
                change_pct=Decimal("0.95")
            )
            db_session.add(daily)

        # 添加新闻
        news = News(
            id=1,  # 手动设置ID
            stock_code=stock_code,
            title="万科发布年度报告",
            content="万科A发布2025年度报告...",
            source="财经网",
            publish_time=today,
            sentiment_score=0.7,
            sentiment_label=1
        )
        db_session.add(news)

        db_session.commit()

        response = client.get(f"/api/v1/stocks/{stock_code}")
        assert response.status_code == 200

        data = response.json()

        # 验证基本信息
        assert data["stock_code"] == stock_code
        assert data["stock_name"] == "万科A"
        assert data["industry"] == "房地产"

        # 验证K线数据
        assert len(data["kline_data"]) == 30

        # 验证新闻
        assert len(data["news"]) >= 1

        # 验证指标
        assert "indicators" in data
        assert isinstance(data["indicators"], list)


class TestStockListAPIIntegration:
    """测试股票列表API的集成功能"""

    def test_get_stocks_empty_database(self, client):
        """测试空数据库时获取股票列表"""
        response = client.get("/api/v1/stocks")
        assert response.status_code == 200

        data = response.json()
        assert "stocks" in data
        assert "total" in data
        assert "vix_value" in data
        assert isinstance(data["stocks"], list)

    def test_get_stocks_with_signals(self, client, db_session):
        """测试带信号的股票列表"""
        # 添加多个股票和信号
        stocks_data = [
            ("600519", "贵州茅台", "白酒", 0.85),
            ("000661", "长春高新", "医药", 0.72),
            ("600036", "招商银行", "银行", 0.68),
        ]

        for code, name, industry, signal_val in stocks_data:
            stock = Stock(
                stock_code=code,
                stock_name=name,
                industry=industry
            )
            db_session.add(stock)

            signal = Signal(
                stock_code=code,
                signal_date=date.today(),
                short_signal=signal_val,
                mid_signal=signal_val - 0.05,
                long_signal=signal_val + 0.05,
                combined_signal=signal_val,
                recommendation=1  # 买入
            )
            db_session.add(signal)

        db_session.commit()

        response = client.get("/api/v1/stocks")
        assert response.status_code == 200

        data = response.json()
        assert data["total"] >= 3
        assert len(data["stocks"]) >= 3

        # 验证股票数据结构
        stock_item = data["stocks"][0]
        assert "stock_code" in stock_item
        assert "stock_name" in stock_item
        assert "industry" in stock_item
        assert "combined_signal" in stock_item
        assert "recommendation" in stock_item

    def test_get_stocks_with_filters(self, client, db_session):
        """测试带筛选条件的股票列表"""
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
            short_signal=0.85,
            combined_signal=0.82,
            recommendation=1
        )
        db_session.add(signal)
        db_session.commit()

        # 测试信号筛选
        response = client.get("/api/v1/stocks?signal_min=0.8&signal_max=1.0")
        assert response.status_code == 200

        data = response.json()
        for stock_item in data["stocks"]:
            if stock_item["combined_signal"]:
                assert stock_item["combined_signal"] >= 0.8

    def test_get_stocks_sorting(self, client, db_session):
        """测试股票列表排序"""
        # 添加多个股票，信号值不同
        stocks = [
            ("600001", "邯郸钢铁", "钢铁", 0.5),
            ("600002", "齐鲁石化", "化工", 0.8),
            ("600003", "ST东北高", "其他", 0.3),
        ]

        for code, name, industry, signal_val in stocks:
            stock = Stock(stock_code=code, stock_name=name, industry=industry)
            signal = Signal(
                stock_code=code,
                signal_date=date.today(),
                short_signal=signal_val,
                combined_signal=signal_val,
                recommendation=1
            )
            db_session.add(stock)
            db_session.add(signal)

        db_session.commit()

        # 测试降序排序
        response = client.get("/api/v1/stocks?sort_by=combined_signal&order=desc")
        assert response.status_code == 200

        data = response.json()
        if len(data["stocks"]) >= 2:
            # 验证降序排序
            for i in range(len(data["stocks"]) - 1):
                if data["stocks"][i]["combined_signal"] and data["stocks"][i+1]["combined_signal"]:
                    assert data["stocks"][i]["combined_signal"] >= data["stocks"][i+1]["combined_signal"]


class TestAPIErrorHandling:
    """测试API错误处理"""

    def test_stock_detail_handles_missing_imports(self, client, db_session):
        """测试股票详情API能够处理缺失的依赖"""
        # 添加股票
        stock = Stock(
            stock_code="600519",
            stock_name="贵州茅台",
            industry="白酒"
        )
        db_session.add(stock)
        db_session.commit()

        # 即使没有外部API数据，也应该能返回基本信息
        response = client.get("/api/v1/stocks/600519")
        assert response.status_code == 200

        data = response.json()
        assert data["stock_code"] == "600519"
        # 应该至少有基本的indicators（如RSI可能为默认值）
        assert "indicators" in data

    def test_invalid_stock_code_format(self, client):
        """测试无效的股票代码格式"""
        response = client.get("/api/v1/stocks/INVALID")
        # 应返回404或能优雅处理
        assert response.status_code in [404, 200]

    def test_api_robustness_without_external_data(self, client, db_session):
        """测试在没有外部数据源时API的健壮性"""
        # 添加最小数据
        stock = Stock(
            stock_code="000001",
            stock_name="平安银行",
            industry="银行"
        )
        db_session.add(stock)
        db_session.commit()

        # 测试各个端点的健壮性
        endpoints = [
            "/api/v1/stocks",
            "/api/v1/stocks/000001",
            "/api/v1/vix",
        ]

        for endpoint in endpoints:
            response = client.get(endpoint)
            # 应该能返回数据或合理的错误，而不是500
            assert response.status_code in [200, 404, 503]
