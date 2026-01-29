"""数据库初始化模块"""
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User
from app.core.security import get_password_hash, generate_random_password
from app.core.config import get_settings

settings = get_settings()


async def init_db_data(db: AsyncSession) -> None:
    """
    初始化数据库数据

    创建默认超级管理员用户

    Args:
        db: 数据库会话
    """
    # 检查是否已存在管理员
    result = await db.execute(
        select(User).where(User.email == "admin@example.com")
    )
    admin = result.scalar_one_or_none()

    if not admin:
        # 生成随机密码或使用固定密码
        admin_password = "admin123" if settings.is_development else generate_random_password(12)

        admin = User(
            email="admin@example.com",
            username="admin",
            hashed_password=get_password_hash(admin_password),
            is_superuser=True,
            is_active=True,
        )
        db.add(admin)
        await db.commit()
        await db.refresh(admin)

        print("✅ Created admin user")
        print(f"   Email: {admin.email}")
        print(f"   Password: {admin_password}")

        if settings.is_production:
            print("⚠️  Please change the admin password immediately!")
    else:
        print("ℹ️  Admin user already exists")
