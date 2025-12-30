# AI驱动A股量化交易系统

基于多策略信号分析的A股量化交易系统，通过短期/中期/长期三维信号生成买入/持有/卖出建议，并提供Streamlit可视化看板。

## 技术栈

### 后端
- **框架**: FastAPI 0.104+
- **数据库**: MySQL 8.0+, Redis 7.0+
- **数据处理**: Pandas 2.1+, NumPy
- **ORM**: SQLAlchemy 2.0+
- **数据源**: Tushare Pro (主), AkShare (备用)

### 前端
- **框架**: Streamlit 1.29+
- **可视化**: Plotly 5.18+, Altair

## 功能特性

### ✅ 已实现 (MVP v1.0)
- ✅ 股票交易信号看板 (买入/持有/卖出建议)
- ✅ 短期技术信号分析 (RSI + 量能 + 新闻情绪)
- ✅ VIX风险警示 (市场波动率监控)
- ✅ 三层容错数据获取 (Tushare → AkShare → 数据库)
- ✅ Redis缓存优化
- ✅ 单元测试覆盖

### ⏳ 待实现
- ⏳ 中期基本面信号分析 (ROE + 营收增速 + 行业景气度)
- ⏳ 长期价值信号分析 (专利 + 研发费用 + ESG评分)
- ⏳ 历史回测功能 (胜率、夏普比率、最大回撤)
- ⏳ 详细分析弹窗 (K线图、新闻、技术指标)

## 安装步骤

### 1. 克隆仓库
```bash
git clone <repository-url>
cd qtrade
```

### 2. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 Tushare Token
```

### 3. 安装依赖

#### 后端依赖
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cd ..
```

#### 前端依赖
```bash
cd frontend
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cd ..
```

### 4. 数据库初始化

#### 启动 MySQL 和 Redis
```bash
# MySQL (确保已安装并运行)
mysql -u root -p < sql/init.sql

# Redis (确保已安装并运行)
redis-server
```

#### 运行数据库迁移
```bash
cd backend
source venv/bin/activate
alembic upgrade head
cd ..
```

### 5. 初始化历史数据
```bash
cd backend
source venv/bin/activate
python scripts/init_data.py
cd ..
```

## 运行命令

### 启动后端 API
```bash
# 方法1: 使用启动脚本（推荐）
./start_backend.sh

# 方法2: 手动启动
cd backend
source venv/bin/activate
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

访问 API 文档: http://localhost:8000/docs

### 启动前端看板
```bash
cd frontend
source venv/bin/activate
streamlit run app.py
```

访问看板: http://localhost:8501

## 测试

### 运行所有测试
```bash
cd backend
source venv/bin/activate
python -m pytest
```

### 运行集成测试
```bash
cd backend
./run_integration_tests.sh
```

查看详细测试文档: [backend/TESTING.md](backend/TESTING.md)

### 启动定时任务 (可选)

#### 方式1: APScheduler (推荐)
```bash
cd backend
source venv/bin/activate
python scripts/scheduler.py
```

#### 方式2: 系统 crontab
```bash
# 编辑 crontab
crontab -e

# 添加以下行 (每日凌晨2点执行)
0 2 * * * cd /path/to/qtrade/backend && /path/to/venv/bin/python scripts/update_data.py >> /path/to/qtrade/logs/cron.log 2>&1
```

## 项目结构

```
qtrade/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # API路由
│   │   ├── core/            # 核心配置
│   │   ├── models/          # 数据模型
│   │   ├── schemas/         # Pydantic Schema
│   │   ├── services/        # 业务逻辑
│   │   ├── config.py        # 配置管理
│   │   ├── database.py      # 数据库连接
│   │   ├── dependencies.py  # 依赖注入
│   │   └── main.py          # FastAPI入口
│   ├── scripts/             # 数据初始化和更新脚本
│   └── requirements.txt
├── frontend/
│   ├── components/          # Streamlit组件
│   ├── services/            # API客户端
│   ├── styles/              # 样式主题
│   ├── app.py               # Streamlit主页面
│   └── requirements.txt
├── data/                    # 数据存储
├── logs/                    # 日志文件
├── sql/                     # SQL初始化脚本
├── .env.example             # 环境变量模板
└── README.md
```

## 开发指南

### 代码格式化
```bash
# 格式化代码
black backend/ frontend/

# 代码检查
flake8 backend/ frontend/
```

### 运行测试
```bash
# 运行所有测试
cd backend
python3 -m pytest

# 运行单元测试
python3 -m pytest tests/unit/

# 显示详细输出
python3 -m pytest -v

# 使用测试脚本
bash run_tests.sh
```

**测试覆盖**:
- ✅ 数据模型测试 (Stock, Signal, DailyData, News)
- ✅ 业务服务测试 (情绪分析, 信号计算, 交易建议)
- ✅ API端点测试 (健康检查, 股票列表, VIX, 信号计算)

### 数据库迁移
```bash
# 创建新迁移
alembic revision --autogenerate -m "description"

# 执行迁移
alembic upgrade head

# 回滚迁移
alembic downgrade -1
```

## 成功标准

- ⏱️ 看板加载时间 < 3秒 (50只股票)
- ⏱️ 详情弹窗加载 < 5秒
- ⏱️ 筛选响应时间 < 10秒
- 📊 策略胜率 > 55%
- 📊 夏普比率 > 1.0
- 📊 最大回撤 < 30%
- ⚠️ VIX > 30 时显示风险警示
- 🔧 容错率 > 95%

## 注意事项

1. **数据源**: 系统主要使用 Tushare Pro (付费版)，需要有效的 Token
2. **备用数据源**: 当 Tushare API 失败时，自动切换至 AkShare
3. **VIX指标**: 使用上证50ETF期权隐含波动率或20日历史波动率作为替代
4. **风险控制**: 系统仅提供信号建议，不涉及实际交易执行
5. **回测验证**: 建议在Phase 8完成回测功能后验证策略有效性

## License

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！
