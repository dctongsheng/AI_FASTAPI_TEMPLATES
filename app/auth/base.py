"""认证基类模块"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from pydantic import BaseModel
from app.core.config import Settings


class UserInfo(BaseModel):
    """用户信息"""
    id: str
    username: str
    email: Optional[str] = None
    avatar: Optional[str] = None
    is_active: bool = True
    is_superuser: bool = False
    raw_data: Optional[Dict[str, Any]] = None


class AuthProviderInterface(ABC):
    """认证提供者抽象接口"""

    def __init__(self, config: Settings):
        self.config = config
        self.name = self.__class__.__name__

    @abstractmethod
    async def authenticate(self, **credentials) -> UserInfo:
        """
        执行认证，返回用户信息

        Args:
            **credentials: 认证凭据

        Returns:
            UserInfo: 用户信息

        Raises:
            ValueError: 认证失败
        """
        pass

    @abstractmethod
    async def get_login_url(self) -> str:
        """
        获取登录 URL（用于 OAuth）
        账号密码登录返回空字符串

        Returns:
            str: 登录 URL
        """
        pass

    @abstractmethod
    async def exchange_token(self, token: str) -> UserInfo:
        """
        交换临时 token 为用户信息（OAuth 回调）
        账号密码登录抛出异常

        Args:
            token: 临时令牌

        Returns:
            UserInfo: 用户信息

        Raises:
            NotImplementedError: 不支持此操作
        """
        pass

    def is_enabled(self) -> bool:
        """检查此提供者是否启用"""
        from app.core.config import AuthProvider

        provider_map = {
            "PasswordProvider": AuthProvider.PASSWORD,
            "GoogleProvider": AuthProvider.GOOGLE,
            "FeishuProvider": AuthProvider.FEISHU,
        }

        auth_type = provider_map.get(self.name)
        return auth_type in self.config.ENABLED_AUTH_PROVIDERS
