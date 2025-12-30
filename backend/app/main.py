"""
FastAPI应用入口
注册CORS中间件、异常处理器、路由
"""
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from .config import settings
from .core.logging_config import app_logger
from .core.exceptions import DataNotFoundError, APICallError, DatabaseError, ValidationError


# 应用生命周期管理
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用启动和关闭时的生命周期管理
    """
    # 启动时执行
    app_logger.info("FastAPI应用启动中...")

    # 启动定时任务调度器
    from .scheduler import scheduler
    scheduler.start()

    yield

    # 关闭时执行
    app_logger.info("FastAPI应用关闭中...")
    scheduler.shutdown()


# 创建FastAPI应用实例
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    debug=settings.debug,
    lifespan=lifespan
)

# 配置CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 异常处理器
@app.exception_handler(DataNotFoundError)
async def data_not_found_handler(request: Request, exc: DataNotFoundError):
    """处理数据未找到异常，返回404"""
    app_logger.warning(f"DataNotFoundError: {exc.message} - Path: {request.url.path}")
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"error": "数据未找到", "detail": exc.message}
    )


@app.exception_handler(APICallError)
async def api_call_error_handler(request: Request, exc: APICallError):
    """处理API调用失败异常，返回503"""
    app_logger.error(f"APICallError: {exc.message} - Source: {exc.source}")
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={"error": "外部服务不可用", "detail": exc.message, "source": exc.source}
    )


@app.exception_handler(DatabaseError)
async def database_error_handler(request: Request, exc: DatabaseError):
    """处理数据库异常，返回500"""
    app_logger.error(f"DatabaseError: {exc.message}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "数据库错误", "detail": exc.message}
    )


@app.exception_handler(ValidationError)
async def validation_error_handler(request: Request, exc: ValidationError):
    """处理验证异常，返回400"""
    app_logger.warning(f"ValidationError: {exc.message}")
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"error": "数据验证失败", "detail": exc.message}
    )


# 根路径
@app.get("/")
async def root():
    """API根路径，返回欢迎信息"""
    return {
        "message": "欢迎使用 QTrade API",
        "version": settings.api_version,
        "docs": "/docs"
    }


# 健康检查端点
@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {"status": "healthy", "service": "qtrade-api"}


# 注册路由
from .api.v1 import stocks, vix, signals, news, backtest

app.include_router(stocks.router, prefix=settings.api_prefix, tags=["stocks"])
app.include_router(vix.router, prefix=settings.api_prefix, tags=["vix"])
app.include_router(signals.router, prefix=settings.api_prefix, tags=["signals"])
app.include_router(news.router, prefix=settings.api_prefix, tags=["news"])
app.include_router(backtest.router, prefix=settings.api_prefix, tags=["backtest"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
