"""Google OAuth 认证"""
from typing import Dict, Any
import httpx
from urllib.parse import urlencode
from app.auth.base import AuthProviderInterface, UserInfo
from app.core.config import Settings


class GoogleProvider(AuthProviderInterface):
    """Google OAuth 登录"""

    AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
    TOKEN_URL = "https://oauth2.googleapis.com/token"
    USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"

    async def get_login_url(self) -> str:
        """获取 Google 登录 URL"""
        params = {
            "client_id": self.config.GOOGLE_CLIENT_ID,
            "redirect_uri": self.config.GOOGLE_REDIRECT_URI,
            "response_type": "code",
            "scope": "openid email profile",
            "access_type": "offline",
        }
        return f"{self.AUTH_URL}?{urlencode(params)}"

    async def exchange_token(self, code: str, db) -> UserInfo:
        """
        用授权码换取用户信息

        Args:
            code: 授权码
            db: 数据库会话

        Returns:
            UserInfo: 用户信息

        Raises:
            ValueError: 认证失败
        """
        from app.crud.user import crud_user

        async with httpx.AsyncClient() as client:
            # 1. 用 code 换取 access_token
            token_response = await client.post(
                self.TOKEN_URL,
                data={
                    "code": code,
                    "client_id": self.config.GOOGLE_CLIENT_ID,
                    "client_secret": self.config.GOOGLE_CLIENT_SECRET,
                    "redirect_uri": self.config.GOOGLE_REDIRECT_URI,
                    "grant_type": "authorization_code",
                }
            )
            token_data = token_response.json()

            if "error" in token_data:
                raise ValueError(f"Google 认证失败: {token_data.get('error_description')}")

            # 2. 用 access_token 获取用户信息
            userinfo_response = await client.get(
                self.USERINFO_URL,
                headers={"Authorization": f"Bearer {token_data['access_token']}"}
            )
            user_data = userinfo_response.json()

        # 3. 获取或创建本地用户
        user = await self._get_or_create_user(db, user_data)

        return UserInfo(
            id=str(user.id),
            username=user.username,
            email=user.email,
            avatar=user_data.get("picture"),
            is_active=user.is_active,
            is_superuser=user.is_superuser,
            raw_data=user_data
        )

    async def authenticate(self, **credentials) -> UserInfo:
        """Google 登录请使用 OAuth 流程"""
        raise NotImplementedError("Google 登录请使用 OAuth 流程")

    async def _get_or_create_user(self, db, google_data: Dict[str, Any]):
        """根据 Google 信息获取或创建用户"""
        from app.crud.user import crud_user
        from app.core.security import get_password_hash
        import secrets

        email = google_data.get("email")
        if not email:
            raise ValueError("无法获取用户邮箱")

        # 查找现有用户
        user = await crud_user.get_by_email(db, email=email)

        if not user:
            # 创建新用户
            random_password = secrets.token_urlsafe(32)
            user = await crud_user.create(
                db,
                obj_in={
                    "email": email,
                    "username": google_data.get("email", "").split("@")[0],
                    "password": random_password
                }
            )

        return user
