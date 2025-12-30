"""
数据初始化脚本
从Tushare/AkShare批量获取历史数据
选股标准: 沪深300成分股 + 创业板50成分股
排除: ST股票、上市不足1年的新股
"""
import sys
import os
from datetime import date, timedelta
from pathlib import Path

# 添加项目路径到 sys.path
backend_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_path))

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models import Stock
from app.services.data_service import DataService
from app.services.signal_service import SignalService
from app.core.logging_config import data_logger


# 示例股票池 (实际应从Tushare获取沪深300+创业板50成分股)
STOCK_POOL = [
    # 白酒
    ("600519", "贵州茅台", "白酒"),
    ("000858", "五粮液", "白酒"),
    ("000568", "泸州老窖", "白酒"),

    # 新能源
    ("300750", "宁德时代", "新能源"),
    ("002594", "比亚迪", "新能源"),
    ("601012", "隆基绿能", "新能源"),

    # 半导体
    ("688981", "中芯国际", "半导体"),
    ("002371", "北方华创", "半导体"),
    ("603501", "韦尔股份", "半导体"),

    # 医药
    ("600276", "恒瑞医药", "医药"),
    ("000661", "长春高新", "医药"),
    ("300015", "爱尔眼科", "医药"),

    # 消费电子
    ("002475", "立讯精密", "消费电子"),
    ("000725", "京东方A", "消费电子"),

    # 家电
    ("000651", "格力电器", "家电"),
    ("000333", "美的集团", "家电"),

    # 金融
    ("601318", "中国平安", "保险"),
    ("600036", "招商银行", "银行"),
    ("601288", "农业银行", "银行"),

    # 汽车
    ("601633", "长城汽车", "汽车"),
]


def init_stocks(db: Session):
    """
    初始化股票基础信息

    Args:
        db: 数据库会话
    """
    data_logger.info("开始初始化股票基础信息...")

    added_count = 0
    for stock_code, stock_name, industry in STOCK_POOL:
        # 检查是否已存在
        existing = db.query(Stock).filter(Stock.stock_code == stock_code).first()

        if not existing:
            stock = Stock(
                stock_code=stock_code,
                stock_name=stock_name,
                industry=industry,
                listing_date=None  # 实际应从Tushare获取
            )
            db.add(stock)
            added_count += 1
            data_logger.info(f"添加股票: {stock_code} {stock_name}")
        else:
            data_logger.info(f"股票已存在: {stock_code} {stock_name}")

    db.commit()
    data_logger.info(f"股票初始化完成，新增 {added_count} 只股票")


def init_historical_data(db: Session, days_back: int = 365):
    """
    初始化历史日线数据

    Args:
        db: 数据库会话
        days_back: 回溯天数，默认1年
    """
    data_logger.info(f"开始初始化历史日线数据 (回溯{days_back}天)...")

    data_service = DataService(db)
    start_date = date.today() - timedelta(days=days_back)
    end_date = date.today()

    stocks = db.query(Stock).all()
    success_count = 0
    failed_stocks = []

    for i, stock in enumerate(stocks, 1):
        try:
            data_logger.info(
                f"[{i}/{len(stocks)}] 获取 {stock.stock_code} {stock.stock_name} 的日线数据..."
            )

            daily_data = data_service.fetch_daily_data(
                stock_code=stock.stock_code,
                start_date=start_date,
                end_date=end_date
            )

            if daily_data:
                success_count += 1
                data_logger.info(
                    f"成功: {stock.stock_code} 获取 {len(daily_data)} 条日线数据"
                )
            else:
                failed_stocks.append(stock.stock_code)
                data_logger.warning(f"失败: {stock.stock_code} 未获取到数据")

        except Exception as e:
            failed_stocks.append(stock.stock_code)
            data_logger.error(f"失败: {stock.stock_code} 错误: {e}")

    data_logger.info(
        f"日线数据初始化完成: 成功={success_count}, 失败={len(failed_stocks)}"
    )
    if failed_stocks:
        data_logger.warning(f"失败股票列表: {', '.join(failed_stocks)}")


def init_news_data(db: Session, days_back: int = 30):
    """
    初始化新闻数据

    Args:
        db: 数据库会话
        days_back: 回溯天数，默认30天
    """
    data_logger.info(f"开始初始化新闻数据 (最近{days_back}天)...")

    data_service = DataService(db)
    stocks = db.query(Stock).all()

    success_count = 0
    total_news = 0

    for i, stock in enumerate(stocks, 1):
        try:
            data_logger.info(
                f"[{i}/{len(stocks)}] 获取 {stock.stock_code} {stock.stock_name} 的新闻..."
            )

            news_list = data_service.fetch_news_data(
                stock_code=stock.stock_code,
                days=days_back
            )

            if news_list:
                success_count += 1
                total_news += len(news_list)
                data_logger.info(
                    f"成功: {stock.stock_code} 获取 {len(news_list)} 条新闻"
                )
            else:
                data_logger.warning(f"{stock.stock_code} 未获取到新闻")

        except Exception as e:
            data_logger.error(f"失败: {stock.stock_code} 错误: {e}")

    data_logger.info(
        f"新闻数据初始化完成: {success_count}/{len(stocks)} 只股票, "
        f"总计 {total_news} 条新闻"
    )


def calculate_initial_signals(db: Session):
    """
    计算初始交易信号

    Args:
        db: 数据库会话
    """
    data_logger.info("开始计算初始交易信号...")

    signal_service = SignalService(db)
    stocks = db.query(Stock).all()

    success_count = 0
    failed_stocks = []

    for i, stock in enumerate(stocks, 1):
        try:
            data_logger.info(
                f"[{i}/{len(stocks)}] 计算 {stock.stock_code} {stock.stock_name} 的信号..."
            )

            signal = signal_service.calculate_and_save_signal(
                stock_code=stock.stock_code
            )

            success_count += 1
            data_logger.info(
                f"成功: {stock.stock_code} 信号={signal.combined_signal:.2f}, "
                f"建议={signal.get_recommendation_enum().value}"
            )

        except Exception as e:
            failed_stocks.append(stock.stock_code)
            data_logger.error(f"失败: {stock.stock_code} 错误: {e}")

    data_logger.info(
        f"信号计算完成: 成功={success_count}, 失败={len(failed_stocks)}"
    )
    if failed_stocks:
        data_logger.warning(f"失败股票列表: {', '.join(failed_stocks)}")


def main():
    """主函数"""
    data_logger.info("=" * 60)
    data_logger.info("QTrade 数据初始化脚本")
    data_logger.info("=" * 60)

    # 创建数据库表
    data_logger.info("创建数据库表...")
    Base.metadata.create_all(bind=engine)

    # 创建数据库会话
    db = SessionLocal()

    try:
        # 步骤1: 初始化股票基础信息
        init_stocks(db)

        # 步骤2: 初始化历史日线数据 (1年)
        init_historical_data(db, days_back=365)

        # 步骤3: 初始化新闻数据 (30天)
        init_news_data(db, days_back=30)

        # 步骤4: 计算初始交易信号
        calculate_initial_signals(db)

        data_logger.info("=" * 60)
        data_logger.info("数据初始化完成!")
        data_logger.info("=" * 60)

    except Exception as e:
        data_logger.error(f"数据初始化失败: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
