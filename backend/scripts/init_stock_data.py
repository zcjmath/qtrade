"""
数据初始化脚本
批量获取沪深300和创业板50成分股的历史数据并计算信号
"""
import sys
import os
from pathlib import Path
from datetime import datetime, timedelta
from typing import List

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from backend.app.database import SessionLocal
from backend.app.services.data_service import DataService
from backend.app.services.signal_service import SignalService
from backend.app.core.logging_config import app_logger

# 沪深300成分股样本(部分)
HS300_STOCKS = [
    "000001.SZ",  # 平安银行
    "000002.SZ",  # 万科A
    "000063.SZ",  # 中兴通讯
    "000066.SZ",  # 中国长城
    "000069.SZ",  # 华侨城A
    "000100.SZ",  # TCL科技
    "000333.SZ",  # 美的集团
    "000538.SZ",  # 云南白药
    "000568.SZ",  # 泸州老窖
    "000651.SZ",  # 格力电器
    "000858.SZ",  # 五粮液
    "600000.SH",  # 浦发银行
    "600009.SH",  # 上海机场
    "600016.SH",  # 民生银行
    "600028.SH",  # 中国石化
    "600030.SH",  # 中信证券
    "600036.SH",  # 招商银行
    "600048.SH",  # 保利发展
    "600050.SH",  # 中国联通
    "600104.SH",  # 上汽集团
    "600276.SH",  # 恒瑞医药
    "600309.SH",  # 万华化学
    "600519.SH",  # 贵州茅台
    "600887.SH",  # 伊利股份
    "601012.SH",  # 隆基绿能
    "601088.SH",  # 中国神华
    "601166.SH",  # 兴业银行
    "601318.SH",  # 中国平安
    "601398.SH",  # 工商银行
    "601628.SH",  # 中国人寿
    "601668.SH",  # 中国建筑
    "601857.SH",  # 中国石油
    "601988.SH",  # 中国银行
    "603259.SH",  # 药明康德
    "603288.SH",  # 海天味业
]

# 创业板50成分股样本(部分)
CHINEXT50_STOCKS = [
    "300001.SZ",  # 特锐德
    "300002.SZ",  # 神州泰岳
    "300003.SZ",  # 乐普医疗
    "300014.SZ",  # 亿纬锂能
    "300015.SZ",  # 爱尔眼科
    "300033.SZ",  # 同花顺
    "300059.SZ",  # 东方财富
    "300122.SZ",  # 智飞生物
    "300124.SZ",  # 汇川技术
    "300142.SZ",  # 沃森生物
    "300274.SZ",  # 阳光电源
    "300347.SZ",  # 泰格医药
    "300408.SZ",  # 三环集团
    "300496.SZ",  # 中科创达
    "300750.SZ",  # 宁德时代
    "300760.SZ",  # 迈瑞医疗
]


def init_stock_prices(
    db_session,
    stock_codes: List[str],
    start_date: datetime,
    end_date: datetime
):
    """
    初始化股票价格数据

    Args:
        db_session: 数据库会话
        stock_codes: 股票代码列表
        start_date: 开始日期
        end_date: 结束日期
    """
    data_service = DataService(db_session)
    total = len(stock_codes)
    success_count = 0
    failed_stocks = []

    app_logger.info(f"开始初始化股票价格数据,共{total}只股票")

    for idx, stock_code in enumerate(stock_codes, 1):
        try:
            app_logger.info(f"[{idx}/{total}] 正在获取 {stock_code} 的价格数据...")

            # 获取股票价格数据
            prices = data_service.fetch_stock_prices(
                stock_code=stock_code,
                start_date=start_date.strftime("%Y%m%d"),
                end_date=end_date.strftime("%Y%m%d")
            )

            if prices:
                success_count += 1
                app_logger.info(f"✓ {stock_code} 价格数据获取成功")
            else:
                failed_stocks.append(stock_code)
                app_logger.warning(f"✗ {stock_code} 价格数据获取失败")

        except Exception as e:
            failed_stocks.append(stock_code)
            app_logger.error(f"✗ {stock_code} 价格数据获取异常: {e}")

    app_logger.info(f"价格数据初始化完成: 成功{success_count}只, 失败{len(failed_stocks)}只")
    if failed_stocks:
        app_logger.warning(f"失败股票列表: {', '.join(failed_stocks)}")


def init_stock_fundamentals(
    db_session,
    stock_codes: List[str]
):
    """
    初始化股票基本面数据

    Args:
        db_session: 数据库会话
        stock_codes: 股票代码列表
    """
    data_service = DataService(db_session)
    total = len(stock_codes)
    success_count = 0
    failed_stocks = []

    app_logger.info(f"开始初始化基本面数据,共{total}只股票")

    for idx, stock_code in enumerate(stock_codes, 1):
        try:
            app_logger.info(f"[{idx}/{total}] 正在获取 {stock_code} 的基本面数据...")

            # 获取基本面数据
            fundamentals = data_service.fetch_fundamentals(stock_code)

            if fundamentals:
                success_count += 1
                app_logger.info(f"✓ {stock_code} 基本面数据获取成功")
            else:
                failed_stocks.append(stock_code)
                app_logger.warning(f"✗ {stock_code} 基本面数据获取失败")

        except Exception as e:
            failed_stocks.append(stock_code)
            app_logger.error(f"✗ {stock_code} 基本面数据获取异常: {e}")

    app_logger.info(f"基本面数据初始化完成: 成功{success_count}只, 失败{len(failed_stocks)}只")
    if failed_stocks:
        app_logger.warning(f"失败股票列表: {', '.join(failed_stocks)}")


def calculate_signals(
    db_session,
    stock_codes: List[str]
):
    """
    计算股票信号

    Args:
        db_session: 数据库会话
        stock_codes: 股票代码列表
    """
    signal_service = SignalService(db_session)
    total = len(stock_codes)
    success_count = 0
    failed_stocks = []

    app_logger.info(f"开始计算信号,共{total}只股票")

    for idx, stock_code in enumerate(stock_codes, 1):
        try:
            app_logger.info(f"[{idx}/{total}] 正在计算 {stock_code} 的信号...")

            # 计算并保存信号
            result = signal_service.calculate_and_save_signal(
                stock_code=stock_code,
                calculation_date=datetime.now()
            )

            if result:
                success_count += 1
                app_logger.info(
                    f"✓ {stock_code} 信号计算成功 "
                    f"(综合信号: {result.get('combined_signal', 0):.2f})"
                )
            else:
                failed_stocks.append(stock_code)
                app_logger.warning(f"✗ {stock_code} 信号计算失败")

        except Exception as e:
            failed_stocks.append(stock_code)
            app_logger.error(f"✗ {stock_code} 信号计算异常: {e}")

    app_logger.info(f"信号计算完成: 成功{success_count}只, 失败{len(failed_stocks)}只")
    if failed_stocks:
        app_logger.warning(f"失败股票列表: {', '.join(failed_stocks)}")


def main():
    """
    主函数
    """
    app_logger.info("=" * 80)
    app_logger.info("QTrade数据初始化脚本启动")
    app_logger.info("=" * 80)

    # 合并股票列表
    all_stocks = list(set(HS300_STOCKS + CHINEXT50_STOCKS))
    app_logger.info(f"将初始化{len(all_stocks)}只股票的数据")

    # 设置时间范围(最近2年)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=730)
    app_logger.info(f"数据时间范围: {start_date.date()} 至 {end_date.date()}")

    # 创建数据库会话
    db = SessionLocal()

    try:
        # Step 1: 初始化价格数据
        app_logger.info("\n" + "=" * 80)
        app_logger.info("Step 1: 初始化股票价格数据")
        app_logger.info("=" * 80)
        init_stock_prices(db, all_stocks, start_date, end_date)

        # Step 2: 初始化基本面数据
        app_logger.info("\n" + "=" * 80)
        app_logger.info("Step 2: 初始化基本面数据")
        app_logger.info("=" * 80)
        init_stock_fundamentals(db, all_stocks)

        # Step 3: 计算信号
        app_logger.info("\n" + "=" * 80)
        app_logger.info("Step 3: 计算股票信号")
        app_logger.info("=" * 80)
        calculate_signals(db, all_stocks)

        app_logger.info("\n" + "=" * 80)
        app_logger.info("✅ 数据初始化完成!")
        app_logger.info("=" * 80)

    except Exception as e:
        app_logger.error(f"❌ 数据初始化失败: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
