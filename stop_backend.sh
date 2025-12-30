#!/bin/bash
# QTrade后端停止脚本

echo "🛑 停止 QTrade 后端服务..."

# 查找并停止端口8000上的进程
PID=$(lsof -ti:8000)

if [ -z "$PID" ]; then
    echo "✅ 端口8000上没有运行的服务"
else
    echo "📌 找到进程: PID=$PID"
    kill -9 $PID
    echo "✅ 已停止后端服务"
fi
