"""认证测试"""
from fastapi.testclient import TestClient


def test_get_auth_methods(client: TestClient):
    """测试获取认证方法"""
    response = client.get("/api/v1/auth/methods")
    assert response.status_code == 200
    data = response.json()
    assert "methods" in data
    assert isinstance(data["methods"], list)


def test_login_with_invalid_credentials(client: TestClient):
    """测试无效凭据登录"""
    response = client.post(
        "/api/v1/auth/login/password",
        data={
            "username": "invalid",
            "password": "invalid"
        }
    )
    assert response.status_code == 401


def test_access_protected_route_without_token(client: TestClient):
    """测试未授权访问受保护路由"""
    response = client.get("/api/v1/todos")
    assert response.status_code == 401
