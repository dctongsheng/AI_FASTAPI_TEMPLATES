"""安全工具模块"""
from datetime import datetime, timedelta
from typing import Optional, Any, Dict
from jose import jwt, JWTError
from passlib.context import CryptContext
from app.core.config import get_settings

settings = get_settings()

# 密码哈希上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    验证密码

    Args:
        plain_password: 明文密码
        hashed_password: 哈希密码

    Returns:
        bool: 密码是否匹配
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    获取密码哈希

    Args:
        password: 明文密码

    Returns:
        str: 哈希后的密码
    """
    return pwd_context.hash(password)


def create_access_token(
    subject: str | Any,
    expires_delta: Optional[timedelta] = None,
    additional_claims: Optional[Dict[str, Any]] = None
) -> str:
    """
    创建访问令牌

    Args:
        subject: 令牌主题（通常是用户 ID）
        expires_delta: 过期时间增量
        additional_claims: 额外的声明

    Returns:
        str: JWT 令牌
    """
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access"
    }

    if additional_claims:
        to_encode.update(additional_claims)

    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def create_refresh_token(
    subject: str | Any,
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    创建刷新令牌

    Args:
        subject: 令牌主题
        expires_delta: 过期时间增量

    Returns:
        str: JWT 刷新令牌
    """
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh"
    }

    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def decode_token(token: str) -> Dict[str, Any]:
    """
    解码令牌

    Args:
        token: JWT 令牌

    Returns:
        Dict: 解码后的令牌数据

    Raises:
        JWTError: 令牌无效
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError as e:
        raise JWTError(f"Invalid token: {str(e)}")


def verify_token(token: str, token_type: str = "access") -> Dict[str, Any]:
    """
    验证令牌

    Args:
        token: JWT 令牌
        token_type: 令牌类型（access 或 refresh）

    Returns:
        Dict: 令牌数据

    Raises:
        JWTError: 令牌无效或类型不匹配
    """
    payload = decode_token(token)

    if payload.get("type") != token_type:
        raise JWTError(f"Invalid token type. Expected {token_type}")

    return payload


def validate_password_strength(password: str) -> tuple[bool, str]:
    """
    验证密码强度

    Args:
        password: 密码

    Returns:
        tuple: (是否有效, 错误消息)
    """
    settings_obj = get_settings()

    # 检查长度
    if len(password) < settings_obj.PASSWORD_MIN_LENGTH:
        return False, f"密码长度至少 {settings_obj.PASSWORD_MIN_LENGTH} 位"

    if len(password) > settings_obj.PASSWORD_MAX_LENGTH:
        return False, f"密码长度最多 {settings_obj.PASSWORD_MAX_LENGTH} 位"

    # 检查大写字母
    if settings_obj.PASSWORD_REQUIRE_UPPERCASE:
        if not any(c.isupper() for c in password):
            return False, "密码必须包含至少一个大写字母"

    # 检查小写字母
    if settings_obj.PASSWORD_REQUIRE_LOWERCASE:
        if not any(c.islower() for c in password):
            return False, "密码必须包含至少一个小写字母"

    # 检查数字
    if settings_obj.PASSWORD_REQUIRE_DIGIT:
        if not any(c.isdigit() for c in password):
            return False, "密码必须包含至少一个数字"

    # 检查特殊字符
    if settings_obj.PASSWORD_REQUIRE_SPECIAL:
        special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
        if not any(c in special_chars for c in password):
            return False, "密码必须包含至少一个特殊字符"

    return True, ""


def generate_random_password(length: int = 12) -> str:
    """
    生成随机密码

    Args:
        length: 密码长度

    Returns:
        str: 随机密码
    """
    import secrets
    import string

    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    password = ''.join(secrets.choice(alphabet) for _ in range(length))
    return password
