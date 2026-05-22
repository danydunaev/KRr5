from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_storage, require_admin
from app.schemas import AdminStatsResponse, TaskRead, UserContext
from app.storage import TaskStorage

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStatsResponse)
async def read_stats(
    current_admin: UserContext = Depends(require_admin),
    task_storage: TaskStorage = Depends(get_storage),
) -> AdminStatsResponse:
    return AdminStatsResponse(total_tasks=len(task_storage.tasks), by_status=task_storage.stats_by_status())


@router.delete("/tasks/{task_id}", response_model=TaskRead)
async def admin_delete_task(
    task_id: int,
    current_admin: UserContext = Depends(require_admin),
    task_storage: TaskStorage = Depends(get_storage),
) -> TaskRead:
    task = task_storage.get_task(task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    task_storage.delete_task(task_id)
    return TaskRead.model_validate(task)
