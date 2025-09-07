from typing import Dict, Optional
from fastapi import WebSocket

class ConnectionManager:
    def __init__(self) -> None:
        self._conns: Dict[str, WebSocket] = {}

    def set(self, sid: str, ws: WebSocket) -> None:
        self._conns[sid] = ws

    def get(self, sid: str) -> Optional[WebSocket]:
        return self._conns.get(sid)

    def remove(self, sid: str) -> None:
        self._conns.pop(sid, None)

connections = ConnectionManager()
