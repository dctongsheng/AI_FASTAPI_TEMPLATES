#!/bin/bash

# FastAPI Todo 启动脚本

set -e

# 默认环境
ENVIRONMENT=${1:-development}

echo "======================================"
echo "  FastAPI Todo Application"
echo "======================================"
echo ""

# 检查环境文件
if [ -f ".env.$ENVIRONMENT" ]; then
    echo "📄 加载环境配置: .env.$ENVIRONMENT"
    export $(cat .env.$ENVIRONMENT | grep -v '^#' | xargs)
elif [ -f ".env" ]; then
    echo "📄 加载环境配置: .env"
    export $(cat .env | grep -v '^#' | xargs)
else
    echo "❌ 未找到环境配置文件"
    exit 1
fi

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "⚠️  虚拟环境不存在，正在创建..."
    python -m venv venv
    echo "✅ 虚拟环境已创建"
fi

# 激活虚拟环境
echo "🔧 激活虚拟环境..."
source venv/bin/activate

# 安装依赖
if [ "$ENVIRONMENT" = "development" ]; then
    echo "📦 检查依赖..."
    pip install -q -r requirements.txt
fi

# 执行数据库迁移
if [ "$ENVIRONMENT" = "development" ]; then
    echo "🗄️  检查数据库迁移..."
    alembic upgrade head
fi

# 启动应用
echo ""
echo "🚀 启动应用 ($ENVIRONMENT)..."
echo "======================================"
echo ""

if [ "$ENVIRONMENT" = "production" ]; then
    uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 4
else
    uvicorn app.main:app --reload --host 0.0.0.0 --port ${PORT:-8000}
fi
