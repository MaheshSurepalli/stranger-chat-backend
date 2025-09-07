import json, time
from typing import Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from ..schemas.wire import (
    Outbound,
    OutReady, OutWaiting, OutMatched, OutMessage, OutDelivered, OutLeft, OutPeerLeft, OutPong, OutError
)
from ..services.sessions import sessions
from ..services.connections import connections
from ..services.rooms import rooms
from ..services.matchmaker import matchmaker

router = APIRouter()

async def send(ws: WebSocket, model: Outbound):
    await ws.send_text(model.model_dump_json())

@router.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()
    sid = ws.query_params.get("sid") or ws.headers.get("x-session-id")
    if not sid or not sessions.ensure(sid):
        await ws.close(code=4000)
        return

    connections.set(sid, ws)
    sessions.set_status(sid, "idle")

    try:
        await send(ws, OutReady())

        while True:
            raw = await ws.receive_text()
            try:
                payload = json.loads(raw)
            except Exception:
                await send(ws, OutError(code="BAD_JSON", message="Invalid JSON"))
                continue

            t = payload.get("type")

            if t == "ping":
                await send(ws, OutPong())
                continue

            if t == "start":
                status = sessions.get_status(sid)
                if status in ("waiting", "chatting"):
                    continue
                sessions.set_status(sid, "waiting")
                peer = await matchmaker.match_or_enqueue(sid)
                if peer:
                    rid = rooms.make_room(sid, peer)
                    sessions.set_status(sid, "chatting")
                    sessions.set_status(peer, "chatting")
                    pws = connections.get(peer)
                    if pws:
                        await send(pws, OutMatched(roomId=rid, peerId=sid))
                    await send(ws, OutMatched(roomId=rid, peerId=peer))
                else:
                    await send(ws, OutWaiting())
                continue

            if t == "leave":
                await matchmaker.remove(sid)
                res = rooms.break_room_for(sid)
                sessions.set_status(sid, "idle")
                if res:
                    _, other = res
                    if other:
                        ows = connections.get(other)
                        if ows:
                            await send(ows, OutPeerLeft())
                        sessions.set_status(other, "idle")
                await send(ws, OutLeft())
                continue

            if t == "next":
                await matchmaker.remove(sid)
                res = rooms.break_room_for(sid)
                sessions.set_status(sid, "waiting")
                if res:
                    _, other = res
                    if other:
                        ows = connections.get(other)
                        if ows:
                            await send(ows, OutPeerLeft())
                        sessions.set_status(other, "idle")
                peer = await matchmaker.match_or_enqueue(sid)
                if peer:
                    rid = rooms.make_room(sid, peer)
                    sessions.set_status(sid, "chatting")
                    sessions.set_status(peer, "chatting")
                    pws = connections.get(peer)
                    if pws:
                        await send(pws, OutMatched(roomId=rid, peerId=sid))
                    await send(ws, OutMatched(roomId=rid, peerId=peer))
                else:
                    await send(ws, OutWaiting())
                continue

            if t == "send":
                rid = rooms.room_of(sid)
                if not rid:
                    await send(ws, OutError(code="NO_ROOM", message="Not in a room"))
                    continue
                other = rooms.peer_of(sid)
                if not other:
                    await send(ws, OutError(code="NO_PEER", message="Peer not available"))
                    continue
                text = payload.get("text", "")
                ows = connections.get(other)
                if ows:
                    await send(ows, OutMessage(from_=sid, text=text, ts=int(time.time() * 1000)))
                await send(ws, OutDelivered())
                continue

            await send(ws, OutError(code="UNKNOWN_TYPE", message=f"Unknown type: {t}"))

    except WebSocketDisconnect:
        pass
    finally:
        connections.remove(sid)
        await matchmaker.remove(sid)
        res = rooms.break_room_for(sid)
        sessions.set_status(sid, "idle")
        if res:
            _, other = res
            if other:
                ows = connections.get(other)
                if ows:
                    try:
                        await send(ows, OutPeerLeft())
                    except Exception:
                        pass
                sessions.set_status(other, "idle")
