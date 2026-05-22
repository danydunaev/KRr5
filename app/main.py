from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, status

from app.routers.admin import router as admin_router
from app.routers.rooms import router as rooms_router
from app.routers.tasks import router as tasks_router
from app.routers.users import router as users_router
from app.schemas import HealthResponse
from app.storage import room_manager

app = FastAPI(
    title="Task and Chat API",
    version="1.0.0",
    openapi_tags=[
        {"name": "tasks", "description": "Task management"},
        {"name": "users", "description": "User lookup"},
        {"name": "admin", "description": "Administrative actions"},
        {"name": "rooms", "description": "WebSocket room inspection"},
    ],
)

app.include_router(tasks_router)
app.include_router(users_router)
app.include_router(admin_router)
app.include_router(rooms_router)


@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    return HealthResponse(status="ok", env=os.getenv("APP_ENV", "local"))


@app.websocket("/ws/rooms/{room_id}")
async def websocket_room(websocket: WebSocket, room_id: str, username: str | None = None) -> None:
    if username is None or not username.strip():
        await websocket.close(code=1008)
        return

    try:
        await room_manager.connect(room_id, username.strip(), websocket)
        while True:
            payload = await websocket.receive_json()
            if payload.get("type") != "message":
                await websocket.send_json({"type": "error", "detail": "Unsupported message type"})
                continue

            text = payload.get("text", "")
            if len(text) > 300:
                await websocket.send_json({"type": "error", "detail": "Message is too long"})
                continue

            await room_manager.broadcast(
                room_id,
                {"type": "message", "room_id": room_id, "username": username.strip(), "text": text},
            )
    except WebSocketDisconnect:
        pass
    finally:
        await room_manager.disconnect(room_id, username.strip(), websocket)
