"""
FastAPI dependencies for authentication and authorization.
"""

from typing import Annotated, Optional

from fastapi import Cookie, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.auth import get_session
from backend.database import get_db
from backend.models import AdminSession


async def get_current_admin(
    session_token: Annotated[Optional[str], Cookie()] = None,
    db: AsyncSession = Depends(get_db),
) -> AdminSession:
    """
    Dependency to get current authenticated admin.
    
    Args:
        session_token: Session token from cookie
        db: Database session
        
    Returns:
        AdminSession if authenticated
        
    Raises:
        HTTPException: If not authenticated
    """
    if not session_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    
    session = await get_session(db, session_token)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session",
        )
    
    return session
