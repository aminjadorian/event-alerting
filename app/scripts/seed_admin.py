import asyncio
from getpass import getpass

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import SessionLocal, engine
from app.models.user import User, UserRole


async def seed_admin(email: str, password: str) -> None:
    async with SessionLocal() as session:
        existing_admin = await session.scalar(select(User).where(User.email == email))
        if existing_admin:
            print(f"Admin user with email '{email}' already exists.")
            return

        session.add(
            User(
                name="Admin",
                email=email,
                hashed_password=hash_password(password),
                role=UserRole.ADMIN,
            )
        )

        await session.commit()
        print("Admin is created successfully.")


async def main() -> None:
    email = input("Email: ").strip().lower()
    password = getpass("Password: ")

    if not email or len(password) < 8:
        print("Email is required and password must be at least 8 characters long.")
        return

    await seed_admin(email, password)
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
