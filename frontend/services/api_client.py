"""
API客户端
使用httpx调用后端API
"""
import httpx
from typing import Optional, Dict, Any


class APIClient:
    """API客户端类"""

    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        初始化API客户端

        Args:
            base_url: 后端API基础URL
        """
        self.base_url = base_url
        self.timeout = 10.0

    def get_stocks(
        self,
        signal_min: float = 0.0,
        signal_max: float = 1.0,
        industry: Optional[str] = None,
        sort_by: str = "combined_signal",
        order: str = "desc",
        limit: int = 50
    ) -> Dict[str, Any]:
        """
        获取股票列表

        Args:
            signal_min: 最小信号值
            signal_max: 最大信号值
            industry: 行业筛选
            sort_by: 排序字段
            order: 排序方向
            limit: 返回数量

        Returns:
            dict: API响应
        """
        params = {
            "signal_min": signal_min,
            "signal_max": signal_max,
            "sort_by": sort_by,
            "order": order,
            "limit": limit
        }

        if industry:
            params["industry"] = industry

        try:
            response = httpx.get(
                f"{self.base_url}/api/v1/stocks",
                params=params,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"获取股票列表失败: {e}")
            return {"stocks": [], "total": 0, "vix_value": 25.0}

    def get_vix(self) -> Dict[str, Any]:
        """
        获取VIX值

        Returns:
            dict: VIX信息
        """
        try:
            response = httpx.get(
                f"{self.base_url}/api/v1/vix",
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"获取VIX值失败: {e}")
            return {
                "vix_value": 25.0,
                "status": "normal",
                "message": "✓ 市场波动率正常 (VIX: 25.0)",
                "calculation_time": ""
            }

    def get_stock_detail(self, stock_code: str) -> Dict[str, Any]:
        """
        获取股票详情（预留）

        Args:
            stock_code: 股票代码

        Returns:
            dict: 股票详情
        """
        try:
            response = httpx.get(
                f"{self.base_url}/api/v1/stocks/{stock_code}",
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"获取股票详情失败: {e}")
            return {}

    def calculate_signal(
        self,
        stock_code: str,
        calculation_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        计算股票信号

        Args:
            stock_code: 股票代码
            calculation_date: 计算日期 (YYYY-MM-DD格式，可选)

        Returns:
            dict: 信号计算结果
        """
        payload = {"stock_code": stock_code}
        if calculation_date:
            payload["calculation_date"] = calculation_date

        try:
            response = httpx.post(
                f"{self.base_url}/api/v1/signals/calculate",
                json=payload,
                timeout=30.0  # 信号计算可能需要较长时间
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"计算信号失败: {e}")
            return {
                "error": str(e),
                "stock_code": stock_code
            }

    def get_latest_signal(self, stock_code: str) -> Dict[str, Any]:
        """
        获取股票最新信号

        Args:
            stock_code: 股票代码

        Returns:
            dict: 最新信号数据
        """
        try:
            response = httpx.get(
                f"{self.base_url}/api/v1/signals/{stock_code}/latest",
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"获取最新信号失败: {e}")
            return {
                "error": str(e),
                "stock_code": stock_code
            }

    def get_news(
        self,
        stock_code: Optional[str] = None,
        sentiment: Optional[str] = None,
        days: int = 30,
        limit: int = 10
    ) -> Dict[str, Any]:
        """
        获取新闻列表

        Args:
            stock_code: 股票代码（可选）
            sentiment: 情绪筛选（可选）: positive/neutral/negative
            days: 获取最近多少天的新闻
            limit: 返回数量限制

        Returns:
            dict: 新闻列表数据
        """
        params = {
            "days": days,
            "limit": limit
        }

        if stock_code:
            params["stock_code"] = stock_code

        if sentiment:
            params["sentiment"] = sentiment

        try:
            response = httpx.get(
                f"{self.base_url}/api/v1/news",
                params=params,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"获取新闻失败: {e}")
            return {
                "news": [],
                "total": 0
            }

    def run_backtest(
        self,
        stock_codes: list,
        start_date: str,
        end_date: str,
        signal_threshold: float = 0.6,
        holding_days: int = 5,
        initial_capital: float = 100000.0
    ) -> Dict[str, Any]:
        """
        运行回测

        Args:
            stock_codes: 股票代码列表
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
            signal_threshold: 信号阈值
            holding_days: 持仓天数
            initial_capital: 初始资金

        Returns:
            dict: 回测结果
        """
        payload = {
            "stock_codes": stock_codes,
            "start_date": start_date,
            "end_date": end_date,
            "signal_threshold": signal_threshold,
            "holding_days": holding_days,
            "initial_capital": initial_capital
        }

        try:
            response = httpx.post(
                f"{self.base_url}/api/v1/backtest",
                json=payload,
                timeout=60.0  # 回测可能需要较长时间
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"运行回测失败: {e}")
            return {
                "error": str(e),
                "total_trades": 0
            }
