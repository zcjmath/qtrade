# AI量化交易系统 - 快速入门指南

## 系统要求

### 必需环境
- **Python**: 3.11+ (推荐使用 3.11.x)
- **MySQL**: 8.0+ (用于主数据库)
- **操作系统**: macOS / Linux / Windows (支持WSL)

### 可选环境
- **Redis**: 7.0+ (可选,用于缓存加速)
- **Docker**: 20.10+ (可选,用于容器化部署)

---

## 安装步骤

### 1. 克隆项目

```bash
git clone <repository-url>
cd qtrade
```

### 2. 创建Python虚拟环境

```bash
# 使用venv
python3.11 -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# 或使用conda
conda create -n qtrade python=3.11
conda activate qtrade
```

### 3. 安装依赖

```bash
pip install --upgrade pip
pip install -r backend/requirements.txt
pip install -r frontend/requirements.txt
```

**核心依赖清单**:
```txt
# Backend (backend/requirements.txt)
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
pymysql==1.1.0
alembic==1.12.1
pydantic==2.5.0
pydantic-settings==2.1.0
tushare==1.4.0        # 主数据源(付费版)
akshare==1.12.0       # 备用数据源
pandas==2.1.3
numpy==1.26.2
python-dotenv==1.0.0

# Optional
redis==5.0.1

# Frontend (frontend/requirements.txt)
streamlit==1.29.0
plotly==5.18.0
requests==2.31.0
pandas==2.1.3
```

---

## 数据库初始化

### 步骤1: 创建MySQL数据库

```bash
# 登录MySQL
mysql -u root -p

# 创建数据库
CREATE DATABASE qtrade CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# 创建用户(可选,推荐)
CREATE USER 'qtrade_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON qtrade.* TO 'qtrade_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 步骤2: 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑.env文件
vim .env  # 或使用其他编辑器
```

**.env 配置示例**:
```env
# 数据库配置
DATABASE_URL=mysql+pymysql://qtrade_user:your_password@localhost:3306/qtrade

# Tushare Token (必需,主数据源)
TUSHARE_TOKEN=your_tushare_paid_token_here

# 数据源配置
DATA_SOURCE=tushare  # 主数据源(tushare|akshare), 默认tushare

# Redis配置 (可选)
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# 应用配置
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
FRONTEND_PORT=8501
DEBUG=true

# 交易参数
VIX_THRESHOLD=30
DATA_START_DATE=2018-01-01
```

**获取Tushare Token** (必需):
1. 访问 https://tushare.pro/register
2. 注册账号并完成实名认证
3. 购买付费套餐(推荐积分2000+或VIP会员)
4. 在用户中心获取Token
5. 将Token填入`.env`文件的`TUSHARE_TOKEN`字段
6. 注意: 本系统优先使用Tushare付费版(数据质量更高),AkShare作为容错备用

### 步骤3: 运行数据库迁移

```bash
cd backend

# 初始化Alembic (首次运行)
alembic init alembic

# 生成迁移脚本
alembic revision --autogenerate -m "Initial schema"

# 执行迁移
alembic upgrade head

# 验证表创建
mysql -u qtrade_user -p qtrade -e "SHOW TABLES;"
```

**预期输出**:
```
+-------------------+
| Tables_in_qtrade  |
+-------------------+
| alembic_version   |
| daily_data        |
| fundamentals      |
| industry_index    |
| news              |
| northbound_flow   |
| signals           |
| stocks            |
+-------------------+
```

---

## 启动应用

### 方式一: 分别启动后端和前端 (开发模式)

#### 启动后端服务

```bash
# 在项目根目录
cd backend

# 启动FastAPI服务 (带热重载)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**启动成功标志**:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [xxxxx] using WatchFiles
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**API文档访问**:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

#### 启动前端服务 (新终端)

```bash
# 在项目根目录
cd frontend

# 启动Streamlit应用
streamlit run app.py --server.port 8501
```

**启动成功标志**:
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

### 方式二: 使用Docker Compose (生产模式)

```bash
# 构建并启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

**docker-compose.yml 示例**:
```yaml
version: '3.8'
services:
  mysql:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: rootpassword
      MYSQL_DATABASE: qtrade
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    depends_on:
      - mysql
    env_file:
      - .env

  frontend:
    build: ./frontend
    ports:
      - "8501:8501"
    depends_on:
      - backend
    environment:
      BACKEND_URL: http://backend:8000

volumes:
  mysql_data:
```

---

## 功能验证

### 1. 访问前端仪表盘

打开浏览器访问: **http://localhost:8501**

**预期界面**:
```
╔══════════════════════════════════════════════════════════════╗
║  ⚠️ 市场风险警示: VIX指数 35.2 (高波动)                      ║
╠══════════════════════════════════════════════════════════════╣
║  [ 0.0 ━━━━●━━━━ 1.0 ]  [✓金融] [✓医药]  [排序: 信号值↓]     ║
╠══════════════════════════════════════════════════════════════╣
║  股票代码 | 股票名称 | 行业   | 信号值 | 操作               ║
║  -------- | -------- | ------ | ------ | ------------------ ║
║  600519   | 贵州茅台 | 白酒   | 0.87   | [📊详情]           ║
║  000001   | 平安银行 | 银行   | 0.76   | [📊详情]           ║
╚══════════════════════════════════════════════════════════════╝
```

### 2. 测试核心功能

#### 功能1: 查看VIX风险警示
- **条件**: VIX指数 > 30
- **验证**: 顶部出现红色警示条
- **API调用**: `GET http://localhost:8000/api/v1/vix`

#### 功能2: 筛选股票列表
- **操作**: 拖动信号值滑块至 0.6-1.0
- **验证**: 表格仅显示高信号值股票
- **API调用**: `GET http://localhost:8000/api/v1/stocks?signal_min=0.6&signal_max=1.0`

#### 功能3: 查看股票详情
- **操作**: 点击任意股票的"📊详情"按钮
- **验证**: 弹出模态框显示K线图、基本面数据、新闻列表
- **API调用**:
  - `GET http://localhost:8000/api/v1/stocks/{stock_code}`
  - `GET http://localhost:8000/api/v1/news?stock_code={stock_code}`

#### 功能4: 手动计算信号
- **操作**: 在侧边栏选择股票代码,点击"计算信号"
- **验证**: 返回短期/中期/长期信号值和综合信号
- **API调用**: `POST http://localhost:8000/api/v1/signals/calculate`

### 3. API健康检查

```bash
# 检查后端健康状态
curl http://localhost:8000/health

# 预期响应
{
  "status": "healthy",
  "database": "connected",
  "timestamp": "2025-12-19T10:30:00Z"
}
```

### 4. 数据初始化验证

```bash
# 检查股票数据是否已加载
curl http://localhost:8000/api/v1/stocks | jq '.total'

# 预期: 返回数字 > 0 (如: 4500)

# 检查每日数据是否存在
mysql -u qtrade_user -p qtrade -e "SELECT COUNT(*) FROM daily_data;"

# 预期: 返回 > 0
```

---

## 常见问题排查

### 问题1: 数据库连接失败

**错误信息**:
```
sqlalchemy.exc.OperationalError: (pymysql.err.OperationalError) (2003, "Can't connect to MySQL server")
```

**解决方案**:
```bash
# 1. 检查MySQL是否运行
sudo systemctl status mysql  # Linux
brew services list           # macOS

# 2. 验证数据库凭据
mysql -u qtrade_user -p qtrade

# 3. 检查.env文件DATABASE_URL格式
# 正确格式: mysql+pymysql://user:password@host:port/database
```

### 问题2: 前端无法连接后端

**错误信息**: `ConnectionError: Failed to connect to http://localhost:8000`

**解决方案**:
```bash
# 1. 确认后端已启动
curl http://localhost:8000/health

# 2. 检查端口占用
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# 3. 检查防火墙设置
sudo ufw allow 8000  # Linux
```

### 问题3: Tushare数据获取失败

**错误信息**: `TushareError: 权限不足或Token无效`

**解决方案**:
```bash
# 1. 检查Token是否有效
# 登录 https://tushare.pro 查看账号状态

# 2. 检查积分或套餐是否过期
# 付费账号需要保持有效期内

# 3. 验证Token配置
# 确保.env中TUSHARE_TOKEN正确填写

# 4. 切换到AkShare备用源(临时方案)
# 在.env中设置DATA_SOURCE=akshare

# 5. 更新Tushare版本
pip install --upgrade tushare
```

### 问题4: Streamlit页面空白

**解决方案**:
```bash
# 1. 清除缓存
streamlit cache clear

# 2. 重启Streamlit
# Ctrl+C 停止,然后重新运行
streamlit run app.py --server.port 8501

# 3. 检查浏览器控制台错误 (F12)
```

### 问题5: 数据库迁移失败

**错误信息**: `alembic.util.exc.CommandError: Target database is not up to date`

**解决方案**:
```bash
# 1. 检查当前版本
alembic current

# 2. 查看迁移历史
alembic history

# 3. 强制升级到最新版本
alembic upgrade head

# 4. 如需重置数据库
alembic downgrade base
alembic upgrade head
```

---

## 开发工作流

### 添加新API端点

1. **定义Schema** (`backend/app/schemas/`)
```python
# backend/app/schemas/example.py
from pydantic import BaseModel

class ExampleRequest(BaseModel):
    param1: str
    param2: int

class ExampleResponse(BaseModel):
    result: str
```

2. **创建Service** (`backend/app/services/`)
```python
# backend/app/services/example_service.py
def process_example(param1: str, param2: int) -> str:
    return f"Processed {param1} with {param2}"
```

3. **添加路由** (`backend/app/api/v1/`)
```python
# backend/app/api/v1/example.py
from fastapi import APIRouter
router = APIRouter()

@router.post("/example", response_model=ExampleResponse)
async def create_example(request: ExampleRequest):
    result = process_example(request.param1, request.param2)
    return ExampleResponse(result=result)
```

4. **注册路由** (`backend/app/main.py`)
```python
from app.api.v1 import example
app.include_router(example.router, prefix="/api/v1", tags=["example"])
```

### 数据库模型变更

```bash
# 1. 修改模型 (backend/app/models/*.py)
# 2. 生成迁移脚本
alembic revision --autogenerate -m "Add new column"

# 3. 审查生成的迁移文件 (alembic/versions/*.py)
# 4. 执行迁移
alembic upgrade head

# 5. 回滚 (如需)
alembic downgrade -1
```

---

## 性能优化建议

### 1. 启用Redis缓存

```bash
# 安装Redis
brew install redis      # macOS
sudo apt install redis  # Ubuntu

# 启动Redis
redis-server

# 在.env中配置
REDIS_HOST=localhost
REDIS_PORT=6379
```

**缓存使用示例**:
```python
# backend/app/services/cache_service.py
import redis
r = redis.Redis(host='localhost', port=6379, db=0)

def get_cached_stocks():
    cached = r.get('stocks_list')
    if cached:
        return json.loads(cached)
    # ... fetch from database
    r.setex('stocks_list', 3600, json.dumps(data))  # 1小时过期
```

### 2. 数据库索引优化

```sql
-- 复合索引 (stock_code + trade_date)
CREATE INDEX idx_daily_data_code_date ON daily_data(stock_code, trade_date DESC);

-- 行业索引
CREATE INDEX idx_stocks_industry ON stocks(industry);

-- 信号查询索引
CREATE INDEX idx_signals_value_date ON signals(signal_value DESC, calculate_date DESC);
```

### 3. API分页

```python
# backend/app/api/v1/stocks.py
@router.get("/stocks")
async def get_stocks(
    page: int = 1,
    page_size: int = 50,
    db: Session = Depends(get_db)
):
    offset = (page - 1) * page_size
    stocks = db.query(Stock).offset(offset).limit(page_size).all()
    return {"items": stocks, "page": page, "page_size": page_size}
```

---

## 下一步

1. **阅读完整文档**:
   - [技术方案](./plan.md)
   - [数据模型](./data-model.md)
   - [API契约](./contracts/api-contract.md)

2. **开始开发**: 等待 `tasks.md` 生成后,按优先级逐一实现

3. **运行测试**:
```bash
# 单元测试
pytest backend/tests/ -v

# 集成测试
pytest backend/tests/integration/ -v

# 覆盖率报告
pytest --cov=backend/app --cov-report=html
```

4. **生产部署**: 参考 [plan.md](./plan.md) 中的K8s部署方案

---

## 技术支持

- **文档**: 查看 `specs/001-ai-quant-trading/` 目录下所有文档
- **问题**: 在项目仓库提交Issue
- **贡献**: 遵循项目宪法 `.specify/memory/constitution.md` 中的规范

**快速入门完成!** 🎉 您现在可以开始使用AI量化交易系统了。
