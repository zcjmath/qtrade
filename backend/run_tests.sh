#!/bin/bash
# QTrade 测试运行脚本

echo "🧪 QTrade 后端测试套件"
echo "======================="
echo ""

# 检查Python3
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 python3"
    exit 1
fi

# 检查pytest
if ! python3 -c "import pytest" 2>/dev/null; then
    echo "📦 安装测试依赖..."
    pip3 install pytest pytest-mock
fi

# 运行测试
echo "🚀 运行测试..."
echo ""

python3 -m pytest -v \
    --tb=short \
    --disable-warnings \
    "$@"

TEST_RESULT=$?

echo ""
if [ $TEST_RESULT -eq 0 ]; then
    echo "✅ 所有测试通过!"
else
    echo "❌ 测试失败,请检查错误信息"
fi

exit $TEST_RESULT
