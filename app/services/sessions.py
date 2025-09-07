import uuid
from typing import Dict

class SessionStore:
    def __init__(self) -> None:
        self._status: Dict[str, str] = {}  # idle|waiting|chatting

    def new_session(self) -> str:
        sid = str(uuid.uuid4())
        self._status[sid] = "idle"
        return sid

    def get_status(self, sid: str) -> str:
        return self._status.get(sid, "idle")

    def set_status(self, sid: str, status: str) -> None:
        self._status[sid] = status

    def ensure(self, sid: str) -> bool:
        return sid in self._status

sessions = SessionStore()
