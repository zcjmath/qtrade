"""
股票数据模型
包含股票基础信息
"""
from sqlalchemy import Column, Integer, String, Date
from ..database import Base


class Stock(Base):
    """
    股票模型
    存储A股股票的基础信息
    """
    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True, index=True, comment="主键ID")
    stock_code = Column(String(10), unique=True, nullable=False, index=True, comment="股票代码，如600519")
    stock_name = Column(String(50), nullable=False, comment="股票名称，如贵州茅台")
    industry = Column(String(50), nullable=True, comment="所属行业，如白酒")
    listing_date = Column(Date, nullable=True, comment="上市日期")

    def __repr__(self):
        return f"<Stock(code={self.stock_code}, name={self.stock_name})>"
