"""Todo Schema"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from app.models.todo import TodoStatus, TodoPriority


class TodoBase(BaseModel):
    """Todo 基础 Schema"""
    title: str = Field(..., min_length=1, max_length=255, description="Todo 标题")
    description: Optional[str] = Field(None, description="Todo 描述")
    status: TodoStatus = Field(default=TodoStatus.PENDING, description="Todo 状态")
    priority: TodoPriority = Field(default=TodoPriority.MEDIUM, description="Todo 优先级")
    due_date: Optional[datetime] = Field(None, description="截止日期")


class TodoCreate(TodoBase):
    """Todo 创建 Schema"""
    pass


class TodoUpdate(BaseModel):
    """Todo 更新 Schema"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[TodoStatus] = None
    priority: Optional[TodoPriority] = None
    is_completed: Optional[bool] = None
    due_date: Optional[datetime] = None


class TodoInDB(TodoBase):
    """数据库中的 Todo Schema"""
    id: int
    owner_id: int
    is_completed: bool
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Todo(TodoBase):
    """Todo 响应 Schema"""
    id: int
    owner_id: int
    is_completed: bool
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TodoListResponse(BaseModel):
    """Todo 列表响应 Schema"""
    items: list[Todo]
    total: int
    page: int
    page_size: int
    total_pages: int


class TodoStats(BaseModel):
    """Todo 统计 Schema"""
    total: int
    pending: int
    in_progress: int
    completed: int
    cancelled: int
    overdue: int
