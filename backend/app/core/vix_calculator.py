"""
VIX指数计算器
基于上证指数20日波动率计算VIX替代值
"""
import numpy as np
from datetime import datetime, timedelta
from typing import Optional
from ..core.logging_config import data_logger


def calculate_vix_proxy(
    price_data: Optional[list] = None,
    window: int = 20
) -> float:
    """
    计算VIX替代值

    使用上证指数的20日历史波动率作为VIX的替代指标
    公式: VIX = σ × √252 × 100
    其中 σ 是20日收益率的标准差，252是年化系数

    Args:
        price_data: 价格数据列表（如果为None，则返回模拟值）
        window: 计算窗口，默认20日

    Returns:
        float: VIX值（范围通常在10-50之间）
    """
    try:
        # 如果没有提供数据，返回模拟值（实际应从数据库或API获取）
        if price_data is None or len(price_data) < window:
            data_logger.warning("VIX计算缺少足够的价格数据，使用模拟值")
            # 返回一个合理的模拟值（正态分布，均值25，标准差5）
            simulated_vix = np.random.normal(25, 5)
            return max(10.0, min(50.0, simulated_vix))  # 限制在10-50范围内

        # 计算日收益率
        prices = np.array(price_data[-window:])
        returns = np.diff(prices) / prices[:-1]

        # 计算标准差（波动率）
        volatility = np.std(returns)

        # 年化波动率并转换为VIX指数
        # VIX = 波动率 × √252 × 100
        vix_value = volatility * np.sqrt(252) * 100

        data_logger.info(f"VIX计算完成: {vix_value:.2f}")
        return round(vix_value, 2)

    except Exception as e:
        data_logger.error(f"VIX计算失败: {e}")
        # 返回默认安全值
        return 25.0


def get_vix_status(vix_value: float, threshold: float = 30.0) -> dict:
    """
    获取VIX状态和风险提示

    Args:
        vix_value: VIX值
        threshold: 风险阈值，默认30

    Returns:
        dict: 包含status和message的字典
    """
    if vix_value >= threshold:
        status = "danger"
        message = f"⚠️ 市场波动率过高 (VIX: {vix_value:.1f}) | 建议暂停交易"
    elif vix_value >= threshold * 0.8:  # 24以上为warning
        status = "warning"
        message = f"⚠ 市场波动率偏高 (VIX: {vix_value:.1f}) | 建议谨慎操作"
    else:
        status = "normal"
        message = f"✓ 市场波动率正常 (VIX: {vix_value:.1f})"

    return {
        "status": status,
        "message": message,
        "calculation_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }


# 模拟数据生成函数（用于演示）
def generate_mock_price_data(days: int = 30) -> list:
    """
    生成模拟价格数据

    Args:
        days: 天数

    Returns:
        list: 价格数据
    """
    base_price = 3000
    prices = [base_price]

    for _ in range(days - 1):
        # 随机涨跌，日波动率约1-2%
        change = np.random.normal(0, 0.015)
        new_price = prices[-1] * (1 + change)
        prices.append(new_price)

    return prices
