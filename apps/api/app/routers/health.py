from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_session
from ..config import get_settings
router = APIRouter(tags=["health"])
@router.get("/health/live")
async def liveness():
    return {"status":"ok"}
@router.get("/health/ready")
async def readiness(session: AsyncSession = Depends(get_session)):
    await session.execute(text("SELECT 1"))
    return {"status":"ready", "database":"ok", "authentication_configured":get_settings().auth_configured}
