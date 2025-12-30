"""
北向资金流向数据模型
"""
from sqlalchemy import Column, Integer, String, Float, Date, BigInteger
from ..database import Base


class NorthboundFlow(Base):
    """
    北向资金流向表
    存储沪深股通（北向资金）的流向数据
    """
    __tablename__ = "northbound_flow"

    id = Column(Integer, primary_key=True, index=True, comment="主键ID")
    stock_code = Column(String(10), nullable=False, index=True, comment="股票代码")
    flow_date = Column(Date, nullable=False, index=True, comment="流向日期")
    net_inflow_amount = Column(BigInteger, comment="净流入金额(元)")

    def __repr__(self):
        return f"<NorthboundFlow(stock_code={self.stock_code}, flow_date={self.flow_date}, net_inflow={self.net_inflow_amount})>"
