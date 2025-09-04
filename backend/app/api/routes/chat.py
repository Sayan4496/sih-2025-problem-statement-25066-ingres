"""
Chat API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import uuid
import time
import logging

from app.core.database import get_db
from app.schemas.chat import ChatRequest, ChatResponse, ChatSession, ChatMessage
from app.services.chatbot import ChatbotService
from app.services.translation import TranslationService
from app.services.visualization import VisualizationService
from app.core.exceptions import ChatbotException

router = APIRouter()

@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """
    Process chat message and return response
    """
    try:
        start_time = time.time()
        
        # Initialize services
        chatbot_service = ChatbotService(db)
        translation_service = TranslationService()
        visualization_service = VisualizationService()
        
        # Generate session ID if not provided
        session_id = request.session_id or str(uuid.uuid4())
        
        # Translate message if needed
        if request.language != "en":
            translated_message = await translation_service.translate_to_english(
                request.message, request.language
            )
        else:
            translated_message = request.message
        
        # Process the message
        response_data = await chatbot_service.process_message(
            message=translated_message,
            language=request.language,
            session_id=session_id,
            conversation_history=request.conversation_history or []
        )
        
        # Translate response if needed
        if request.language != "en":
            response_data["response"] = await translation_service.translate_from_english(
                response_data["response"], request.language
            )
        
        # Generate visualization if applicable
        if response_data.get("visualization_type"):
            visualization_data = await visualization_service.generate_visualization(
                response_data["data"],
                response_data["visualization_type"],
                request.language
            )
            response_data["visualization"] = visualization_data
        
        # Calculate response time
        response_time = time.time() - start_time
        response_data["response_time"] = response_time
        
        # Create response
        response = ChatResponse(
            response=response_data["response"],
            session_id=session_id,
            language=request.language,
            confidence=response_data.get("confidence"),
            intent=response_data.get("intent"),
            entities=response_data.get("entities"),
            visualization=response_data.get("visualization"),
            sources=response_data.get("sources"),
            response_time=response_time
        )
        
        logging.info(f"Chat response generated in {response_time:.2f}s")
        return response
        
    except Exception as e:
        logging.error(f"Error processing chat message: {e}")
        raise ChatbotException(f"Failed to process message: {str(e)}")

@router.get("/sessions/{session_id}", response_model=ChatSession)
async def get_chat_session(
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    Get chat session details
    """
    try:
        chatbot_service = ChatbotService(db)
        session = await chatbot_service.get_session(session_id)
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        return session
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error getting chat session: {e}")
        raise ChatbotException(f"Failed to get session: {str(e)}")

@router.get("/sessions/{session_id}/messages", response_model=List[ChatMessage])
async def get_chat_messages(
    session_id: str,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """
    Get chat messages for a session
    """
    try:
        chatbot_service = ChatbotService(db)
        messages = await chatbot_service.get_session_messages(
            session_id, limit, offset
        )
        
        return messages
        
    except Exception as e:
        logging.error(f"Error getting chat messages: {e}")
        raise ChatbotException(f"Failed to get messages: {str(e)}")

@router.delete("/sessions/{session_id}")
async def delete_chat_session(
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    Delete a chat session
    """
    try:
        chatbot_service = ChatbotService(db)
        await chatbot_service.delete_session(session_id)
        
        return {"message": "Session deleted successfully"}
        
    except Exception as e:
        logging.error(f"Error deleting chat session: {e}")
        raise ChatbotException(f"Failed to delete session: {str(e)}")

@router.post("/analyze")
async def analyze_query(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """
    Analyze a query without generating a full response
    """
    try:
        chatbot_service = ChatbotService(db)
        analysis = await chatbot_service.analyze_query(request.message)
        
        return analysis
        
    except Exception as e:
        logging.error(f"Error analyzing query: {e}")
        raise ChatbotException(f"Failed to analyze query: {str(e)}")
