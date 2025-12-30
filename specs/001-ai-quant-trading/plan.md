# 实施计划：AI驱动A股量化交易系统

**分支**: `001-ai-quant-trading` | **日期**: 2025-12-19 | **规格**: [spec.md](./spec.md)
**输入**: 功能规格说明来自 `/specs/001-ai-quant-trading/spec.md`

**说明**: 本模板由 `/speckit.plan` 命令填写。详见 `.specify/templates/commands/plan.md` 执行工作流。

## 概要

构建AI驱动的A股量化交易系统,通过短期/中期/长期三维信号分析生成买入/持有/卖出建议,并通过Streamlit可视化看板展示。系统采用Python全栈架构,后端负责数据获取、信号计算、回测验证,前端提供深蓝科技风响应式界面,支持实时筛选、详情查看、风险警示等交互功能。核心技术包括:FastAPI服务层、Pandas数据处理、Tushare/AkShare数据源(主用Tushare付费版)、Plotly图表可视化、MySQL数据库。

## 技术上下文

**语言/版本**: Python 3.11+
**主要依赖**:
- 后端: FastAPI 0.104+, Pandas 2.1+, SQLAlchemy 2.0+, Pydantic 2.5+
- 数据源: Tushare 1.4+ (主数据源,付费版), AkShare 1.12+ (备用数据源)
- 前端: Streamlit 1.29+, Plotly 5.18+, Altair 5.2+ (备用图表库)
- 工具: Black (格式化), Flake8 (代码检查), Mypy (类型检查)

**存储**:
- MySQL 8.0+ (主数据库,持久化存储历史股票数据、基本面数据、信号计算结果)
- Redis 7.0+ (必需,用于缓存热数据:当日信号、VIX值、最近查询的股票详情,TTL=24小时)
- CSV文件 (原始数据备份、导出功能)

**测试**:
- pytest 7.4+ (单元测试、集成测试)
- pytest-mock (Mock外部API调用)
- 注: 本功能规格未明确要求测试,测试为可选项

**目标平台**:
- 开发环境: macOS/Windows/Linux桌面端
- 运行环境: 单用户本地运行,无需服务器部署
- 浏览器: Chrome/Edge/Safari最新版(访问Streamlit界面)

**项目类型**: Web应用 (FastAPI后端 + Streamlit前端)

**性能目标**:
- 看板加载时间: <3秒(50只股票)
- 详情弹窗加载: <5秒(K线图+新闻+指标)
- 筛选响应时间: <10秒(实时过滤)
- 数据更新频率: 每日1次(T+1日开盘前)

**约束条件**:
- API调用限制: Tushare付费版无严格限制(或限制较高),AkShare无限制
- 内存使用: <500MB(缓存6个月历史数据)
- 数据时效性: 禁止使用未来数据(避免前视偏差)
- 单股仓位: ≤5%总资金(风险控制)
- VIX阈值: >30时禁止交易建议

**规模/范围**:
- 监控股票数量: 50-100只A股
- 历史数据跨度: 2018-01-01至今(约7年)
- 新闻数据: 每只股票最近30天新闻(最多显示5条)
- 信号维度: 3个(短期/中期/长期)
- 用户故事: 5个(P1:2个, P2:2个, P3:1个)

## 宪法检查

*门控: 必须在Phase 0研究前通过。Phase 1设计后重新检查。*

### ✅ 原则一：分层架构

**检查项**:
- [ ] 后端是否按照`backend/models/`、`backend/schemas/`、`backend/services/`、`backend/api/v1/`、`backend/core/`分层?
- [ ] 前端是否按照`frontend/pages/`、`frontend/components/`、`frontend/services/`分层?
- [ ] API路由是否仅负责路由和验证,业务逻辑委托给services?
- [ ] 模型是否仅定义数据结构,不包含计算逻辑?
- [ ] 是否存在循环依赖?

**评估**: ✅ 通过。本系统采用标准Web应用结构,严格遵循分层架构。

**设计决策**:
- `backend/models/`: 定义Stock、DailyData、Signal等ORM实体
- `backend/schemas/`: 定义API请求/响应的Pydantic模型(StockResponse、SignalRequest等)
- `backend/services/`: 包含signal_service.py(信号计算)、data_service.py(数据获取)、backtest_service.py(回测)
- `backend/api/v1/`: 路由端点stocks.py、signals.py、news.py
- `backend/core/`: config.py(配置)、exceptions.py(异常)、database.py(数据库连接)
- `frontend/`: Streamlit单页应用,按组件和页面组织

### ✅ 原则二：契约优先的API设计

**检查项**:
- [ ] 是否在`backend/schemas/`中定义了所有API请求/响应模式?
- [ ] 是否使用Pydantic进行数据验证?
- [ ] 是否使用版本化路由(`/api/v1/`)?
- [ ] 错误响应是否标准化?

**评估**: ✅ 通过。所有API端点将使用Pydantic Schema定义契约。

**设计决策**:
- 使用`/api/v1/`版本化路由
- 定义标准错误响应格式:`{"error": str, "detail": str, "code": int}`
- 主要Schema:
  - `StockListResponse`: 股票列表(含信号值)
  - `StockDetailResponse`: 股票详情(K线、新闻、指标)
  - `SignalCalculationRequest`: 信号计算请求
  - `FilterRequest`: 筛选条件(信号范围、行业)

### ✅ 原则三：用户故事独立性

**检查项**:
- [ ] P1故事(看板展示、短期信号)是否可独立实现和测试?
- [ ] P2/P3故事是否可在P1完成后独立添加?
- [ ] 用户故事之间是否存在阻塞性依赖?

**评估**: ✅ 通过。用户故事已按优先级设计为独立功能。

**MVP路径**:
1. **P1 MVP**: 看板展示(US1) + 短期信号计算(US3) = 可交付的最小可用系统
2. **P2增强**: 添加详情弹窗(US2) + 中期信号(US4)
3. **P3完整**: 添加长期信号(US5)

### ✅ 原则四：测试纪律

**检查项**:
- [ ] 功能规格是否明确要求测试?
- [ ] 如果要求测试,是否计划TDD流程?

**评估**: ⚠️ 部分通过。功能规格未明确要求测试,但建议添加回测验证(FR-021/FR-022要求胜率>55%)。

**设计决策**:
- 测试为可选,不强制TDD
- 建议实现回测模块验证策略有效性
- 如需测试,优先实现集成测试(验证信号计算公式准确性)

### ✅ 原则五：配置外部化

**检查项**:
- [ ] 是否使用`.env`文件管理环境变量?
- [ ] 是否通过`backend/app/config.py`加载配置?
- [ ] API密钥是否从环境变量读取?

**评估**: ✅ 通过。所有配置项外部化管理。

**设计决策**:
- 创建`.env.example`模板,包含:
  - `TUSHARE_TOKEN`: Tushare API令牌(必需,付费账号token)
  - `DATABASE_URL`: MySQL数据库连接字符串
  - `VIX_THRESHOLD`: VIX风险阈值(默认30)
  - `DATA_START_DATE`: 数据起始日期(默认2018-01-01)
  - `DATA_SOURCE`: 数据源选择(默认`tushare`,可选`akshare`)
- 使用Pydantic Settings类加载配置
- 密钥绝不提交到git(.gitignore中排除.env)

### ✅ 原则六：文档语言规范

**检查项**:
- [ ] 所有设计文档(plan.md、research.md、data-model.md、quickstart.md)是否使用中文?
- [ ] 代码注释和docstring是否使用中文?

**评估**: ✅ 通过。本计划文档及后续所有文档均使用中文。

**设计决策**:
- 所有.md文档使用中文编写
- Python docstring使用中文(遵循Google风格)
- 代码中的变量名/函数名/类名仍使用英文(符合Python规范)
- 技术术语保留英文但附中文说明(如"RSI(相对强弱指数)")

## 项目结构

### 文档结构 (本功能)

```text
specs/001-ai-quant-trading/
├── spec.md              # 功能规格说明(已完成)
├── plan.md              # 本文件(实施计划)
├── research.md          # Phase 0输出(技术调研)
├── data-model.md        # Phase 1输出(数据模型设计)
├── quickstart.md        # Phase 1输出(快速入门指南)
├── contracts/           # Phase 1输出(API契约)
│   ├── stocks-api.yaml  # 股票数据API
│   ├── signals-api.yaml # 信号计算API
│   └── news-api.yaml    # 新闻数据API
├── checklists/          # 质量检查清单
│   └── requirements.md  # 需求质量检查(已完成)
└── tasks.md             # Phase 2输出(任务列表,由/speckit.tasks生成)
```

### 源代码结构 (仓库根目录)

本项目采用**Web应用结构**(FastAPI后端 + Streamlit前端):

```text
qtrade/
├── backend/                      # 后端服务(FastAPI)
│   ├── app/                      # 应用核心
│   │   ├── __init__.py
│   │   ├── main.py               # FastAPI应用入口
│   │   ├── config.py             # 配置管理(Pydantic Settings)
│   │   ├── dependencies.py       # 依赖注入(数据库会话、服务实例)
│   │   └── database.py           # SQLAlchemy数据库连接
│   ├── models/                   # ORM数据模型
│   │   ├── __init__.py
│   │   ├── stock.py              # Stock模型(股票基础信息)
│   │   ├── daily_data.py         # DailyData模型(日线数据)
│   │   ├── fundamentals.py       # Fundamentals模型(基本面数据)
│   │   ├── news.py               # News模型(新闻数据)
│   │   ├── signal.py             # Signal模型(交易信号)
│   │   ├── northbound_flow.py    # NorthboundFlow模型(北向资金)
│   │   └── industry_index.py     # IndustryIndex模型(行业指数)
│   ├── schemas/                  # Pydantic验证模式
│   │   ├── __init__.py
│   │   ├── stock.py              # StockResponse, StockListRequest
│   │   ├── signal.py             # SignalResponse, FilterRequest
│   │   ├── news.py               # NewsResponse, SentimentScore
│   │   └── common.py             # ErrorResponse, PaginationParams
│   ├── api/                      # API路由
│   │   ├── __init__.py
│   │   ├── deps.py               # 路由依赖(get_db, get_service)
│   │   └── v1/                   # API v1版本
│   │       ├── __init__.py
│   │       ├── stocks.py         # GET /api/v1/stocks (列表+详情)
│   │       ├── signals.py        # GET /api/v1/signals (信号计算)
│   │       ├── news.py           # GET /api/v1/news (新闻获取)
│   │       └── backtest.py       # POST /api/v1/backtest (回测)
│   ├── services/                 # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── data_service.py       # 数据获取服务(AkShare/Tushare)
│   │   ├── signal_service.py     # 信号计算服务(短期/中期/长期)
│   │   ├── news_service.py       # 新闻情绪分析服务
│   │   ├── backtest_service.py   # 回测服务(胜率/夏普/回撤)
│   │   └── cache_service.py      # 缓存管理服务(Redis读写)
│   └── core/                     # 核心功能
│       ├── __init__.py
│       ├── config.py             # 配置类(同app/config.py,避免重复)
│       ├── exceptions.py         # 自定义异常(DataNotFoundError等)
│       ├── logging_config.py     # 日志配置
│       └── vix_calculator.py     # VIX替代指标计算
├── frontend/                     # 前端应用(Streamlit)
│   ├── app.py                    # Streamlit应用入口(streamlit run frontend/app.py)
│   ├── pages/                    # 页面组件(当前仅单页)
│   │   └── dashboard.py          # 看板主页(表格+筛选+弹窗)
│   ├── components/               # 可复用UI组件
│   │   ├── __init__.py
│   │   ├── risk_alert.py         # 风险警示条组件
│   │   ├── filter_bar.py         # 筛选控制栏组件
│   │   ├── stock_table.py        # 股票列表表格组件
│   │   ├── detail_modal.py       # 详情弹窗组件
│   │   ├── chart_tab.py          # K线图Tab
│   │   ├── news_tab.py           # 新闻Tab
│   │   ├── metrics_tab.py        # 指标Tab
│   │   └── backtest_tab.py       # 回测Tab
│   ├── services/                 # 前端API客户端
│   │   ├── __init__.py
│   │   ├── api_client.py         # HTTP客户端(requests/httpx)
│   │   └── data_fetcher.py       # 数据获取封装
│   └── styles/                   # 样式配置
│       ├── __init__.py
│       └── theme.py              # 深蓝科技风主题(颜色、字体定义)
├── tests/                        # 测试代码(可选)
│   ├── backend/                  # 后端测试
│   │   ├── test_signal_service.py  # 信号计算测试
│   │   └── test_data_service.py    # 数据获取测试
│   └── frontend/                 # 前端测试(可选)
├── data/                         # 数据存储目录
│   └── exports/                  # 导出文件目录(CSV)
├── sql/                          # 数据库脚本
│   ├── init.sql                  # 初始化脚本(建表)
│   └── migrations/               # Alembic迁移文件
├── docs/                         # 项目文档
│   └── architecture.md           # 架构说明文档
├── .env.example                  # 环境变量模板
├── .gitignore                    # Git忽略规则(.env, data/, __pycache__)
├── requirements.txt              # Python依赖(pip install -r requirements.txt)
├── pyproject.toml                # Poetry配置(可选,如使用Poetry)
├── README.md                     # 项目说明文档
└── docker-compose.yml            # Docker编排(可选,用于容器化部署)
```

**结构说明**:
- **后端**(backend/): 遵循FastAPI最佳实践,按功能模块分层(models/schemas/services/api四层架构)
- **前端**(frontend/): Streamlit单页应用,包含8个可复用UI组件(RiskAlert风险警示、FilterBar筛选栏、StockTable股票表格、DetailModal详情弹窗、ChartTab/NewsTab/MetricsTab/BacktestTab四个Tab组件),支持响应式布局(桌面/平板/手机三端适配,详见spec.md前端交互设计章节)
- **数据**(data/): MySQL持久化存储,Redis热数据缓存
- **测试**(tests/): 可选,如需测试则按backend/frontend分离

**依赖关系**:
- frontend → backend (通过HTTP API通信,localhost:8000)
- backend/api → backend/services (API调用业务逻辑)
- backend/services → backend/models (服务层操作数据模型)
- backend/services → 外部API (AkShare/Tushare)

## 复杂性跟踪

> **仅在宪法检查发现违规且必须证明合理性时填写**

| 违规项 | 为何需要 | 拒绝更简单替代方案的原因 |
|--------|----------|-------------------------|
| 无违规 | N/A      | N/A                     |

**说明**: 本系统完全符合项目宪法的所有6项原则,无违规情况。
