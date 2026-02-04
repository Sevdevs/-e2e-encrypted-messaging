"""API routes for user management and search."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models import User
from app.schemas import UserResponse, UserSearch
from app.dependencies import get_current_user
from typing import List

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """Get current user's information."""
    return UserResponse.model_validate(current_user)


@router.get("/search", response_model=List[UserSearch])
async def search_users(
    query: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = 10
):
    """Search for users by username.
    
    Returns minimal user info for recipient selection.
    Excludes current user from results.
    """
    if len(query) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Query must be at least 2 characters"
        )
    
    # Search for users by username (case-insensitive)
    result = await db.execute(
        select(User)
        .where(
            User.username.ilike(f"%{query}%"),
            User.id != current_user.id
        )
        .limit(limit)
    )
    users = result.scalars().all()
    
    return [UserSearch.model_validate(u) for u in users]


@router.get("/{username}", response_model=UserResponse)
async def get_user_by_username(
    username: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get public information about a user by username.
    
    Returns public key for message encryption.
    """
    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserResponse.model_validate(user)
