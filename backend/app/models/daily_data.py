"""
日线行情数据模型
存储股票每日交易行情数据
"""
from sqlalchemy import Column, BigInteger, String, Date, DECIMAL, Index
from ..database import Base


class DailyData(Base):
    """
    日线行情数据模型
    存储A股股票的日线交易数据(前复权)
    """
    __tablename__ = "daily_data"

    id = Column(BigInteger, primary_key=True, index=True, comment="主键ID")
    stock_code = Column(String(10), nullable=False, index=True, comment="股票代码")
    trade_date = Column(Date, nullable=False, index=True, comment="交易日期")

    # 价格数据
    open_price = Column(DECIMAL(10, 2), nullable=True, comment="开盘价")
    close_price = Column(DECIMAL(10, 2), nullable=False, comment="收盘价")
    high_price = Column(DECIMAL(10, 2), nullable=True, comment="最高价")
    low_price = Column(DECIMAL(10, 2), nullable=True, comment="最低价")

    # 成交数据
    volume = Column(BigInteger, nullable=True, comment="成交量(手)")
    amount = Column(DECIMAL(20, 2), nullable=True, comment="成交额(元)")
    change_pct = Column(DECIMAL(10, 4), nullable=True, comment="涨跌幅(%)")

    # 联合索引和唯一约束
    __table_args__ = (
        Index('uk_stock_trade_date', 'stock_code', 'trade_date', unique=True),
    )

    def __repr__(self):
        return f"<DailyData(code={self.stock_code}, date={self.trade_date}, close={self.close_price})>"
