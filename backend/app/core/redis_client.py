"""
Redis客户端配置
提供Redis连接池和客户端实例
"""
import redis
from redis.connection import ConnectionPool
from ..config import settings
from ..core.logging_config import app_logger


# 创建Redis连接池
try:
    redis_pool = ConnectionPool.from_url(
        settings.redis_url,
        max_connections=10,
        decode_responses=True,  # 自动解码为字符串
        socket_connect_timeout=5,
        socket_timeout=5
    )

    # 创建Redis客户端实例
    redis_client = redis.Redis(connection_pool=redis_pool)

    # 测试连接
    redis_client.ping()
    app_logger.info("Redis连接成功")

except redis.ConnectionError as e:
    app_logger.error(f"Redis连接失败: {e}")
    redis_client = None
except Exception as e:
    app_logger.error(f"Redis初始化失败: {e}")
    redis_client = None


def get_redis_client():
    """
    获取Redis客户端实例

    Returns:
        redis.Redis: Redis客户端实例，如果连接失败则返回None
    """
    return redis_client


__all__ = ["redis_client", "get_redis_client"]
