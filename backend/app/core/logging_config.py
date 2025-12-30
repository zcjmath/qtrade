"""
日志配置模块
配置日志格式、输出处理器和多个Logger实例
"""
import logging
from logging.handlers import RotatingFileHandler
import os


# 日志格式配置
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# 日志文件路径
LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "qtrade.log")

# 确保日志目录存在
os.makedirs(LOG_DIR, exist_ok=True)

# 配置RotatingFileHandler
file_handler = RotatingFileHandler(
    filename=LOG_FILE,
    maxBytes=100 * 1024 * 1024,  # 100MB
    backupCount=30,  # 保留最近30个备份
    encoding="utf-8"
)
file_handler.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))

# 配置控制台处理器 (可选，用于开发调试)
console_handler = logging.Formatter(
    fmt=LOG_FORMAT,
    datefmt=DATE_FORMAT
)


def get_logger(name: str, level: str = "INFO") -> logging.Logger:
    """
    获取配置好的Logger实例

    Args:
        name: Logger名称
        level: 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)

    Returns:
        logging.Logger: 配置好的Logger实例
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))

    # 避免重复添加handler
    if not logger.handlers:
        logger.addHandler(file_handler)

    return logger


# 预定义三个Logger实例
app_logger = get_logger("qtrade.app")  # 应用日志
data_logger = get_logger("qtrade.data")  # 数据更新日志
api_logger = get_logger("qtrade.api")  # API调用日志


# 导出常用logger
__all__ = ["app_logger", "data_logger", "api_logger", "get_logger"]
