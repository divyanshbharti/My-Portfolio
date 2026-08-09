"""In-memory document rooms; use Redis-backed fanout when scaling beyond one server."""
from collections import defaultdict
from fastapi import WebSocket

class ConnectionManager:
    """Keep document rooms isolated inside one application process.

    A Redis fan-out adapter should replace this manager when the API is deployed
    with multiple worker processes.
    """

    def __init__(self): self.rooms: dict[int, dict[int, tuple[WebSocket, str]]] = defaultdict(dict)

    async def connect(self, document_id: int, user_id: int, name: str, socket: WebSocket) -> None:
        await socket.accept(); self.rooms[document_id][user_id] = (socket, name)
    def disconnect(self, document_id: int, user_id: int) -> None:
        self.rooms[document_id].pop(user_id, None)
        if not self.rooms[document_id]: self.rooms.pop(document_id, None)
    async def broadcast(self, document_id: int, message: dict, exclude: int | None = None) -> None:
        for user_id, (socket, _) in list(self.rooms.get(document_id, {}).items()):
            if user_id != exclude:
                try:
                    await socket.send_json(message)
                except RuntimeError:
                    self.disconnect(document_id, user_id)

    def users(self, document_id: int) -> list[dict[str, object]]:
        return [{"id": user_id, "name": name} for user_id, (_, name) in self.rooms.get(document_id, {}).items()]

manager = ConnectionManager()
