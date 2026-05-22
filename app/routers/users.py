from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_current_user, get_storage
from app.schemas import UserContext, UserRead
from app.storage import TaskStorage

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserRead)
async def read_current_user(current_user: UserContext = Depends(get_current_user)) -> UserRead:
    return UserRead.model_validate(current_user.model_dump())


@router.get("/{user_id}", response_model=UserRead)
async def read_user(
    user_id: int,
    current_user: UserContext = Depends(get_current_user),
    task_storage: TaskStorage = Depends(get_storage),
) -> UserRead:
    if user_id <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="user_id must be positive")
    user = task_storage.get_user(user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return UserRead.model_validate(user)
