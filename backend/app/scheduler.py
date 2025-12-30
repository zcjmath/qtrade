"""
定时任务调度器
使用APScheduler定时更新股票数据和计算信号
"""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
from typing import List
import atexit

from .database import SessionLocal
from .services.data_service import DataService
from .services.signal_service import SignalService
from .core.logging_config import app_logger


# 需要定时更新的股票代码列表(可从配置文件读取)
TRACKED_STOCKS = [
    # 沪深300样本
    "000001.SZ", "000002.SZ", "000063.SZ", "000333.SZ", "000858.SZ",
    "600000.SH", "600036.SH", "600519.SH", "601318.SH", "601398.SH",
    # 创业板50样本
    "300015.SZ", "300059.SZ", "300750.SZ", "300760.SZ",
]


class DataUpdateScheduler:
    """
    数据更新调度器
    管理所有定时任务的执行
    """

    def __init__(self):
        self.scheduler = BackgroundScheduler(timezone='Asia/Shanghai')
        self._configure_jobs()

    def _configure_jobs(self):
        """
        配置定时任务
        """
        # 任务1: 每个交易日收盘后更新价格数据 (周一到周五 15:30)
        self.scheduler.add_job(
            func=self.update_stock_prices,
            trigger=CronTrigger(
                day_of_week='mon-fri',
                hour=15,
                minute=30
            ),
            id='update_stock_prices',
            name='更新股票价格数据',
            replace_existing=True
        )

        # 任务2: 每个交易日收盘后更新基本面数据 (周一到周五 16:00)
        self.scheduler.add_job(
            func=self.update_fundamentals,
            trigger=CronTrigger(
                day_of_week='mon-fri',
                hour=16,
                minute=0
            ),
            id='update_fundamentals',
            name='更新基本面数据',
            replace_existing=True
        )

        # 任务3: 每个交易日收盘后计算信号 (周一到周五 16:30)
        self.scheduler.add_job(
            func=self.calculate_signals,
            trigger=CronTrigger(
                day_of_week='mon-fri',
                hour=16,
                minute=30
            ),
            id='calculate_signals',
            name='计算股票信号',
            replace_existing=True
        )

        # 任务4: 每周一更新VIX数据 (周一 09:30)
        self.scheduler.add_job(
            func=self.update_vix,
            trigger=CronTrigger(
                day_of_week='mon',
                hour=9,
                minute=30
            ),
            id='update_vix',
            name='更新VIX数据',
            replace_existing=True
        )

        app_logger.info("定时任务配置完成")

    def update_stock_prices(self):
        """
        更新股票价格数据
        """
        app_logger.info("=" * 80)
        app_logger.info(f"开始定时任务: 更新股票价格数据 - {datetime.now()}")
        app_logger.info("=" * 80)

        db = SessionLocal()
        try:
            data_service = DataService(db)
            success_count = 0
            failed_stocks = []

            for stock_code in TRACKED_STOCKS:
                try:
                    app_logger.info(f"正在更新 {stock_code} 的价格数据...")

                    # 获取最近30天的价格数据
                    end_date = datetime.now()
                    start_date = datetime(end_date.year, end_date.month, end_date.day - 30)

                    prices = data_service.fetch_stock_prices(
                        stock_code=stock_code,
                        start_date=start_date.strftime("%Y%m%d"),
                        end_date=end_date.strftime("%Y%m%d")
                    )

                    if prices:
                        success_count += 1
                        app_logger.info(f"✓ {stock_code} 价格数据更新成功")
                    else:
                        failed_stocks.append(stock_code)
                        app_logger.warning(f"✗ {stock_code} 价格数据更新失败")

                except Exception as e:
                    failed_stocks.append(stock_code)
                    app_logger.error(f"✗ {stock_code} 价格数据更新异常: {e}")

            app_logger.info(
                f"价格数据更新完成: 成功{success_count}只, 失败{len(failed_stocks)}只"
            )
            if failed_stocks:
                app_logger.warning(f"失败股票: {', '.join(failed_stocks)}")

        except Exception as e:
            app_logger.error(f"价格数据更新任务失败: {e}")
        finally:
            db.close()

    def update_fundamentals(self):
        """
        更新基本面数据
        """
        app_logger.info("=" * 80)
        app_logger.info(f"开始定时任务: 更新基本面数据 - {datetime.now()}")
        app_logger.info("=" * 80)

        db = SessionLocal()
        try:
            data_service = DataService(db)
            success_count = 0
            failed_stocks = []

            for stock_code in TRACKED_STOCKS:
                try:
                    app_logger.info(f"正在更新 {stock_code} 的基本面数据...")

                    fundamentals = data_service.fetch_fundamentals(stock_code)

                    if fundamentals:
                        success_count += 1
                        app_logger.info(f"✓ {stock_code} 基本面数据更新成功")
                    else:
                        failed_stocks.append(stock_code)
                        app_logger.warning(f"✗ {stock_code} 基本面数据更新失败")

                except Exception as e:
                    failed_stocks.append(stock_code)
                    app_logger.error(f"✗ {stock_code} 基本面数据更新异常: {e}")

            app_logger.info(
                f"基本面数据更新完成: 成功{success_count}只, 失败{len(failed_stocks)}只"
            )
            if failed_stocks:
                app_logger.warning(f"失败股票: {', '.join(failed_stocks)}")

        except Exception as e:
            app_logger.error(f"基本面数据更新任务失败: {e}")
        finally:
            db.close()

    def calculate_signals(self):
        """
        计算股票信号
        """
        app_logger.info("=" * 80)
        app_logger.info(f"开始定时任务: 计算股票信号 - {datetime.now()}")
        app_logger.info("=" * 80)

        db = SessionLocal()
        try:
            signal_service = SignalService(db)
            success_count = 0
            failed_stocks = []

            for stock_code in TRACKED_STOCKS:
                try:
                    app_logger.info(f"正在计算 {stock_code} 的信号...")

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

            app_logger.info(
                f"信号计算完成: 成功{success_count}只, 失败{len(failed_stocks)}只"
            )
            if failed_stocks:
                app_logger.warning(f"失败股票: {', '.join(failed_stocks)}")

        except Exception as e:
            app_logger.error(f"信号计算任务失败: {e}")
        finally:
            db.close()

    def update_vix(self):
        """
        更新VIX数据
        """
        app_logger.info("=" * 80)
        app_logger.info(f"开始定时任务: 更新VIX数据 - {datetime.now()}")
        app_logger.info("=" * 80)

        db = SessionLocal()
        try:
            data_service = DataService(db)

            vix_data = data_service.calculate_vix()

            if vix_data:
                app_logger.info(
                    f"✓ VIX更新成功: {vix_data.get('vix_value', 0):.2f} "
                    f"({vix_data.get('status', 'unknown')})"
                )
            else:
                app_logger.warning("✗ VIX更新失败")

        except Exception as e:
            app_logger.error(f"VIX更新任务失败: {e}")
        finally:
            db.close()

    def start(self):
        """
        启动调度器
        """
        try:
            self.scheduler.start()
            app_logger.info("定时任务调度器已启动")

            # 打印所有已注册的任务
            jobs = self.scheduler.get_jobs()
            app_logger.info(f"已注册{len(jobs)}个定时任务:")
            for job in jobs:
                app_logger.info(f"  - {job.name} (ID: {job.id})")

            # 注册程序退出时的清理函数
            atexit.register(lambda: self.scheduler.shutdown())

        except Exception as e:
            app_logger.error(f"调度器启动失败: {e}")

    def shutdown(self):
        """
        关闭调度器
        """
        try:
            self.scheduler.shutdown()
            app_logger.info("定时任务调度器已关闭")
        except Exception as e:
            app_logger.error(f"调度器关闭失败: {e}")

    def run_job_now(self, job_id: str):
        """
        立即运行指定任务(用于测试)

        Args:
            job_id: 任务ID
        """
        try:
            job = self.scheduler.get_job(job_id)
            if job:
                app_logger.info(f"立即执行任务: {job.name}")
                job.func()
            else:
                app_logger.warning(f"任务不存在: {job_id}")
        except Exception as e:
            app_logger.error(f"执行任务失败: {e}")


# 全局调度器实例
scheduler = DataUpdateScheduler()
