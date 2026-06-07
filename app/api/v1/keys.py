from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.config import settings
from app.database import get_db
from app.models.platform_key import PlatformKey
from app.models.user import User
from app.schemas.keys import PlatformKeyCreate, PlatformKeyCreatedResponse, PlatformKeyResponse
from app.services.auth_service import auth_service
router = APIRouter(prefix="/keys", tags=["keys"])


@router.get("", response_model=list[PlatformKeyResponse])
async def list_keys(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(PlatformKey)
        .where(PlatformKey.user_id == current_user.id)
        .order_by(PlatformKey.created_at.desc())
    )
    keys = result.scalars().all()
    return [
        PlatformKeyResponse(
            id=k.id,
            name=k.name,
            key_masked=f"{k.key_prefix}****{k.key_suffix}",
            is_enabled=k.is_enabled,
            created_at=k.created_at,
        )
        for k in keys
    ]


@router.post("", response_model=PlatformKeyCreatedResponse, status_code=status.HTTP_201_CREATED)
async def create_key(
    data: PlatformKeyCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    count_result = await db.execute(
        select(func.count())
        .select_from(PlatformKey)
        .where(PlatformKey.user_id == current_user.id)
    )
    if count_result.scalar_one() >= settings.max_platform_keys_per_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Maximum {settings.max_platform_keys_per_user} platform keys allowed",
        )

    raw_key = auth_service.generate_platform_key()
    platform_key = PlatformKey(
        user_id=current_user.id,
        name=data.name,
        key_hash=auth_service.hash_platform_key(raw_key),
        key_prefix=raw_key[:12],
        key_suffix=raw_key[-4:],
    )
    db.add(platform_key)
    await db.flush()

    return PlatformKeyCreatedResponse(
        id=platform_key.id,
        name=platform_key.name,
        key_masked=f"{platform_key.key_prefix}****{platform_key.key_suffix}",
        is_enabled=platform_key.is_enabled,
        created_at=platform_key.created_at,
        key=raw_key,
    )


@router.delete("/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_key(
    key_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(PlatformKey).where(PlatformKey.id == key_id, PlatformKey.user_id == current_user.id)
    )
    platform_key = result.scalar_one_or_none()
    if not platform_key:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Key not found")
    await db.delete(platform_key)


@router.patch("/{key_id}/toggle", response_model=PlatformKeyResponse)
async def toggle_key(
    key_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(PlatformKey).where(PlatformKey.id == key_id, PlatformKey.user_id == current_user.id)
    )
    platform_key = result.scalar_one_or_none()
    if not platform_key:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Key not found")

    platform_key.is_enabled = not platform_key.is_enabled
    await db.flush()

    return PlatformKeyResponse(
        id=platform_key.id,
        name=platform_key.name,
        key_masked=f"{platform_key.key_prefix}****{platform_key.key_suffix}",
        is_enabled=platform_key.is_enabled,
        created_at=platform_key.created_at,
    )
