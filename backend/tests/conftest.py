"""
pytest配置文件
定义测试fixture和配置
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.database import Base
from app.main import app
from app.dependencies import get_db


# 测试数据库URL (使用内存数据库)
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """
    创建测试数据库会话
    每个测试函数使用独立的数据库会话
    """
    # 创建所有表
    Base.metadata.create_all(bind=engine)

    # 创建会话
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        # 清理所有表
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """
    创建测试客户端
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def sample_stock_data():
    """示例股票数据"""
    return {
        "stock_code": "600519",
        "stock_name": "贵州茅台",
        "industry": "白酒"
    }


@pytest.fixture
def sample_signal_data():
    """示例信号数据"""
    return {
        "stock_code": "600519",
        "short_signal": 0.75,
        "mid_signal": 0.65,
        "long_signal": 0.80,
        "combined_signal": 0.73,
        "recommendation": 1  # 买入
    }
