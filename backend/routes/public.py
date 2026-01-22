"""
Public API routes for widget integration.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.models import Bot, Conversation, Message
from backend.schemas import BotPublicConfig, ChatRequest, ChatResponse

router = APIRouter(prefix="/api/public", tags=["public"])


@router.get("/bots/{bot_id}/config", response_model=BotPublicConfig)
async def get_bot_config(
    bot_id: str,
    api_key: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Get public bot configuration for widget initialization.
    
    Requires valid bot_id and api_key.
    """
    result = await db.execute(
        select(Bot).where(Bot.id == bot_id, Bot.api_key == api_key)
    )
    bot = result.scalar_one_or_none()
    
    if not bot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bot not found or invalid API key",
        )
    
    return BotPublicConfig(
        name=bot.name,
        welcome_message=bot.welcome_message,
        avatar_url=bot.avatar_url,
        accent_color=bot.accent_color,
        position=bot.position,
        show_button_text=bot.show_button_text,
        button_text=bot.button_text,
    )


@router.get("/bots/{bot_id}/avatar")
async def get_bot_avatar(
    bot_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get bot avatar image."""
    result = await db.execute(select(Bot).where(Bot.id == bot_id))
    bot = result.scalar_one_or_none()
    
    if not bot or not bot.avatar_url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Avatar not found",
        )
    
    return FileResponse(bot.avatar_url)


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Handle chat requests from widgets.
    
    Validates bot credentials and processes the chat message.
    This will be fully implemented after vector storage is updated.
    """
    # Validate bot and API key
    result = await db.execute(
        select(Bot).where(Bot.id == request.bot_id, Bot.api_key == request.api_key)
    )
    bot = result.scalar_one_or_none()
    
    if not bot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bot not found or invalid API key",
        )
    
    # Check message limit
    if bot.message_count >= bot.message_limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Message limit exceeded",
        )
    
    # Get or create conversation
    conv_result = await db.execute(
        select(Conversation).where(
            Conversation.bot_id == request.bot_id,
            Conversation.session_id == request.session_id,
        )
    )
    conversation = conv_result.scalar_one_or_none()
    
    if not conversation:
        conversation = Conversation(
            bot_id=request.bot_id,
            session_id=request.session_id,
        )
        db.add(conversation)
        await db.commit()
        await db.refresh(conversation)
    
    # Save user message
    user_message = Message(
        conversation_id=conversation.id,
        role="user",
        content=request.message,
    )
    db.add(user_message)
    await db.flush()
    
    # Get RAG response
    from backend.bot_services import get_chat_response_for_bot
    
    rag_result = await get_chat_response_for_bot(
        bot_id=request.bot_id,
        query=request.message,
        conversation_history=[{"role": msg.role, "content": msg.content} for msg in request.conversation_history],
    )
    
    response_text = rag_result["response"]
    sources = rag_result.get("sources", [])
    
    # Save assistant message
    assistant_message = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=response_text,
    )
    db.add(assistant_message)
    
    # Increment message count
    bot.message_count += 1
    
    await db.commit()
    
    return ChatResponse(
        response=response_text,
        sources=sources,
    )
