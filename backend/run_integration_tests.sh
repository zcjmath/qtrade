#!/bin/bash
# 运行集成测试脚本

echo "🧪 运行QTrade集成测试..."
echo ""

# 激活虚拟环境
source venv/bin/activate

# 运行集成测试
echo "📋 运行API集成测试..."
python -m pytest tests/integration/ -v --tb=short --color=yes

# 检查测试结果
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ 所有集成测试通过！"
    exit 0
else
    echo ""
    echo "❌ 部分集成测试失败，请检查错误信息"
    exit 1
fi
