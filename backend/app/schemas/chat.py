"""
Pydantic schemas for chat-related operations
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class MessageType(str, Enum):
    """Message type enum"""
    USER = "user"
    BOT = "bot"
    SYSTEM = "system"

class ChatRequest(BaseModel):
    """Chat request schema"""
    message: str = Field(..., min_length=1, max_length=1000, description="User message")
    language: str = Field(default="en", description="Language code")
    session_id: Optional[str] = Field(None, description="Session ID for conversation continuity")
    conversation_history: Optional[List[Dict[str, Any]]] = Field(None, description="Previous conversation messages")

class ChatResponse(BaseModel):
    """Chat response schema"""
    response: str = Field(..., description="Bot response message")
    session_id: str = Field(..., description="Session ID")
    language: str = Field(..., description="Response language")
    confidence: Optional[float] = Field(None, description="Confidence score")
    intent: Optional[str] = Field(None, description="Detected intent")
    entities: Optional[Dict[str, Any]] = Field(None, description="Extracted entities")
    visualization: Optional[Dict[str, Any]] = Field(None, description="Visualization data")
    sources: Optional[List[str]] = Field(None, description="Data sources used")
    response_time: Optional[float] = Field(None, description="Response time in seconds")

class ChatMessage(BaseModel):
    """Chat message schema"""
    id: str
    content: str
    sender: MessageType
    timestamp: datetime
    language: str
    visualization: Optional[Dict[str, Any]] = None

class ChatSession(BaseModel):
    """Chat session schema"""
    id: str
    user_id: Optional[int] = None
    language: str
    is_active: bool
    created_at: datetime
    last_activity: datetime
    message_count: int

class VisualizationData(BaseModel):
    """Visualization data schema"""
    type: str = Field(..., description="Visualization type: chart, map, table, heatmap")
    title: str = Field(..., description="Visualization title")
    data: Dict[str, Any] = Field(..., description="Visualization data")
    config: Optional[Dict[str, Any]] = Field(None, description="Visualization configuration")
    description: Optional[str] = Field(None, description="Visualization description")

class IntentClassification(BaseModel):
    """Intent classification schema"""
    intent: str = Field(..., description="Detected intent")
    confidence: float = Field(..., description="Confidence score")
    entities: Dict[str, Any] = Field(default_factory=dict, description="Extracted entities")

class QueryAnalysis(BaseModel):
    """Query analysis schema"""
    original_query: str = Field(..., description="Original user query")
    processed_query: str = Field(..., description="Processed query for database search")
    language: str = Field(..., description="Query language")
    intent: str = Field(..., description="Detected intent")
    entities: Dict[str, Any] = Field(default_factory=dict, description="Extracted entities")
    filters: Dict[str, Any] = Field(default_factory=dict, description="Applied filters")
    visualization_type: Optional[str] = Field(None, description="Suggested visualization type")
