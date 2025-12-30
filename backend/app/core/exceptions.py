"""
自定义异常模块
定义系统使用的各类异常
"""


class QTradeException(Exception):
    """QTrade系统基础异常类"""
    pass


class DataNotFoundError(QTradeException):
    """数据未找到异常"""
    def __init__(self, message: str = "请求的数据未找到"):
        self.message = message
        super().__init__(self.message)


class APICallError(QTradeException):
    """API调用失败异常"""
    def __init__(self, message: str = "外部API调用失败", source: str = ""):
        self.message = message
        self.source = source
        super().__init__(f"{self.message} (来源: {self.source})")


class DatabaseError(QTradeException):
    """数据库操作异常"""
    def __init__(self, message: str = "数据库操作失败"):
        self.message = message
        super().__init__(self.message)


class ValidationError(QTradeException):
    """数据验证异常"""
    def __init__(self, message: str = "数据验证失败"):
        self.message = message
        super().__init__(self.message)


class CalculationError(QTradeException):
    """信号计算异常"""
    def __init__(self, message: str = "信号计算失败"):
        self.message = message
        super().__init__(self.message)
