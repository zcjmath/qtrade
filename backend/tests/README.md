# QTrade 后端测试文档

## 测试结构

```
tests/
├── conftest.py          # pytest配置和fixtures
├── unit/                # 单元测试
│   ├── test_models.py   # 数据模型测试
│   ├── test_services.py # 业务服务测试
│   └── test_api.py      # API端点测试
└── integration/         # 集成测试 (待实现)
```

## 运行测试

### 运行所有测试

```bash
cd backend
python3 -m pytest
```

### 运行单元测试

```bash
python3 -m pytest tests/unit/
```

### 运行特定测试文件

```bash
python3 -m pytest tests/unit/test_models.py
```

### 运行特定测试函数

```bash
python3 -m pytest tests/unit/test_models.py::TestStockModel::test_create_stock
```

### 显示详细输出

```bash
python3 -m pytest -v
```

### 显示测试覆盖率

```bash
python3 -m pytest --cov=app --cov-report=html
```

## 测试内容

### 1. 数据模型测试 (`test_models.py`)

- ✅ Stock模型创建和查询
- ✅ Signal模型和建议映射
- ✅ DailyData模型
- ✅ News模型和情绪映射

### 2. 业务服务测试 (`test_services.py`)

- ✅ 新闻情绪分析 (利好/利空/中性)
- ✅ 综合信号计算
- ✅ 交易建议生成

### 3. API端点测试 (`test_api.py`)

- ✅ 健康检查
- ✅ 股票列表API
- ✅ VIX API
- ✅ 信号计算API

## Fixtures说明

- `db_session`: 测试数据库会话 (使用SQLite内存数据库)
- `client`: FastAPI测试客户端
- `sample_stock_data`: 示例股票数据
- `sample_signal_data`: 示例信号数据

## 注意事项

1. 测试使用SQLite内存数据库,不会影响生产数据库
2. 每个测试函数使用独立的数据库会话
3. 测试完成后自动清理数据
4. API测试通过TestClient模拟HTTP请求

## 持续集成

测试可以集成到CI/CD流程:

```yaml
# .github/workflows/test.yml
- name: Run tests
  run: |
    cd backend
    python3 -m pytest --cov=app
```
