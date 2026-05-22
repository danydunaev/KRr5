from __future__ import annotations


def test_websocket_connects_to_room(client) -> None:
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        event = websocket.receive_json()
        assert event == {"type": "user_connected", "room_id": "python", "username": "alice"}


def test_websocket_message_roundtrip(client) -> None:
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        websocket.send_json({"type": "message", "text": "Всем привет"})
        message = websocket.receive_json()

    assert message == {"type": "message", "room_id": "python", "username": "alice", "text": "Всем привет"}


def test_two_clients_in_same_room_receive_same_message(client) -> None:
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice_ws:
        alice_ws.receive_json()
        with client.websocket_connect("/ws/rooms/python?username=bob") as bob_ws:
            alice_ws.receive_json()
            bob_ws.receive_json()
            alice_ws.send_json({"type": "message", "text": "Hello room"})
            alice_message = alice_ws.receive_json()
            bob_message = bob_ws.receive_json()

    expected = {"type": "message", "room_id": "python", "username": "alice", "text": "Hello room"}
    assert alice_message == expected
    assert bob_message == expected


def test_users_in_different_rooms_do_not_share_messages(client) -> None:
    with client.websocket_connect("/ws/rooms/python?username=alice") as python_ws:
        python_ws.receive_json()
        with client.websocket_connect("/ws/rooms/golang?username=bob") as golang_ws:
            golang_ws.receive_json()
            python_ws.send_json({"type": "message", "text": "Python only"})
            golang_ws.send_json({"type": "message", "text": "Go only"})
            python_message = python_ws.receive_json()
            golang_message = golang_ws.receive_json()

    assert python_message == {"type": "message", "room_id": "python", "username": "alice", "text": "Python only"}
    assert golang_message == {"type": "message", "room_id": "golang", "username": "bob", "text": "Go only"}


def test_long_message_returns_error_event(client) -> None:
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        websocket.send_json({"type": "message", "text": "a" * 301})
        error = websocket.receive_json()

    assert error == {"type": "error", "detail": "Message is too long"}


def test_user_removed_from_room_after_disconnect(client) -> None:
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()

    response = client.get("/rooms/python/users")

    assert response.status_code == 200
    assert response.json() == {"room_id": "python", "users": []}
