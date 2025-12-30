# 技术调研：AI驱动A股量化交易系统

**阶段**: Phase 0 - 技术调研与决策
**日期**: 2025-12-19
**目标**: 解决技术上下文中的未知项,确定技术选型和最佳实践

## 调研任务概览

本文档解决以下关键技术决策:

1. **数据源选择**: AkShare vs Tushare
2. **VIX替代指标**: A股波动率计算方法
3. **新闻情绪分析**: 情绪标注/分类方案
4. **图表库选型**: Plotly vs ECharts vs Altair
5. **前后端通信**: FastAPI与Streamlit集成方案
6. **数据缓存策略**: SQLite表结构设计
7. **回测框架**: 自研 vs 第三方库(Backtrader)

---

## 决策1: 数据源选择

### 问题描述
系统需要从外部获取A股股票数据,包括日线数据、基本面数据、新闻数据、北向资金等。可选方案:Tushare(付费版)和AkShare(免费开源)。

### 调研结果

**Tushare特点**:
- ✅ 数据质量高,经过清洗和复权处理
- ✅ 官方文档完善,API稳定可靠
- ✅ 支持历史数据回溯,数据覆盖全面
- ✅ 付费账号无调用次数限制(或限制较高)
- ✅ 数据更新及时,适合生产环境
- ❌ 需要付费订阅(用户已有付费账号)
- ❌ 需要注册并获取token

**AkShare特点**:
- ✅ 完全免费,无API调用次数限制
- ✅ 数据源丰富:东方财富、新浪财经、巨潮资讯等
- ✅ 接口简单,返回Pandas DataFrame
- ❌ 数据质量依赖第三方网站,稳定性一般
- ❌ 缺乏官方文档,主要靠示例代码
- ❌ 数据可能存在延迟或缺失

### 决策
**主要数据源: Tushare(付费版),备用数据源: AkShare**

### 理由
1. **用户已有Tushare付费账号**,无需担心调用次数限制
2. **数据质量优先**:Tushare数据经过专业清洗和复权,适合量化交易
3. **生产环境稳定性**:Tushare API稳定可靠,官方文档完善
4. **AkShare作为容错机制**:当Tushare服务异常时自动切换,确保系统可用性

### 考虑的替代方案
- **纯AkShare**: 被拒绝,数据质量和稳定性不如Tushare
- **Wind API**: 被拒绝,付费且需要机构账号,成本过高

### 实现建议
- 在`backend/services/data_service.py`中实现双数据源适配器
- **优先调用Tushare**,失败时自动切换AkShare(降级策略)
- 配置文件中添加`DATA_SOURCE`参数(默认`tushare`,可选`akshare`)
- `.env`文件必须配置`TUSHARE_TOKEN`(付费账号token)

### 子决策1.1: 财务报表数据来源

**问题**: FR-003要求获取"利润表和资产负债表数据",需要选择巨潮资讯网或东方财富网。

**调研结果**:

| 数据源 | AkShare支持 | Tushare支持 | 数据覆盖 | 稳定性 |
|--------|-------------|-------------|----------|--------|
| 巨潮资讯网 | ❌ 不直接支持 | ❌ 不直接支持 | 官方披露,完整 | 需要爬虫,不稳定 |
| 东方财富网 | ✅ `ak.stock_financial_analysis_indicator()` | ❌ | 完整,含计算指标 | 较稳定 |
| Tushare财务数据 | ❌ | ✅ `pro.income()`, `pro.balancesheet()` | 完整,官方披露 | 高稳定性 |

**决策**: 主要使用**Tushare财务数据接口** (`tushare.pro.income`, `tushare.pro.balancesheet`, `tushare.pro.fina_indicator`),备用AkShare东方财富接口。

**理由**:
1. Tushare付费版提供完整财务报表数据,与主数据源一致,减少依赖
2. Tushare财务数据已包含计算好的ROE、营收增长率等指标,无需手动计算
3. 东方财富网需要通过AkShare爬虫获取,存在反爬风险
4. 巨潮资讯网无现成库支持,需自行开发爬虫,成本高

**实施**: 在tasks.md T064中明确:"使用Tushare Pro接口 `pro.fina_indicator(ts_code, fields='roe,revenue_yoy,gross_margin')` 获取基本面数据"

### 子决策1.2: 新闻数据来源

**问题**: FR-005要求"获取财联社新闻数据",需要明确数据获取方式。

**调研结果**:

| 数据源 | 获取方式 | AkShare支持 | 数据质量 | 风险 |
|--------|----------|-------------|----------|------|
| 财联社官方API | 付费API | ❌ | 高,实时更新 | 需要付费订阅 |
| 财联社网站爬虫 | 自研爬虫 | ❌ | 中,可能被反爬 | 违反服务条款,不稳定 |
| 东方财富新闻 | AkShare库 | ✅ `ak.stock_news_em()` | 中,覆盖主流媒体 | 依赖第三方,稳定性一般 |
| Tushare新闻 | Tushare Pro | ✅ `pro.news()` | 高,多来源聚合 | 付费账号积分消耗 |

**决策**: 主要使用**Tushare Pro新闻接口** (`pro.news(src='sina,wallstreetcn,10jqka')`),备用**AkShare东方财富新闻**。

**理由**:
1. Tushare Pro新闻接口聚合了新浪财经、华尔街见闻、同花顺等多个来源,覆盖财联社类型新闻
2. 避免直接爬取财联社网站(违反服务条款,存在法律风险)
3. AkShare的`stock_news_em()`可作为备用,虽然不是财联社但包含相关公司新闻
4. 新闻主要用于情绪分析(关键词规则),数据来源影响不大

**实施**:
- 更新spec.md FR-005:"系统必须获取股票相关新闻数据(优先Tushare Pro新闻接口,备用东方财富新闻),并为每条新闻标注情绪标签"
- 更新tasks.md T048:"使用Tushare Pro接口 `pro.news(ts_code=stock_code, start_date=30天前, src='sina,wallstreetcn')` 获取新闻,存入news表"

**注意**: 如果用户坚持使用"财联社"品牌新闻,需要:
1. 申请财联社官方API(付费)
2. 或在spec.md假设前提中明确:"财联社新闻"指代同类财经新闻,实际使用Tushare/AkShare新闻源

---

## 决策2: VIX替代指标计算

### 问题描述
A股没有官方VIX指数(波动率指数),但系统需要VIX>30作为风险警示条件。需要找到合适的替代指标。

### 调研结果

**方案1: 上证50ETF期权隐含波动率**
- 原理: 从上证50ETF期权价格反推市场预期波动率
- 数据源: 上交所官网或金融数据接口
- 优点: 类似美股VIX的计算逻辑,反映市场情绪
- 缺点: 期权数据获取复杂,计算量大

**方案2: 自行计算滚动历史波动率**
- 原理: 使用上证指数或沪深300指数过去20日收益率的标准差
- 公式: `σ = sqrt(sum((r_i - r_mean)^2) / N) * sqrt(252)` (年化)
- 数据源: AkShare可直接获取指数日线数据
- 优点: 简单易实现,数据易获取
- 缺点: 反映的是历史波动,非预期波动

**方案3: 中证波指(CVIX)**
- 原理: 中证指数公司发布的波动率指数
- 数据源: 中证指数官网
- 优点: 官方指标,权威性高
- 缺点: 数据更新可能滞后,接口不友好

### 决策
**采用方案2: 自行计算上证指数20日滚动波动率,并标准化至0-100区间**

### 理由
1. 实现简单,AkShare可直接获取上证指数日线数据
2. 计算快速,不依赖外部期权数据
3. 通过标准化处理(均值30,标准差10),可将波动率映射到VIX相似区间

### 考虑的替代方案
- **方案1(期权隐含波动率)**: 被拒绝,实现复杂且数据获取困难
- **方案3(中证波指)**: 被拒绝,数据接口不稳定

### 实现建议
- 在`backend/core/vix_calculator.py`中实现:
  ```python
  def calculate_vix_proxy(index_data: pd.DataFrame) -> float:
      """
      计算VIX替代指标(基于上证指数20日波动率)

      参数:
          index_data: 上证指数日线数据(至少20日)

      返回:
          vix_proxy: VIX替代值(0-100区间,阈值30)
      """
      returns = index_data['close'].pct_change().dropna()
      volatility = returns.rolling(20).std() * np.sqrt(252)  # 年化波动率
      # 标准化: 均值30,标准差10
      vix_proxy = 30 + (volatility.iloc[-1] - 0.20) / 0.05 * 10
      return max(0, min(100, vix_proxy))  # 限制在0-100
  ```

---

## 决策3: 新闻情绪分析方案

### 问题描述
系统需要对财联社新闻进行情绪标注(利好/利空/中性)并计算情绪得分(0-1)。可选方案:使用已标注数据、关键词规则、NLP模型。

### 调研结果

**方案1: 使用第三方标注数据**
- 数据源: 财联社API(如果提供情绪标签)、金融数据平台
- 优点: 准确率高,无需训练模型
- 缺点: 可能需要付费,数据获取受限

**方案2: 关键词规则匹配**
- 原理: 定义利好/利空关键词词典,统计新闻中关键词出现次数
- 利好词典: ["利好", "暴涨", "超预期", "增长", "突破", "上涨", "盈利", "创新高"]
- 利空词典: ["利空", "暴跌", "下跌", "亏损", "风险", "处罚", "诉讼", "下调"]
- 计算公式: `情绪得分 = (利好词数 - 利空词数) / (总词数 + 1)`
- 优点: 简单快速,无需外部依赖
- 缺点: 准确率一般,无法理解上下文

**方案3: 使用NLP情感分类模型**
- 模型: SnowNLP、BERT-based金融情感分类模型
- 数据源: Hugging Face预训练模型
- 优点: 准确率高,能理解上下文
- 缺点: 需要加载模型,推理速度慢(CPU约100ms/条)

### 决策
**Phase 1采用方案2(关键词规则),Phase 2可升级至方案3(NLP模型)**

### 理由
1. 关键词规则实现简单,满足MVP需求
2. 情绪得分用于短期信号(权重仅40%×0.4=16%),对准确率要求不高
3. 预留NLP模型接口,后续可无缝升级

### 考虑的替代方案
- **方案1(第三方标注)**: 被拒绝,免费数据源未找到
- **方案3(NLP模型)**: 暂不采用,可作为Phase 2优化项

### 实现建议
- 在`backend/services/news_service.py`中实现:
  ```python
  POSITIVE_KEYWORDS = ["利好", "暴涨", "超预期", "增长", "突破", "上涨", "盈利", "创新高"]
  NEGATIVE_KEYWORDS = ["利空", "暴跌", "下跌", "亏损", "风险", "处罚", "诉讼", "下调"]

  def analyze_sentiment(title: str, content: str) -> tuple[str, float]:
      """分析新闻情绪"""
      text = title + " " + content
      pos_count = sum(1 for kw in POSITIVE_KEYWORDS if kw in text)
      neg_count = sum(1 for kw in NEGATIVE_KEYWORDS if kw in text)

      # 情绪标签
      if pos_count > neg_count:
          label = "利好"
      elif neg_count > pos_count:
          label = "利空"
      else:
          label = "中性"

      # 情绪得分(0-1归一化)
      score = 0.5 + (pos_count - neg_count) / (pos_count + neg_count + 1) * 0.5
      return label, score
  ```

---

## 决策4: 图表库选型

### 问题描述
前端详情弹窗需要展示K线图、成交量柱状图、回测收益率曲线等。需选择合适的Python图表库与Streamlit集成。

### 调研结果

**Plotly**:
- ✅ 交互性强(缩放、平移、悬停提示)
- ✅ 支持金融图表(Candlestick蜡烛图)
- ✅ Streamlit原生支持`st.plotly_chart()`
- ✅ 文档完善,社区活跃
- ❌ 图表加载略慢(初次渲染约1-2秒)

**ECharts (pyecharts)**:
- ✅ 配置灵活,视觉效果好
- ✅ 支持K线图和技术指标叠加
- ❌ Streamlit集成需要`streamlit-echarts`第三方组件
- ❌ Python API不如Plotly友好

**Altair**:
- ✅ 语法简洁,声明式API
- ✅ Streamlit原生支持`st.altair_chart()`
- ❌ 不直接支持金融K线图(需自定义)
- ❌ 交互功能较弱

### 决策
**主要图表库: Plotly,备用: Altair(用于简单图表)**

### 理由
1. Plotly原生支持Candlestick蜡烛图,适合金融场景
2. Streamlit原生集成,无需额外组件
3. 交互性强,支持缩放和数据点悬停
4. Altair作为备用,用于筛选结果统计等简单图表

### 考虑的替代方案
- **ECharts**: 被拒绝,Streamlit集成不友好
- **纯Altair**: 被拒绝,不支持K线图

### 实现建议
- 在`frontend/components/chart_tab.py`中使用Plotly绘制K线图:
  ```python
  import plotly.graph_objects as go
  from plotly.subplots import make_subplots

  def render_kline_chart(stock_data: pd.DataFrame):
      fig = make_subplots(
          rows=2, cols=1,
          shared_xaxes=True,
          vertical_spacing=0.03,
          row_heights=[0.7, 0.3]
      )

      # K线图
      fig.add_trace(go.Candlestick(
          x=stock_data['date'],
          open=stock_data['open'],
          high=stock_data['high'],
          low=stock_data['low'],
          close=stock_data['close'],
          name='K线'
      ), row=1, col=1)

      # 成交量柱状图
      fig.add_trace(go.Bar(
          x=stock_data['date'],
          y=stock_data['volume'],
          name='成交量'
      ), row=2, col=1)

      st.plotly_chart(fig, use_container_width=True)
  ```

---

## 决策5: FastAPI与Streamlit集成方案

### 问题描述
前端Streamlit需要与后端FastAPI通信。可选方案:直接HTTP调用、共享进程、数据库共享。

### 调研结果

**方案1: HTTP API调用(推荐)**
- 架构: Streamlit通过`requests`或`httpx`调用FastAPI端点
- 启动: 两个独立进程,FastAPI监听8000端口,Streamlit监听8501端口
- 优点: 前后端完全解耦,符合分层架构原则
- 缺点: 需要同时启动两个进程

**方案2: 共享进程(不推荐)**
- 架构: 在Streamlit中直接import backend模块,调用service层
- 优点: 无需启动FastAPI服务,部署简单
- 缺点: 违反分层架构,无法独立扩展

**方案3: 数据库共享(不推荐)**
- 架构: Streamlit和FastAPI各自操作SQLite数据库
- 优点: 解耦程度高
- 缺点: 无法实现实时信号计算,数据一致性问题

### 决策
**采用方案1: HTTP API调用**

### 理由
1. 符合宪法原则二(契约优先API设计)
2. 前后端可独立开发和测试
3. 未来可扩展为微服务架构

### 考虑的替代方案
- **方案2(共享进程)**: 被拒绝,违反分层架构
- **方案3(数据库共享)**: 被拒绝,无法实现实时计算

### 实现建议
- 在`frontend/services/api_client.py`中封装HTTP客户端:
  ```python
  import httpx

  class APIClient:
      def __init__(self, base_url: str = "http://localhost:8000"):
          self.base_url = base_url
          self.client = httpx.Client(timeout=10.0)

      def get_stocks(self, filters: dict = None) -> list:
          response = self.client.get(f"{self.base_url}/api/v1/stocks", params=filters)
          response.raise_for_status()
          return response.json()

      def get_stock_detail(self, stock_code: str) -> dict:
          response = self.client.get(f"{self.base_url}/api/v1/stocks/{stock_code}")
          response.raise_for_status()
          return response.json()
  ```
- 启动脚本`start.sh`:
  ```bash
  #!/bin/bash
  # 启动后端FastAPI
  cd backend && uvicorn app.main:app --reload --port 8000 &
  # 启动前端Streamlit
  cd frontend && streamlit run app.py --server.port 8501
  ```

---

## 决策6: MySQL数据库表结构设计

### 问题描述
系统需要缓存股票历史数据、信号计算结果,避免重复调用API。需设计MySQL表结构。

### 调研结果

**核心表设计**:
1. `stocks`: 股票基础信息(代码、名称、行业)
2. `daily_data`: 日线数据(日期、开高低收、成交量)
3. `fundamentals`: 基本面数据(ROE、营收增速、毛利率)
4. `news`: 新闻数据(标题、情绪标签、情绪得分)
5. `signals`: 交易信号(短期/中期/长期信号值、综合信号)
6. `northbound_flow`: 北向资金流向(日期、净流入金额)
7. `industry_index`: 行业指数(行业名称、日期、涨跌幅)

**索引策略**:
- `daily_data`: 复合索引`(stock_code, date)`,单列索引`(date)`
- `signals`: 复合索引`(stock_code, date)`,单列索引`(signal_value)`用于筛选
- `news`: 复合索引`(stock_code, publish_time)`,单列索引`(sentiment_label)`

**MySQL特性利用**:
- 使用InnoDB存储引擎(支持事务、外键)
- 使用`DECIMAL(10,2)`存储价格数据(避免浮点误差)
- 使用`TINYINT`存储枚举类型字段(如情绪标签: 1=利好,2=中性,3=利空,比ENUM更灵活)
- 使用`INDEX`加速查询,`UNIQUE INDEX`防止重复数据

### 决策
**采用上述7表设计,使用MySQL 8.0+,通过SQLAlchemy ORM管理**

### 理由
1. MySQL支持并发访问,可扩展至多用户场景
2. 符合项目宪法要求(项目使用MySQL作为核心数据库)
3. InnoDB引擎提供事务支持,确保数据一致性
4. 性能优于SQLite,适合处理大量历史数据(7年×100只股票)

### 考虑的替代方案
- **SQLite**: 被拒绝,不符合项目宪法技术栈要求
- **PostgreSQL**: 被拒绝,项目明确使用MySQL

### 实现建议
- 使用Docker部署MySQL 8.0容器(docker-compose.yml)
- 连接字符串: `mysql+pymysql://user:password@localhost:3306/qtrade`
- 使用Alembic管理数据库迁移(版本控制表结构变更)
- 配置`.env`文件:
  ```
  DATABASE_URL=mysql+pymysql://qtrade_user:password@localhost:3306/qtrade_db
  DATABASE_POOL_SIZE=5
  DATABASE_MAX_OVERFLOW=10
  ```
- 详细表结构设计见下一阶段`data-model.md`文档。

---

## 决策7: 回测框架选择

### 问题描述
系统需要验证策略有效性(胜率>55%、夏普>1.0、回撤<30%)。可选方案:自研回测引擎、使用Backtrader/Zipline等第三方库。

### 调研结果

**方案1: 自研回测引擎**
- 实现: 遍历历史信号,模拟买卖,计算收益率
- 优点: 逻辑简单,可控性强
- 缺点: 需要自行处理交易成本、滑点、资金管理

**方案2: Backtrader**
- 特点: 功能完善的回测框架,支持策略回测、指标计算
- 优点: 社区活跃,文档完善
- 缺点: 学习曲线陡峭,可能过度设计

**方案3: Vectorized Backtest(Pandas)**
- 原理: 使用Pandas向量化计算,避免for循环
- 优点: 速度快,适合信号类策略
- 缺点: 需要自行处理复杂逻辑

### 决策
**采用方案3: 基于Pandas的向量化回测,辅以自研逻辑**

### 理由
1. 本系统是信号类策略(非高频),向量化计算足够
2. 避免引入Backtrader复杂依赖
3. 实现简单,代码可控

### 实现建议
- 在`backend/services/backtest_service.py`中实现:
  ```python
  def run_backtest(signals: pd.DataFrame, prices: pd.DataFrame) -> dict:
      """
      向量化回测

      参数:
          signals: 信号DataFrame(columns: date, stock_code, signal)
          prices: 价格DataFrame(columns: date, stock_code, close)

      返回:
          {
              "win_rate": 胜率,
              "sharpe_ratio": 夏普比率,
              "max_drawdown": 最大回撤
          }
      """
      # 合并信号和价格
      merged = pd.merge(signals, prices, on=['date', 'stock_code'])

      # 计算收益率(次日买入,持有N日后卖出)
      merged['next_close'] = merged.groupby('stock_code')['close'].shift(-5)  # 5日后价格
      merged['return'] = (merged['next_close'] - merged['close']) / merged['close']

      # 筛选买入信号
      trades = merged[merged['signal'] > 0.6].copy()

      # 计算胜率
      win_rate = (trades['return'] > 0).sum() / len(trades)

      # 计算夏普比率
      sharpe = trades['return'].mean() / trades['return'].std() * np.sqrt(252)

      # 计算最大回撤
      cumulative = (1 + trades['return']).cumprod()
      drawdown = (cumulative - cumulative.cummax()) / cumulative.cummax()
      max_drawdown = drawdown.min()

      return {
          "win_rate": win_rate,
          "sharpe_ratio": sharpe,
          "max_drawdown": abs(max_drawdown)
      }
  ```

---

## 总结

所有技术决策已完成,无遗留的NEEDS CLARIFICATION项。主要决策如下:

| 决策项         | 选择方案                          | 关键理由                          |
|----------------|-----------------------------------|-----------------------------------|
| 数据源         | Tushare主(付费版),AkShare备       | 数据质量高,稳定可靠,用户已有付费账号 |
| VIX替代指标    | 上证指数20日滚动波动率            | 简单易实现,数据易获取             |
| 情绪分析       | 关键词规则(MVP),NLP模型(Phase 2)  | 快速上线,预留升级空间             |
| 图表库         | Plotly主,Altair备                 | 原生支持K线图,交互性强            |
| 前后端通信     | HTTP API调用                      | 符合分层架构,解耦合               |
| 数据库         | MySQL 8.0 + SQLAlchemy ORM        | 符合宪法要求,支持并发,性能强      |
| 回测框架       | Pandas向量化回测                  | 简单可控,适合信号策略             |

**下一步**: 进入Phase 1设计阶段,生成`data-model.md`、`contracts/`和`quickstart.md`。
