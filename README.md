# FastAPI Todo Template

> 生产级 FastAPI 项目模板 - 包含完整的认证系统、数据库迁移、RESTful API

## ✨ 特性

- 🔐 **多认证方式** - 账号密码、Google OAuth、飞书 OAuth
- 🗄️ **数据库迁移** - Alembic 自动迁移
- 📝 **完整 CRUD** - RESTful API 设计
- 🧪 **单元测试** - pytest 集成
- 📚 **自动文档** - Swagger UI 和 ReDoc
- 🐳 **Docker 支持** - 一键部署
- 🔒 **安全最佳实践** - JWT、密码哈希、CORS
- 📊 **日志系统** - 结构化日志
- ⚡ **异步支持** - 异步数据库操作

## 📁 项目结构

```
fastapi-todo-template/
├── app/
│   ├── api/              # API 路由
│   │   └── v1/           # API v1
│   │       ├── auth.py   # 认证接口
│   │       ├── todos.py  # Todo 接口
│   │       └── users.py  # 用户接口
│   ├── auth/             # 认证模块
│   │   ├── base.py       # 认证基类
│   │   ├── providers/    # 认证提供者
│   │   ├── manager.py    # 认证管理器
│   │   └── router.py     # 认证路由
│   ├── core/             # 核心配置
│   │   ├── config.py     # 配置管理
│   │   ├── security.py   # 安全工具
│   │   └── deps.py       # 依赖注入
│   ├── crud/             # CRUD 操作
│   │   ├── base.py       # 基础 CRUD
│   │   ├── user.py       # 用户 CRUD
│   │   └── todo.py       # Todo CRUD
│   ├── db/               # 数据库
│   │   ├── base.py       # Base 模型
│   │   ├── session.py    # 数据库会话
│   │   └── init_db.py    # 初始化数据
│   ├── models/           # 数据库模型
│   │   ├── user.py       # 用户模型
│   │   └── todo.py       # Todo 模型
│   ├── schemas/          # Pydantic 模型
│   │   ├── user.py       # 用户 Schema
│   │   ├── todo.py       # Todo Schema
│   │   └── token.py      # Token Schema
│   ├── main.py           # 应用入口
│   └── __init__.py
├── alembic/              # 数据库迁移
│   ├── versions/         # 迁移脚本
│   ├── env.py            # Alembic 配置
│   └── script.py.mako    # 迁移模板
├── tests/                # 测试
│   ├── conftest.py       # 测试配置
│   ├── test_auth.py      # 认证测试
│   └── test_todos.py     # Todo 测试
├── .env.example          # 环境变量示例
├── .env.dev              # 开发环境
├── .env.test             # 测试环境
├── .gitignore
├── alembic.ini           # Alembic 配置
├── docker-compose.yml    # Docker Compose
├── Dockerfile            # Docker 镜像
├── Makefile              # 自动化命令
├── pytest.ini            # Pytest 配置
├── requirements.txt      # 依赖列表
└── run.sh                # 启动脚本
```

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone <your-repo>
cd fastapi-todo-template
```

### 2. 安装依赖

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env.dev

# 编辑配置
vim .env.dev
```

### 4. 初始化数据库

```bash
# 创建数据库迁移
alembic revision --autogenerate -m "Initial migration"

# 执行迁移
alembic upgrade head
```

### 5. 启动应用

```bash
# 方式 1: 使用启动脚本
chmod +x run.sh
./run.sh dev

# 方式 2: 直接运行
uvicorn app.main:app --reload --env-file .env.dev
```

### 6. 访问 API

- **API 文档**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **健康检查**: http://localhost:8000/health

## 📖 API 文档

### 认证接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/auth/methods` | 获取可用登录方式 |
| POST | `/api/v1/auth/login/password` | 账号密码登录 |
| GET | `/api/v1/auth/login/{provider}` | OAuth 登录 |
| POST | `/api/v1/auth/callback/{provider}` | OAuth 回调 |

### Todo 接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | `/api/v1/todos` | 获取 Todo 列表 | ✅ |
| POST | `/api/v1/todos` | 创建 Todo | ✅ |
| GET | `/api/v1/todos/{id}` | 获取 Todo 详情 | ✅ |
| PUT | `/api/v1/todos/{id}` | 更新 Todo | ✅ |
| DELETE | `/api/v1/todos/{id}` | 删除 Todo | ✅ |

详细文档请访问: http://localhost:8000/docs

## 🛠️ 开发指南

### 添加新的认证方式

1. 在 `app/auth/providers/` 创建新文件
2. 继承 `AuthProviderInterface`
3. 在 `app/core/config.py` 添加枚举
4. 在 `app/auth/manager.py` 注册

### 添加新的模型

1. 在 `app/models/` 创建模型文件
2. 继承 `Base`
3. 生成迁移: `alembic revision --autogenerate -m "Add new model"`
4. 执行迁移: `alembic upgrade head`

### 添加新的 API

1. 在 `app/schemas/` 定义 Pydantic 模型
2. 在 `app/crud/` 实现 CRUD 操作
3. 在 `app/api/v1/` 创建路由
4. 在 `app/main.py` 注册路由

## 🧪 测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_todos.py

# 生成覆盖率报告
pytest --cov=app --cov-report=html

# 查看覆盖率
open htmlcov/index.html
```

## 📦 部署

### Docker

```bash
# 构建镜像
docker build -t fastapi-todo .

# 运行容器
docker run -p 8000:8000 --env-file .env.prod fastapi-todo

# 使用 Docker Compose
docker-compose up -d
```

### 手动部署

```bash
# 拉取代码
git pull origin main

# 安装依赖
pip install -r requirements.txt

# 执行迁移
alembic upgrade head

# 启动服务
./run.sh prod
```

## 🔧 配置说明

### 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DATABASE_URL` | 数据库连接 | `sqlite+aiosqlite:///./todos.db` |
| `SECRET_KEY` | JWT 密钥 | - |
| `ENABLED_AUTH_PROVIDERS` | 启用的认证方式 | `["password"]` |
| `DEBUG` | 调试模式 | `false` |
| `CORS_ORIGINS` | CORS 允许源 | `[]` |

### 认证提供者配置

**Google OAuth**
- `GOOGLE_CLIENT_ID`: Google 客户端 ID
- `GOOGLE_CLIENT_SECRET`: Google 客户端密钥

**飞书 OAuth**
- `FEISHU_APP_ID`: 飞书应用 ID
- `FEISHU_APP_SECRET`: 飞书应用密钥

## 📝 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📮 联系方式

- Email: your-email@example.com
- GitHub: your-github

---

**Made with ❤️ using FastAPI**
