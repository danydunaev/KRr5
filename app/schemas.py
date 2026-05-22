from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


TaskStatus = Literal["todo", "in_progress", "done"]


class UserContext(BaseModel):
    id: int
    role: str


class TaskBase(BaseModel):
    title: str = Field(min_length=3, max_length=80)
    description: str | None = None
    status: TaskStatus
    priority: int = Field(ge=1, le=5)


class TaskCreate(TaskBase):
    pass


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


class TaskRead(TaskBase):
    id: int
    owner_id: int


class HealthResponse(BaseModel):
    status: str
    env: str


class RoomUsersResponse(BaseModel):
    room_id: str
    users: list[str]


class UserRead(UserContext):
    pass


class AdminStatsResponse(BaseModel):
    total_tasks: int
    by_status: dict[str, int]
