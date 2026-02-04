"""API routes for messaging functionality."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_
from app.database import get_db
from app.models import User, Message
from app.schemas import MessageCreate, MessageResponse, MessageList, UserSearch
from app.dependencies import get_current_user
from typing import List
from uuid import UUID
from datetime import datetime

router = APIRouter(prefix="/messages", tags=["Messages"])


@router.post("/", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def send_message(
    message_data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Send an encrypted message to another user.
    
    Security considerations:
    - Message content is already encrypted client-side
    - Server only routes encrypted data
    - Validates recipient exists
    """
    # Verify recipient exists
    result = await db.execute(select(User).where(User.id == message_data.recipient_id))
    recipient = result.scalar_one_or_none()
    
    if not recipient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipient not found"
        )
    
    # Create message
    new_message = Message(
        sender_id=current_user.id,
        recipient_id=message_data.recipient_id,
        encrypted_content=message_data.encrypted_content
    )
    
    db.add(new_message)
    await db.commit()
    await db.refresh(new_message)
    
    return MessageResponse.model_validate(new_message)


@router.get("/", response_model=MessageList)
async def get_messages(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 50
):
    """Get all messages for current user (sent and received).
    
    Returns messages in chronological order.
    """
    # Get messages where user is sender or recipient
    result = await db.execute(
        select(Message)
        .where(
            or_(
                Message.sender_id == current_user.id,
                Message.recipient_id == current_user.id
            )
        )
        .order_by(Message.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    messages = result.scalars().all()
    
    # Get total count
    count_result = await db.execute(
        select(Message)
        .where(
            or_(
                Message.sender_id == current_user.id,
                Message.recipient_id == current_user.id
            )
        )
    )
    total = len(count_result.scalars().all())
    
    return MessageList(
        messages=[MessageResponse.model_validate(m) for m in messages],
        total=total
    )


@router.get("/conversation/{user_id}", response_model=MessageList)
async def get_conversation(
    user_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 50
):
    """Get conversation with a specific user.
    
    Returns all messages between current user and specified user.
    """
    # Get messages between current user and specified user
    result = await db.execute(
        select(Message)
        .where(
            or_(
                and_(Message.sender_id == current_user.id, Message.recipient_id == user_id),
                and_(Message.sender_id == user_id, Message.recipient_id == current_user.id)
            )
        )
        .order_by(Message.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    messages = result.scalars().all()
    
    # Get total count
    count_result = await db.execute(
        select(Message)
        .where(
            or_(
                and_(Message.sender_id == current_user.id, Message.recipient_id == user_id),
                and_(Message.sender_id == user_id, Message.recipient_id == current_user.id)
            )
        )
    )
    total = len(count_result.scalars().all())
    
    return MessageList(
        messages=[MessageResponse.model_validate(m) for m in messages],
        total=total
    )


@router.put("/{message_id}/read")
async def mark_message_read(
    message_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Mark a message as read.
    
    Only recipient can mark message as read.
    """
    result = await db.execute(select(Message).where(Message.id == message_id))
    message = result.scalar_one_or_none()
    
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    if message.recipient_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only recipient can mark message as read"
        )
    
    message.read_at = datetime.utcnow()
    await db.commit()
    
    return {"message": "Message marked as read"}
