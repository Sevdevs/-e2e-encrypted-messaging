"""Pydantic schemas for request/response validation."""
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime
from uuid import UUID


# ============ User Schemas ============

class UserRegister(BaseModel):
    """User registration request."""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=12, max_length=128)
    encrypted_private_key: str  # Client-encrypted private key
    public_key: str  # Public key for E2E encryption
    
    @validator('username')
    def username_alphanumeric(cls, v):
        """Ensure username is alphanumeric with underscores/hyphens."""
        if not v.replace('_', '').replace('-', '').isalnum():
            raise ValueError('Username must be alphanumeric (underscores and hyphens allowed)')
        return v


class UserLogin(BaseModel):
    """User login request."""
    username: str
    password: str
    mfa_token: Optional[str] = None  # Optional TOTP token


class UserResponse(BaseModel):
    """User response (public information)."""
    id: UUID
    username: str
    email: EmailStr
    public_key: str
    mfa_enabled: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserWithKeys(BaseModel):
    """User response with encrypted private key (for owner only)."""
    id: UUID
    username: str
    email: EmailStr
    encrypted_private_key: str
    public_key: str
    mfa_enabled: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============ Auth Schemas ============

class TokenResponse(BaseModel):
    """JWT token response."""
    access_token: str
    token_type: str = "bearer"
    user: UserWithKeys


class MFASetup(BaseModel):
    """MFA setup response."""
    secret: str
    qr_code_url: str


class MFAEnable(BaseModel):
    """Enable MFA request."""
    token: str  # TOTP token to verify setup


# ============ Message Schemas ============

class MessageCreate(BaseModel):
    """Create encrypted message request."""
    recipient_id: UUID
    encrypted_content: str  # JSON string with encrypted data and nonce
    
    @validator('encrypted_content')
    def validate_encrypted_content(cls, v):
        """Ensure encrypted content is not empty."""
        if not v or len(v.strip()) == 0:
            raise ValueError('Encrypted content cannot be empty')
        return v


class MessageResponse(BaseModel):
    """Message response."""
    id: UUID
    sender_id: UUID
    recipient_id: UUID
    encrypted_content: str
    created_at: datetime
    read_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class MessageList(BaseModel):
    """List of messages."""
    messages: list[MessageResponse]
    total: int


# ============ User Search ============

class UserSearch(BaseModel):
    """User search result (minimal info for recipient selection)."""
    id: UUID
    username: str
    public_key: str
    
    class Config:
        from_attributes = True
