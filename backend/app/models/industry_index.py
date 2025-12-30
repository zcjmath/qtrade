"""
行业指数数据模型
存储申万行业指数数据
"""
from sqlalchemy import Column, Integer, String, Float, Date
from ..database import Base


class IndustryIndex(Base):
    """
    行业指数表
    存储申万行业指数的历史数据
    """
    __tablename__ = "industry_index"

    id = Column(Integer, primary_key=True, index=True, comment="主键ID")
    industry_name = Column(String(50), nullable=False, index=True, comment="行业名称")
    index_date = Column(Date, nullable=False, index=True, comment="指数日期")
    index_value = Column(Float, nullable=False, comment="指数值")
    change_pct = Column(Float, comment="涨跌幅(%)")

    def __repr__(self):
        return f"<IndustryIndex(industry={self.industry_name}, date={self.index_date}, value={self.index_value})>"
