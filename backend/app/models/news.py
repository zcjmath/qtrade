"""
新闻数据模型
存储股票相关新闻和情绪分析结果
"""
from sqlalchemy import Column, BigInteger, String, Text, DateTime, Float, SmallInteger, TIMESTAMP
from sqlalchemy.sql import func
from ..database import Base
from enum import Enum


class SentimentEnum(str, Enum):
    """情绪标签枚举"""
    POSITIVE = "利好"
    NEUTRAL = "中性"
    NEGATIVE = "利空"


class SentimentMapper:
    """
    情绪标签映射器
    将数据库TINYINT值映射到Pydantic枚举
    """
    # 数据库值 -> 枚举
    DB_TO_ENUM = {
        1: SentimentEnum.POSITIVE,
        2: SentimentEnum.NEUTRAL,
        3: SentimentEnum.NEGATIVE
    }

    # 枚举 -> 数据库值
    ENUM_TO_DB = {
        SentimentEnum.POSITIVE: 1,
        SentimentEnum.NEUTRAL: 2,
        SentimentEnum.NEGATIVE: 3
    }

    @classmethod
    def to_enum(cls, db_value: int) -> SentimentEnum:
        """将数据库值转换为枚举"""
        return cls.DB_TO_ENUM.get(db_value, SentimentEnum.NEUTRAL)

    @classmethod
    def to_db(cls, enum_value: SentimentEnum) -> int:
        """将枚举转换为数据库值"""
        return cls.ENUM_TO_DB.get(enum_value, 2)


class News(Base):
    """
    新闻数据模型
    存储股票相关新闻和情绪分析
    """
    __tablename__ = "news"

    id = Column(BigInteger, primary_key=True, index=True, comment="主键ID")
    stock_code = Column(String(10), nullable=True, index=True, comment="关联股票代码")
    title = Column(String(500), nullable=False, comment="新闻标题")
    content = Column(Text, nullable=True, comment="新闻正文")
    source = Column(String(100), nullable=True, comment="新闻来源")
    publish_time = Column(DateTime, nullable=False, index=True, comment="发布时间")

    # 情绪分析结果
    sentiment_label = Column(SmallInteger, nullable=True, index=True, comment="情绪标签: 1=利好, 2=中性, 3=利空")
    sentiment_score = Column(Float, nullable=True, comment="情绪得分(0-1)")

    created_at = Column(TIMESTAMP, server_default=func.now(), comment="创建时间")

    def __repr__(self):
        return f"<News(code={self.stock_code}, title={self.title[:20]}...)>"

    def get_sentiment_enum(self) -> SentimentEnum:
        """获取情绪标签枚举值"""
        return SentimentMapper.to_enum(self.sentiment_label)
