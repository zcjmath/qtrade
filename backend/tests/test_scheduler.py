"""
定时任务调度器单元测试
"""
import pytest
from datetime import datetime
from unittest.mock import Mock, MagicMock, patch, call

from backend.app.scheduler import DataUpdateScheduler, TRACKED_STOCKS


@pytest.fixture
def mock_db_session():
    """模拟数据库会话"""
    with patch('backend.app.scheduler.SessionLocal') as mock:
        session = Mock()
        mock.return_value = session
        yield session


@pytest.fixture
def scheduler():
    """创建调度器实例(不启动)"""
    with patch('backend.app.scheduler.BackgroundScheduler'):
        scheduler = DataUpdateScheduler()
        return scheduler


class TestDataUpdateScheduler:
    """定时任务调度器测试类"""

    def test_init(self):
        """测试初始化"""
        with patch('backend.app.scheduler.BackgroundScheduler') as mock_bg_scheduler:
            scheduler = DataUpdateScheduler()
            mock_bg_scheduler.assert_called_once_with(timezone='Asia/Shanghai')
            assert scheduler.scheduler is not None

    def test_configure_jobs(self):
        """测试任务配置"""
        with patch('backend.app.scheduler.BackgroundScheduler') as mock_bg_scheduler:
            mock_scheduler_instance = Mock()
            mock_bg_scheduler.return_value = mock_scheduler_instance

            scheduler = DataUpdateScheduler()

            # 验证添加了4个任务
            assert mock_scheduler_instance.add_job.call_count == 4

            # 验证任务ID
            job_ids = [
                call[1]['id'] for call in mock_scheduler_instance.add_job.call_args_list
            ]
            assert 'update_stock_prices' in job_ids
            assert 'update_fundamentals' in job_ids
            assert 'calculate_signals' in job_ids
            assert 'update_vix' in job_ids

    @patch('backend.app.scheduler.SessionLocal')
    @patch('backend.app.scheduler.DataService')
    def test_update_stock_prices(self, mock_data_service_class, mock_session_local, scheduler):
        """测试更新股票价格任务"""
        # 模拟数据库会话
        mock_db = Mock()
        mock_session_local.return_value = mock_db

        # 模拟DataService
        mock_service = Mock()
        mock_data_service_class.return_value = mock_service
        mock_service.fetch_stock_prices.return_value = {"success": True}

        # 执行任务
        scheduler.update_stock_prices()

        # 验证调用
        mock_session_local.assert_called_once()
        mock_data_service_class.assert_called_once_with(mock_db)

        # 验证至少尝试获取第一只股票的数据
        if len(TRACKED_STOCKS) > 0:
            assert mock_service.fetch_stock_prices.called

        # 验证数据库会话被关闭
        mock_db.close.assert_called_once()

    @patch('backend.app.scheduler.SessionLocal')
    @patch('backend.app.scheduler.DataService')
    def test_update_stock_prices_with_error(
        self, mock_data_service_class, mock_session_local, scheduler
    ):
        """测试更新价格任务遇到错误"""
        mock_db = Mock()
        mock_session_local.return_value = mock_db

        mock_service = Mock()
        mock_data_service_class.return_value = mock_service
        mock_service.fetch_stock_prices.side_effect = Exception("API Error")

        # 不应该抛出异常,应该被捕获
        scheduler.update_stock_prices()

        # 验证数据库会话仍被关闭
        mock_db.close.assert_called_once()

    @patch('backend.app.scheduler.SessionLocal')
    @patch('backend.app.scheduler.DataService')
    def test_update_fundamentals(self, mock_data_service_class, mock_session_local, scheduler):
        """测试更新基本面数据任务"""
        mock_db = Mock()
        mock_session_local.return_value = mock_db

        mock_service = Mock()
        mock_data_service_class.return_value = mock_service
        mock_service.fetch_fundamentals.return_value = {"roe": 15.0}

        scheduler.update_fundamentals()

        mock_session_local.assert_called_once()
        mock_data_service_class.assert_called_once_with(mock_db)

        if len(TRACKED_STOCKS) > 0:
            assert mock_service.fetch_fundamentals.called

        mock_db.close.assert_called_once()

    @patch('backend.app.scheduler.SessionLocal')
    @patch('backend.app.scheduler.SignalService')
    def test_calculate_signals(self, mock_signal_service_class, mock_session_local, scheduler):
        """测试计算信号任务"""
        mock_db = Mock()
        mock_session_local.return_value = mock_db

        mock_service = Mock()
        mock_signal_service_class.return_value = mock_service
        mock_service.calculate_and_save_signal.return_value = {"combined_signal": 0.7}

        scheduler.calculate_signals()

        mock_session_local.assert_called_once()
        mock_signal_service_class.assert_called_once_with(mock_db)

        if len(TRACKED_STOCKS) > 0:
            assert mock_service.calculate_and_save_signal.called

        mock_db.close.assert_called_once()

    @patch('backend.app.scheduler.SessionLocal')
    @patch('backend.app.scheduler.DataService')
    def test_update_vix(self, mock_data_service_class, mock_session_local, scheduler):
        """测试更新VIX数据任务"""
        mock_db = Mock()
        mock_session_local.return_value = mock_db

        mock_service = Mock()
        mock_data_service_class.return_value = mock_service
        mock_service.calculate_vix.return_value = {"vix_value": 18.5, "status": "normal"}

        scheduler.update_vix()

        mock_session_local.assert_called_once()
        mock_data_service_class.assert_called_once_with(mock_db)
        mock_service.calculate_vix.assert_called_once()
        mock_db.close.assert_called_once()

    def test_start(self):
        """测试启动调度器"""
        with patch('backend.app.scheduler.BackgroundScheduler') as mock_bg_scheduler:
            mock_scheduler_instance = Mock()
            mock_bg_scheduler.return_value = mock_scheduler_instance

            # 模拟获取任务列表
            mock_job1 = Mock()
            mock_job1.name = "Task 1"
            mock_job1.id = "task1"

            mock_job2 = Mock()
            mock_job2.name = "Task 2"
            mock_job2.id = "task2"

            mock_scheduler_instance.get_jobs.return_value = [mock_job1, mock_job2]

            scheduler = DataUpdateScheduler()
            scheduler.start()

            # 验证调度器被启动
            mock_scheduler_instance.start.assert_called_once()
            mock_scheduler_instance.get_jobs.assert_called_once()

    def test_shutdown(self):
        """测试关闭调度器"""
        with patch('backend.app.scheduler.BackgroundScheduler') as mock_bg_scheduler:
            mock_scheduler_instance = Mock()
            mock_bg_scheduler.return_value = mock_scheduler_instance

            scheduler = DataUpdateScheduler()
            scheduler.shutdown()

            # 验证调度器被关闭
            mock_scheduler_instance.shutdown.assert_called_once()

    def test_shutdown_with_error(self):
        """测试关闭调度器遇到错误"""
        with patch('backend.app.scheduler.BackgroundScheduler') as mock_bg_scheduler:
            mock_scheduler_instance = Mock()
            mock_bg_scheduler.return_value = mock_scheduler_instance
            mock_scheduler_instance.shutdown.side_effect = Exception("Shutdown error")

            scheduler = DataUpdateScheduler()

            # 不应该抛出异常
            scheduler.shutdown()

    def test_run_job_now(self):
        """测试立即运行任务"""
        with patch('backend.app.scheduler.BackgroundScheduler') as mock_bg_scheduler:
            mock_scheduler_instance = Mock()
            mock_bg_scheduler.return_value = mock_scheduler_instance

            # 创建模拟任务
            mock_job = Mock()
            mock_job.name = "Test Job"
            mock_job.func = Mock()
            mock_scheduler_instance.get_job.return_value = mock_job

            scheduler = DataUpdateScheduler()
            scheduler.run_job_now('update_stock_prices')

            # 验证获取任务并执行
            mock_scheduler_instance.get_job.assert_called_once_with('update_stock_prices')
            mock_job.func.assert_called_once()

    def test_run_job_now_job_not_found(self):
        """测试运行不存在的任务"""
        with patch('backend.app.scheduler.BackgroundScheduler') as mock_bg_scheduler:
            mock_scheduler_instance = Mock()
            mock_bg_scheduler.return_value = mock_scheduler_instance
            mock_scheduler_instance.get_job.return_value = None

            scheduler = DataUpdateScheduler()

            # 不应该抛出异常
            scheduler.run_job_now('nonexistent_job')

            mock_scheduler_instance.get_job.assert_called_once_with('nonexistent_job')

    def test_tracked_stocks_list(self):
        """测试跟踪股票列表"""
        assert isinstance(TRACKED_STOCKS, list)
        assert len(TRACKED_STOCKS) > 0

        # 验证股票代码格式
        for code in TRACKED_STOCKS:
            assert isinstance(code, str)
            assert '.' in code  # 应该包含市场后缀

    @patch('backend.app.scheduler.SessionLocal')
    @patch('backend.app.scheduler.DataService')
    def test_update_stock_prices_success_and_failure_mix(
        self, mock_data_service_class, mock_session_local, scheduler
    ):
        """测试价格更新成功和失败混合场景"""
        mock_db = Mock()
        mock_session_local.return_value = mock_db

        mock_service = Mock()
        mock_data_service_class.return_value = mock_service

        # 模拟部分成功部分失败
        call_count = [0]

        def fetch_side_effect(*args, **kwargs):
            call_count[0] += 1
            if call_count[0] % 2 == 0:
                return {"success": True}
            else:
                return None

        mock_service.fetch_stock_prices.side_effect = fetch_side_effect

        scheduler.update_stock_prices()

        # 验证对所有股票都尝试了
        if len(TRACKED_STOCKS) > 0:
            assert mock_service.fetch_stock_prices.call_count == len(TRACKED_STOCKS)

    @patch('backend.app.scheduler.SessionLocal')
    @patch('backend.app.scheduler.SignalService')
    def test_calculate_signals_with_partial_failure(
        self, mock_signal_service_class, mock_session_local, scheduler
    ):
        """测试信号计算部分失败场景"""
        mock_db = Mock()
        mock_session_local.return_value = mock_db

        mock_service = Mock()
        mock_signal_service_class.return_value = mock_service

        # 前3个成功,后面失败
        results = [
            {"combined_signal": 0.7},
            {"combined_signal": 0.6},
            {"combined_signal": 0.8},
        ] + [None] * (len(TRACKED_STOCKS) - 3)

        mock_service.calculate_and_save_signal.side_effect = results

        scheduler.calculate_signals()

        if len(TRACKED_STOCKS) > 0:
            assert mock_service.calculate_and_save_signal.call_count == len(TRACKED_STOCKS)
