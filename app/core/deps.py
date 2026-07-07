from fastapi import Depends, HTTPException, status, Header
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.core.security import decode_access_token
from app.models.user import User
from app import i18n


async def get_current_user(
    authorization: str | None = Header(default=None),
    token: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> User:
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    # Support both the standard Authorization header and a `?token=` query
    # param, since browser-initiated downloads (e.g. report PDFs opened via
    # window.open) can't attach custom headers.
    if authorization and authorization.startswith("Bearer "):
        token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise credentials_error
    payload = decode_access_token(token)
    if not payload or "user_id" not in payload:
        raise credentials_error

    result = await db.execute(select(User).where(User.id == payload["user_id"]))
    user = result.scalar_one_or_none()
    if not user or not user.is_active:
        raise credentials_error
    return user


def role_required(*roles: str):
    async def checker(user: User = Depends(get_current_user)) -> User:
        if user.role.value not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=i18n.t("error.forbidden", user.preferred_lang),
            )
        return user

    return checker
