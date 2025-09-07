from fastapi import APIRouter
from fastapi.responses import JSONResponse
from ..services.sessions import sessions

router = APIRouter()

@router.post("/session")
async def new_session():
    sid = sessions.new_session()
    return JSONResponse({"session_id": sid})
