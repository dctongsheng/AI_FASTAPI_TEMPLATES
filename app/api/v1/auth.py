"""认证路由"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.deps import get_db
from app.auth.manager import auth_manager
from app.schemas.user import UserLogin
from app.schemas.token import Token

router = APIRouter(prefix="/auth", tags=["认证"])


@router.get("/methods")
async def get_login_methods(
    db: AsyncSession = Depends(get_db)
):
    """
    获取可用的登录方式

    返回当前启用的所有认证方式
    """
    methods = await auth_manager.get_login_methods(db)
    return {
        "methods": methods,
        "total": len(methods)
    }


@router.post("/login/password", response_model=Token)
async def login_with_password(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    """
    账号密码登录

    Args:
        form_data: OAuth2 密码表单
        db: 数据库会话

    Returns:
        Token: 访问令牌

    Raises:
        HTTPException: 登录失败
    """
    from app.core.security import create_access_token
    from app.core.config import get_settings

    try:
        provider = auth_manager.get_provider("password")
        user_info = await provider.authenticate(
            username=form_data.username,
            password=form_data.password,
            db=db
        )

        # 创建 token
        settings = get_settings()
        access_token = create_access_token(
            subject=user_info.id,
            additional_claims={
                "username": user_info.username,
                "is_superuser": user_info.is_superuser
            }
        )

        return Token(
            access_token=access_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.get("/login/{provider}")
async def oauth_login(
    provider: str,
    db: AsyncSession = Depends(get_db)
):
    """
    OAuth 登录入口

    获取 OAuth 提供者的登录 URL

    Args:
        provider: 提供者名称（google, feishu）
        db: 数据库会话

    Returns:
        dict: 登录 URL

    Raises:
        HTTPException: 提供者未找到
    """
    try:
        auth_provider = auth_manager.get_provider(provider)
        login_url = await auth_provider.get_login_url()
        return {
            "provider": provider,
            "login_url": login_url
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.post("/callback/{provider}", response_model=Token)
async def oauth_callback(
    provider: str,
    code: str,
    db: AsyncSession = Depends(get_db)
):
    """
    OAuth 回调处理

    用授权码换取访问令牌

    Args:
        provider: 提供者名称
        code: 授权码
        db: 数据库会话

    Returns:
        Token: 访问令牌

    Raises:
        HTTPException: 认证失败
    """
    from app.core.security import create_access_token
    from app.core.config import get_settings

    try:
        auth_provider = auth_manager.get_provider(provider)
        user_info = await auth_provider.exchange_token(code, db)

        # 创建 token
        settings = get_settings()
        access_token = create_access_token(
            subject=user_info.id,
            additional_claims={
                "username": user_info.username,
                "is_superuser": user_info.is_superuser
            }
        )

        return Token(
            access_token=access_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
