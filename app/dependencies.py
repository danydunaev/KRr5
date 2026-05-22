from __future__ import annotations

from fastapi import Depends, Header, HTTPException, status

from app.schemas import UserContext
from app.storage import TaskStorage, storage


def get_storage() -> TaskStorage:
    return storage


async def get_current_user(
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
    x_user_role: str = Header(default="user", alias="X-User-Role"),
    task_storage: TaskStorage = Depends(get_storage),
) -> UserContext:
    try:
        user_id = int(x_user_id) if x_user_id is not None else None
    except (TypeError, ValueError):
        user_id = None

    if user_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")

    task_storage.register_user(user_id, x_user_role)
    return UserContext(id=user_id, role=x_user_role)


async def require_admin(current_user: UserContext = Depends(get_current_user)) -> UserContext:
    if current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    return current_user
