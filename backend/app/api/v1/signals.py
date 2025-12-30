"""
信号计算API路由
提供信号计算和查询功能
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional

from ...dependencies import get_db
from ...schemas.signal import SignalCalculationRequest, SignalCalculationResponse
from ...services.signal_service import SignalService
from ...models.signal import RecommendationMapper
from ...core.logging_config import api_logger
from ...core.exceptions import APICallError, DataNotFoundError


router = APIRouter(prefix="/signals", tags=["signals"])


@router.post("/calculate", response_model=SignalCalculationResponse)
async def calculate_signal(
    request: SignalCalculationRequest,
    db: Session = Depends(get_db)
):
    """
    计算股票交易信号

    计算指定股票的短期信号，并保存到数据库。

    **请求参数**:
    - stock_code: 股票代码（必填）
    - calculation_date: 计算日期（可选，默认今日）

    **返回**:
    - 包含短期/中期/长期信号值和交易建议的响应

    **示例**:
    ```json
    {
        "stock_code": "600519",
        "calculation_date": "2025-12-22"
    }
    ```
    """
    try:
        api_logger.info(f"开始计算信号: {request.stock_code}")

        signal_service = SignalService(db)

        # 计算并保存信号
        signal = signal_service.calculate_and_save_signal(
            stock_code=request.stock_code,
            calculation_date=request.calculation_date
        )

        # 构造响应
        response = SignalCalculationResponse(
            stock_code=signal.stock_code,
            signal_date=signal.signal_date,
            short_signal=signal.short_signal,
            mid_signal=signal.mid_signal,
            long_signal=signal.long_signal,
            combined_signal=signal.combined_signal,
            recommendation=signal.get_recommendation_enum().value
        )

        api_logger.info(
            f"信号计算成功: {request.stock_code}, "
            f"综合信号={signal.combined_signal:.2f}"
        )

        return response

    except DataNotFoundError as e:
        api_logger.error(f"数据不足: {e}")
        raise HTTPException(status_code=404, detail=str(e))

    except APICallError as e:
        api_logger.error(f"API调用失败: {e}")
        raise HTTPException(status_code=503, detail=str(e))

    except Exception as e:
        api_logger.error(f"信号计算失败: {e}")
        raise HTTPException(status_code=500, detail=f"信号计算失败: {str(e)}")


@router.get("/{stock_code}/latest", response_model=SignalCalculationResponse)
async def get_latest_signal(
    stock_code: str,
    db: Session = Depends(get_db)
):
    """
    获取股票最新的信号

    查询数据库中指定股票的最新信号记录。

    **路径参数**:
    - stock_code: 股票代码

    **返回**:
    - 最新的信号数据

    **示例**:
    - GET /api/v1/signals/600519/latest
    """
    try:
        from ...models.signal import Signal

        # 查询最新信号
        latest_signal = db.query(Signal).filter(
            Signal.stock_code == stock_code
        ).order_by(Signal.signal_date.desc()).first()

        if not latest_signal:
            raise HTTPException(
                status_code=404,
                detail=f"未找到股票 {stock_code} 的信号记录"
            )

        # 构造响应
        response = SignalCalculationResponse(
            stock_code=latest_signal.stock_code,
            signal_date=latest_signal.signal_date,
            short_signal=latest_signal.short_signal,
            mid_signal=latest_signal.mid_signal,
            long_signal=latest_signal.long_signal,
            combined_signal=latest_signal.combined_signal,
            recommendation=latest_signal.get_recommendation_enum().value
        )

        api_logger.info(f"查询最新信号: {stock_code}")
        return response

    except HTTPException:
        raise

    except Exception as e:
        api_logger.error(f"查询信号失败: {e}")
        raise HTTPException(status_code=500, detail=f"查询信号失败: {str(e)}")


@router.post("/batch-calculate")
async def batch_calculate_signals(
    stock_codes: list[str],
    calculation_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    """
    批量计算股票信号

    为多个股票批量计算交易信号。

    **请求体**:
    ```json
    {
        "stock_codes": ["600519", "000858", "000651"],
        "calculation_date": "2025-12-22"
    }
    ```

    **返回**:
    - 计算结果汇总（成功数、失败数、详细列表）
    """
    try:
        api_logger.info(f"开始批量计算信号: {len(stock_codes)}只股票")

        signal_service = SignalService(db)
        results = {
            "success": [],
            "failed": [],
            "total": len(stock_codes)
        }

        for stock_code in stock_codes:
            try:
                signal = signal_service.calculate_and_save_signal(
                    stock_code=stock_code,
                    calculation_date=calculation_date
                )
                results["success"].append({
                    "stock_code": stock_code,
                    "combined_signal": signal.combined_signal,
                    "recommendation": signal.get_recommendation_enum().value
                })
            except Exception as e:
                results["failed"].append({
                    "stock_code": stock_code,
                    "error": str(e)
                })
                api_logger.error(f"计算{stock_code}信号失败: {e}")

        api_logger.info(
            f"批量计算完成: 成功={len(results['success'])}, "
            f"失败={len(results['failed'])}"
        )

        return results

    except Exception as e:
        api_logger.error(f"批量计算失败: {e}")
        raise HTTPException(status_code=500, detail=f"批量计算失败: {str(e)}")
