# Python 全栈项目代码结构
my-python-fullstack-project/
├── README.md
├── docker-compose.yml
├── .env.example
├── .gitignore
├── requirements.txt
├── backend/                    # 后端服务
│   ├── app/                    # 应用核心
│   │   ├── __init__.py
│   │   ├── main.py             # FastAPI应用入口
│   │   ├── config.py           # 配置文件
│   │   ├── dependencies.py     # 依赖注入
│   │   └── database.py         # 数据库连接
│   ├── models/                 # 数据模型
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── product.py
│   │   └── base.py
│   ├── schemas/                # Pydantic模式（数据验证）
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── product.py
│   │   └── response.py
│   ├── api/                    # API路由
│   │   ├── __init__.py
│   │   ├── deps.py
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── auth.py
│   │       ├── users.py
│   │       └── products.py
│   ├── services/               # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── user_service.py
│   │   └── product_service.py
│   └── core/                   # 核心功能
│       ├── __init__.py
│       ├── security.py         # 安全相关
│       ├── auth.py             # 认证逻辑
│       └── exceptions.py       # 异常处理
├── frontend/                   # 前端应用
│   ├── app.py                  # 应用入口
│   ├── pages/                  # 页面组件
│   │   ├── home.py
│   │   └── user_list.py
│   ├── components/             # 可复用组件
│   │   ├── header.py
│   │   └── footer.py
│   └── services/               # API服务层
│       ├── __init__.py
│       ├── user_service.py
│       └── product_service.py
├── tests/                      # 测试代码
│   ├── backend/
│   └── frontend/
└── docs/                       # 文档


## 职责划分：
models/：数据模型，定义数据库结构
schemas/：API数据验证，确保输入输出格式正确
api/：定义API端点，实现路由
services/：业务逻辑，避免在API层写复杂逻辑
core/：核心功能，如安全、认证、异常处理
# 技术栈选择：
后端：FastAPI（高性能异步框架）+ Mysql + Redis
前端：Streamlit
部署：Docker + Kubernetes

# 环境管理：
使用poetry或venv管理依赖，requirements.txt和pyproject.toml配合