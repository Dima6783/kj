"""Run once to create the first admin user.

Usage:
    python seed.py admin@example.com yourpassword "Admin Name"
"""
import asyncio
import sys

from app.db import AsyncSessionLocal, init_db
from app.models.user import User, Role
from app.core.security import hash_password
from sqlalchemy import select


async def main():
    if len(sys.argv) < 4:
        print('Usage: python seed.py <email> <password> "<full name>" [lang: tr|ru|uk]')
        sys.exit(1)

    email, password, full_name = sys.argv[1], sys.argv[2], sys.argv[3]
    lang = sys.argv[4] if len(sys.argv) > 4 else "tr"

    await init_db()
    async with AsyncSessionLocal() as db:
        existing = await db.execute(select(User).where(User.email == email))
        if existing.scalar_one_or_none():
            print(f"User {email} already exists.")
            return

        user = User(
            email=email,
            hashed_password=hash_password(password),
            full_name=full_name,
            role=Role.admin,
            preferred_lang=lang,
        )
        db.add(user)
        await db.commit()
        print(f"Admin user created: {email}")


if __name__ == "__main__":
    asyncio.run(main())
