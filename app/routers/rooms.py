from __future__ import annotations

from fastapi import APIRouter

from app.schemas import RoomUsersResponse
from app.storage import room_manager

router = APIRouter(prefix="/rooms", tags=["rooms"])


@router.get("/{room_id}/users", response_model=RoomUsersResponse)
async def read_room_users(room_id: str) -> RoomUsersResponse:
    return RoomUsersResponse(room_id=room_id, users=room_manager.get_users(room_id))
