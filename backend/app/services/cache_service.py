"""
Redis缓存服务
提供缓存数据的set、get、delete方法，支持TTL设置
"""
import json
from typing import Optional, Any
from ..core.redis_client import get_redis_client
from ..core.logging_config import data_logger


class CacheService:
    """Redis缓存服务类"""

    def __init__(self):
        self.redis_client = get_redis_client()

    def set_cache(
        self,
        key: str,
        value: Any,
        ttl: int = 86400  # 默认TTL=24小时
    ) -> bool:
        """
        设置缓存数据

        Args:
            key: 缓存键
            value: 缓存值（将被JSON序列化）
            ttl: 过期时间（秒），默认24小时

        Returns:
            bool: 设置成功返回True，失败返回False
        """
        if not self.redis_client:
            data_logger.warning("Redis客户端不可用，跳过缓存设置")
            return False

        try:
            # 将值序列化为JSON
            serialized_value = json.dumps(value, ensure_ascii=False)

            # 设置缓存并指定TTL
            self.redis_client.setex(
                name=key,
                time=ttl,
                value=serialized_value
            )
            data_logger.debug(f"缓存设置成功: {key} (TTL={ttl}秒)")
            return True

        except Exception as e:
            data_logger.error(f"缓存设置失败: {key} - {e}")
            return False

    def get_cache(self, key: str) -> Optional[Any]:
        """
        获取缓存数据

        Args:
            key: 缓存键

        Returns:
            Any: 缓存值（已反序列化），不存在或失败返回None
        """
        if not self.redis_client:
            data_logger.warning("Redis客户端不可用，跳过缓存读取")
            return None

        try:
            # 获取缓存值
            cached_value = self.redis_client.get(key)

            if cached_value is None:
                data_logger.debug(f"缓存未命中: {key}")
                return None

            # 反序列化JSON
            deserialized_value = json.loads(cached_value)
            data_logger.debug(f"缓存命中: {key}")
            return deserialized_value

        except json.JSONDecodeError as e:
            data_logger.error(f"缓存反序列化失败: {key} - {e}")
            return None
        except Exception as e:
            data_logger.error(f"缓存读取失败: {key} - {e}")
            return None

    def delete_cache(self, key: str) -> bool:
        """
        删除缓存数据

        Args:
            key: 缓存键

        Returns:
            bool: 删除成功返回True，失败返回False
        """
        if not self.redis_client:
            data_logger.warning("Redis客户端不可用，跳过缓存删除")
            return False

        try:
            # 删除缓存
            result = self.redis_client.delete(key)
            data_logger.debug(f"缓存删除: {key} (结果={result})")
            return result > 0

        except Exception as e:
            data_logger.error(f"缓存删除失败: {key} - {e}")
            return False

    def clear_pattern(self, pattern: str) -> int:
        """
        按模式删除缓存（如清除所有vix_*缓存）

        Args:
            pattern: 缓存键模式（支持*通配符）

        Returns:
            int: 删除的缓存数量
        """
        if not self.redis_client:
            data_logger.warning("Redis客户端不可用，跳过模式清除")
            return 0

        try:
            # 查找匹配的键
            keys = self.redis_client.keys(pattern)

            if not keys:
                data_logger.debug(f"未找到匹配模式的缓存: {pattern}")
                return 0

            # 批量删除
            count = self.redis_client.delete(*keys)
            data_logger.info(f"模式清除缓存: {pattern} (删除{count}条)")
            return count

        except Exception as e:
            data_logger.error(f"模式清除失败: {pattern} - {e}")
            return 0


# 全局缓存服务实例
cache_service = CacheService()

__all__ = ["CacheService", "cache_service"]
