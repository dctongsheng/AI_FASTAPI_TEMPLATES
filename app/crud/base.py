"""CRUD 基础类"""
from typing import Generic, TypeVar, Type, Optional, List, Any
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import DeclarativeMeta
from app.schemas.common import CommonQueryParams

ModelType = TypeVar("ModelType", bound=Any)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """CRUD 基础类"""

    def __init__(self, model: Type[ModelType]):
        """
        初始化 CRUD 基础类

        Args:
            model: SQLAlchemy 模型类
        """
        self.model = model

    async def get(
        self,
        db: AsyncSession,
        id: Any
    ) -> Optional[ModelType]:
        """
        根据 ID 获取单个对象

        Args:
            db: 数据库会话
            id: 对象 ID

        Returns:
            Optional[ModelType]: 对象或 None
        """
        result = await db.execute(
            select(self.model).where(self.model.id == id)
        )
        return result.scalar_one_or_none()

    async def get_multi(
        self,
        db: AsyncSession,
        commons: CommonQueryParams,
        *,
        user_id: Optional[int] = None
    ) -> tuple[List[ModelType], int]:
        """
        获取多个对象（分页）

        Args:
            db: 数据库会话
            commons: 通用查询参数
            user_id: 用户 ID（用于过滤）

        Returns:
            tuple[List[ModelType], int]: (对象列表, 总数)
        """
        # 构建基础查询
        query = select(self.model)

        # 用户过滤
        if user_id is not None and hasattr(self.model, 'owner_id'):
            query = query.where(self.model.owner_id == user_id)

        # 搜索
        if commons.search and hasattr(self.model, 'title'):
            query = query.where(
                self.model.title.ilike(f"%{commons.search}%")
            )

        # 获取总数
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total = total_result.scalar()

        # 排序
        if commons.sort_by and hasattr(self.model, commons.sort_by):
            order_column = getattr(self.model, commons.sort_by)
            if commons.sort_order == "desc":
                query = query.order_by(order_column.desc())
            else:
                query = query.order_by(order_column.asc())
        else:
            query = query.order_by(self.model.id.desc())

        # 分页
        query = query.offset(commons.skip).limit(commons.limit)

        # 执行查询
        result = await db.execute(query)
        items = result.scalars().all()

        return list(items), total

    async def create(
        self,
        db: AsyncSession,
        *,
        obj_in: CreateSchemaType | dict,
        user_id: Optional[int] = None
    ) -> ModelType:
        """
        创建新对象

        Args:
            db: 数据库会话
            obj_in: 创建 Schema 或字典
            user_id: 用户 ID

        Returns:
            ModelType: 创建的对象
        """
        if isinstance(obj_in, dict):
            obj_in_data = obj_in
        else:
            obj_in_data = obj_in.model_dump()

        # 如果模型有 owner_id 字段，自动设置
        if user_id is not None and hasattr(self.model, 'owner_id'):
            obj_in_data['owner_id'] = user_id

        db_obj = self.model(**obj_in_data)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: ModelType,
        obj_in: UpdateSchemaType | dict
    ) -> ModelType:
        """
        更新对象

        Args:
            db: 数据库会话
            db_obj: 数据库对象
            obj_in: 更新 Schema 或字典

        Returns:
            ModelType: 更新后的对象
        """
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(db_obj, field, value)

        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def delete(
        self,
        db: AsyncSession,
        *,
        id: int
    ) -> Optional[ModelType]:
        """
        删除对象

        Args:
            db: 数据库会话
            id: 对象 ID

        Returns:
            Optional[ModelType]: 删除的对象或 None
        """
        obj = await self.get(db, id=id)
        if obj:
            await db.delete(obj)
            await db.commit()
        return obj

    async def count(
        self,
        db: AsyncSession,
        *,
        user_id: Optional[int] = None
    ) -> int:
        """
        统计对象数量

        Args:
            db: 数据库会话
            user_id: 用户 ID（用于过滤）

        Returns:
            int: 对象数量
        """
        query = select(func.count()).select_from(self.model)

        if user_id is not None and hasattr(self.model, 'owner_id'):
            query = query.where(self.model.owner_id == user_id)

        result = await db.execute(query)
        return result.scalar()
