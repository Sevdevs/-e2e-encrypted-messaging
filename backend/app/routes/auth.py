"""API routes for user authentication."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models import User, Session
from app.schemas import (
    UserRegister, UserLogin, TokenResponse, 
    MFASetup, MFAEnable, UserWithKeys
)
from app.security import (
    hash_password, verify_password, create_access_token,
    generate_totp_secret, verify_totp, hash_token
)
from app.dependencies import get_current_user
from datetime import datetime, timedelta
import pyotp

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserRegister,
    db: AsyncSession = Depends(get_db)
):
    """Register a new user.
    
    Security considerations:
    - Password is hashed with Argon2id before storage
    - Private key comes pre-encrypted from client
    - Username and email uniqueness enforced
    - Minimum password length: 12 characters
    """
    # Check if username already exists
    result = await db.execute(select(User).where(User.username == user_data.username))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists"
        )
    
    # Check if email already exists
    result = await db.execute(select(User).where(User.email == user_data.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already exists"
        )
    
    # Hash password with Argon2
    password_hash = hash_password(user_data.password)
    
    # Create new user
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=password_hash,
        encrypted_private_key=user_data.encrypted_private_key,
        public_key=user_data.public_key
    )
    
    db.add(new_user)
    await db.flush()
    
    # Create access token
    access_token = create_access_token(str(new_user.id))
    
    # Store session
    session = Session(
        user_id=new_user.id,
        token_hash=hash_token(access_token),
        expires_at=datetime.utcnow() + timedelta(minutes=60)
    )
    db.add(session)
    await db.commit()
    
    # Return token and user info
    return TokenResponse(
        access_token=access_token,
        user=UserWithKeys.model_validate(new_user)
    )


@router.post("/login", response_model=TokenResponse)
async def login(
    credentials: UserLogin,
    db: AsyncSession = Depends(get_db)
):
    """Authenticate user and return JWT token.
    
    Security considerations:
    - Verifies password using Argon2
    - Checks TOTP token if MFA is enabled
    - Creates session for token revocation support
    - Returns encrypted private key for client-side decryption
    """
    # Find user by username
    result = await db.execute(select(User).where(User.username == credentials.username))
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    # Check MFA if enabled
    if user.mfa_enabled:
        if not credentials.mfa_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="MFA token required"
            )
        
        if not verify_totp(user.mfa_secret, credentials.mfa_token):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid MFA token"
            )
    
    # Update last login
    user.last_login = datetime.utcnow()
    
    # Create access token
    access_token = create_access_token(str(user.id))
    
    # Store session
    session = Session(
        user_id=user.id,
        token_hash=hash_token(access_token),
        expires_at=datetime.utcnow() + timedelta(minutes=60)
    )
    db.add(session)
    await db.commit()
    
    return TokenResponse(
        access_token=access_token,
        user=UserWithKeys.model_validate(user)
    )


@router.post("/mfa/setup", response_model=MFASetup)
async def setup_mfa(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate TOTP secret for MFA setup.
    
    Returns QR code URL for authenticator apps.
    Does not enable MFA until verified with /mfa/enable.
    """
    if current_user.mfa_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="MFA already enabled"
        )
    
    # Generate new TOTP secret
    secret = generate_totp_secret()
    
    # Store secret temporarily (not enabled yet)
    current_user.mfa_secret = secret
    await db.commit()
    
    # Generate provisioning URI for QR code
    totp = pyotp.TOTP(secret)
    provisioning_uri = totp.provisioning_uri(
        name=current_user.email,
        issuer_name="E2E Messaging App"
    )
    
    return MFASetup(
        secret=secret,
        qr_code_url=provisioning_uri
    )


@router.post("/mfa/enable")
async def enable_mfa(
    mfa_data: MFAEnable,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Enable MFA after verifying TOTP token.
    
    Requires user to prove they can generate valid tokens.
    """
    if current_user.mfa_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="MFA already enabled"
        )
    
    if not current_user.mfa_secret:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="MFA not set up. Call /mfa/setup first"
        )
    
    # Verify TOTP token
    if not verify_totp(current_user.mfa_secret, mfa_data.token):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid MFA token"
        )
    
    # Enable MFA
    current_user.mfa_enabled = True
    await db.commit()
    
    return {"message": "MFA enabled successfully"}


@router.post("/logout")
async def logout(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Logout user by revoking current session.
    
    Security consideration:
    - Revokes JWT token by marking session as revoked
    - Client should delete token from storage
    """
    # Get current session from dependencies (token is validated there)
    # For simplicity, revoke all active sessions for this user
    result = await db.execute(
        select(Session).where(
            Session.user_id == current_user.id,
            Session.revoked == False
        )
    )
    sessions = result.scalars().all()
    
    for session in sessions:
        session.revoked = True
    
    await db.commit()
    
    return {"message": "Logged out successfully"}
