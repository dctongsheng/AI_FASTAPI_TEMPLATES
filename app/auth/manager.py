"""认证管理器模块"""
from typing import Dict, List, Type
from app.auth.base import AuthProviderInterface
from app.auth.providers.password import PasswordProvider
from app.auth.providers.google import GoogleProvider
from app.core.config import Settings, get_settings


class AuthManager:
    """认证管理器 - 统一管理所有登录方式"""

    def __init__(self, settings: Settings = None):
        self.settings = settings or get_settings()
        self._providers: Dict[str, AuthProviderInterface] = {}
        self._register_providers()

    def _register_providers(self):
        """注册所有提供者"""
        provider_classes: List[Type[AuthProviderInterface]] = [
            PasswordProvider,
            GoogleProvider,
        ]

        for provider_class in provider_classes:
            provider = provider_class(self.settings)
            if provider.is_enabled():
                self._providers[provider.name.replace("Provider", "").lower()] = provider

    def get_provider(self, name: str) -> AuthProviderInterface:
        """
        获取指定的认证提供者

        Args:
            name: 提供者名称

        Returns:
            AuthProviderInterface: 认证提供者

        Raises:
            ValueError: 提供者未找到或未启用
        """
        provider = self._providers.get(name.lower())
        if not provider:
            raise ValueError(f"Provider '{name}' not found or disabled")
        return provider

    def get_enabled_providers(self) -> List[str]:
        """获取所有启用的登录方式"""
        return list(self._providers.keys())

    async def get_login_methods(self, db) -> List[Dict[str, any]]:
        """
        获取可用的登录方法列表

        Args:
            db: 数据库会话

        Returns:
            List[Dict]: 登录方法列表
        """
        methods = []
        for name, provider in self._providers.items():
            login_url = await provider.get_login_url()
            methods.append({
                "name": name,
                "display_name": name.capitalize(),
                "login_url": login_url,
                "requires_redirect": bool(login_url)
            })
        return methods


# 全局实例
auth_manager = AuthManager()
