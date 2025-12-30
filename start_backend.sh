#!/bin/bash
# QTrade后端启动脚本

echo "🚀 启动 QTrade 后端服务..."

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 python3"
    exit 1
fi

# 检查端口8000是否被占用
PORT=8000
if lsof -ti:$PORT > /dev/null 2>&1; then
    echo "⚠️  端口 $PORT 已被占用"
    PID=$(lsof -ti:$PORT)
    echo "📌 进程ID: $PID"

    read -p "是否停止旧进程并重启? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "🛑 停止旧进程..."
        kill -9 $PID
        sleep 1
        echo "✅ 旧进程已停止"
    else
        echo "❌ 取消启动"
        exit 1
    fi
fi

# 进入backend目录
cd "$(dirname "$0")/backend" || exit 1

# 检查依赖
echo "📦 检查依赖..."
if [ ! -d "venv" ]; then
    echo "💡 提示: 建议创建虚拟环境"
    echo "   python3 -m venv venv"
    echo "   source venv/bin/activate"
fi

# 安装依赖(静默模式,仅首次或更新时)
pip3 install -q -r requirements.txt 2>&1 | grep -v "Requirement already satisfied" || true

# 启动FastAPI
echo ""
echo "✅ 启动 FastAPI 服务"
echo "📍 API地址: http://localhost:$PORT"
echo "📖 API文档: http://localhost:$PORT/docs"
echo "📊 健康检查: http://localhost:$PORT/health"
echo ""
echo "按 Ctrl+C 停止服务"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port $PORT
