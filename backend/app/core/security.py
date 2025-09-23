from fastapi import Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.models.user import User, UserRole


async def get_current_user(request: Request, db: AsyncSession = Depends(get_db)) -> User:
    sess_user = request.session.get("user")
    if not sess_user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    user = await db.get(User, sess_user["id"])  # type: ignore[index]
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return user


def require_roles(*roles: UserRole):
    async def checker(user: User = Depends(get_current_user)) -> User:
        if roles and user.role not in roles:
            raise HTTPException(status_code=403, detail="Forbidden")
        return user
    return checker

