# 🚀 QTrade 快速启动指南

**版本**: MVP v1.0
**预计启动时间**: 5分钟

---

## ⚡ 3步快速启动

### 步骤1: 配置环境 (1分钟)

```bash
# 复制环境变量模板
cp .env.example .env

# 可选: 编辑.env填入真实的Tushare Token
# vim .env  (当前使用模拟数据，可跳过)
```

### 步骤2: 启动后端 (2分钟)

打开第一个终端窗口：

```bash
# 方式A: 使用启动脚本 (推荐)
./start_backend.sh

# 方式B: 手动启动
cd backend
pip3 install -r requirements.txt
python3 -m uvicorn app.main:app --reload
```

**验证**: 访问 http://localhost:8000/docs 查看API文档

### 步骤3: 启动前端 (2分钟)

打开第二个终端窗口：

```bash
# 方式A: 使用启动脚本 (推荐)
./start_frontend.sh

# 方式B: 手动启动
cd frontend
pip3 install -r requirements.txt
python3 -m streamlit run app.py
```

**验证**: 访问 http://localhost:8501 查看量化看板

---

## 🎯 快速演示

### 1. 查看股票看板 (30秒)

1. 打开 http://localhost:8501
2. 查看顶部的VIX风险警示
3. 浏览股票列表（显示10只模拟股票）
4. 观察"买入/持有/卖出"建议的颜色标记

### 2. 筛选功能 (1分钟)

1. **信号值筛选**:
   - 拖动"信号值范围"滑块至 0.6-1.0
   - 只显示高信号股票

2. **行业筛选**:
   - 选择"半导体"行业
   - 只显示该行业股票

3. **排序**:
   - 选择"短期信号↓"
   - 按短期信号降序排列

### 3. API测试 (1分钟)

```bash
# 健康检查
curl http://localhost:8000/health

# 获取股票列表
curl http://localhost:8000/api/v1/stocks?limit=5

# 获取VIX值
curl http://localhost:8000/api/v1/vix

# 筛选高信号股票
curl "http://localhost:8000/api/v1/stocks?signal_min=0.6"
```

---

## 📊 功能说明

### VIX风险警示

- **绿色**: VIX < 24 (市场正常)
- **黄色**: 24 ≤ VIX < 30 (波动偏高)
- **红色**: VIX ≥ 30 (波动过高，建议暂停交易)

### 信号值说明

- **短期信号** (0-3个月): 技术面 + 新闻情绪
- **中期信号** (3-12个月): 基本面 + 资金流向
- **长期信号** (1年以上): 价值因子 (专利/研发/ESG)
- **综合信号**: 40% × 短期 + 30% × 中期 + 30% × 长期

### 交易建议

- 🔴 **买入**: 综合信号 > 0.6
- 🟠 **持有**: 0.3 ≤ 综合信号 ≤ 0.6
- 🟢 **卖出**: 综合信号 < 0.3

---

## 🔧 常见问题

### Q1: 端口被占用

**错误**: `Address already in use`

**解决**:
```bash
# 查找占用8000端口的进程
lsof -ti:8000 | xargs kill -9

# 查找占用8501端口的进程
lsof -ti:8501 | xargs kill -9
```

### Q2: 依赖安装失败

**错误**: `pip install` 失败

**解决**:
```bash
# 升级pip
python3 -m pip install --upgrade pip

# 使用国内镜像
pip3 install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### Q3: 看板无数据

**原因**: 后端未启动或连接失败

**解决**:
1. 确保后端已启动 (http://localhost:8000/health 返回200)
2. 检查前端控制台错误信息
3. 重新启动前端

### Q4: MySQL/Redis错误

**说明**: MVP版本使用模拟数据，不需要MySQL/Redis

**可选**: 如需真实数据库
```bash
# 启动MySQL
brew services start mysql  # macOS
mysql -u root -p < sql/init.sql

# 启动Redis
brew services start redis  # macOS
redis-cli ping  # 验证
```

---

## 📚 下一步

### 探索功能

1. **查看API文档**:
   - http://localhost:8000/docs
   - 测试各个API端点

2. **修改筛选条件**:
   - 尝试不同的信号范围
   - 切换不同的行业
   - 改变排序方式

3. **查看代码**:
   - `backend/app/api/v1/` - API路由
   - `frontend/components/` - UI组件
   - `backend/app/services/` - 业务逻辑

### 配置真实数据源

1. 注册Tushare Pro账号: https://tushare.pro
2. 获取Token
3. 编辑`.env`文件:
   ```
   TUSHARE_TOKEN=你的token
   ```
4. 重启后端服务

### 继续开发

参考文档:
- `IMPLEMENTATION_STATUS.md` - 实施指南
- `MVP_DELIVERY_REPORT.md` - 交付报告
- `specs/001-ai-quant-trading/tasks.md` - 任务清单

下一步开发: Phase 4 短期信号计算

---

## 🎉 成功！

如果看到以下界面，说明启动成功：

**后端**:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

**前端**:
```
  You can now view your Streamlit app in your browser.
  Local URL: http://localhost:8501
```

**看板**:
- 顶部显示VIX风险警示
- 中间显示筛选控制栏
- 下方显示股票列表表格

---

**提示**: 第一次启动可能需要安装依赖，请耐心等待。

**帮助**: 遇到问题请查看 README.md 或 MVP_DELIVERY_REPORT.md
