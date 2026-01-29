"""账号密码认证"""
from app.auth.base import AuthProviderInterface, UserInfo
from app.core.config import Settings


class PasswordProvider(AuthProviderInterface):
    """账号密码登录"""

    async def authenticate(self, username: str, password: str, db, **kwargs) -> UserInfo:
        """
        验证用户名密码

        Args:
            username: 用户名
            password: 密码
            db: 数据库会话

        Returns:
            UserInfo: 用户信息

        Raises:
            ValueError: 认证失败
        """
        from app.crud.user import crud_user

        # 验证用户名密码
        user = await crud_user.authenticate(db, username=username, password=password)

        if not user:
            raise ValueError("用户名或密码错误")

        return UserInfo(
            id=str(user.id),
            username=user.username,
            email=user.email,
            is_active=user.is_active,
            is_superuser=user.is_superuser
        )

    async def get_login_url(self) -> str:
        """账号密码不需要跳转 URL"""
        return ""

    async def exchange_token(self, token: str) -> UserInfo:
        """账号密码登录不支持 token 交换"""
        raise NotImplementedError("账号密码登录不支持 token 交换")
