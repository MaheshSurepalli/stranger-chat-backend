from pydantic import BaseModel, Field
from typing import Literal

class InStart(BaseModel):
    type: Literal["start"]

class InSend(BaseModel):
    type: Literal["send"]
    text: str = Field(min_length=1)

class InLeave(BaseModel):
    type: Literal["leave"]

class InNext(BaseModel):
    type: Literal["next"]

class InPing(BaseModel):
    type: Literal["ping"]

Inbound = InStart | InSend | InLeave | InNext | InPing

class OutReady(BaseModel):
    type: Literal["ready"] = "ready"

class OutWaiting(BaseModel):
    type: Literal["waiting"] = "waiting"

class OutMatched(BaseModel):
    type: Literal["matched"] = "matched"
    roomId: str
    peerId: str

class OutMessage(BaseModel):
    type: Literal["message"] = "message"
    from_: str
    text: str
    ts: int

class OutDelivered(BaseModel):
    type: Literal["delivered"] = "delivered"

class OutLeft(BaseModel):
    type: Literal["left"] = "left"

class OutPeerLeft(BaseModel):
    type: Literal["peer_left"] = "peer_left"

class OutPong(BaseModel):
    type: Literal["pong"] = "pong"

class OutError(BaseModel):
    type: Literal["error"] = "error"
    code: str
    message: str

Outbound = (
    OutReady | OutWaiting | OutMatched | OutMessage |
    OutDelivered | OutLeft | OutPeerLeft | OutPong | OutError
)
