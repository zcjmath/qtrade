"""Add daily_data and news tables

Revision ID: 001
Revises:
Create Date: 2025-12-22

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 创建 stocks 表
    op.create_table('stocks',
        sa.Column('id', sa.Integer(), nullable=False, comment='主键ID'),
        sa.Column('stock_code', sa.String(length=10), nullable=False, comment='股票代码，如600519'),
        sa.Column('stock_name', sa.String(length=50), nullable=False, comment='股票名称，如贵州茅台'),
        sa.Column('industry', sa.String(length=50), nullable=True, comment='所属行业，如白酒'),
        sa.Column('listing_date', sa.Date(), nullable=True, comment='上市日期'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('stock_code', name='uk_stock_code'),
        mysql_charset='utf8mb4',
        mysql_collate='utf8mb4_unicode_ci',
        mysql_engine='InnoDB',
        comment='股票基础信息表'
    )
    op.create_index('idx_stock_code', 'stocks', ['stock_code'])
    op.create_index('idx_industry', 'stocks', ['industry'])

    # 创建 signals 表
    op.create_table('signals',
        sa.Column('id', sa.Integer(), nullable=False, comment='主键ID'),
        sa.Column('stock_code', sa.String(length=10), nullable=False, comment='股票代码'),
        sa.Column('signal_date', sa.Date(), nullable=False, comment='信号计算日期'),
        sa.Column('short_signal', sa.Float(), nullable=True, comment='短期信号值(0-3个月)'),
        sa.Column('mid_signal', sa.Float(), nullable=True, comment='中期信号值(3-12个月)'),
        sa.Column('long_signal', sa.Float(), nullable=True, comment='长期信号值(1年以上)'),
        sa.Column('combined_signal', sa.Float(), nullable=True, comment='综合信号值'),
        sa.Column('recommendation', sa.SmallInteger(), nullable=True, comment='交易建议: 1=买入, 2=持有, 3=卖出'),
        sa.PrimaryKeyConstraint('id'),
        mysql_charset='utf8mb4',
        mysql_collate='utf8mb4_unicode_ci',
        mysql_engine='InnoDB',
        comment='交易信号表'
    )
    op.create_index('idx_stock_code', 'signals', ['stock_code'])
    op.create_index('idx_signal_date', 'signals', ['signal_date'])
    op.create_index('idx_stock_date', 'signals', ['stock_code', 'signal_date'])
    op.create_index('idx_combined_signal', 'signals', ['combined_signal'])

    # 创建 daily_data 表
    op.create_table('daily_data',
        sa.Column('id', sa.BigInteger(), nullable=False, comment='主键ID'),
        sa.Column('stock_code', sa.String(length=10), nullable=False, comment='股票代码'),
        sa.Column('trade_date', sa.Date(), nullable=False, comment='交易日期'),
        sa.Column('open_price', sa.DECIMAL(precision=10, scale=2), nullable=True, comment='开盘价'),
        sa.Column('close_price', sa.DECIMAL(precision=10, scale=2), nullable=False, comment='收盘价'),
        sa.Column('high_price', sa.DECIMAL(precision=10, scale=2), nullable=True, comment='最高价'),
        sa.Column('low_price', sa.DECIMAL(precision=10, scale=2), nullable=True, comment='最低价'),
        sa.Column('volume', sa.BigInteger(), nullable=True, comment='成交量(手)'),
        sa.Column('amount', sa.DECIMAL(precision=20, scale=2), nullable=True, comment='成交额(元)'),
        sa.Column('change_pct', sa.DECIMAL(precision=10, scale=4), nullable=True, comment='涨跌幅(%)'),
        sa.PrimaryKeyConstraint('id'),
        mysql_charset='utf8mb4',
        mysql_collate='utf8mb4_unicode_ci',
        mysql_engine='InnoDB',
        comment='日线行情数据表'
    )
    op.create_index('uk_stock_trade_date', 'daily_data', ['stock_code', 'trade_date'], unique=True)
    op.create_index('idx_stock_code', 'daily_data', ['stock_code'])
    op.create_index('idx_trade_date', 'daily_data', ['trade_date'])

    # 创建 news 表
    op.create_table('news',
        sa.Column('id', sa.BigInteger(), nullable=False, comment='主键ID'),
        sa.Column('stock_code', sa.String(length=10), nullable=True, comment='关联股票代码'),
        sa.Column('title', sa.String(length=500), nullable=False, comment='新闻标题'),
        sa.Column('content', sa.Text(), nullable=True, comment='新闻正文'),
        sa.Column('source', sa.String(length=100), nullable=True, comment='新闻来源'),
        sa.Column('publish_time', sa.DateTime(), nullable=False, comment='发布时间'),
        sa.Column('sentiment_label', sa.SmallInteger(), nullable=True, comment='情绪标签: 1=利好, 2=中性, 3=利空'),
        sa.Column('sentiment_score', sa.Float(), nullable=True, comment='情绪得分(0-1)'),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True, comment='创建时间'),
        sa.PrimaryKeyConstraint('id'),
        mysql_charset='utf8mb4',
        mysql_collate='utf8mb4_unicode_ci',
        mysql_engine='InnoDB',
        comment='新闻数据表'
    )
    op.create_index('idx_stock_code', 'news', ['stock_code'])
    op.create_index('idx_publish_time', 'news', ['publish_time'])
    op.create_index('idx_sentiment_label', 'news', ['sentiment_label'])


def downgrade() -> None:
    op.drop_table('news')
    op.drop_table('daily_data')
    op.drop_table('signals')
    op.drop_table('stocks')
