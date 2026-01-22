"""
Pydantic schemas for request/response validation.
"""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


# Bot Schemas
class BotBase(BaseModel):
    """Base schema for Bot with common fields."""
    
    name: str = Field(..., min_length=1, max_length=255, description="Bot name")
    welcome_message: Optional[str] = Field(None, description="Welcome message")
    accent_color: str = Field(
        "#3B82F6", pattern=r"^#[0-9A-Fa-f]{6}$", description="Hex color code"
    )
    position: str = Field(
        "bottom-right",
        pattern=r"^(bottom-right|bottom-left|bottom-center)$",
        description="Widget position",
    )
    show_button_text: bool = Field(False, description="Show text on chat button")
    button_text: str = Field(
        "Chat with us", min_length=1, max_length=100, description="Chat button text"
    )
    source_type: Optional[str] = Field(
        None, pattern=r"^(url|text|file)$", description="Knowledge source type"
    )
    source_content: Optional[str] = Field(None, description="URL or text content")
    message_limit: int = Field(
        1000, ge=1, le=1000000, description="Monthly message limit"
    )


class BotCreate(BotBase):
    """Schema for creating a new bot."""
    pass


class BotUpdate(BaseModel):
    """Schema for updating a bot (all fields optional)."""
    
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    welcome_message: Optional[str] = None
    accent_color: Optional[str] = Field(None, pattern=r"^#[0-9A-Fa-f]{6}$")
    position: Optional[str] = Field(
        None, pattern=r"^(bottom-right|bottom-left|bottom-center)$"
    )
    show_button_text: Optional[bool] = None
    button_text: Optional[str] = Field(None, min_length=1, max_length=100)
    source_type: Optional[str] = Field(None, pattern=r"^(url|text|file)$")
    source_content: Optional[str] = None
    message_limit: Optional[int] = Field(None, ge=1, le=1000000)


class BotResponse(BotBase):
    """Schema for bot response."""
    
    id: str
    avatar_url: Optional[str]
    api_key: str
    message_count: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class BotPublicConfig(BaseModel):
    """Public bot configuration for widget (no sensitive data)."""
    
    name: str
    welcome_message: Optional[str]
    avatar_url: Optional[str]
    accent_color: str
    position: str
    show_button_text: bool
    button_text: str
    
    class Config:
        from_attributes = True


# Authentication Schemas
class LoginRequest(BaseModel):
    """Schema for admin login request."""
    
    username: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=1)


class LoginResponse(BaseModel):
    """Schema for login response."""
    
    message: str
    username: str


# Chat Schemas
class ChatMessage(BaseModel):
    """Schema for a chat message in conversation history."""
    
    role: str = Field(..., pattern=r"^(user|assistant)$")
    content: str


class ChatRequest(BaseModel):
    """Schema for chat request from widget."""
    
    bot_id: str
    api_key: str
    session_id: str
    message: str = Field(..., min_length=1, max_length=10000)
    conversation_history: List[ChatMessage] = Field(default_factory=list, max_length=50)


class ChatResponse(BaseModel):
    """Schema for chat response."""
    
    response: str
    sources: List[dict] = []


# Generic Response Schemas
class MessageOnlyResponse(BaseModel):
    """Generic response with just a message."""
    
    message: str


class IngestResponse(BaseModel):
    """Response for content ingestion."""
    
    success: bool
    message: str
    chunks: int = 0
    embeddings: int = 0
