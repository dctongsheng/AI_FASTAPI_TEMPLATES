# API 使用示例

## 认证 API

### 1. 获取可用的登录方式

```bash
curl -X GET "http://localhost:8000/api/v1/auth/methods"
```

响应:
```json
{
  "methods": [
    {
      "name": "password",
      "display_name": "Password",
      "login_url": "",
      "requires_redirect": false
    }
  ],
  "total": 1
}
```

### 2. 账号密码登录

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login/password" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"
```

响应:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400
}
```

### 3. Google OAuth 登录

```bash
# 1. 获取登录 URL
curl -X GET "http://localhost:8000/api/v1/auth/login/google"

# 2. 用户访问返回的 login_url 并授权

# 3. 回调处理（通常由前端自动完成）
curl -X POST "http://localhost:8000/api/v1/auth/callback/google" \
  -H "Content-Type: application/json" \
  -d '{"code": "4/0A..."}'
```

## Todo API

### 1. 获取 Todo 列表

```bash
curl -X GET "http://localhost:8000/api/v1/todos" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

响应:
```json
{
  "items": [
    {
      "id": 1,
      "title": "完成 FastAPI 项目",
      "description": "创建一个完整的 Todo 应用",
      "status": "pending",
      "priority": "high",
      "is_completed": false,
      "due_date": null,
      "completed_at": null,
      "owner_id": 1,
      "created_at": "2024-01-29T12:00:00",
      "updated_at": "2024-01-29T12:00:00"
    }
  ],
  "total": 1,
  "page": 1,
  "page_size": 20,
  "total_pages": 1
}
```

### 2. 创建 Todo

```bash
curl -X POST "http://localhost:8000/api/v1/todos" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "完成 FastAPI 项目",
    "description": "创建一个完整的 Todo 应用",
    "priority": "high",
    "due_date": "2024-12-31T23:59:59"
  }'
```

### 3. 获取 Todo 详情

```bash
curl -X GET "http://localhost:8000/api/v1/todos/1" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 4. 更新 Todo

```bash
curl -X PUT "http://localhost:8000/api/v1/todos/1" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "更新后的标题",
    "status": "in_progress"
  }'
```

### 5. 标记完成

```bash
curl -X POST "http://localhost:8000/api/v1/todos/1/complete" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 6. 标记未完成

```bash
curl -X POST "http://localhost:8000/api/v1/todos/1/incomplete" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 7. 删除 Todo

```bash
curl -X DELETE "http://localhost:8000/api/v1/todos/1" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 8. 获取统计信息

```bash
curl -X GET "http://localhost:8000/api/v1/todos/stats" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

响应:
```json
{
  "total": 10,
  "pending": 3,
  "in_progress": 2,
  "completed": 4,
  "cancelled": 1,
  "overdue": 1
}
```

## 用户 API

### 1. 获取当前用户信息

```bash
curl -X GET "http://localhost:8000/api/v1/users/me" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

响应:
```json
{
  "id": 1,
  "email": "admin@example.com",
  "username": "admin",
  "is_active": true,
  "is_superuser": true,
  "created_at": "2024-01-29T12:00:00",
  "updated_at": "2024-01-29T12:00:00"
}
```

### 2. 更新当前用户信息

```bash
curl -X PUT "http://localhost:8000/api/v1/users/me" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "newusername"
  }'
```

## 分页和搜索

### 分页

```bash
curl -X GET "http://localhost:8000/api/v1/todos?page=2&page_size=10" \
  -h "Authorization: Bearer YOUR_TOKEN"
```

### 搜索

```bash
curl -X GET "http://localhost:8000/api/v1/todos?search=FastAPI" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 排序

```bash
# 按创建时间降序
curl -X GET "http://localhost:8000/api/v1/todos?sort_by=created_at&sort_order=desc" \
  -H "Authorization: Bearer YOUR_TOKEN"

# 按优先级升序
curl -X GET "http://localhost:8000/api/v1/todos?sort_by=priority&sort_order=asc" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 错误响应

### 401 未授权

```json
{
  "detail": "无法验证凭据"
}
```

### 403 禁止访问

```json
{
  "detail": "权限不足"
}
```

### 404 未找到

```json
{
  "detail": "Todo not found"
}
```

### 422 验证错误

```json
{
  "detail": [
    {
      "loc": ["body", "title"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

## Python 客户端示例

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# 1. 登录
response = requests.post(
    f"{BASE_URL}/auth/login/password",
    data={"username": "admin", "password": "admin123"}
)
token = response.json()["access_token"]

# 设置请求头
headers = {"Authorization": f"Bearer {token}"}

# 2. 创建 Todo
todo = {
    "title": "学习 FastAPI",
    "description": "完成 FastAPI 教程",
    "priority": "high"
}
response = requests.post(f"{BASE_URL}/todos", json=todo, headers=headers)
print(response.json())

# 3. 获取 Todo 列表
response = requests.get(f"{BASE_URL}/todos", headers=headers)
print(response.json())

# 4. 标记完成
response = requests.post(f"{BASE_URL}/todos/1/complete", headers=headers)
print(response.json())
```

## JavaScript 客户端示例

```javascript
const BASE_URL = 'http://localhost:8000/api/v1';

// 1. 登录
async function login(username, password) {
  const response = await fetch(`${BASE_URL}/auth/login/password`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
    },
    body: `username=${username}&password=${password}`,
  });
  const data = await response.json();
  return data.access_token;
}

// 2. 创建 Todo
async function createTodo(token, todo) {
  const response = await fetch(`${BASE_URL}/todos`, {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(todo),
  });
  return await response.json();
}

// 3. 获取 Todo 列表
async function getTodos(token, page = 1) {
  const response = await fetch(
    `${BASE_URL}/todos?page=${page}`,
    {
      headers: {
        'Authorization': `Bearer ${token}`,
      },
    }
  );
  return await response.json();
}

// 使用示例
(async () => {
  const token = await login('admin', 'admin123');
  await createTodo(token, {
    title: '学习 FastAPI',
    priority: 'high'
  });
  const todos = await getTodos(token);
  console.log(todos);
})();
```
