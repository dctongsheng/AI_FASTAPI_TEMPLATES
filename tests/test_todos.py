"""Todo 测试"""
from fastapi.testclient import TestClient


def test_create_todo_authenticated(client: TestClient, test_user_data, test_todo_data):
    """测试创建已认证用户的 Todo"""
    # 先注册并登录
    client.post("/api/v1/users/", json=test_user_data)
    response = client.post(
        "/api/v1/auth/login/password",
        data={
            "username": test_user_data["username"],
            "password": test_user_data["password"]
        }
    )
    token = response.json()["access_token"]

    # 创建 Todo
    response = client.post(
        "/api/v1/todos",
        json=test_todo_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == test_todo_data["title"]
    assert "id" in data


def test_get_todos_authenticated(client: TestClient, test_user_data):
    """测试获取已认证用户的 Todo 列表"""
    # 先登录
    client.post("/api/v1/users/", json=test_user_data)
    response = client.post(
        "/api/v1/auth/login/password",
        data={
            "username": test_user_data["username"],
            "password": test_user_data["password"]
        }
    )
    token = response.json()["access_token"]

    # 获取 Todo 列表
    response = client.get(
        "/api/v1/todos",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
