# 集成测试说明

## 概述

本目录包含QTrade API的集成测试，用于验证各个API端点在实际环境中的功能和稳定性。

## 测试覆盖

### test_stock_api_integration.py

#### 1. TestStockDetailAPIIntegration
测试股票详情API (`/api/v1/stocks/{stock_code}`) 的完整功能：

- ✅ `test_get_stock_detail_not_found` - 获取不存在的股票，验证404错误
- ✅ `test_get_stock_detail_basic` - 获取基本股票信息
- ✅ `test_get_stock_detail_with_kline` - 包含K线数据的股票详情
- ✅ `test_get_stock_detail_with_news` - 包含新闻数据的股票详情
- ✅ `test_get_stock_detail_with_complete_data` - 完整数据测试（股票+K线+新闻）

#### 2. TestStockListAPIIntegration
测试股票列表API (`/api/v1/stocks`) 的功能：

- ✅ `test_get_stocks_empty_database` - 空数据库时的列表返回
- ✅ `test_get_stocks_with_signals` - 带交易信号的股票列表
- ✅ `test_get_stocks_with_filters` - 筛选功能测试
- ✅ `test_get_stocks_sorting` - 排序功能测试

#### 3. TestAPIErrorHandling
测试API的错误处理和健壮性：

- ✅ `test_stock_detail_handles_missing_imports` - 处理缺失依赖
- ✅ `test_invalid_stock_code_format` - 处理无效股票代码
- ✅ `test_api_robustness_without_external_data` - 无外部数据源时的健壮性

## 运行测试

### 运行所有集成测试
```bash
cd backend
source venv/bin/activate
python -m pytest tests/integration/ -v
```

### 运行特定测试类
```bash
python -m pytest tests/integration/test_stock_api_integration.py::TestStockDetailAPIIntegration -v
```

### 运行特定测试
```bash
python -m pytest tests/integration/test_stock_api_integration.py::TestStockDetailAPIIntegration::test_get_stock_detail_basic -v
```

### 使用测试脚本
```bash
./run_integration_tests.sh
```

## 测试原理

### 测试数据库
- 使用SQLite内存数据库（`test.db`）
- 每个测试函数使用独立的数据库会话
- 测试后自动清理数据

### Fixture使用
- `client`: FastAPI测试客户端
- `db_session`: 数据库会话
- 来自 `tests/conftest.py`

### 测试隔离
每个测试方法：
1. 创建新的数据库Schema
2. 添加测试数据
3. 执行API调用
4. 验证结果
5. 清理数据库

## 预防的问题类型

这些集成测试能够捕获：

### 1. 导入错误
```python
# ❌ 错误示例
from ..models.stock_price import StockPrice  # 模型不存在

# ✅ 集成测试会捕获
ImportError: cannot import name 'StockPrice'
```

### 2. 依赖注入错误
```python
# ❌ 错误示例
def endpoint(db: Session = Depends(get_db)):  # get_db未定义
    pass

# ✅ 集成测试会捕获
NameError: name 'get_db' is not defined
```

### 3. 配置引用错误
```python
# ❌ 错误示例
pro = ts.pro_api(self.config.tushare_token)  # self.config不存在

# ✅ 集成测试会捕获
AttributeError: 'DataService' object has no attribute 'config'
```

### 4. API路由错误
```python
# ❌ 错误示例
@router.get("/stocks/{stock_cod}")  # 拼写错误

# ✅ 集成测试会捕获
404 Not Found
```

### 5. 数据库Schema问题
```python
# ❌ 错误示例
daily = DailyData(
    stock_code="600519",
    trade_date=date.today()
    # 缺少必填字段 close_price
)

# ✅ 集成测试会捕获
IntegrityError: NOT NULL constraint failed
```

## 添加新测试

当添加新的API端点时：

1. 在此目录创建或更新测试文件
2. 遵循现有的测试结构
3. 至少包含：
   - 成功场景测试
   - 边界条件测试
   - 错误处理测试
4. 运行测试确保通过
5. 更新此README

## 示例

```python
class TestNewAPIIntegration:
    """测试新API端点"""

    def test_success_case(self, client, db_session):
        """测试正常情况"""
        # 准备测试数据
        test_data = Stock(stock_code="000001", stock_name="平安银行")
        db_session.add(test_data)
        db_session.commit()

        # 调用API
        response = client.get("/api/v1/new-endpoint/000001")

        # 验证结果
        assert response.status_code == 200
        data = response.json()
        assert data["stock_code"] == "000001"

    def test_not_found(self, client):
        """测试资源不存在"""
        response = client.get("/api/v1/new-endpoint/999999")
        assert response.status_code == 404

    def test_error_handling(self, client):
        """测试错误处理"""
        response = client.get("/api/v1/new-endpoint/INVALID")
        assert response.status_code in [400, 404]
```

## 持续改进

集成测试应该：
- ✅ 在每次代码提交前运行
- ✅ 在PR合并前通过
- ✅ 覆盖所有关键API端点
- ✅ 定期更新以匹配新功能
- ✅ 保持快速执行（< 1分钟）

## 故障排查

### 测试失败常见原因

1. **数据库Schema不匹配**
   - 解决：运行 `alembic upgrade head`

2. **缺少测试依赖**
   - 解决：`pip install -r requirements.txt`

3. **端口占用**
   - 解决：关闭占用8000端口的进程

4. **环境变量缺失**
   - 解决：确保 `.env` 文件存在且配置正确

## 联系

如有问题或建议，请提交Issue或PR。
