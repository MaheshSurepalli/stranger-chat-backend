import asyncio
from collections import deque
from typing import Deque, Set, Optional

class InMemoryMatchmaker:
    def __init__(self) -> None:
        self._wait_q: Deque[str] = deque()
        self._waiting: Set[str] = set()
        self._lock = asyncio.Lock()

    async def match_or_enqueue(self, sid: str) -> Optional[str]:
        async with self._lock:
            if self._wait_q:
                peer = self._wait_q.popleft()
                if peer == sid:
                    # put back and treat as empty
                    self._wait_q.append(peer)
                    self._waiting.add(peer)
                    return None
                self._waiting.discard(peer)
                return peer
            if sid not in self._waiting:
                self._wait_q.append(sid)
                self._waiting.add(sid)
            return None

    async def remove(self, sid: str) -> None:
        async with self._lock:
            if sid in self._waiting:
                self._waiting.discard(sid)
                try:
                    self._wait_q.remove(sid)
                except ValueError:
                    pass

    async def is_waiting(self, sid: str) -> bool:
        async with self._lock:
            return sid in self._waiting

matchmaker = InMemoryMatchmaker()
