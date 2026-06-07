import hashlib
import secrets
from datetime import UTC, datetime, timedelta

from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.user import User
from app.schemas.auth import TokenResponse, UserRegister

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

ALGORITHM = "HS256"


class AuthService:
    def hash_password(self, password: str) -> str:
        return pwd_context.hash(password)

    def verify_password(self, plain: str, hashed: str) -> bool:
        return pwd_context.verify(plain, hashed)

    def create_access_token(self, user_id: str) -> str:
        expire = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
        return jwt.encode({"sub": user_id, "exp": expire, "type": "access"}, settings.secret_key, algorithm=ALGORITHM)

    def create_refresh_token(self, user_id: str) -> str:
        expire = datetime.now(UTC) + timedelta(days=settings.refresh_token_expire_days)
        return jwt.encode({"sub": user_id, "exp": expire, "type": "refresh"}, settings.secret_key, algorithm=ALGORITHM)

    def decode_token(self, token: str, token_type: str = "access") -> str | None:
        try:
            payload = jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
            if payload.get("type") != token_type:
                return None
            return payload.get("sub")
        except JWTError:
            return None

    async def register(self, db: AsyncSession, data: UserRegister) -> User:
        user = User(email=data.email, password_hash=self.hash_password(data.password))
        db.add(user)
        await db.flush()
        return user

    async def authenticate(self, db: AsyncSession, email: str, password: str) -> User | None:
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if not user or not self.verify_password(password, user.password_hash):
            return None
        return user

    def issue_tokens(self, user: User) -> TokenResponse:
        return TokenResponse(
            access_token=self.create_access_token(user.id),
            refresh_token=self.create_refresh_token(user.id),
        )

    @staticmethod
    def hash_platform_key(key: str) -> str:
        return hashlib.sha256(key.encode()).hexdigest()

    @staticmethod
    def generate_platform_key() -> str:
        return f"lgw_sk_{secrets.token_urlsafe(32)}"


auth_service = AuthService()
