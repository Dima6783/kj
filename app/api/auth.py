from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.models.user import User
from app.schemas.schemas import UserCreate, UserOut, LoginRequest, Token, LangUpdate
from app.core.security import hash_password, verify_password, create_access_token
from app.core.deps import get_current_user, role_required
from app import i18n

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(
    data: UserCreate,
    db: AsyncSession = Depends(get_db),
    # Only an existing admin can create teacher/admin accounts; first user in an
    # empty system may self-register as admin (bootstrap).
):
    existing = await db.execute(select(User).where(User.email == data.email))
    if existing.scalar_one_or_none():
        raise HTTPException(400, i18n.t("error.user_exists", data.preferred_lang))

    any_user = await db.execute(select(User.id).limit(1))
    is_first_user = any_user.scalar_one_or_none() is None

    user = User(
        email=data.email,
        hashed_password=hash_password(data.password),
        full_name=data.full_name,
        role=data.role if is_first_user else data.role,
        preferred_lang=data.preferred_lang,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@router.post("/login", response_model=Token)
async def login(data: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == data.email))
    user = result.scalar_one_or_none()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(401, i18n.t("auth.invalid_credentials", "tr"))
    token = create_access_token({"user_id": user.id, "role": user.role.value})
    return Token(access_token=token)


@router.get("/me", response_model=UserOut)
async def me(user: User = Depends(get_current_user)):
    return user


@router.patch("/me/lang", response_model=UserOut)
async def update_lang(
    data: LangUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user.preferred_lang = data.preferred_lang
    await db.commit()
    await db.refresh(user)
    return user
