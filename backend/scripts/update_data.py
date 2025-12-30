"""
每日数据更新脚本
每天定时执行，更新股票数据和计算交易信号
建议执行时间: 每日凌晨2:00 (确保T日收盘数据已更新)
"""
import sys
from pathlib import Path
from datetime import date, timedelta, datetime

# 添加项目路径到 sys.path
backend_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_path))

from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Stock
from app.services.data_service import DataService
from app.services.signal_service import SignalService
from app.core.logging_config import data_logger


def update_daily_data(db: Session, target_date: date = None):
    """
    更新指定日期的日线数据

    Args:
        db: 数据库会话
        target_date: 目标日期，默认为昨日
    """
    if not target_date:
        target_date = date.today() - timedelta(days=1)

    data_logger.info(f"开始更新 {target_date} 的日线数据...")

    data_service = DataService(db)
    stocks = db.query(Stock).all()

    success_count = 0
    failed_stocks = []

    for i, stock in enumerate(stocks, 1):
        try:
            # 获取单日数据
            daily_data = data_service.fetch_daily_data(
                stock_code=stock.stock_code,
                start_date=target_date,
                end_date=target_date
            )

            if daily_data:
                success_count += 1
                data_logger.info(
                    f"[{i}/{len(stocks)}] {stock.stock_code} 数据更新成功"
                )
            else:
                failed_stocks.append(stock.stock_code)
                data_logger.warning(
                    f"[{i}/{len(stocks)}] {stock.stock_code} 未获取到数据"
                )

        except Exception as e:
            failed_stocks.append(stock.stock_code)
            data_logger.error(
                f"[{i}/{len(stocks)}] {stock.stock_code} 更新失败: {e}"
            )

    data_logger.info(
        f"日线数据更新完成: 成功={success_count}/{len(stocks)}, "
        f"失败={len(failed_stocks)}"
    )

    return success_count, failed_stocks


def update_news_data(db: Session, days: int = 1):
    """
    更新最近N天的新闻数据

    Args:
        db: 数据库会话
        days: 更新最近N天的新闻
    """
    data_logger.info(f"开始更新最近 {days} 天的新闻数据...")

    data_service = DataService(db)
    stocks = db.query(Stock).all()

    success_count = 0
    total_news = 0

    for i, stock in enumerate(stocks, 1):
        try:
            news_list = data_service.fetch_news_data(
                stock_code=stock.stock_code,
                days=days
            )

            if news_list:
                success_count += 1
                total_news += len(news_list)
                data_logger.info(
                    f"[{i}/{len(stocks)}] {stock.stock_code} 获取 {len(news_list)} 条新闻"
                )

        except Exception as e:
            data_logger.error(
                f"[{i}/{len(stocks)}] {stock.stock_code} 新闻更新失败: {e}"
            )

    data_logger.info(
        f"新闻更新完成: {success_count}/{len(stocks)} 只股票, "
        f"总计 {total_news} 条新闻"
    )

    return success_count, total_news


def recalculate_signals(db: Session, target_date: date = None):
    """
    重新计算所有股票的交易信号

    Args:
        db: 数据库会话
        target_date: 目标日期，默认为今日
    """
    if not target_date:
        target_date = date.today()

    data_logger.info(f"开始计算 {target_date} 的交易信号...")

    signal_service = SignalService(db)
    stocks = db.query(Stock).all()

    success_count = 0
    buy_signals = []
    sell_signals = []
    failed_stocks = []

    for i, stock in enumerate(stocks, 1):
        try:
            signal = signal_service.calculate_and_save_signal(
                stock_code=stock.stock_code,
                calculation_date=target_date
            )

            success_count += 1
            recommendation = signal.get_recommendation_enum().value

            # 统计买入/卖出信号
            if recommendation == "买入":
                buy_signals.append(
                    f"{stock.stock_code}({signal.combined_signal:.2f})"
                )
            elif recommendation == "卖出":
                sell_signals.append(
                    f"{stock.stock_code}({signal.combined_signal:.2f})"
                )

            data_logger.info(
                f"[{i}/{len(stocks)}] {stock.stock_code} "
                f"信号={signal.combined_signal:.2f}, 建议={recommendation}"
            )

        except Exception as e:
            failed_stocks.append(stock.stock_code)
            data_logger.error(
                f"[{i}/{len(stocks)}] {stock.stock_code} 信号计算失败: {e}"
            )

    data_logger.info(
        f"信号计算完成: 成功={success_count}/{len(stocks)}, "
        f"失败={len(failed_stocks)}"
    )
    data_logger.info(f"买入信号 ({len(buy_signals)}): {', '.join(buy_signals)}")
    data_logger.info(f"卖出信号 ({len(sell_signals)}): {', '.join(sell_signals)}")

    return success_count, buy_signals, sell_signals, failed_stocks


def generate_daily_report(
    update_date: date,
    daily_success: int,
    daily_failed: list,
    news_count: int,
    signal_success: int,
    buy_signals: list,
    sell_signals: list
):
    """
    生成每日更新报告

    Args:
        update_date: 更新日期
        daily_success: 日线数据成功数
        daily_failed: 日线数据失败列表
        news_count: 新闻总数
        signal_success: 信号计算成功数
        buy_signals: 买入信号列表
        sell_signals: 卖出信号列表
    """
    report = f"""
{'='*60}
QTrade 每日数据更新报告
更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
目标日期: {update_date}
{'='*60}

1. 日线数据更新
   - 成功: {daily_success} 只股票
   - 失败: {len(daily_failed)} 只股票
   {f'- 失败列表: {", ".join(daily_failed)}' if daily_failed else ''}

2. 新闻数据更新
   - 总计: {news_count} 条新闻

3. 交易信号计算
   - 成功: {signal_success} 只股票
   - 买入信号: {len(buy_signals)} 只
     {', '.join(buy_signals[:10])}{'...' if len(buy_signals) > 10 else ''}
   - 卖出信号: {len(sell_signals)} 只
     {', '.join(sell_signals[:10])}{'...' if len(sell_signals) > 10 else ''}

{'='*60}
更新完成!
{'='*60}
"""
    data_logger.info(report)
    return report


def main():
    """主函数"""
    start_time = datetime.now()
    data_logger.info("=" * 60)
    data_logger.info("QTrade 每日数据更新脚本启动")
    data_logger.info(f"执行时间: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    data_logger.info("=" * 60)

    # 创建数据库会话
    db = SessionLocal()

    try:
        # 确定更新日期 (T-1日)
        update_date = date.today() - timedelta(days=1)

        # 步骤1: 更新日线数据
        daily_success, daily_failed = update_daily_data(db, update_date)

        # 步骤2: 更新新闻数据 (最近1天)
        news_success, news_count = update_news_data(db, days=1)

        # 步骤3: 重新计算交易信号
        signal_success, buy_signals, sell_signals, signal_failed = \
            recalculate_signals(db, target_date=date.today())

        # 步骤4: 生成每日报告
        report = generate_daily_report(
            update_date=update_date,
            daily_success=daily_success,
            daily_failed=daily_failed,
            news_count=news_count,
            signal_success=signal_success,
            buy_signals=buy_signals,
            sell_signals=sell_signals
        )

        # 计算耗时
        duration = (datetime.now() - start_time).total_seconds()
        data_logger.info(f"总耗时: {duration:.2f} 秒")

    except Exception as e:
        data_logger.error(f"每日更新失败: {e}", exc_info=True)
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
