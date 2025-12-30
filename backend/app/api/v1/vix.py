"""
VIX指数相关API路由
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ...dependencies import get_db
from ...schemas.stock import VIXResponse
from ...services.data_service import DataService
from ...core.logging_config import api_logger

router = APIRouter()


@router.get("/vix", response_model=VIXResponse)
def get_vix(db: Session = Depends(get_db)):
    """
    获取当前VIX指数值和风险状态

    Returns:
        VIXResponse: VIX值、状态和风险提示
    """
    api_logger.info("获取VIX请求")

    data_service = DataService(db)
    vix_info = data_service.get_vix_value()

    return vix_info
