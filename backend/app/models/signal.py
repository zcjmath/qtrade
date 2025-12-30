"""
交易信号数据模型
包含短期/中期/长期信号和综合建议
"""
from sqlalchemy import Column, Integer, String, Date, Float, SmallInteger
from ..database import Base
from enum import Enum


class RecommendationEnum(str, Enum):
    """交易建议枚举"""
    BUY = "买入"
    HOLD = "持有"
    SELL = "卖出"


class RecommendationMapper:
    """
    交易建议映射器
    将数据库TINYINT值映射到Pydantic枚举
    """
    # 数据库值 -> 枚举
    DB_TO_ENUM = {
        1: RecommendationEnum.BUY,
        2: RecommendationEnum.HOLD,
        3: RecommendationEnum.SELL
    }

    # 枚举 -> 数据库值
    ENUM_TO_DB = {
        RecommendationEnum.BUY: 1,
        RecommendationEnum.HOLD: 2,
        RecommendationEnum.SELL: 3
    }

    @classmethod
    def to_enum(cls, db_value: int) -> RecommendationEnum:
        """将数据库值转换为枚举"""
        return cls.DB_TO_ENUM.get(db_value, RecommendationEnum.HOLD)

    @classmethod
    def to_db(cls, enum_value: RecommendationEnum) -> int:
        """将枚举转换为数据库值"""
        return cls.ENUM_TO_DB.get(enum_value, 2)


class Signal(Base):
    """
    交易信号模型
    存储每日计算的股票交易信号
    """
    __tablename__ = "signals"

    id = Column(Integer, primary_key=True, index=True, comment="主键ID")
    stock_code = Column(String(10), nullable=False, index=True, comment="股票代码")
    signal_date = Column(Date, nullable=False, index=True, comment="信号计算日期")

    # 三维信号值 (0-1范围)
    short_signal = Column(Float, nullable=True, comment="短期信号值(0-3个月)")
    mid_signal = Column(Float, nullable=True, comment="中期信号值(3-12个月)")
    long_signal = Column(Float, nullable=True, comment="长期信号值(1年以上)")

    # 综合信号和建议
    combined_signal = Column(Float, nullable=True, comment="综合信号值")
    recommendation = Column(SmallInteger, nullable=True, comment="交易建议: 1=买入, 2=持有, 3=卖出")

    def __repr__(self):
        return f"<Signal(code={self.stock_code}, date={self.signal_date}, combined={self.combined_signal})>"

    def get_recommendation_enum(self) -> RecommendationEnum:
        """获取交易建议枚举值"""
        return RecommendationMapper.to_enum(self.recommendation)
