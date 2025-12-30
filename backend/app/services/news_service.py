"""
新闻情绪分析服务
基于关键词规则进行情绪分析
"""
from typing import List
from ..models.news import News, SentimentMapper, SentimentEnum
from ..core.logging_config import data_logger


# 利好关键词
POSITIVE_KEYWORDS = [
    "上涨", "增长", "利好", "突破", "新高", "盈利", "业绩",
    "增收", "扩张", "合作", "中标", "订单", "创新", "研发",
    "投资", "收购", "并购", "扩产", "涨价", "调高", "看好",
    "机会", "受益", "推动", "优化", "提升", "强劲", "积极"
]

# 利空关键词
NEGATIVE_KEYWORDS = [
    "下跌", "下滑", "利空", "亏损", "下调", "减持", "卖出",
    "风险", "问题", "调查", "处罚", "违规", "诉讼", "警示",
    "停产", "停牌", "退市", "破产", "裁员", "关闭", "危机",
    "下降", "缩水", "疲软", "低迷", "压力", "困难", "挑战"
]


class NewsService:
    """新闻情绪分析服务类"""

    @staticmethod
    def analyze_sentiment(news_text: str) -> tuple[SentimentEnum, float]:
        """
        分析新闻情绪（基于关键词规则）

        Args:
            news_text: 新闻文本（标题+内容）

        Returns:
            tuple[SentimentEnum, float]: (情绪标签, 情绪得分0-1)
        """
        if not news_text:
            return SentimentEnum.NEUTRAL, 0.5

        # 统计利好和利空关键词数量
        positive_count = sum(1 for keyword in POSITIVE_KEYWORDS if keyword in news_text)
        negative_count = sum(1 for keyword in NEGATIVE_KEYWORDS if keyword in news_text)

        # 计算情绪得分
        total_count = positive_count + negative_count
        if total_count == 0:
            # 无关键词，视为中性
            return SentimentEnum.NEUTRAL, 0.5

        # 计算情绪倾向
        sentiment_score = positive_count / total_count

        # 判断情绪标签
        if sentiment_score >= 0.6:
            sentiment_label = SentimentEnum.POSITIVE
        elif sentiment_score <= 0.4:
            sentiment_label = SentimentEnum.NEGATIVE
        else:
            sentiment_label = SentimentEnum.NEUTRAL

        data_logger.debug(
            f"情绪分析: 利好={positive_count}, 利空={negative_count}, "
            f"得分={sentiment_score:.2f}, 标签={sentiment_label.value}"
        )

        return sentiment_label, sentiment_score

    @staticmethod
    def analyze_news_list(news_list: List[News]) -> float:
        """
        分析新闻列表的整体情绪得分

        Args:
            news_list: 新闻列表

        Returns:
            float: 平均情绪得分 (0-1)
        """
        if not news_list:
            return 0.5  # 无新闻，默认中性

        total_score = 0.0
        valid_count = 0

        for news in news_list:
            # 如果新闻已有情绪得分，直接使用
            if news.sentiment_score is not None:
                total_score += news.sentiment_score
                valid_count += 1
            else:
                # 否则，重新分析
                news_text = f"{news.title} {news.content or ''}"
                _, score = NewsService.analyze_sentiment(news_text)
                total_score += score
                valid_count += 1

        if valid_count == 0:
            return 0.5

        avg_score = total_score / valid_count
        data_logger.info(f"新闻列表情绪分析: 总数={len(news_list)}, 平均得分={avg_score:.2f}")

        return avg_score

    @staticmethod
    def update_news_sentiment(news: News) -> News:
        """
        更新新闻的情绪标签和得分

        Args:
            news: 新闻对象

        Returns:
            News: 更新后的新闻对象
        """
        news_text = f"{news.title} {news.content or ''}"
        sentiment_label, sentiment_score = NewsService.analyze_sentiment(news_text)

        # 更新情绪信息
        news.sentiment_label = SentimentMapper.to_db(sentiment_label)
        news.sentiment_score = sentiment_score

        data_logger.debug(
            f"更新新闻情绪: {news.title[:30]}... -> "
            f"{sentiment_label.value}({sentiment_score:.2f})"
        )

        return news
