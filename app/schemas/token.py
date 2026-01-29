"""Token Schema"""
from typing import Optional
from pydantic import BaseModel


class Token(BaseModel):
    """Token 响应 Schema"""
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    expires_in: Optional[int] = None


class TokenPayload(BaseModel):
    """Token 载荷 Schema"""
    sub: Optional[str] = None  # 用户 ID
    exp: Optional[int] = None  # 过期时间
    type: Optional[str] = None  # token 类型
