"""Initialize database with default admin user."""
import asyncio
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "backend"))

from app.database import AsyncSessionLocal, init_db  # type: ignore
from app.models.user import User  # type: ignore
from app.core.security import hash_password  # type: ignore


async def create_admin_user():
    """Create default admin user if not exists."""
    await init_db()

    username = os.getenv("ADMIN_USER", "admin")
    password = os.getenv("ADMIN_PASS", "admin123")
    email = os.getenv("ADMIN_EMAIL", "admin@bank.com")

    async with AsyncSessionLocal() as db:
        from sqlalchemy import select

        # Check if admin exists
        result = await db.execute(
            select(User).where(User.username == username)
        )
        admin = result.scalar_one_or_none()

        if not admin:
            admin = User(
                username=username,
                email=email,
                password_hash=hash_password(password),
                full_name="System Administrator",
                is_active=True,
                is_superuser=True
            )
            db.add(admin)
            await db.commit()
            print(f"Created admin user: {username} / {password}")
        else:
            print(f"Admin user '{username}' already exists")


if __name__ == "__main__":
    asyncio.run(create_admin_user())
