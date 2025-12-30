"""
配置管理模块
使用 Pydantic Settings 加载环境变量
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    """应用配置类"""

    # Tushare API Token
    tushare_token: str = ""

    # 数据库配置
    database_url: str = "mysql+pymysql://qtrade_user:qtrade123@localhost:3306/qtrade"

    # Redis配置
    redis_url: str = "redis://localhost:6379/0"

    # 数据源优先级 (tushare 或 akshare)
    data_source: str = "tushare"

    # VIX阈值
    vix_threshold: float = 30.0

    # 数据起始日期
    data_start_date: str = "2018-01-01"

    # 应用设置
    debug: bool = False
    log_level: str = "INFO"

    # API设置
    api_title: str = "QTrade API"
    api_version: str = "1.0.0"
    api_prefix: str = "/api/v1"

    # CORS设置
    cors_origins: list[str] = ["http://localhost:8501", "http://127.0.0.1:8501"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


# 全局配置实例
settings = Settings()
