#!/bin/bash

# QTrade单元测试运行脚本

set -e

echo "=================================================="
echo "QTrade单元测试执行"
echo "=================================================="
echo ""

# 检查pytest是否安装
if ! command -v pytest &> /dev/null; then
    echo "❌ pytest未安装,请先安装依赖:"
    echo "   pip install -r backend/requirements.txt"
    exit 1
fi

echo "✓ 环境检查通过"
echo ""

# 设置Python路径
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# 运行测试选项
TEST_SCOPE="${1:-all}"

case "$TEST_SCOPE" in
    "backtest")
        echo "📊 运行回测服务测试..."
        pytest backend/tests/test_backtest_service.py -v
        ;;
    "scheduler")
        echo "⏰ 运行调度器测试..."
        pytest backend/tests/test_scheduler.py -v
        ;;
    "api")
        echo "🌐 运行API测试..."
        pytest backend/tests/test_backtest_api.py -v
        ;;
    "init")
        echo "🚀 运行数据初始化测试..."
        pytest backend/tests/test_init_stock_data.py -v
        ;;
    "phase8")
        echo "🔬 运行Phase 8所有测试..."
        pytest backend/tests/test_backtest_service.py \
               backend/tests/test_scheduler.py \
               backend/tests/test_backtest_api.py \
               backend/tests/test_init_stock_data.py \
               -v
        ;;
    "all")
        echo "🧪 运行所有测试..."
        pytest backend/tests/ -v
        ;;
    "coverage")
        echo "📈 运行测试并生成覆盖率报告..."
        pytest backend/tests/ \
               --cov=backend/app/services/backtest_service \
               --cov=backend/app/scheduler \
               --cov=backend/app/api/v1/backtest \
               --cov=backend/scripts/init_stock_data \
               --cov-report=term-missing \
               --cov-report=html \
               -v
        echo ""
        echo "✓ 覆盖率报告已生成: htmlcov/index.html"
        ;;
    "help")
        echo "使用方法: ./run_tests.sh [scope]"
        echo ""
        echo "可用的scope:"
        echo "  all         - 运行所有测试 (默认)"
        echo "  backtest    - 只运行回测服务测试"
        echo "  scheduler   - 只运行调度器测试"
        echo "  api         - 只运行API测试"
        echo "  init        - 只运行数据初始化测试"
        echo "  phase8      - 运行Phase 8所有测试"
        echo "  coverage    - 运行测试并生成覆盖率报告"
        echo "  help        - 显示此帮助信息"
        exit 0
        ;;
    *)
        echo "❌ 未知的测试范围: $TEST_SCOPE"
        echo "运行 './run_tests.sh help' 查看可用选项"
        exit 1
        ;;
esac

echo ""
echo "=================================================="
echo "✅ 测试完成!"
echo "=================================================="
