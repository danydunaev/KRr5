from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status as http_status

from app.dependencies import get_current_user, get_storage
from app.schemas import TaskCreate, TaskRead, TaskStatusUpdate, UserContext
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskRead, status_code=http_status.HTTP_201_CREATED)
async def create_task(
    task_in: TaskCreate,
    current_user: UserContext = Depends(get_current_user),
    task_storage: TaskStorage = Depends(get_storage),
) -> TaskRead:
    task = task_storage.create_task(task_in.model_dump(), current_user.id)
    return TaskRead.model_validate(task)


@router.get("", response_model=list[TaskRead])
async def list_tasks(
    status: str | None = Query(default=None),
    min_priority: int | None = None,
    current_user: UserContext = Depends(get_current_user),
    task_storage: TaskStorage = Depends(get_storage),
) -> list[TaskRead]:
    tasks = [task for task in task_storage.tasks.values() if task["owner_id"] == current_user.id]
    if status is not None:
        tasks = [task for task in tasks if task["status"] == status]
    if min_priority is not None:
        tasks = [task for task in tasks if task["priority"] >= min_priority]
    return [TaskRead.model_validate(task) for task in tasks]


@router.get("/{task_id}", response_model=TaskRead)
async def get_task(
    task_id: int,
    current_user: UserContext = Depends(get_current_user),
    task_storage: TaskStorage = Depends(get_storage),
) -> TaskRead:
    task = task_storage.get_task(task_id)
    if task is None or task["owner_id"] != current_user.id:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Task not found")
    return TaskRead.model_validate(task)


@router.patch("/{task_id}/status", response_model=TaskRead)
async def update_task_status(
    task_id: int,
    payload: TaskStatusUpdate,
    current_user: UserContext = Depends(get_current_user),
    task_storage: TaskStorage = Depends(get_storage),
) -> TaskRead:
    task = task_storage.get_task(task_id)
    if task is None or task["owner_id"] != current_user.id:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Task not found")
    task["status"] = payload.status
    return TaskRead.model_validate(task)


@router.delete("/{task_id}", status_code=http_status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    current_user: UserContext = Depends(get_current_user),
    task_storage: TaskStorage = Depends(get_storage),
) -> None:
    task = task_storage.get_task(task_id)
    if task is None or task["owner_id"] != current_user.id:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Task not found")
    task_storage.delete_task(task_id)
