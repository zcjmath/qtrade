"""
新闻相关API路由
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime, timedelta

from ...dependencies import get_db
from ...models.news import News, SentimentMapper
from ...core.logging_config import api_logger

router = APIRouter()


@router.get("/news")
def get_news(
    stock_code: Optional[str] = Query(None, description="股票代码筛选"),
    sentiment: Optional[str] = Query(None, description="情绪筛选: positive/neutral/negative"),
    days: int = Query(30, ge=1, le=365, description="获取最近多少天的新闻"),
    limit: int = Query(10, ge=1, le=100, description="返回数量限制"),
    db: Session = Depends(get_db)
):
    """
    获取新闻列表

    支持按股票代码、情绪标签、时间范围筛选

    Args:
        stock_code: 股票代码（可选）
        sentiment: 情绪标签（可选）
        days: 获取最近多少天的新闻
        limit: 返回数量限制

    Returns:
        List[dict]: 新闻列表
    """
    api_logger.info(f"获取新闻列表: stock_code={stock_code}, sentiment={sentiment}, days={days}")

    # 构建查询
    query = db.query(News)

    # 股票代码筛选
    if stock_code:
        query = query.filter(News.stock_code == stock_code)

    # 情绪筛选
    if sentiment:
        sentiment_mapping = {
            'positive': 1,
            'neutral': 2,
            'negative': 3
        }
        sentiment_value = sentiment_mapping.get(sentiment.lower())
        if sentiment_value:
            query = query.filter(News.sentiment_label == sentiment_value)

    # 时间范围筛选
    start_date = datetime.now() - timedelta(days=days)
    query = query.filter(News.publish_time >= start_date)

    # 排序并限制数量
    news_list = query.order_by(News.publish_time.desc()).limit(limit).all()

    # 转换为字典格式
    result = []
    mapper = SentimentMapper()

    for news in news_list:
        result.append({
            'id': news.id,
            'stock_code': news.stock_code,
            'title': news.title,
            'content': news.content,
            'source': news.source,
            'publish_time': str(news.publish_time),
            'sentiment_label': mapper.to_enum(news.sentiment_label).value if news.sentiment_label else '中性',
            'sentiment_score': float(news.sentiment_score) if news.sentiment_score else 0.5
        })

    api_logger.info(f"返回{len(result)}条新闻")

    return {
        'news': result,
        'total': len(result),
        'filters': {
            'stock_code': stock_code,
            'sentiment': sentiment,
            'days': days
        }
    }
