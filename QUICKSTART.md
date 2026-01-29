# 快速开始指南

## 📋 前置要求

- Python 3.11+
- pip
- Git（可选）

## 🚀 5 分钟快速启动

### 1. 安装依赖

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境

```bash
# 复制环境变量模板
cp .env.example .env.dev

# 编辑配置（可选，使用默认配置也可以）
vim .env.dev
```

### 3. 初始化数据库

```bash
# 创建数据库迁移
alembic revision --autogenerate -m "Initial migration"

# 执行迁移
alembic upgrade head
```

### 4. 启动应用

```bash
# 方式 1: 使用 Makefile
make dev

# 方式 2: 使用启动脚本
chmod +x run.sh
./run.sh development

# 方式 3: 直接运行
uvicorn app.main:app --reload --env-file .env.dev
```

### 5. 访问 API

打开浏览器访问:
- **API 文档**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **健康检查**: http://localhost:8000/health

## 📝 基本使用

### 1. 创建管理员账户

应用启动时会自动创建管理员账户:
- **Email**: admin@example.com
- **Password**: admin123 (开发环境)

⚠️ **生产环境请立即修改密码！**

### 2. 登录获取 Token

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login/password" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"
```

响应:
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 86400
}
```

### 3. 创建 Todo

```bash
curl -X POST "http://localhost:8000/api/v1/todos" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "完成 FastAPI 项目",
    "description": "创建一个完整的 Todo 应用",
    "priority": "high"
  }'
```

### 4. 获取 Todo 列表

```bash
curl -X GET "http://localhost:8000/api/v1/todos" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 🧪 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_todos.py

# 生成覆盖率报告
pytest --cov=app --cov-report=html

# 查看覆盖率
open htmlcov/index.html
```

## 🐳 Docker 部署

### 使用 Docker Compose（推荐）

```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f app

# 停止服务
docker-compose down

# 停止并删除数据
docker-compose down -v
```

### 使用 Docker

```bash
# 构建镜像
docker build -t fastapi-todo .

# 运行容器
docker run -p 8000:8000 --env-file .env fastapi-todo
```

## 📚 下一步

- 📖 阅读 [完整文档](README.md)
- 🔧 查看 [配置说明](README.md#-配置说明)
- 🌍 了解 [部署选项](README.md#-部署)
- 🧪 查看 [测试示例](tests/)

## ❓ 常见问题

### 1. 数据库连接失败

**SQLite**: 确保有写入权限
```bash
chmod +w todos.db
```

**PostgreSQL**: 确保数据库已创建
```bash
createdb todos
```

### 2. 端口被占用

修改 `.env.dev` 中的端口:
```bash
PORT=9000
```

### 3. 依赖安装失败

使用国内镜像:
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 4. Alembic 迁移失败

删除数据库重新开始:
```bash
rm todos.db
alembic upgrade head
```

## 🆘 获取帮助

- 📧 Email: your-email@example.com
- 🐛 Issues: GitHub Issues
- 📖 文档: [完整文档](README.md)

---

**祝你使用愉快！** 🎉
