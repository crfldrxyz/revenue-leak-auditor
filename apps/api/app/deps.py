from collections.abc import AsyncIterator
from fastapi import Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from .database import SessionFactory
from .security import Principal, require_principal
async def get_user_session(principal: Principal = Depends(require_principal)) -> AsyncIterator[AsyncSession]:
    async with SessionFactory() as session:
        async with session.begin():
            await session.execute(text("SELECT set_config('app.user_id', :user_id, true)"), {"user_id": str(principal.user_id)})
            yield session
