from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, hash_password, verify_password
from app.models.enums import UserRole
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repository = UserRepository(session)

    async def login(self, payload: LoginRequest) -> str:
        user = await self.repository.get_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Inactive account")
        return create_access_token(subject=str(user.id), role=user.role.value)

    async def register(self, payload: RegisterRequest) -> User:
        existing = await self.repository.get_by_email(payload.email)
        if existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already exists")

        user = User(
            email=payload.email,
            full_name=payload.full_name,
            hashed_password=hash_password(payload.password),
            role=payload.role,
            is_active=True,
        )
        await self.repository.create(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def bootstrap_admin(self, email: str, password: str) -> None:
        existing = await self.repository.get_by_email(email)
        if existing:
            return
        user = User(
            email=email,
            full_name="DataLens Admin",
            hashed_password=hash_password(password),
            role=UserRole.admin,
            is_active=True,
        )
        self.session.add(user)
        await self.session.commit()
