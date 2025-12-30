# Tasks: AI驱动A股量化交易系统

**输入**: `/specs/001-ai-quant-trading/` 的设计文档
**前置条件**: plan.md (必需), spec.md (必需), research.md, data-model.md, contracts/api-contract.md

**测试说明**: 功能规格未明确要求TDD,测试任务为可选。本任务列表不包含测试任务,但建议在Phase 7实现回测验证。

**组织方式**: 任务按用户故事分组,确保每个故事可独立实现和测试。

## 格式: `[ID] [P?] [Story] 描述`

- **[P]**: 可并行执行(不同文件,无依赖)
- **[Story]**: 任务归属的用户故事(如US1、US2、US3)
- 描述中包含准确的文件路径

## 路径约定

本项目采用Web应用结构:
- 后端: `backend/app/`
- 前端: `frontend/`
- 数据: `data/`、`sql/`

---

## Phase 1: Setup (项目初始化)

**目的**: 创建项目基础结构和依赖配置

- [X] T001 在项目根目录创建backend/、frontend/、data/、sql/目录结构
- [X] T002 [P] 创建backend/requirements.txt,添加FastAPI 0.104+、SQLAlchemy 2.0+、Pandas 2.1+、Tushare 1.4+、AkShare 1.12+、Pydantic 2.5+、PyMySQL 1.1+、Alembic 1.12+
- [X] T003 [P] 创建frontend/requirements.txt,添加Streamlit 1.29+、Plotly 5.18+、httpx、pandas
- [X] T004 [P] 创建.env.example模板文件,包含TUSHARE_TOKEN、DATABASE_URL、REDIS_URL、DATA_SOURCE、VIX_THRESHOLD、DATA_START_DATE
- [X] T005 [P] 创建.gitignore文件,忽略.env、__pycache__/、*.pyc、data/*.db、data/exports/
- [X] T006 [P] 创建README.md,包含项目简介、技术栈、安装步骤、运行命令
- [X] T007 [P] 配置Black格式化工具(pyproject.toml)和Flake8代码检查(.flake8)

---

## Phase 2: Foundational (基础设施 - 阻塞所有用户故事)

**目的**: 构建所有用户故事依赖的核心基础设施

**⚠️ 关键**: 在此阶段完成前,任何用户故事实现都不能开始

- [X] T008 创建backend/app/config.py,使用Pydantic Settings加载环境变量配置类
- [X] T009 创建backend/app/database.py,配置SQLAlchemy引擎(pool_size=10, max_overflow=20, pool_pre_ping=True启用连接健康检查)、SessionLocal工厂、Base基类
- [X] T010 创建backend/app/dependencies.py,定义get_db依赖注入函数
- [X] T011 [P] 创建backend/app/core/exceptions.py,定义DataNotFoundError、APICallError等自定义异常
- [X] T012 [P] 在项目根目录创建logs/目录,并在.gitignore中添加logs/*.log排除规则
- [X] T012a [P] 创建backend/app/core/logging_config.py,配置日志格式(格式模板:"%(asctime)s - %(name)s - %(levelname)s - %(message)s",时间格式:"%Y-%m-%d %H:%M:%S")
- [X] T012b 在backend/app/core/logging_config.py配置RotatingFileHandler(filename="logs/qtrade.log", maxBytes=100*1024*1024, backupCount=30, encoding="utf-8")
- [X] T012c 在backend/app/core/logging_config.py配置三个Logger:app_logger(应用日志)、data_logger(数据更新日志)、api_logger(API调用日志),均输出到同一文件但使用不同name前缀
- [X] T013 创建backend/app/main.py FastAPI应用入口,注册CORS中间件、异常处理器、路由
- [X] T014 创建backend/app/models/__init__.py,导出所有模型类
- [X] T015 创建backend/app/schemas/__init__.py,导出所有Schema类
- [X] T016 创建backend/app/schemas/common.py,定义ErrorResponse、PaginationParams通用Schema
- [X] T017 [P] 创建backend/app/api/__init__.py和backend/app/api/v1/__init__.py空文件
- [X] T018 [P] 创建backend/app/services/__init__.py空文件
- [X] T019 初始化Alembic迁移框架(alembic init alembic),配置alembic.ini的sqlalchemy.url
- [X] T020 创建sql/init.sql MySQL初始化脚本,创建qtrade数据库和qtrade_user用户
- [X] T020a [P] 在backend/requirements.txt添加redis 5.0+依赖
- [X] T020b [P] 在backend/app/config.py的Settings类添加REDIS_URL配置项(default="redis://localhost:6379/0")
- [X] T020c 创建backend/app/core/redis_client.py,配置Redis连接池和客户端实例
- [X] T020d 在backend/app/services/cache_service.py实现Redis缓存服务(set_cache、get_cache、delete_cache方法,支持TTL设置)

**检查点**: 基础设施就绪(包含MySQL和Redis) - 用户故事实现现在可以并行开始

---

## Phase 3: User Story 1 - 查看股票交易信号看板 (优先级: P1) 🎯 MVP

**目标**: 提供统一看板展示所有候选股票的综合交易信号(买入/持有/卖出),支持VIX风险警示和信号值/行业筛选

**独立测试**: 访问http://localhost:8501,查看股票列表表格(包含代码、名称、短期/中期/长期信号、综合建议),验证颜色标记(红色=买入、橙色=持有、绿色=卖出),测试信号值范围筛选和行业筛选功能,验证VIX>30时显示红色风险警示条

### 数据模型 (US1依赖的实体)

- [X] T021 [P] [US1] 创建backend/app/models/stock.py Stock模型(id, stock_code, stock_name, industry, listing_date)
- [X] T022 [P] [US1] 创建backend/app/models/signal.py Signal模型(id, stock_code, signal_date, short_signal, mid_signal, long_signal, combined_signal, recommendation TINYINT)并添加RecommendationMapper映射器类
- [X] T023 [P] [US1] 创建Alembic迁移脚本生成stocks和signals表(alembic revision --autogenerate -m "Add stocks and signals tables")
- [X] T024 [US1] 执行数据库迁移(alembic upgrade head),验证表创建成功

### API Schemas (US1)

- [X] T025 [P] [US1] 创建backend/app/schemas/stock.py,定义RecommendationEnum枚举、StockListRequest、StockListItem、StockListResponse
- [X] T026 [P] [US1] 创建backend/app/schemas/signal.py,定义FilterRequest Schema(signal_min, signal_max, industry, sort_by, order)

### 业务逻辑层 (US1)

- [X] T027 [P] [US1] 创建backend/app/services/data_service.py,实现get_stock_list方法(从Tushare获取股票基础信息,支持备用AkShare)
- [X] T028 [P] [US1] 创建backend/app/core/vix_calculator.py,实现calculate_vix_proxy函数(基于上证指数20日波动率计算VIX替代值)
- [X] T029 [US1] 在backend/app/services/data_service.py添加get_vix_value方法(调用vix_calculator计算当前VIX值)
- [X] T030 [US1] 在backend/app/services/data_service.py添加apply_filters方法(根据FilterRequest筛选股票列表)

### API路由 (US1)

- [X] T031 [US1] 创建backend/app/api/v1/stocks.py,实现GET /api/v1/stocks端点(支持signal_min、signal_max、industry、sort_by、order、limit参数)
- [X] T032 [US1] 创建backend/app/api/v1/vix.py,实现GET /api/v1/vix端点(返回当前VIX值)
- [X] T033 [US1] 在backend/app/main.py注册stocks和vix路由

### 前端组件 (US1)

- [X] T034 [P] [US1] 创建frontend/components/risk_alert.py RiskAlert组件(条件显示,VIX>30时红色背景,显示警示文字)
- [X] T035 [P] [US1] 创建frontend/components/filter_bar.py FilterBar组件(信号值范围滑块、行业多选框、排序下拉框)
- [X] T036 [P] [US1] 创建frontend/components/stock_table.py StockTable组件(显示股票列表,建议列颜色标记:买入红色/持有橙色/卖出绿色)
- [X] T037 [P] [US1] 创建frontend/services/api_client.py APIClient类,实现get_stocks和get_vix方法(httpx调用后端API)
- [X] T038 [P] [US1] 创建frontend/styles/theme.py,定义深蓝科技风颜色常量(#0A1929主色、#00D9FF强调色、#FF6B35警示色)
- [X] T039 [US1] 创建frontend/app.py Streamlit主页面,集成RiskAlert、FilterBar、StockTable组件
- [X] T040 [US1] 在frontend/app.py添加筛选逻辑,连接FilterBar参数到api_client.get_stocks调用

**检查点**: 此时User Story 1应完全功能化并可独立测试。启动后端(uvicorn backend.app.main:app --reload)和前端(streamlit run frontend/app.py),访问看板验证筛选和警示功能。

---

## Phase 4: User Story 3 - 短期技术信号分析 (优先级: P1) 🎯 MVP

**目标**: 基于技术面(RSI、量能)和情绪面(新闻情绪得分)生成0-3个月的短期交易信号

**独立测试**: 调用POST /api/v1/signals/calculate端点,提供测试股票代码,验证返回的short_signal值符合公式: short_signal = (RSI权重 * 0.6) + (情绪得分 * 0.4)

### 数据模型 (US3新增实体)

- [X] T041 [P] [US3] 创建backend/app/models/daily_data.py DailyData模型(id, stock_code, trade_date, open_price, close_price, high_price, low_price, volume, amount)
- [X] T042 [P] [US3] 创建backend/app/models/news.py News模型(id, stock_code, title, publish_time, sentiment_label TINYINT, sentiment_score)并添加SentimentMapper映射器类
- [X] T043 [P] [US3] 创建Alembic迁移脚本生成daily_data和news表(alembic revision --autogenerate -m "Add daily_data and news tables")
- [X] T044 [US3] 执行数据库迁移(alembic upgrade head)

### API Schemas (US3)

- [X] T045 [P] [US3] 在backend/app/schemas/signal.py添加SignalCalculationRequest(stock_code, calculation_date)和SignalCalculationResponse
- [X] T046 [P] [US3] 在backend/app/schemas/stock.py添加SentimentEnum枚举(POSITIVE="利好", NEUTRAL="中性", NEGATIVE="利空")

### 业务逻辑层 (US3)

- [X] T047 [P] [US3] 在backend/app/services/data_service.py添加fetch_daily_data方法(使用Tushare Pro接口pro.daily(ts_code, start_date, end_date, adj='qfq')获取前复权日线数据;备用AkShare的stock_zh_a_hist接口,adjust='qfq'参数;存入daily_data表)
- [X] T048 [P] [US3] 在backend/app/services/data_service.py添加fetch_news_data方法(使用Tushare Pro接口pro.news(ts_code, start_date, src='sina,wallstreetcn,10jqka')获取最近30天新闻,存入news表;备用AkShare的stock_news_em接口)
- [X] T049 [P] [US3] 创建backend/app/services/news_service.py,实现analyze_sentiment函数(关键词规则:利好词vs利空词,返回情绪得分0-1)
- [X] T050 [US3] 创建backend/app/services/signal_service.py,实现calculate_rsi函数(基于14日RSI计算,返回RSI权重分数0-1)
- [X] T051 [US3] 在backend/app/services/signal_service.py添加calculate_volume_surge函数(检查量能是否>150%均量)
- [X] T052 [US3] 在backend/app/services/signal_service.py添加calculate_short_signal函数(公式: RSI权重*0.6 + 情绪得分*0.4)
- [X] T053 [US3] 在backend/app/services/signal_service.py添加save_signal方法(将计算的signal保存到signals表)

### API路由 (US3)

- [X] T054 [US3] 创建backend/app/api/v1/signals.py,实现POST /api/v1/signals/calculate端点(调用signal_service计算短期信号)
- [X] T055 [US3] 在backend/app/main.py注册signals路由

### 前端集成 (US3)

- [X] T056 [US3] 在frontend/services/api_client.py添加calculate_signal方法
- [X] T057 [US3] 在frontend/app.py侧边栏添加"手动计算信号"功能(股票选择器+计算按钮,调用calculate_signal并显示结果)

**检查点**: User Story 3完成。短期信号计算功能可独立测试,看板上的short_signal列应显示计算值。

---

## Phase 5: User Story 2 - 查看股票详细分析 (优先级: P2)

**目标**: 点击股票行查看详细分析弹窗,包含K线图、关键新闻、技术指标卡片

**独立测试**: 在看板点击任意股票行,验证弹窗显示K线图(近6个月)、最近5条新闻(含情绪标签)、指标卡片(RSI、20日均量、ROE、营收增长率、北向资金流入状态)

### 数据模型 (US2新增实体)

- [X] T058 [P] [US2] 创建backend/app/models/fundamentals.py Fundamentals模型(id, stock_code, report_date, roe, revenue_growth, gross_margin)
- [X] T059 [P] [US2] 创建backend/app/models/northbound_flow.py NorthboundFlow模型(id, stock_code, flow_date, net_inflow_amount)
- [X] T060 [P] [US2] 创建Alembic迁移脚本生成fundamentals和northbound_flow表(alembic revision --autogenerate -m "Add fundamentals and northbound_flow tables")
- [X] T061 [US2] 执行数据库迁移(alembic upgrade head)

### API Schemas (US2)

- [X] T062 [P] [US2] 在backend/app/schemas/stock.py添加StockDetailResponse(包含kline_data、news、indicators字段)
- [X] T063 [P] [US2] 在backend/app/schemas/stock.py添加KlineData、NewsItem、IndicatorCard Schema

### 业务逻辑层 (US2)

- [X] T064 [P] [US2] 在backend/app/services/data_service.py添加fetch_fundamentals方法(主要使用Tushare Pro接口pro.fina_indicator获取ROE、营收增长率、毛利率,备用AkShare的stock_financial_analysis_indicator接口)
- [X] T065 [P] [US2] 在backend/app/services/data_service.py添加fetch_northbound_flow方法(获取北向资金流向数据)
- [X] T066 [US2] 在backend/app/services/data_service.py添加get_stock_detail方法(聚合K线、新闻、基本面、北向资金数据)

### API路由 (US2)

- [X] T067 [US2] 在backend/app/api/v1/stocks.py添加GET /api/v1/stocks/{stock_code}端点(返回StockDetailResponse)
- [X] T068 [US2] 创建backend/app/api/v1/news.py,实现GET /api/v1/news端点(支持stock_code、sentiment、days、limit参数)
- [X] T069 [US2] 在backend/app/main.py注册news路由

### 前端组件 (US2)

- [X] T070 [P] [US2] 创建frontend/components/detail_modal.py DetailModal组件(弹窗容器,包含Tab导航:K线图、新闻、指标)
- [X] T071 [P] [US2] 创建frontend/components/chart_tab.py ChartTab组件(使用Plotly绘制K线图+成交量柱状图)
- [X] T072 [P] [US2] 创建frontend/components/news_tab.py NewsTab组件(显示新闻列表,标注情绪标签颜色:利好绿色/利空红色/中性灰色)
- [X] T073 [P] [US2] 创建frontend/components/metrics_tab.py MetricsTab组件(显示RSI、20日均量、ROE、营收增长率、北向资金卡片)
- [X] T074 [US2] 在frontend/services/api_client.py添加get_stock_detail和get_news方法
- [X] T075 [US2] 在frontend/app.py的StockTable添加行点击事件,触发DetailModal显示

**检查点**: User Story 2完成。点击股票行应弹出详情窗口,显示完整分析数据。

---

## Phase 6: User Story 4 - 中期基本面信号分析 (优先级: P2)

**目标**: 基于基本面指标(ROE、营收增速)和资金流向(北向资金)生成3-12个月的中期信号

**独立测试**: 调用POST /api/v1/signals/calculate,验证返回的mid_signal值符合公式: mid_signal = (ROE * 0.4) + (营收增速 * 0.3) + (行业景气度 * 0.3)

### 数据模型 (US4新增实体)

- [X] T076 [P] [US4] 创建backend/app/models/industry_index.py IndustryIndex模型(id, industry_name, index_date, index_value, change_pct)
- [X] T077 [P] [US4] 创建Alembic迁移脚本生成industry_index表(alembic revision --autogenerate -m "Add industry_index table")
- [X] T078 [US4] 执行数据库迁移(alembic upgrade head)

### 业务逻辑层 (US4)

- [X] T079 [P] [US4] 在backend/app/services/data_service.py添加fetch_industry_index方法(获取申万行业指数数据)
- [X] T080 [US4] 在backend/app/services/signal_service.py添加calculate_roe_score函数(ROE>15%得分1,否则归一化)
- [X] T081 [US4] 在backend/app/services/signal_service.py添加calculate_revenue_growth_score函数(营收增速>20%得分1,否则归一化)
- [X] T082 [US4] 在backend/app/services/signal_service.py添加calculate_industry_prosperity函数(行业指数近30日涨幅>5%得分1,否则归一化)
- [X] T083 [US4] 在backend/app/services/signal_service.py添加calculate_mid_signal函数(公式: ROE*0.4 + 营收增速*0.3 + 行业景气度*0.3)
- [X] T084 [US4] 在backend/app/api/v1/signals.py的calculate端点中集成calculate_mid_signal调用

### 前端集成 (US4)

- [X] T085 [US4] 在frontend/app.py更新看板表格,确保mid_signal列显示计算值
- [X] T086 [US4] 在frontend/components/metrics_tab.py添加中期信号分项指标卡片(ROE、营收增速、行业景气度)

**检查点**: User Story 4完成。中期信号计算功能可独立测试,看板和详情页应显示mid_signal值。

---

## Phase 7: User Story 5 - 长期价值信号分析 (优先级: P3)

**目标**: 基于价值因子(专利数、研发费用占比、ESG评分)生成1年以上的长期信号

**独立测试**: 调用POST /api/v1/signals/calculate,验证返回的long_signal值符合公式: long_signal = (专利 * 0.3) + (研发 * 0.4) + (ESG * 0.3)

### 业务逻辑层 (US5)

- [X] T087 [P] [US5] 在backend/app/models/fundamentals.py的Fundamentals模型添加字段: patent_count, rd_expense_ratio, esg_score
- [X] T088 [P] [US5] 创建Alembic迁移脚本添加专利、研发、ESG字段到fundamentals表(alembic revision --autogenerate -m "Add patent rd esg to fundamentals")
- [X] T089 [US5] 执行数据库迁移(alembic upgrade head)
- [X] T090 [P] [US5] 在backend/app/services/data_service.py添加fetch_patent_data方法(从国家知识产权局或东方财富获取专利数)
- [X] T091 [P] [US5] 在backend/app/services/data_service.py添加fetch_rd_data方法(从财务报表计算研发费用占营收比)
- [X] T092 [P] [US5] 在backend/app/services/data_service.py添加fetch_esg_score方法(从第三方评级或简化规则获取ESG评分)
- [X] T093 [US5] 在backend/app/services/signal_service.py添加calculate_patent_score函数(专利>100得分1,否则归一化)
- [X] T094 [US5] 在backend/app/services/signal_service.py添加calculate_rd_score函数(研发费用占比>5%得分1,否则归一化)
- [X] T095 [US5] 在backend/app/services/signal_service.py添加calculate_esg_score函数(ESG评分>70得分1,否则归一化到0-1)
- [X] T096 [US5] 在backend/app/services/signal_service.py添加calculate_long_signal函数(公式: 专利*0.3 + 研发*0.4 + ESG*0.3)
- [X] T097 [US5] 在backend/app/api/v1/signals.py的calculate端点中集成calculate_long_signal调用

### 业务逻辑整合 (US5)

- [X] T098 [US5] 在backend/app/services/signal_service.py添加calculate_combined_signal函数(公式: short*0.4 + mid*0.3 + long*0.3)
- [X] T099 [US5] 在backend/app/services/signal_service.py添加generate_recommendation函数(combined_signal>0.6返回"买入",0.3-0.6返回"持有",<0.3返回"卖出")
- [X] T100 [US5] 在backend/app/api/v1/signals.py的calculate端点中调用calculate_combined_signal和generate_recommendation,保存完整信号到signals表

### 前端集成 (US5)

- [X] T101 [US5] 在frontend/app.py更新看板表格,确保long_signal和combined_signal列显示计算值
- [X] T102 [US5] 在frontend/components/metrics_tab.py添加长期信号分项指标卡片(专利数、研发费用占比、ESG评分)

**检查点**: User Story 5完成。所有信号(短期/中期/长期/综合)应可计算,看板显示完整的交易建议。

---

## Phase 8: 回测功能与数据初始化 (扩展功能)

**目的**: 实现回测功能验证策略有效性,并初始化历史数据

- [X] T103 [P] 创建backend/app/services/backtest_service.py,实现run_backtest函数(Pandas向量化回测,计算胜率、夏普比率、最大回撤)
- [X] T104 [P] 在backend/app/schemas/backtest.py添加BacktestRequest(stock_codes, start_date, end_date, signal_threshold, holding_days)和BacktestResponse
- [X] T105 创建backend/app/api/v1/backtest.py,实现POST /api/v1/backtest端点
- [X] T106 在backend/app/main.py注册backtest路由
- [X] T107 [P] 创建frontend/components/backtest_form.py和backtest_results.py组件(显示回测表单、收益率指标、胜率、夏普、回撤指标)
- [X] T108 在frontend/services/api_client.py添加run_backtest方法
- [X] T109 创建frontend/pages/1_回测分析.py回测页面集成所有回测组件
- [X] T110 创建backend/scripts/init_stock_data.py数据初始化脚本(批量获取沪深300+创业板50成分股的历史数据,存入stock_price、fundamentals表)
- [X] T111 在backend/app/scheduler.py实现每日数据更新任务(获取T日收盘数据,计算信号,更新signals表)
- [X] T111a [P] 在backend/requirements.txt添加APScheduler 3.10+依赖(已存在)
- [X] T111b 创建backend/app/scheduler.py定时任务调度器,使用APScheduler配置CronTrigger每日收盘后执行数据更新
- [X] T111c 在backend/app/main.py集成scheduler,实现应用启动时自动启动定时任务
- [X] T111d 更新frontend/app.py侧边栏状态显示Phase 8完成

**检查点**: Phase 8完成。回测功能可用,数据初始化脚本就绪,定时任务调度器已集成。

### Phase 8测试覆盖 (新增)

- [X] T114a 创建backend/tests/test_backtest_service.py单元测试(18个测试用例,覆盖run_backtest、calculate_metrics、回测逻辑)
- [X] T114b 创建backend/tests/test_scheduler.py单元测试(16个测试用例,覆盖调度器启动、任务执行、异常处理)
- [X] T114c 创建backend/tests/test_backtest_api.py单元测试(15个测试用例,覆盖API端点、参数验证、错误处理)
- [X] T114d 创建backend/tests/test_init_stock_data.py单元测试(14个测试用例,覆盖数据初始化逻辑、异常处理)
- [X] T114e 创建pytest.ini配置文件和run_tests.sh测试运行脚本

**测试统计**: 63个测试用例,覆盖Phase 8所有核心功能

---

## Phase 9: Polish & Cross-Cutting Concerns (优化与完善)

**目的**: 影响多个用户故事的改进和优化

- [ ] T112 [P] 在backend/app/services/data_service.py实现三层容错逻辑:1)尝试Tushare主数据源;2)失败则切换AkShare备用源;3)两者均失败则查询数据库返回最近一次成功获取的缓存数据,并记录ERROR日志"API调用失败,返回缓存数据"
- [ ] T113 [P] 在backend/app/api/v1/添加统一异常处理装饰器(捕获DataNotFoundError返回404,APICallError返回503)
- [ ] T114 [P] 在frontend/app.py添加加载状态指示器(spinner),改善用户体验
- [ ] T115 [P] 在frontend/app.py添加错误提示(st.error),显示API调用失败信息
- [ ] T116 添加代码注释和docstring(Google风格中文),覆盖所有service和model类
- [ ] T117 [P] 创建docs/architecture.md架构文档,包含系统架构图、数据流图
- [ ] T118 使用Black格式化所有Python代码(black backend/ frontend/)
- [ ] T119 运行Flake8代码检查并修复警告(flake8 backend/ frontend/)
- [ ] T120 验证quickstart.md中的启动步骤(安装依赖、数据库初始化、启动后端和前端)
- [ ] T121 创建data/exports/目录,实现信号导出CSV功能(在frontend添加导出按钮)
- [ ] T122 [P] 优化SQL查询性能(在data_service中添加查询缓存,避免重复数据库访问)
- [ ] T123 [P] 在frontend/styles/theme.py完善响应式布局CSS,适配手机端(<768px)

---

## Dependencies & Execution Order (依赖关系与执行顺序)

### Phase依赖关系

- **Setup (Phase 1)**: 无依赖 - 可立即开始
- **Foundational (Phase 2)**: 依赖Setup完成 - **阻塞所有用户故事**
- **User Stories (Phase 3-7)**: 全部依赖Foundational完成
  - US1 (Phase 3): 可在Phase 2后开始 - 无其他故事依赖
  - US3 (Phase 4): 可在Phase 2后开始 - 无其他故事依赖
  - US2 (Phase 5): 可在Phase 2后开始 - 无其他故事依赖
  - US4 (Phase 6): 可在Phase 2后开始 - 无其他故事依赖
  - US5 (Phase 7): 可在Phase 2后开始 - 无其他故事依赖
- **回测与初始化 (Phase 8)**: 依赖US3/US4/US5完成(需要完整信号计算逻辑)
- **Polish (Phase 9)**: 依赖所需用户故事完成

### 用户故事依赖关系

- **User Story 1 (P1)**: Foundational后可开始 - 无其他故事依赖
- **User Story 3 (P1)**: Foundational后可开始 - 无其他故事依赖 (与US1并行开发)
- **User Story 2 (P2)**: Foundational后可开始 - 依赖US1的Stock模型和US3的News/DailyData模型
- **User Story 4 (P2)**: Foundational后可开始 - 依赖US2的Fundamentals和NorthboundFlow模型
- **User Story 5 (P3)**: Foundational后可开始 - 依赖US2的Fundamentals模型(需扩展字段)

### 单个用户故事内部

- 数据模型 → API Schemas → 业务逻辑 → API路由 → 前端组件
- 标记[P]的任务可在同一阶段并行执行
- 核心实现完成后再集成
- 每个故事完成后再进入下一优先级

### 并行执行机会

- Setup阶段所有[P]任务可并行
- Foundational阶段所有[P]任务可并行(Phase 2内部)
- Foundational完成后,US1和US3可并行开发(推荐MVP策略)
- 每个用户故事内的[P]任务可并行
- 不同用户故事可由不同团队成员并行实现

---

## Parallel Example: User Story 1 (并行示例)

```bash
# Phase 3中的US1数据模型任务可同时启动:
Task T021: "创建backend/app/models/stock.py Stock模型"
Task T022: "创建backend/app/models/signal.py Signal模型"

# Phase 3中的US1 Schemas任务可同时启动:
Task T025: "创建backend/app/schemas/stock.py"
Task T026: "创建backend/app/schemas/signal.py"

# Phase 3中的US1业务逻辑任务可同时启动:
Task T027: "创建backend/app/services/data_service.py get_stock_list方法"
Task T028: "创建backend/app/core/vix_calculator.py"

# Phase 3中的US1前端组件任务可同时启动:
Task T034: "创建frontend/components/risk_alert.py"
Task T035: "创建frontend/components/filter_bar.py"
Task T036: "创建frontend/components/stock_table.py"
Task T037: "创建frontend/services/api_client.py"
Task T038: "创建frontend/styles/theme.py"
```

---

## Implementation Strategy (实施策略)

### MVP优先 (仅User Story 1 + User Story 3)

1. 完成Phase 1: Setup
2. 完成Phase 2: Foundational (**关键 - 阻塞所有故事**)
3. 完成Phase 3: User Story 1 (看板展示)
4. 完成Phase 4: User Story 3 (短期信号计算)
5. **停止并验证**: 独立测试US1和US3,看板应显示短期信号和综合建议
6. 准备就绪后部署/演示

### 增量交付

1. 完成Setup + Foundational → 基础就绪
2. 添加User Story 1 + User Story 3 → 独立测试 → 部署/演示 (**MVP!**)
3. 添加User Story 2 → 独立测试 → 部署/演示 (增加详情分析)
4. 添加User Story 4 → 独立测试 → 部署/演示 (增加中期信号)
5. 添加User Story 5 → 独立测试 → 部署/演示 (完整三维信号)
6. 添加Phase 8 → 回测验证 → 部署/演示 (策略验证)
7. 每个故事增加价值且不破坏已有故事

### 并行团队策略

有多个开发者时:

1. 团队共同完成Setup + Foundational
2. Foundational完成后:
   - 开发者A: User Story 1 + User Story 3 (MVP核心)
   - 开发者B: User Story 2 (详情分析)
   - 开发者C: User Story 4 + User Story 5 (中长期信号)
3. 故事独立完成并集成

---

## Notes (注意事项)

- [P]任务 = 不同文件,无依赖关系
- [Story]标签将任务映射到特定用户故事,便于追溯
- 每个用户故事应可独立完成和测试
- 功能规格未要求TDD,故未包含测试任务,但建议在Phase 8实现回测验证策略有效性(FR-021/FR-022要求胜率>55%)
- 每完成任务或逻辑组后提交代码
- 在任何检查点停止以独立验证故事
- 避免: 模糊任务、同文件冲突、破坏故事独立性的跨故事依赖
- 数据库使用MySQL替代ENUM,Recommendation和Sentiment使用TINYINT存储,需要Mapper类映射到Pydantic Enum
- 主数据源Tushare(付费版),备用AkShare,需在data_service实现容错切换
