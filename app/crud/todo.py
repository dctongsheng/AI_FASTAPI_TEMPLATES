"""Todo CRUD"""
from typing import Optional, List
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from app.crud.base import CRUDBase
from app.models.todo import Todo, TodoStatus
from app.schemas.todo import TodoCreate, TodoUpdate


class CRUDTodo(CRUDBase[Todo, TodoCreate, TodoUpdate]):
    """Todo CRUD"""

    async def get_multi_by_owner(
        self,
        db: AsyncSession,
        *,
        owner_id: int,
        skip: int = 0,
        limit: int = 100,
        status: Optional[TodoStatus] = None
    ) -> tuple[List[Todo], int]:
        """
        获取用户的所有 Todo

        Args:
            db: 数据库会话
            owner_id: 所有者 ID
            skip: 跳过数量
            limit: 限制数量
            status: 状态过滤

        Returns:
            tuple[List[Todo], int]: (Todo 列表, 总数)
        """
        # 构建查询
        query = select(Todo).where(Todo.owner_id == owner_id)

        # 状态过滤
        if status:
            query = query.where(Todo.status == status)

        # 获取总数
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total = total_result.scalar()

        # 排序和分页
        query = query.order_by(Todo.created_at.desc())
        query = query.offset(skip).limit(limit)

        result = await db.execute(query)
        items = result.scalars().all()

        return list(items), total

    async def create_with_owner(
        self,
        db: AsyncSession,
        *,
        obj_in: TodoCreate,
        owner_id: int
    ) -> Todo:
        """
        创建 Todo（带所有者）

        Args:
            db: 数据库会话
            obj_in: Todo 创建 Schema
            owner_id: 所有者 ID

        Returns:
            Todo: 创建的 Todo
        """
        obj_in_data = obj_in.model_dump()
        obj_in_data["owner_id"] = owner_id
        return await super().create(db, obj_in=obj_in_data)

    async def mark_completed(
        self,
        db: AsyncSession,
        *,
        db_obj: Todo
    ) -> Todo:
        """
        标记 Todo 为完成

        Args:
            db: 数据库会话
            db_obj: Todo 对象

        Returns:
            Todo: 更新后的 Todo
        """
        db_obj.is_completed = True
        db_obj.completed_at = datetime.utcnow()
        db_obj.status = TodoStatus.COMPLETED

        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def mark_incomplete(
        self,
        db: AsyncSession,
        *,
        db_obj: Todo
    ) -> Todo:
        """
        标记 Todo 为未完成

        Args:
            db: 数据库会话
            db_obj: Todo 对象

        Returns:
            Todo: 更新后的 Todo
        """
        db_obj.is_completed = False
        db_obj.completed_at = None
        db_obj.status = TodoStatus.PENDING

        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def get_overdue_todos(
        self,
        db: AsyncSession,
        *,
        owner_id: int
    ) -> List[Todo]:
        """
        获取过期的 Todo

        Args:
            db: 数据库会话
            owner_id: 所有者 ID

        Returns:
            List[Todo]: 过期的 Todo 列表
        """
        query = select(Todo).where(
            and_(
                Todo.owner_id == owner_id,
                Todo.due_date < datetime.utcnow(),
                Todo.is_completed == False
            )
        )
        query = query.order_by(Todo.due_date.asc())

        result = await db.execute(query)
        return list(result.scalars().all())

    async def get_statistics(
        self,
        db: AsyncSession,
        *,
        owner_id: int
    ) -> dict:
        """
        获取 Todo 统计信息

        Args:
            db: 数据库会话
            owner_id: 所有者 ID

        Returns:
            dict: 统计信息
        """
        # 总数
        total = await self.count(db, user_id=owner_id)

        # 各状态数量
        pending_result = await db.execute(
            select(func.count()).select_from(Todo).where(
                and_(
                    Todo.owner_id == owner_id,
                    Todo.status == TodoStatus.PENDING
                )
            )
        )
        pending = pending_result.scalar()

        in_progress_result = await db.execute(
            select(func.count()).select_from(Todo).where(
                and_(
                    Todo.owner_id == owner_id,
                    Todo.status == TodoStatus.IN_PROGRESS
                )
            )
        )
        in_progress = in_progress_result.scalar()

        completed_result = await db.execute(
            select(func.count()).select_from(Todo).where(
                and_(
                    Todo.owner_id == owner_id,
                    Todo.status == TodoStatus.COMPLETED
                )
            )
        )
        completed = completed_result.scalar()

        cancelled_result = await db.execute(
            select(func.count()).select_from(Todo).where(
                and_(
                    Todo.owner_id == owner_id,
                    Todo.status == TodoStatus.CANCELLED
                )
            )
        )
        cancelled = cancelled_result.scalar()

        # 过期数量
        overdue_todos = await self.get_overdue_todos(db, owner_id=owner_id)
        overdue = len(overdue_todos)

        return {
            "total": total,
            "pending": pending,
            "in_progress": in_progress,
            "completed": completed,
            "cancelled": cancelled,
            "overdue": overdue
        }


# 导入 func
from sqlalchemy import func

# 创建全局实例
crud_todo = CRUDTodo(Todo)
