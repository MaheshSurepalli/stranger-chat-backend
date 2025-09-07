import uuid
from typing import Dict, Optional, Tuple

class RoomStore:
    def __init__(self) -> None:
        self._rooms: Dict[str, Tuple[str, str]] = {}  # room_id -> (a,b)
        self._user_room: Dict[str, str] = {}          # sid -> room_id

    def make_room(self, a: str, b: str) -> str:
        rid = str(uuid.uuid4())
        self._rooms[rid] = (a, b)
        self._user_room[a] = rid
        self._user_room[b] = rid
        return rid

    def room_of(self, sid: str) -> Optional[str]:
        return self._user_room.get(sid)

    def peer_of(self, sid: str) -> Optional[str]:
        rid = self._user_room.get(sid)
        if not rid: return None
        a, b = self._rooms.get(rid, (None, None))
        if a == sid: return b
        if b == sid: return a
        return None

    def break_room_for(self, sid: str) -> Optional[Tuple[str, Optional[str]]]:
        rid = self._user_room.pop(sid, None)
        if not rid:
            return None
        a, b = self._rooms.pop(rid, (None, None))
        other = b if a == sid else a
        if other:
            self._user_room.pop(other, None)
        return rid, other

rooms = RoomStore()
