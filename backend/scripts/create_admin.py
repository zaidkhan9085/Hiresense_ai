"""Create the first admin, or promote an existing user to admin.

Run from backend/:   uv run python -m scripts.create_admin
The password is typed at a hidden prompt (getpass), so it never lands in shell history.
"""

import asyncio
import getpass

from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.db.session import SessionFactory
from app.modules.auth.schemas import RegisterRequest
from app.modules.users.models import User
from app.modules.users.repository import SqlUserRepository
from app.modules.users.schemas import UserRole


async def create_or_promote_admin(
    session: AsyncSession, email: str, full_name: str, password: str
) -> tuple[User, bool]:
    """Return (user, created). An existing user is promoted and re-activated; password kept."""
    data = RegisterRequest(email=email, password=password, full_name=full_name)  # same rules
    users = SqlUserRepository(session)

    user = await users.get_by_email(data.email)
    created = user is None
    if user is None:
        user = User(
            email=data.email.lower(),
            hashed_password=await asyncio.to_thread(hash_password, data.password),
            full_name=data.full_name,
        )
        users.add(user)
    user.role = UserRole.ADMIN
    user.is_active = True
    await users.commit_and_refresh(user)
    return user, created


async def main() -> None:
    email = input("Admin email: ").strip()
    full_name = input("Full name: ").strip()
    password = getpass.getpass("Password (min 8 chars): ")
    if getpass.getpass("Repeat password: ") != password:
        raise SystemExit("Passwords do not match.")

    async with SessionFactory() as session:
        try:
            user, created = await create_or_promote_admin(session, email, full_name, password)
        except ValidationError as error:
            details = error.errors(include_url=False, include_input=False)
            raise SystemExit(f"Invalid input: {details}") from None
    print(f"{'Created' if created else 'Promoted'} admin: {user.email}")


if __name__ == "__main__":
    asyncio.run(main())
