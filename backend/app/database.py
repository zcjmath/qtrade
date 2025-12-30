"""
数据库连接管理模块
配置SQLAlchemy引擎、会话工厂和Base基类
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .config import settings

# 创建数据库引擎，配置连接池参数
engine = create_engine(
    settings.database_url,
    pool_size=10,  # 连接池大小
    max_overflow=20,  # 最大溢出连接数
    pool_pre_ping=True,  # 启用连接健康检查
    echo=settings.debug,  # 调试模式下打印SQL语句
)

# 创建SessionLocal工厂
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# 创建Base基类，所有模型继承此类
Base = declarative_base()


def get_db_connection():
    """
    获取数据库连接
    用于测试或脚本中直接获取连接
    """
    return engine.connect()


def get_db():
    """
    获取数据库会话的依赖函数
    用于FastAPI路由中的依赖注入

    使用方法:
    @app.get("/endpoint")
    def endpoint(db: Session = Depends(get_db)):
        # 使用 db 进行数据库操作
        pass
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
