"""
Authentication service for admin users.

Handles password hashing, session management, and authentication.
"""

import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models import AdminSession

# Admin credentials (in production, use environment variables)
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"  # Change this in production!

# Session configuration
SESSION_DURATION_HOURS = 24


def hash_password(password: str) -> str:
    """
    Hash a password using SHA-256.
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password
    """
    return hashlib.sha256(password.encode()).hexdigest()


def generate_session_token() -> str:
    """
    Generate a secure random session token.
    
    Returns:
        64-character hex token
    """
    return secrets.token_hex(32)


def hash_token(token: str) -> str:
    """
    Hash a session token using SHA-256.
    
    Args:
        token: Session token
        
    Returns:
        Hashed token
    """
    return hashlib.sha256(token.encode()).hexdigest()


async def create_session(db: AsyncSession, username: str) -> tuple[str, datetime]:
    """
    Create a new admin session.
    
    Args:
        db: Database session
        username: Admin username
        
    Returns:
        Tuple of (session_token, expires_at)
    """
    token = generate_session_token()
    token_hash = hash_token(token)
    expires_at = datetime.utcnow() + timedelta(hours=SESSION_DURATION_HOURS)
    
    session = AdminSession(
        username=username,
        token_hash=token_hash,
        expires_at=expires_at,
    )
    
    db.add(session)
    await db.commit()
    
    return token, expires_at


async def get_session(db: AsyncSession, token: str) -> Optional[AdminSession]:
    """
    Get an admin session by token.
    
    Args:
        db: Database session
        token: Session token
        
    Returns:
        AdminSession if valid, None otherwise
    """
    token_hash = hash_token(token)
    
    result = await db.execute(
        select(AdminSession).where(AdminSession.token_hash == token_hash)
    )
    session = result.scalar_one_or_none()
    
    if not session:
        return None
    
    # Check if expired
    if session.expires_at < datetime.utcnow():
        await db.delete(session)
        await db.commit()
        return None
    
    return session


async def delete_session(db: AsyncSession, token: str) -> bool:
    """
    Delete an admin session (logout).
    
    Args:
        db: Database session
        token: Session token
        
    Returns:
        True if deleted, False if not found
    """
    token_hash = hash_token(token)
    
    result = await db.execute(
        select(AdminSession).where(AdminSession.token_hash == token_hash)
    )
    session = result.scalar_one_or_none()
    
    if session:
        await db.delete(session)
        await db.commit()
        return True
    
    return False


async def cleanup_expired_sessions(db: AsyncSession) -> int:
    """
    Clean up expired sessions.
    
    Args:
        db: Database session
        
    Returns:
        Number of sessions deleted
    """
    result = await db.execute(
        select(AdminSession).where(AdminSession.expires_at < datetime.utcnow())
    )
    sessions = result.scalars().all()
    
    for session in sessions:
        await db.delete(session)
    
    await db.commit()
    return len(sessions)


def verify_credentials(username: str, password: str) -> bool:
    """
    Verify admin credentials.
    
    Args:
        username: Username
        password: Password
        
    Returns:
        True if valid, False otherwise
    """
    return username == ADMIN_USERNAME and password == ADMIN_PASSWORD
