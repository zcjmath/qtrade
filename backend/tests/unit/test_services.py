"""
测试业务服务
"""
import pytest
from datetime import date, datetime

from app.services.news_service import NewsService
from app.services.signal_service import SignalService
from app.models.news import News, SentimentEnum


class TestNewsService:
    """测试新闻情绪分析服务"""

    def test_analyze_sentiment_positive(self):
        """测试利好情绪分析"""
        text = "公司业绩增长强劲，营收创新高，利润大幅上涨"
        sentiment, score = NewsService.analyze_sentiment(text)

        assert sentiment == SentimentEnum.POSITIVE
        assert score > 0.6

    def test_analyze_sentiment_negative(self):
        """测试利空情绪分析"""
        text = "公司业绩下滑，利润大幅下降，面临亏损风险"
        sentiment, score = NewsService.analyze_sentiment(text)

        assert sentiment == SentimentEnum.NEGATIVE
        assert score < 0.4

    def test_analyze_sentiment_neutral(self):
        """测试中性情绪分析"""
        text = "公司召开股东大会"
        sentiment, score = NewsService.analyze_sentiment(text)

        assert sentiment == SentimentEnum.NEUTRAL
        assert score == 0.5

    def test_analyze_news_list_empty(self):
        """测试空新闻列表"""
        score = NewsService.analyze_news_list([])
        assert score == 0.5

    def test_analyze_news_list(self, db_session):
        """测试新闻列表分析"""
        news_list = [
            News(
                stock_code="600519",
                title="利好消息",
                publish_time=datetime.now(),
                sentiment_score=0.8
            ),
            News(
                stock_code="600519",
                title="中性消息",
                publish_time=datetime.now(),
                sentiment_score=0.5
            )
        ]

        score = NewsService.analyze_news_list(news_list)
        assert 0.5 < score < 0.8


class TestSignalService:
    """测试信号计算服务"""

    def test_calculate_combined_signal(self, db_session):
        """测试综合信号计算"""
        service = SignalService(db_session)

        # 测试完整信号
        combined = service.calculate_combined_signal(
            short_signal=0.7,
            mid_signal=0.6,
            long_signal=0.8
        )
        expected = 0.7 * 0.4 + 0.6 * 0.3 + 0.8 * 0.3
        assert abs(combined - expected) < 0.01

        # 测试缺失中长期信号
        combined = service.calculate_combined_signal(
            short_signal=0.7,
            mid_signal=None,
            long_signal=None
        )
        assert combined == 0.7

    def test_generate_recommendation(self, db_session):
        """测试交易建议生成"""
        service = SignalService(db_session)

        # 测试买入
        from app.models.signal import RecommendationEnum
        recommendation = service.generate_recommendation(0.75)
        assert recommendation == RecommendationEnum.BUY

        # 测试持有
        recommendation = service.generate_recommendation(0.5)
        assert recommendation == RecommendationEnum.HOLD

        # 测试卖出
        recommendation = service.generate_recommendation(0.2)
        assert recommendation == RecommendationEnum.SELL
