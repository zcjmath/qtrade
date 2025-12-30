# QTrade 快速启动指南

## 📋 前置要求

1. **Python 3.9+**
2. **MySQL 8.0+** (运行中)
3. **Redis 7.0+** (运行中,可选)
4. **Tushare Token** (可选,用于真实数据)

---

## 🚀 快速启动 (5分钟)

### 1. 安装依赖

```bash
# 安装后端依赖
cd backend
pip install -r requirements.txt

# 安装前端依赖
cd ../frontend
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，填入数据库和Tushare配置
nano .env
```

### 3. 初始化数据库

```bash
# 执行数据库初始化脚本
mysql -u root -p < sql/init.sql

# 或直接使用完整建表脚本
mysql -u root -p qtrade < sql/create_tables.sql
```

### 4. 启动服务

```bash
# 终端1: 启动后端
bash start_backend.sh

# 终端2: 启动前端
bash start_frontend.sh
```

访问: http://localhost:8501

---

## 📊 初始化测试数据

```bash
cd backend
python scripts/init_data.py
```

---

## ⏰ 设置定时任务

```bash
# 添加到crontab
0 2 * * * cd /path/to/qtrade/backend && python scripts/update_data.py >> ../logs/cron.log 2>&1
```

---

## 📁 核心文件说明

- `sql/create_tables.sql` - 完整建表SQL (11张表)
- `backend/scripts/init_data.py` - 数据初始化脚本
- `backend/scripts/update_data.py` - 每日更新脚本
- `IMPLEMENTATION_STATUS.md` - 实现状态文档

---

**API文档**: http://localhost:8000/docs
