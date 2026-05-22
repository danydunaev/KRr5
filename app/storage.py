from __future__ import annotations

from collections import Counter
from typing import Any

from fastapi import WebSocket


class TaskStorage:
    def __init__(self) -> None:
        self.tasks: dict[int, dict[str, Any]] = {}
        self.next_task_id: int = 1
        self.users: dict[int, dict[str, Any]] = {}

    def reset(self) -> None:
        self.tasks.clear()
        self.next_task_id = 1
        self.users.clear()

    def register_user(self, user_id: int, role: str) -> dict[str, Any]:
        user = {"id": user_id, "role": role}
        self.users[user_id] = user
        return user

    def get_user(self, user_id: int) -> dict[str, Any] | None:
        return self.users.get(user_id)

    def create_task(self, data: dict[str, Any], owner_id: int) -> dict[str, Any]:
        task = {
            "id": self.next_task_id,
            "title": data["title"],
            "description": data.get("description"),
            "status": data["status"],
            "priority": data["priority"],
            "owner_id": owner_id,
        }
        self.tasks[self.next_task_id] = task
        self.next_task_id += 1
        return task

    def get_task(self, task_id: int) -> dict[str, Any] | None:
        return self.tasks.get(task_id)

    def delete_task(self, task_id: int) -> None:
        self.tasks.pop(task_id, None)

    def stats_by_status(self) -> dict[str, int]:
        counts = Counter(task["status"] for task in self.tasks.values())
        return {"todo": counts.get("todo", 0), "in_progress": counts.get("in_progress", 0), "done": counts.get("done", 0)}


class RoomManager:
    def __init__(self) -> None:
        self.rooms: dict[str, dict[str, list[WebSocket]]] = {}

    def reset(self) -> None:
        self.rooms.clear()

    async def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        await websocket.accept()
        room = self.rooms.setdefault(room_id, {})
        room.setdefault(username, []).append(websocket)
        await self.broadcast(room_id, {"type": "user_connected", "room_id": room_id, "username": username})

    async def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        room = self.rooms.get(room_id)
        if not room:
            return
        sockets = room.get(username)
        if sockets and websocket in sockets:
            sockets.remove(websocket)
        if sockets == []:
            room.pop(username, None)
        if not room:
            self.rooms.pop(room_id, None)

    async def broadcast(self, room_id: str, payload: dict[str, Any]) -> None:
        room = self.rooms.get(room_id)
        if not room:
            return
        for sockets in room.values():
            for websocket in list(sockets):
                await websocket.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        room = self.rooms.get(room_id, {})
        return sorted(room.keys())


storage = TaskStorage()
room_manager = RoomManager()
