"""
测试数据模型
"""
import pytest
from datetime import date

from app.models.stock import Stock
from app.models.signal import Signal, RecommendationMapper, RecommendationEnum
from app.models.daily_data import DailyData
from app.models.news import News, SentimentMapper, SentimentEnum


class TestStockModel:
    """测试Stock模型"""

    def test_create_stock(self, db_session):
        """测试创建股票"""
        stock = Stock(
            stock_code="600519",
            stock_name="贵州茅台",
            industry="白酒",
            listing_date=date(2001, 8, 27)
        )
        db_session.add(stock)
        db_session.commit()

        assert stock.id is not None
        assert stock.stock_code == "600519"
        assert stock.stock_name == "贵州茅台"

    def test_stock_repr(self):
        """测试Stock的字符串表示"""
        stock = Stock(stock_code="600519", stock_name="贵州茅台")
        assert "600519" in repr(stock)
        assert "贵州茅台" in repr(stock)


class TestSignalModel:
    """测试Signal模型"""

    def test_create_signal(self, db_session):
        """测试创建信号"""
        signal = Signal(
            stock_code="600519",
            signal_date=date.today(),
            short_signal=0.75,
            mid_signal=0.65,
            long_signal=0.80,
            combined_signal=0.73,
            recommendation=1  # 买入
        )
        db_session.add(signal)
        db_session.commit()

        assert signal.id is not None
        assert signal.combined_signal == 0.73

    def test_recommendation_mapper(self):
        """测试交易建议映射器"""
        # 测试枚举到数据库值
        assert RecommendationMapper.to_db(RecommendationEnum.BUY) == 1
        assert RecommendationMapper.to_db(RecommendationEnum.HOLD) == 2
        assert RecommendationMapper.to_db(RecommendationEnum.SELL) == 3

        # 测试数据库值到枚举
        assert RecommendationMapper.to_enum(1) == RecommendationEnum.BUY
        assert RecommendationMapper.to_enum(2) == RecommendationEnum.HOLD
        assert RecommendationMapper.to_enum(3) == RecommendationEnum.SELL

    def test_get_recommendation_enum(self, db_session):
        """测试获取交易建议枚举"""
        signal = Signal(
            stock_code="600519",
            signal_date=date.today(),
            combined_signal=0.73,
            recommendation=1
        )
        assert signal.get_recommendation_enum() == RecommendationEnum.BUY


class TestDailyDataModel:
    """测试DailyData模型"""

    def test_create_daily_data(self, db_session):
        """测试创建日线数据"""
        daily = DailyData(
            stock_code="600519",
            trade_date=date.today(),
            open_price=1800.00,
            close_price=1850.00,
            high_price=1860.00,
            low_price=1790.00,
            volume=1000000,
            amount=185000000.00
        )
        db_session.add(daily)
        db_session.commit()

        assert daily.id is not None
        assert daily.close_price == 1850.00


class TestNewsModel:
    """测试News模型"""

    def test_sentiment_mapper(self):
        """测试情绪映射器"""
        assert SentimentMapper.to_db(SentimentEnum.POSITIVE) == 1
        assert SentimentMapper.to_db(SentimentEnum.NEUTRAL) == 2
        assert SentimentMapper.to_db(SentimentEnum.NEGATIVE) == 3

        assert SentimentMapper.to_enum(1) == SentimentEnum.POSITIVE
        assert SentimentMapper.to_enum(2) == SentimentEnum.NEUTRAL
        assert SentimentMapper.to_enum(3) == SentimentEnum.NEGATIVE

    def test_create_news(self, db_session):
        """测试创建新闻"""
        from datetime import datetime

        news = News(
            stock_code="600519",
            title="贵州茅台业绩创新高",
            content="公司业绩增长强劲",
            source="新浪财经",
            publish_time=datetime.now(),
            sentiment_label=1,
            sentiment_score=0.85
        )
        db_session.add(news)
        db_session.commit()

        assert news.id is not None
        assert news.get_sentiment_enum() == SentimentEnum.POSITIVE
