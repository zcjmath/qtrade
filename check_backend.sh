#!/bin/bash
# QTrade后端诊断脚本

echo "🔍 QTrade后端诊断工具"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 1. 检查Python版本
echo ""
echo "1️⃣  检查Python环境..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✅ $PYTHON_VERSION"
else
    echo "❌ 未找到python3"
fi

# 2. 检查端口占用
echo ""
echo "2️⃣  检查端口8000状态..."
PORT=8000
PID=$(lsof -ti:$PORT 2>/dev/null)

if [ -z "$PID" ]; then
    echo "✅ 端口 $PORT 空闲"
else
    echo "⚠️  端口 $PORT 被占用"
    echo "   进程ID: $PID"
    ps -p $PID -o pid,command | tail -1
fi

# 3. 检查依赖包
echo ""
echo "3️⃣  检查关键依赖包..."
cd "$(dirname "$0")/backend" || exit 1

PACKAGES=("fastapi" "uvicorn" "sqlalchemy" "pandas" "numpy" "tushare" "akshare" "redis" "apscheduler")

for pkg in "${PACKAGES[@]}"; do
    if python3 -c "import $pkg" 2>/dev/null; then
        VERSION=$(python3 -c "import $pkg; print($pkg.__version__)" 2>/dev/null || echo "unknown")
        echo "✅ $pkg ($VERSION)"
    else
        echo "❌ $pkg (未安装)"
    fi
done

# 4. 检查配置文件
echo ""
echo "4️⃣  检查配置文件..."
if [ -f ".env" ]; then
    echo "✅ .env 文件存在"
else
    echo "⚠️  .env 文件不存在"
    if [ -f ".env.example" ]; then
        echo "   💡 提示: cp .env.example .env"
    fi
fi

# 5. 检查数据库连接(可选)
echo ""
echo "5️⃣  检查API模块..."
if python3 -c "from app.main import app; print('OK')" 2>/dev/null | grep -q "OK"; then
    echo "✅ app.main 可以导入"
else
    echo "❌ app.main 导入失败"
    echo ""
    echo "详细错误:"
    python3 -c "from app.main import app" 2>&1 | head -10
fi

# 6. 测试API健康检查
echo ""
echo "6️⃣  测试API健康检查..."
if [ ! -z "$PID" ]; then
    if curl -s http://localhost:$PORT/health > /dev/null 2>&1; then
        HEALTH=$(curl -s http://localhost:$PORT/health)
        echo "✅ API响应正常: $HEALTH"
    else
        echo "⚠️  API无响应"
    fi
else
    echo "⏭️  跳过 (服务未运行)"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📋 诊断完成"
echo ""

# 提供建议
if [ ! -z "$PID" ]; then
    echo "💡 建议操作:"
    echo "   ./stop_backend.sh    # 停止当前服务"
    echo "   ./restart_backend.sh # 重启服务"
else
    echo "💡 建议操作:"
    echo "   ./start_backend.sh   # 启动服务"
fi
