# QTrade 测试文档

本文档说明如何运行和编写测试，确保API接口的稳定性。

## 测试结构

```
tests/
├── unit/                    # 单元测试
│   ├── test_models.py       # 模型测试
│   ├── test_services.py     # 服务层测试
│   └── test_api.py          # API端点基础测试
├── integration/             # 集成测试
│   └── test_stock_api_integration.py  # 股票API集成测试
├── conftest.py              # pytest配置和fixture
└── test_*.py                # 其他测试文件
```

## 快速开始

### 运行所有测试

```bash
cd backend
source venv/bin/activate
python -m pytest
```

### 运行集成测试

```bash
# 使用脚本
./run_integration_tests.sh

# 或直接使用pytest
python -m pytest tests/integration/ -v
```

### 运行特定测试

```bash
# 运行特定文件
python -m pytest tests/integration/test_stock_api_integration.py

# 运行特定测试类
python -m pytest tests/integration/test_stock_api_integration.py::TestStockDetailAPIIntegration

# 运行特定测试方法
python -m pytest tests/integration/test_stock_api_integration.py::TestStockDetailAPIIntegration::test_get_stock_detail_basic
```

## 集成测试覆盖

### 股票详情API (`/api/v1/stocks/{stock_code}`)

✅ **测试场景**:
- 获取不存在的股票（404错误）
- 获取仅有基本信息的股票
- 获取包含K线数据的股票
- 获取包含新闻数据的股票
- 获取完整数据的股票（基本信息+K线+新闻+指标）

✅ **验证内容**:
- 响应状态码正确
- 返回数据结构完整
- K线数据格式正确
- 新闻数据格式正确
- 技术指标计算正常

### 股票列表API (`/api/v1/stocks`)

✅ **测试场景**:
- 空数据库时获取列表
- 获取带信号的股票列表
- 应用筛选条件（信号范围、行业）
- 排序功能（升序/降序）

✅ **验证内容**:
- VIX值正确返回
- 筛选条件生效
- 排序逻辑正确
- 分页限制有效

### 错误处理

✅ **测试场景**:
- 处理缺失的外部依赖（tushare/akshare）
- 处理无效的股票代码格式
- 在没有外部数据时的API健壮性

✅ **验证内容**:
- 不返回500错误
- 优雅降级处理
- 返回合理的错误信息

## 测试最佳实践

### 1. 使用Fixture管理测试数据

```python
def test_get_stock_detail(self, client, db_session):
    # 使用db_session添加测试数据
    stock = Stock(stock_code="600519", stock_name="贵州茅台")
    db_session.add(stock)
    db_session.commit()

    # 测试API
    response = client.get("/api/v1/stocks/600519")
    assert response.status_code == 200
```

### 2. 测试数据隔离

每个测试函数使用独立的数据库会话，测试结束后自动清理：

```python
@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
```

### 3. 验证API响应

```python
# 验证状态码
assert response.status_code == 200

# 验证响应结构
data = response.json()
assert "stock_code" in data
assert "kline_data" in data

# 验证业务逻辑
assert len(data["kline_data"]) == 10
```

### 4. 测试边界情况

```python
# 测试空数据
def test_empty_list(self, client):
    response = client.get("/api/v1/stocks")
    assert response.status_code == 200
    assert data["stocks"] == []

# 测试不存在的资源
def test_not_found(self, client):
    response = client.get("/api/v1/stocks/999999")
    assert response.status_code == 404
```

## 集成测试的价值

集成测试能够及早发现以下问题：

1. **导入错误** - 例如本次修复的 `config` 引用问题
2. **依赖注入错误** - 例如 `get_db` 函数缺失
3. **模型导入错误** - 例如 `StockPrice` vs `DailyData`
4. **API端点配置错误** - 路由、中间件配置问题
5. **数据库Schema问题** - 字段类型、约束错误

## 持续集成

建议在以下场景运行测试：

- ✅ 提交代码前
- ✅ 合并PR前
- ✅ 部署到生产环境前
- ✅ 修改核心API后

## 测试覆盖率

查看测试覆盖率：

```bash
python -m pytest --cov=app --cov-report=html tests/integration/
```

覆盖率报告将生成在 `htmlcov/index.html`

## 故障排查

### 测试失败时的处理步骤

1. **查看详细错误信息**
   ```bash
   python -m pytest tests/integration/ -v --tb=long
   ```

2. **运行单个失败的测试**
   ```bash
   python -m pytest tests/integration/test_stock_api_integration.py::test_name -vv
   ```

3. **检查测试数据库**
   - 确保SQLite测试数据库可写
   - 检查数据库Schema是否最新

4. **检查依赖**
   ```bash
   pip install -r requirements.txt
   ```

## 添加新测试

当添加新的API端点时，请遵循以下步骤：

1. 在 `tests/integration/` 中创建或更新测试文件
2. 添加至少3个测试场景：
   - 正常情况
   - 边界情况
   - 错误情况
3. 验证所有新旧测试通过
4. 更新此文档

## 示例：添加新API的集成测试

```python
class TestNewAPIIntegration:
    """测试新API的集成功能"""

    def test_success_case(self, client, db_session):
        """测试正常情况"""
        # 准备数据
        # 调用API
        # 验证结果
        pass

    def test_edge_case(self, client):
        """测试边界情况"""
        pass

    def test_error_handling(self, client):
        """测试错误处理"""
        pass
```

## 参考资源

- [pytest文档](https://docs.pytest.org/)
- [FastAPI测试](https://fastapi.tiangolo.com/tutorial/testing/)
- [SQLAlchemy测试](https://docs.sqlalchemy.org/en/14/orm/session_transaction.html#joining-a-session-into-an-external-transaction-such-as-for-test-suites)
