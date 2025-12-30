"""
基本面数据模型
包含财务指标数据
"""
from sqlalchemy import Column, Integer, String, Float, Date
from ..database import Base


class Fundamentals(Base):
    """
    基本面数据表
    存储股票的财务指标数据
    """
    __tablename__ = "fundamentals"

    id = Column(Integer, primary_key=True, index=True, comment="主键ID")
    stock_code = Column(String(10), nullable=False, index=True, comment="股票代码")
    report_date = Column(Date, nullable=False, comment="报告期")
    roe = Column(Float, comment="净资产收益率ROE(%)")
    revenue_growth = Column(Float, comment="营收增长率(%)")
    gross_margin = Column(Float, comment="毛利率(%)")

    # 长期价值指标（Phase 7新增）
    patent_count = Column(Integer, comment="专利数量")
    rd_expense_ratio = Column(Float, comment="研发费用占营收比(%)")
    esg_score = Column(Float, comment="ESG评分(0-100)")

    def __repr__(self):
        return f"<Fundamentals(stock_code={self.stock_code}, report_date={self.report_date})>"
