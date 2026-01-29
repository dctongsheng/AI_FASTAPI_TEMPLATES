.PHONY: help dev prod test migrate upgrade downgrade reset-db format lint clean

help:
	@echo "FastAPI Todo Template - 可用命令:"
	@echo ""
	@echo "  make dev         - 启动开发服务器"
	@echo "  make prod        - 启动生产服务器"
	@echo "  make test        - 运行测试"
	@echo "  make migrate     - 生成数据库迁移"
	@echo "  make upgrade     - 升级数据库"
	@echo "  make downgrade   - 降级数据库"
	@echo "  make reset-db    - 重置数据库"
	@echo "  make format      - 格式化代码"
	@echo "  make lint        - 代码检查"
	@echo "  make clean       - 清理临时文件"

dev:
	@echo "🚀 启动开发服务器..."
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --env-file .env.dev

prod:
	@echo "🚀 启动生产服务器..."
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4

test:
	@echo "🧪 运行测试..."
	pytest tests/ -v --cov=app --cov-report=html --cov-report=term

migrate:
	@echo "📝 生成数据库迁移..."
	alembic revision --autogenerate -m "$(msg)"

upgrade:
	@echo "⬆️  升级数据库..."
	alembic upgrade head

downgrade:
	@echo "⬇️  降级数据库..."
	alembic downgrade -1

reset-db:
	@echo "🔄 重置数据库..."
	alembic downgrade base
	alembic upgrade head

format:
	@echo "🎨 格式化代码..."
	black app/
	isort app/

lint:
	@echo "🔍 代码检查..."
	flake8 app/
	mypy app/

clean:
	@echo "🧹 清理临时文件..."
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.coverage" -delete
	rm -rf htmlcov/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
