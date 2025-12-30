#!/bin/bash
# QTrade后端快速重启脚本

echo "🔄 重启 QTrade 后端服务..."

# 停止旧服务
PORT=8000
PID=$(lsof -ti:$PORT)

if [ ! -z "$PID" ]; then
    echo "🛑 停止旧服务 (PID: $PID)..."
    kill -9 $PID
    sleep 1
    echo "✅ 已停止"
fi

# 启动新服务
echo "🚀 启动新服务..."
cd "$(dirname "$0")" || exit 1
./start_backend.sh
