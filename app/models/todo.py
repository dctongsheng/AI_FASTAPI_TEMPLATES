"""Todo 模型"""
from datetime import datetime
from enum import Enum
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.db.base import Base


class TodoStatus(str, Enum):
    """Todo 状态枚举"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TodoPriority(str, Enum):
    """Todo 优先级枚举"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class Todo(Base):
    """Todo 模型"""

    __tablename__ = "todos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(
        SQLEnum(TodoStatus),
        default=TodoStatus.PENDING,
        nullable=False,
        index=True
    )
    priority = Column(
        SQLEnum(TodoPriority),
        default=TodoPriority.MEDIUM,
        nullable=False,
        index=True
    )
    is_completed = Column(Boolean, default=False, nullable=False, index=True)
    due_date = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 外键
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # 关系
    owner = relationship("User", back_populates="todos")

    def __repr__(self):
        return f"<Todo {self.title}>"

    @property
    def is_overdue(self) -> bool:
        """是否过期"""
        if not self.due_date:
            return False
        return self.due_date < datetime.utcnow() and not self.is_completed
