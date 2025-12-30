"""
通用Schema定义
包含ErrorResponse、PaginationParams等通用数据结构
"""
from pydantic import BaseModel, Field
from typing import Optional


class ErrorResponse(BaseModel):
    """错误响应Schema"""
    error: str = Field(..., description="错误类型")
    detail: str = Field(..., description="错误详情")
    code: Optional[int] = Field(None, description="错误代码")

    model_config = {
        "json_schema_extra": {
            "example": {
                "error": "数据未找到",
                "detail": "请求的股票代码不存在",
                "code": 404
            }
        }
    }


class PaginationParams(BaseModel):
    """分页参数Schema"""
    limit: int = Field(50, ge=1, le=200, description="每页数量")
    offset: int = Field(0, ge=0, description="偏移量")

    model_config = {
        "json_schema_extra": {
            "example": {
                "limit": 50,
                "offset": 0
            }
        }
    }
