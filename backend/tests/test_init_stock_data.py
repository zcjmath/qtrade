"""
数据初始化脚本单元测试
"""
import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock, patch, call

from backend.scripts.init_stock_data import (
    init_stock_prices,
    init_stock_fundamentals,
    calculate_signals,
    HS300_STOCKS,
    CHINEXT50_STOCKS
)


@pytest.fixture
def mock_db_session():
    """模拟数据库会话"""
    return Mock()


@pytest.fixture
def sample_stock_codes():
    """样本股票代码"""
    return ["000001.SZ", "600000.SH", "300015.SZ"]


class TestInitStockData:
    """数据初始化脚本测试类"""

    def test_stock_lists_defined(self):
        """测试股票列表已定义"""
        assert isinstance(HS300_STOCKS, list)
        assert isinstance(CHINEXT50_STOCKS, list)
        assert len(HS300_STOCKS) > 0
        assert len(CHINEXT50_STOCKS) > 0

        # 验证股票代码格式
        for code in HS300_STOCKS + CHINEXT50_STOCKS:
            assert isinstance(code, str)
            assert '.' in code
            assert code.endswith('.SZ') or code.endswith('.SH')

    @patch('backend.scripts.init_stock_data.DataService')
    def test_init_stock_prices_success(self, mock_data_service_class, mock_db_session, sample_stock_codes):
        """测试成功初始化股票价格"""
        mock_service = Mock()
        mock_data_service_class.return_value = mock_service
        mock_service.fetch_stock_prices.return_value = {"success": True}

        start_date = datetime(2023, 1, 1)
        end_date = datetime(2023, 12, 31)

        init_stock_prices(
            db_session=mock_db_session,
            stock_codes=sample_stock_codes,
            start_date=start_date,
            end_date=end_date
        )

        # 验证DataService被创建
        mock_data_service_class.assert_called_once_with(mock_db_session)

        # 验证每只股票都调用了fetch_stock_prices
        assert mock_service.fetch_stock_prices.call_count == len(sample_stock_codes)

        # 验证调用参数
        for code in sample_stock_codes:
            mock_service.fetch_stock_prices.assert_any_call(
                stock_code=code,
                start_date=start_date.strftime("%Y%m%d"),
                end_date=end_date.strftime("%Y%m%d")
            )

    @patch('backend.scripts.init_stock_data.DataService')
    def test_init_stock_prices_with_failures(
        self, mock_data_service_class, mock_db_session, sample_stock_codes
    ):
        """测试价格初始化部分失败"""
        mock_service = Mock()
        mock_data_service_class.return_value = mock_service

        # 模拟第一个成功,第二个失败,第三个成功
        mock_service.fetch_stock_prices.side_effect = [
            {"success": True},
            None,  # 失败
            {"success": True}
        ]

        start_date = datetime(2023, 1, 1)
        end_date = datetime(2023, 12, 31)

        # 不应该抛出异常
        init_stock_prices(
            db_session=mock_db_session,
            stock_codes=sample_stock_codes,
            start_date=start_date,
            end_date=end_date
        )

        assert mock_service.fetch_stock_prices.call_count == 3

    @patch('backend.scripts.init_stock_data.DataService')
    def test_init_stock_prices_with_exception(
        self, mock_data_service_class, mock_db_session, sample_stock_codes
    ):
        """测试价格初始化遇到异常"""
        mock_service = Mock()
        mock_data_service_class.return_value = mock_service
        mock_service.fetch_stock_prices.side_effect = Exception("API Error")

        start_date = datetime(2023, 1, 1)
        end_date = datetime(2023, 12, 31)

        # 不应该抛出异常,应该被捕获并继续
        init_stock_prices(
            db_session=mock_db_session,
            stock_codes=sample_stock_codes,
            start_date=start_date,
            end_date=end_date
        )

        # 验证对每只股票都尝试了
        assert mock_service.fetch_stock_prices.call_count == len(sample_stock_codes)

    @patch('backend.scripts.init_stock_data.DataService')
    def test_init_stock_fundamentals_success(
        self, mock_data_service_class, mock_db_session, sample_stock_codes
    ):
        """测试成功初始化基本面数据"""
        mock_service = Mock()
        mock_data_service_class.return_value = mock_service
        mock_service.fetch_fundamentals.return_value = {"roe": 15.0}

        init_stock_fundamentals(
            db_session=mock_db_session,
            stock_codes=sample_stock_codes
        )

        mock_data_service_class.assert_called_once_with(mock_db_session)

        # 验证每只股票都调用了fetch_fundamentals
        assert mock_service.fetch_fundamentals.call_count == len(sample_stock_codes)

        for code in sample_stock_codes:
            mock_service.fetch_fundamentals.assert_any_call(code)

    @patch('backend.scripts.init_stock_data.DataService')
    def test_init_stock_fundamentals_with_failures(
        self, mock_data_service_class, mock_db_session, sample_stock_codes
    ):
        """测试基本面初始化部分失败"""
        mock_service = Mock()
        mock_data_service_class.return_value = mock_service

        # 模拟混合结果
        mock_service.fetch_fundamentals.side_effect = [
            {"roe": 15.0},
            None,
            {"roe": 12.0}
        ]

        init_stock_fundamentals(
            db_session=mock_db_session,
            stock_codes=sample_stock_codes
        )

        assert mock_service.fetch_fundamentals.call_count == 3

    @patch('backend.scripts.init_stock_data.SignalService')
    def test_calculate_signals_success(
        self, mock_signal_service_class, mock_db_session, sample_stock_codes
    ):
        """测试成功计算信号"""
        mock_service = Mock()
        mock_signal_service_class.return_value = mock_service
        mock_service.calculate_and_save_signal.return_value = {
            "combined_signal": 0.7,
            "short_signal": 0.6,
            "mid_signal": 0.7,
            "long_signal": 0.8
        }

        calculate_signals(
            db_session=mock_db_session,
            stock_codes=sample_stock_codes
        )

        mock_signal_service_class.assert_called_once_with(mock_db_session)

        # 验证每只股票都调用了calculate_and_save_signal
        assert mock_service.calculate_and_save_signal.call_count == len(sample_stock_codes)

    @patch('backend.scripts.init_stock_data.SignalService')
    def test_calculate_signals_with_failures(
        self, mock_signal_service_class, mock_db_session, sample_stock_codes
    ):
        """测试信号计算部分失败"""
        mock_service = Mock()
        mock_signal_service_class.return_value = mock_service

        # 模拟混合结果
        mock_service.calculate_and_save_signal.side_effect = [
            {"combined_signal": 0.7},
            None,  # 失败
            {"combined_signal": 0.65}
        ]

        # 不应该抛出异常
        calculate_signals(
            db_session=mock_db_session,
            stock_codes=sample_stock_codes
        )

        assert mock_service.calculate_and_save_signal.call_count == 3

    @patch('backend.scripts.init_stock_data.SignalService')
    def test_calculate_signals_with_exception(
        self, mock_signal_service_class, mock_db_session, sample_stock_codes
    ):
        """测试信号计算遇到异常"""
        mock_service = Mock()
        mock_signal_service_class.return_value = mock_service
        mock_service.calculate_and_save_signal.side_effect = Exception("Calculation error")

        # 不应该抛出异常
        calculate_signals(
            db_session=mock_db_session,
            stock_codes=sample_stock_codes
        )

        assert mock_service.calculate_and_save_signal.call_count == len(sample_stock_codes)

    @patch('backend.scripts.init_stock_data.SessionLocal')
    @patch('backend.scripts.init_stock_data.DataService')
    @patch('backend.scripts.init_stock_data.SignalService')
    def test_main_function_integration(
        self, mock_signal_service_class, mock_data_service_class, mock_session_local
    ):
        """测试main函数集成"""
        # 模拟数据库会话
        mock_db = Mock()
        mock_session_local.return_value = mock_db

        # 模拟服务
        mock_data_service = Mock()
        mock_data_service_class.return_value = mock_data_service
        mock_data_service.fetch_stock_prices.return_value = {"success": True}
        mock_data_service.fetch_fundamentals.return_value = {"roe": 15.0}

        mock_signal_service = Mock()
        mock_signal_service_class.return_value = mock_signal_service
        mock_signal_service.calculate_and_save_signal.return_value = {"combined_signal": 0.7}

        # 注意: main函数会执行实际的逻辑,这里我们不直接测试main
        # 而是通过测试各个组件函数来确保逻辑正确

    def test_empty_stock_list(self, mock_db_session):
        """测试空股票列表"""
        with patch('backend.scripts.init_stock_data.DataService') as mock_service_class:
            mock_service = Mock()
            mock_service_class.return_value = mock_service

            init_stock_prices(
                db_session=mock_db_session,
                stock_codes=[],
                start_date=datetime(2023, 1, 1),
                end_date=datetime(2023, 12, 31)
            )

            # 不应该调用任何fetch方法
            assert mock_service.fetch_stock_prices.call_count == 0

    @patch('backend.scripts.init_stock_data.DataService')
    def test_date_range_formatting(self, mock_data_service_class, mock_db_session):
        """测试日期范围格式化"""
        mock_service = Mock()
        mock_data_service_class.return_value = mock_service
        mock_service.fetch_stock_prices.return_value = {"success": True}

        start_date = datetime(2023, 1, 15)
        end_date = datetime(2023, 12, 20)

        init_stock_prices(
            db_session=mock_db_session,
            stock_codes=["000001.SZ"],
            start_date=start_date,
            end_date=end_date
        )

        # 验证日期被正确格式化为YYYYMMDD
        mock_service.fetch_stock_prices.assert_called_once_with(
            stock_code="000001.SZ",
            start_date="20230115",
            end_date="20231220"
        )

    @patch('backend.scripts.init_stock_data.SignalService')
    def test_calculate_signals_datetime_argument(
        self, mock_signal_service_class, mock_db_session
    ):
        """测试信号计算传递的datetime参数"""
        mock_service = Mock()
        mock_signal_service_class.return_value = mock_service
        mock_service.calculate_and_save_signal.return_value = {"combined_signal": 0.7}

        calculate_signals(
            db_session=mock_db_session,
            stock_codes=["000001.SZ"]
        )

        # 验证calculation_date参数是datetime对象
        call_args = mock_service.calculate_and_save_signal.call_args
        calc_date = call_args.kwargs['calculation_date']
        assert isinstance(calc_date, datetime)

    def test_stock_code_validation(self):
        """测试股票代码验证"""
        # 所有股票代码应该符合格式
        all_codes = HS300_STOCKS + CHINEXT50_STOCKS

        for code in all_codes:
            # 验证格式: 6位数字.市场后缀
            parts = code.split('.')
            assert len(parts) == 2
            assert len(parts[0]) == 6
            assert parts[0].isdigit()
            assert parts[1] in ['SZ', 'SH']

    def test_no_duplicate_stock_codes(self):
        """测试没有重复的股票代码"""
        all_codes = HS300_STOCKS + CHINEXT50_STOCKS
        assert len(all_codes) == len(set(all_codes))
