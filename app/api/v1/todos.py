"""Todo 路由"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.deps import get_db, get_current_user, get_common_params
from app.models.user import User
from app.schemas.todo import (
    TodoCreate,
    TodoUpdate,
    Todo,
    TodoListResponse,
    TodoStats
)
from app.crud.todo import crud_todo

router = APIRouter(prefix="/todos", tags=["Todos"])


@router.get("", response_model=TodoListResponse)
async def get_todos(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    commons: get_common_params = Depends()
):
    """
    获取 Todo 列表

    支持分页、搜索、排序
    """
    items, total = await crud_todo.get_multi(
        db,
        commons,
        user_id=current_user.id
    )

    total_pages = (total + commons.page_size - 1) // commons.page_size

    return TodoListResponse(
        items=items,
        total=total,
        page=commons.page,
        page_size=commons.page_size,
        total_pages=total_pages
    )


@router.get("/stats", response_model=TodoStats)
async def get_todo_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取 Todo 统计信息

    返回各状态的 Todo 数量
    """
    stats = await crud_todo.get_statistics(db, owner_id=current_user.id)
    return TodoStats(**stats)


@router.post("", response_model=Todo, status_code=status.HTTP_201_CREATED)
async def create_todo(
    todo_in: TodoCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    创建 Todo

    创建一个新的待办事项
    """
    todo = await crud_todo.create_with_owner(
        db,
        obj_in=todo_in,
        owner_id=current_user.id
    )
    return todo


@router.get("/{todo_id}", response_model=Todo)
async def get_todo(
    todo_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取 Todo 详情

    根据 ID 获取单个 Todo
    """
    todo = await crud_todo.get(db, id=todo_id)

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )

    # 检查权限
    if todo.owner_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )

    return todo


@router.put("/{todo_id}", response_model=Todo)
async def update_todo(
    todo_id: int,
    todo_in: TodoUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    更新 Todo

    更新指定 ID 的 Todo
    """
    todo = await crud_todo.get(db, id=todo_id)

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )

    # 检查权限
    if todo.owner_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )

    todo = await crud_todo.update(db, db_obj=todo, obj_in=todo_in)
    return todo


@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(
    todo_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    删除 Todo

    删除指定 ID 的 Todo
    """
    todo = await crud_todo.get(db, id=todo_id)

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )

    # 检查权限
    if todo.owner_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )

    await crud_todo.delete(db, id=todo_id)


@router.post("/{todo_id}/complete", response_model=Todo)
async def complete_todo(
    todo_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    标记 Todo 为完成

    将指定 ID 的 Todo 标记为已完成
    """
    todo = await crud_todo.get(db, id=todo_id)

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )

    # 检查权限
    if todo.owner_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )

    todo = await crud_todo.mark_completed(db, db_obj=todo)
    return todo


@router.post("/{todo_id}/incomplete", response_model=Todo)
async def incomplete_todo(
    todo_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    标记 Todo 为未完成

    将指定 ID 的 Todo 标记为未完成
    """
    todo = await crud_todo.get(db, id=todo_id)

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )

    # 检查权限
    if todo.owner_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )

    todo = await crud_todo.mark_incomplete(db, db_obj=todo)
    return todo
