#!/bin/bash
# QTrade前端启动脚本

echo "🎨 启动 QTrade 前端看板..."

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 python3"
    exit 1
fi

# 进入frontend目录
cd "$(dirname "$0")/frontend" || exit 1

# 检查依赖
echo "📦 检查依赖..."
pip3 install -q -r requirements.txt

# 启动Streamlit
echo "✅ 启动 Streamlit 看板 (http://localhost:8501)"
echo ""
python3 -m streamlit run app.py
