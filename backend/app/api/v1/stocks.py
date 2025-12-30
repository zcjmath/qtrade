"""
股票相关API路由
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from ...dependencies import get_db
from ...schemas.stock import StockListResponse, StockListItem
from ...schemas.signal import FilterRequest
from ...services.data_service import DataService
from ...core.logging_config import api_logger

router = APIRouter()


@router.get("/stocks", response_model=StockListResponse)
def get_stocks(
    signal_min: float = Query(0.0, ge=0.0, le=1.0, description="最小信号值"),
    signal_max: float = Query(1.0, ge=0.0, le=1.0, description="最大信号值"),
    industry: Optional[str] = Query(None, description="行业筛选"),
    sort_by: str = Query("combined_signal", description="排序字段"),
    order: str = Query("desc", description="排序方向: asc/desc"),
    limit: int = Query(50, ge=1, le=200, description="返回数量限制"),
    db: Session = Depends(get_db)
):
    """
    获取股票列表

    支持按信号值范围、行业筛选，可排序

    Returns:
        StockListResponse: 股票列表和VIX值
    """
    api_logger.info(f"获取股票列表请求: industry={industry}, signal_range=[{signal_min}, {signal_max}]")

    # 创建筛选条件
    filters = FilterRequest(
        signal_min=signal_min,
        signal_max=signal_max,
        industry=industry,
        sort_by=sort_by,
        order=order
    )

    # 获取数据
    data_service = DataService(db)

    # 先尝试从数据库获取，如果没有数据则使用模拟数据
    stock_list = data_service.get_stock_list(filters, limit)

    if not stock_list:
        api_logger.warning("数据库无数据，使用模拟数据")
        stock_list = data_service.get_mock_data(limit)
        # 应用筛选
        stock_list = data_service.apply_filters(stock_list, filters)

    # 获取VIX值
    vix_info = data_service.get_vix_value()

    return {
        "stocks": stock_list,
        "total": len(stock_list),
        "vix_value": vix_info["vix_value"]
    }


@router.get("/stocks/{stock_code}")
def get_stock_detail(
    stock_code: str,
    db: Session = Depends(get_db)
):
    """
    获取股票详细分析信息
    包含K线图、新闻、技术指标等详细数据

    Args:
        stock_code: 股票代码

    Returns:
        StockDetailResponse: 股票详细分析数据
    """
    api_logger.info(f"获取股票详情: {stock_code}")

    data_service = DataService(db)
    detail = data_service.get_stock_detail(stock_code)

    return detail
