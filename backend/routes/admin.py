"""
Admin API routes for bot management.
"""

import os
import uuid
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.auth import create_session, delete_session, verify_credentials
from backend.database import get_db
from backend.dependencies import get_current_admin
from backend.models import AdminSession, Bot
from backend.schemas import (
    BotCreate,
    BotResponse,
    BotUpdate,
    IngestResponse,
    LoginRequest,
    LoginResponse,
    MessageOnlyResponse,
)

router = APIRouter(prefix="/api/admin", tags=["admin"])

# Avatar storage directory
AVATAR_DIR = "data/avatars"
os.makedirs(AVATAR_DIR, exist_ok=True)


# Authentication endpoints
@router.post("/login", response_model=LoginResponse)
async def login(
    credentials: LoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    """
    Admin login endpoint.
    
    Creates a session and sets a cookie on successful authentication.
    """
    if not verify_credentials(credentials.username, credentials.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    
    # Create session
    token, expires_at = await create_session(db, credentials.username)
    
    # Set cookie
    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        max_age=24 * 60 * 60,  # 24 hours
        samesite="lax",
    )
    
    return LoginResponse(
        message="Login successful",
        username=credentials.username,
    )


@router.post("/logout", response_model=MessageOnlyResponse)
async def logout(
    response: Response,
    admin: AdminSession = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """
    Admin logout endpoint.
    
    Deletes the session and clears the cookie.
    """
    # Get token from admin session
    result = await db.execute(
        select(AdminSession).where(AdminSession.id == admin.id)
    )
    session = result.scalar_one_or_none()
    
    if session:
        await db.delete(session)
        await db.commit()
    
    # Clear cookie
    response.delete_cookie(key="session_token")
    
    return MessageOnlyResponse(message="Logout successful")


@router.get("/me", response_model=LoginResponse)
async def get_current_user(admin: AdminSession = Depends(get_current_admin)):
    """Get current admin user info."""
    return LoginResponse(
        message="Authenticated",
        username=admin.username,
    )


# Bot CRUD endpoints
@router.get("/bots", response_model=List[BotResponse])
async def list_bots(
    admin: AdminSession = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """List all bots."""
    result = await db.execute(select(Bot))
    bots = result.scalars().all()
    return bots


@router.post("/bots", response_model=BotResponse, status_code=status.HTTP_201_CREATED)
async def create_bot(
    bot_data: BotCreate,
    admin: AdminSession = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Create a new bot."""
    bot = Bot(**bot_data.model_dump())
    db.add(bot)
    await db.commit()
    await db.refresh(bot)
    return bot


@router.get("/bots/{bot_id}", response_model=BotResponse)
async def get_bot(
    bot_id: str,
    admin: AdminSession = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific bot by ID."""
    result = await db.execute(select(Bot).where(Bot.id == bot_id))
    bot = result.scalar_one_or_none()
    
    if not bot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bot not found",
        )
    
    return bot


@router.put("/bots/{bot_id}", response_model=BotResponse)
async def update_bot(
    bot_id: str,
    bot_data: BotUpdate,
    admin: AdminSession = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Update a bot."""
    result = await db.execute(select(Bot).where(Bot.id == bot_id))
    bot = result.scalar_one_or_none()
    
    if not bot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bot not found",
        )
    
    # Update only provided fields
    update_data = bot_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(bot, field, value)
    
    await db.commit()
    await db.refresh(bot)
    return bot


@router.delete("/bots/{bot_id}", response_model=MessageOnlyResponse)
async def delete_bot(
    bot_id: str,
    admin: AdminSession = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Delete a bot."""
    result = await db.execute(select(Bot).where(Bot.id == bot_id))
    bot = result.scalar_one_or_none()
    
    if not bot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bot not found",
        )
    
    # Delete avatar if exists
    if bot.avatar_url and os.path.exists(bot.avatar_url):
        try:
            os.remove(bot.avatar_url)
        except Exception:
            pass  # Ignore errors
    
    await db.delete(bot)
    await db.commit()
    
    return MessageOnlyResponse(message="Bot deleted successfully")


# Avatar upload endpoint
@router.post("/bots/{bot_id}/avatar", response_model=MessageOnlyResponse)
async def upload_avatar(
    bot_id: str,
    file: UploadFile = File(...),
    admin: AdminSession = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Upload an avatar image for a bot."""
    # Validate bot exists
    result = await db.execute(select(Bot).where(Bot.id == bot_id))
    bot = result.scalar_one_or_none()
    
    if not bot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bot not found",
        )
    
    # Validate file type
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be an image",
        )
    
    # Generate unique filename
    file_ext = os.path.splitext(file.filename)[1] if file.filename else ".png"
    filename = f"{uuid.uuid4()}{file_ext}"
    filepath = os.path.join(AVATAR_DIR, filename)
    
    # Save file
    try:
        contents = await file.read()
        with open(filepath, "wb") as f:
            f.write(contents)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {str(e)}",
        )
    
    # Delete old avatar if exists
    if bot.avatar_url and os.path.exists(bot.avatar_url):
        try:
            os.remove(bot.avatar_url)
        except Exception:
            pass
    
    # Update bot
    bot.avatar_url = filepath
    await db.commit()
    
    return MessageOnlyResponse(message="Avatar uploaded successfully")


# File upload endpoint for documents
@router.post("/bots/{bot_id}/upload", response_model=IngestResponse)
async def upload_document(
    bot_id: str,
    file: UploadFile = File(...),
    admin: AdminSession = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """
    Upload and ingest a document file (PDF, MD, TXT, DOCX) for a bot.
    """
    from backend.bot_services import ingest_file_for_bot
    
    # Validate bot exists
    result = await db.execute(select(Bot).where(Bot.id == bot_id))
    bot = result.scalar_one_or_none()
    
    if not bot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bot not found",
        )
    
    # Validate file type
    allowed_extensions = {".pdf", ".md", ".txt", ".docx", ".html"}
    file_ext = os.path.splitext(file.filename)[1].lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}",
        )
    
    # Save uploaded file
    upload_dir = Path("documents/uploads")
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = upload_dir / f"{bot_id}_{file.filename}"
    
    try:
        contents = await file.read()
        with open(file_path, "wb") as f:
            f.write(contents)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {str(e)}",
        )
    
    # Process and ingest file
    result = ingest_file_for_bot(bot_id, str(file_path))
    
    # Update bot's source info
    bot.source_type = "file"
    bot.source_content = file.filename
    await db.commit()
    
    return IngestResponse(**result)


# Content ingestion endpoint
@router.post("/bots/{bot_id}/ingest", response_model=IngestResponse)
async def ingest_content(
    bot_id: str,
    admin: AdminSession = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """
    Ingest content for a bot based on its source_type and source_content.
    """
    from backend.bot_services import ingest_text_for_bot, ingest_url_for_bot
    
    # Validate bot exists
    result = await db.execute(select(Bot).where(Bot.id == bot_id))
    bot = result.scalar_one_or_none()
    
    if not bot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bot not found",
        )
    
    if not bot.source_type or not bot.source_content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bot must have source_type and source_content configured",
        )
    
    # Ingest based on source type
    if bot.source_type == "url":
        result = await ingest_url_for_bot(bot_id, bot.source_content)
    elif bot.source_type == "text":
        result = await ingest_text_for_bot(bot_id, bot.source_content)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported source_type: {bot.source_type}",
        )
    
    return IngestResponse(**result)
