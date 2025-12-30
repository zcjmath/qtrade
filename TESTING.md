# QTrade测试文档

## 概览

本项目为Phase 8(回测与数据初始化)实现了全面的单元测试覆盖,确保代码质量和功能正确性。

## 测试统计

- **总测试用例数**: 63个
- **测试文件数**: 4个
- **覆盖模块**:
  - 回测服务 (BacktestService)
  - 定时任务调度器 (DataUpdateScheduler)
  - 回测API端点 (/api/v1/backtest)
  - 数据初始化脚本 (init_stock_data.py)

## 测试文件说明

### 1. test_backtest_service.py (18个测试用例)

测试回测服务的核心功能:

**基础功能测试**:
- ✅ 服务初始化
- ✅ 空股票列表处理
- ✅ 无信号数据处理
- ✅ 单只股票回测逻辑

**指标计算测试**:
- ✅ 空交易列表的指标计算
- ✅ 有交易数据的指标计算
- ✅ 全部盈利交易场景
- ✅ 全部亏损交易场景
- ✅ 夏普比率计算
- ✅ 最大回撤计算

**参数化测试**:
- ✅ 不同持仓周期 (1, 5, 10, 20天)
- ✅ 不同信号阈值 (0.3, 0.5, 0.7, 0.9)

**交易明细测试**:
- ✅ 获取回测交易明细功能

### 2. test_scheduler.py (16个测试用例)

测试定时任务调度器:

**初始化与配置**:
- ✅ 调度器初始化
- ✅ 任务配置验证 (4个定时任务)

**任务执行测试**:
- ✅ 更新股票价格任务
- ✅ 更新基本面数据任务
- ✅ 计算信号任务
- ✅ 更新VIX数据任务

**异常处理测试**:
- ✅ 价格更新遇到错误
- ✅ 成功和失败混合场景
- ✅ 部分失败场景

**生命周期管理**:
- ✅ 启动调度器
- ✅ 关闭调度器
- ✅ 关闭时遇到错误
- ✅ 立即运行任务
- ✅ 运行不存在的任务

**数据验证**:
- ✅ 跟踪股票列表验证

### 3. test_backtest_api.py (15个测试用例)

测试回测API端点:

**成功场景**:
- ✅ 成功运行回测
- ✅ 无交易结果的回测
- ✅ 获取交易明细成功
- ✅ 使用默认参数值
- ✅ 多只股票回测

**参数验证**:
- ✅ 无效的日期格式
- ✅ 空股票代码列表
- ✅ 无效的信号阈值
- ✅ 无效的持仓天数
- ✅ 缺少必需字段

**异常处理**:
- ✅ 服务层异常处理

**参数化测试**:
- ✅ 不同初始资金 (50000, 100000, 500000)
- ✅ 带限制的交易明细获取

### 4. test_init_stock_data.py (14个测试用例)

测试数据初始化脚本:

**股票列表验证**:
- ✅ 股票列表已定义
- ✅ 股票代码格式验证
- ✅ 无重复股票代码

**价格初始化**:
- ✅ 成功初始化股票价格
- ✅ 部分失败场景
- ✅ 遇到异常处理

**基本面初始化**:
- ✅ 成功初始化基本面数据
- ✅ 部分失败场景

**信号计算**:
- ✅ 成功计算信号
- ✅ 部分失败场景
- ✅ 遇到异常处理

**边界条件**:
- ✅ 空股票列表处理
- ✅ 日期范围格式化
- ✅ datetime参数验证

## 运行测试

### 前提条件

```bash
# 安装测试依赖
pip install pytest pytest-mock pytest-cov
```

### 运行所有测试

```bash
# 方式1: 使用测试脚本
./run_tests.sh all

# 方式2: 直接使用pytest
pytest backend/tests/ -v
```

### 运行特定测试

```bash
# 只运行回测服务测试
./run_tests.sh backtest

# 只运行调度器测试
./run_tests.sh scheduler

# 只运行API测试
./run_tests.sh api

# 只运行数据初始化测试
./run_tests.sh init

# 运行Phase 8所有测试
./run_tests.sh phase8
```

### 生成覆盖率报告

```bash
# 运行测试并生成覆盖率报告
./run_tests.sh coverage

# 查看HTML报告
open htmlcov/index.html
```

## 测试工具和技术

### 使用的工具
- **pytest**: Python测试框架
- **pytest-mock**: Mock和Patch功能
- **pytest-cov**: 代码覆盖率统计
- **unittest.mock**: Python标准库Mock

### 测试技术
- **单元测试**: 隔离测试每个函数/方法
- **Mock对象**: 模拟数据库、外部API等依赖
- **参数化测试**: 使用不同参数测试同一功能
- **异常测试**: 验证错误处理逻辑
- **边界条件测试**: 测试极端输入情况

## 测试覆盖范围

### BacktestService覆盖
- ✅ 核心回测逻辑 (run_backtest)
- ✅ 单股票回测 (_backtest_single_stock)
- ✅ 指标计算 (_calculate_metrics)
- ✅ 交易明细获取 (get_backtest_trades)

### DataUpdateScheduler覆盖
- ✅ 初始化和配置 (__init__, _configure_jobs)
- ✅ 价格更新任务 (update_stock_prices)
- ✅ 基本面更新任务 (update_fundamentals)
- ✅ 信号计算任务 (calculate_signals)
- ✅ VIX更新任务 (update_vix)
- ✅ 生命周期管理 (start, shutdown, run_job_now)

### API端点覆盖
- ✅ POST /api/v1/backtest
- ✅ POST /api/v1/backtest/trades
- ✅ 请求验证
- ✅ 错误响应

### 数据初始化覆盖
- ✅ 价格数据初始化 (init_stock_prices)
- ✅ 基本面数据初始化 (init_stock_fundamentals)
- ✅ 信号计算 (calculate_signals)
- ✅ 股票列表验证

## 测试最佳实践

### 1. 隔离性
每个测试用例独立运行,使用Mock隔离外部依赖:
```python
@patch('backend.app.api.v1.backtest.BacktestService')
def test_run_backtest_success(mock_service_class, client):
    mock_service = Mock()
    mock_service_class.return_value = mock_service
    # 测试逻辑...
```

### 2. 可重复性
测试使用固定的测试数据,结果可重复:
```python
@pytest.fixture
def sample_trades():
    return [
        {"stock_code": "000001.SZ", "return_pct": 0.05, ...},
        # 更多测试数据...
    ]
```

### 3. 全面性
覆盖成功路径、失败路径和边界条件:
```python
def test_calculate_metrics_all_winning_trades(...)  # 全胜
def test_calculate_metrics_all_losing_trades(...)   # 全亏
def test_calculate_metrics_empty_trades(...)        # 边界
```

### 4. 可读性
清晰的测试名称和充分的注释:
```python
def test_run_backtest_no_trades(self, backtest_service, mock_db):
    """测试无符合条件的信号"""
    # Given: 配置返回空信号
    # When: 执行回测
    # Then: 返回0交易结果
```

## 持续改进

### 待添加的测试
- [ ] 集成测试 (需要真实数据库)
- [ ] 性能测试 (大量股票回测)
- [ ] 端到端测试 (前后端集成)

### 覆盖率目标
- 当前: Phase 8核心功能100%覆盖
- 目标: 全项目80%+代码覆盖率

## 相关文档

- [pytest.ini](./pytest.ini) - pytest配置文件
- [run_tests.sh](./run_tests.sh) - 测试运行脚本
- [tasks.md](./specs/001-ai-quant-trading/tasks.md) - 任务清单

## 贡献指南

添加新功能时,请确保:
1. 为新功能编写单元测试
2. 测试覆盖成功和失败场景
3. 运行所有测试确保无回归
4. 更新此文档记录新测试

---

**最后更新**: 2025-12-24
**测试版本**: Phase 8 MVP
