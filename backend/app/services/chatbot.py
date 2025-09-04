"""
Chatbot service for processing user queries and generating responses
"""

from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
import logging
import json
import uuid
from datetime import datetime

from app.schemas.chat import ChatRequest, ChatResponse, ChatSession, ChatMessage
from app.services.llm_service import LLMService
from app.services.rag_service import RAGService
from app.services.intent_classifier import IntentClassifier
from app.services.entity_extractor import EntityExtractor
from app.models.chat_session import ChatSession as ChatSessionModel, ChatMessage as ChatMessageModel
from app.core.exceptions import ChatbotException

class ChatbotService:
    """Main chatbot service"""
    
    def __init__(self, db: Session):
        self.db = db
        self.llm_service = LLMService()
        self.rag_service = RAGService(db)
        self.intent_classifier = IntentClassifier()
        self.entity_extractor = EntityExtractor()
        
    async def process_message(
        self,
        message: str,
        language: str,
        session_id: str,
        conversation_history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Process user message and generate response
        """
        try:
            # Get or create session
            session = await self._get_or_create_session(session_id, language)
            
            # Classify intent
            intent_result = await self.intent_classifier.classify_intent(message)
            
            # Extract entities
            entities = await self.entity_extractor.extract_entities(message)
            
            # Determine if we need to query the database
            if intent_result["intent"] in ["data_query", "visualization_request", "analysis_request"]:
                # Use RAG to get relevant data
                rag_result = await self.rag_service.query_data(
                    message, entities, conversation_history
                )
                
                # Generate response with data
                response = await self.llm_service.generate_response_with_data(
                    message=message,
                    data=rag_result["data"],
                    intent=intent_result["intent"],
                    entities=entities,
                    language=language,
                    conversation_history=conversation_history
                )
                
                # Determine visualization type
                visualization_type = self._determine_visualization_type(
                    intent_result["intent"], entities, rag_result["data"]
                )
                
                result = {
                    "response": response["text"],
                    "confidence": response["confidence"],
                    "intent": intent_result["intent"],
                    "entities": entities,
                    "data": rag_result["data"],
                    "visualization_type": visualization_type,
                    "sources": rag_result["sources"]
                }
            else:
                # General conversation
                response = await self.llm_service.generate_general_response(
                    message=message,
                    intent=intent_result["intent"],
                    language=language,
                    conversation_history=conversation_history
                )
                
                result = {
                    "response": response["text"],
                    "confidence": response["confidence"],
                    "intent": intent_result["intent"],
                    "entities": entities
                }
            
            # Save message to database
            await self._save_message(
                session_id=session.id,
                message_type="user",
                content=message,
                language=language,
                intent=intent_result["intent"],
                entities=entities
            )
            
            # Save bot response
            await self._save_message(
                session_id=session.id,
                message_type="bot",
                content=result["response"],
                language=language,
                intent=intent_result["intent"],
                entities=entities,
                confidence=result.get("confidence"),
                visualization_data=result.get("visualization")
            )
            
            return result
            
        except Exception as e:
            logging.error(f"Error processing message: {e}")
            raise ChatbotException(f"Failed to process message: {str(e)}")
    
    async def analyze_query(self, query: str) -> Dict[str, Any]:
        """
        Analyze query without generating full response
        """
        try:
            intent_result = await self.intent_classifier.classify_intent(query)
            entities = await self.entity_extractor.extract_entities(query)
            
            return {
                "intent": intent_result["intent"],
                "confidence": intent_result["confidence"],
                "entities": entities,
                "suggested_visualization": self._suggest_visualization_type(
                    intent_result["intent"], entities
                )
            }
            
        except Exception as e:
            logging.error(f"Error analyzing query: {e}")
            raise ChatbotException(f"Failed to analyze query: {str(e)}")
    
    async def get_session(self, session_id: str) -> Optional[ChatSession]:
        """
        Get chat session by ID
        """
        try:
            session = self.db.query(ChatSessionModel).filter(
                ChatSessionModel.session_id == session_id
            ).first()
            
            if not session:
                return None
            
            return ChatSession(
                id=session.session_id,
                user_id=session.user_id,
                language=session.language,
                is_active=session.is_active,
                created_at=session.created_at,
                last_activity=session.last_activity,
                message_count=len(session.messages)
            )
            
        except Exception as e:
            logging.error(f"Error getting session: {e}")
            raise ChatbotException(f"Failed to get session: {str(e)}")
    
    async def get_session_messages(
        self, 
        session_id: str, 
        limit: int = 50, 
        offset: int = 0
    ) -> List[ChatMessage]:
        """
        Get messages for a session
        """
        try:
            session = self.db.query(ChatSessionModel).filter(
                ChatSessionModel.session_id == session_id
            ).first()
            
            if not session:
                return []
            
            messages = self.db.query(ChatMessageModel).filter(
                ChatMessageModel.session_id == session.id
            ).order_by(ChatMessageModel.created_at.desc()).offset(offset).limit(limit).all()
            
            return [
                ChatMessage(
                    id=str(msg.id),
                    content=msg.content,
                    sender=msg.message_type,
                    timestamp=msg.created_at,
                    language=msg.language,
                    visualization=msg.visualization_data
                )
                for msg in reversed(messages)
            ]
            
        except Exception as e:
            logging.error(f"Error getting session messages: {e}")
            raise ChatbotException(f"Failed to get session messages: {str(e)}")
    
    async def delete_session(self, session_id: str):
        """
        Delete a chat session
        """
        try:
            session = self.db.query(ChatSessionModel).filter(
                ChatSessionModel.session_id == session_id
            ).first()
            
            if session:
                self.db.delete(session)
                self.db.commit()
                
        except Exception as e:
            logging.error(f"Error deleting session: {e}")
            raise ChatbotException(f"Failed to delete session: {str(e)}")
    
    async def _get_or_create_session(self, session_id: str, language: str) -> ChatSessionModel:
        """
        Get existing session or create new one
        """
        session = self.db.query(ChatSessionModel).filter(
            ChatSessionModel.session_id == session_id
        ).first()
        
        if not session:
            session = ChatSessionModel(
                session_id=session_id,
                language=language,
                is_active=True
            )
            self.db.add(session)
            self.db.commit()
            self.db.refresh(session)
        else:
            # Update last activity
            session.last_activity = datetime.utcnow()
            self.db.commit()
        
        return session
    
    async def _save_message(
        self,
        session_id: int,
        message_type: str,
        content: str,
        language: str,
        intent: str = None,
        entities: Dict[str, Any] = None,
        confidence: float = None,
        visualization_data: Dict[str, Any] = None
    ):
        """
        Save message to database
        """
        message = ChatMessageModel(
            session_id=session_id,
            message_type=message_type,
            content=content,
            language=language,
            intent=intent,
            entities=entities,
            confidence=str(confidence) if confidence else None,
            visualization_data=visualization_data
        )
        
        self.db.add(message)
        self.db.commit()
    
    def _determine_visualization_type(
        self, 
        intent: str, 
        entities: Dict[str, Any], 
        data: Any
    ) -> Optional[str]:
        """
        Determine appropriate visualization type based on intent and data
        """
        if intent == "data_query":
            if "location" in entities:
                return "map"
            elif "time" in entities:
                return "chart"
            else:
                return "table"
        elif intent == "visualization_request":
            if "map" in entities.get("visualization_type", []):
                return "map"
            elif "chart" in entities.get("visualization_type", []):
                return "chart"
            elif "heatmap" in entities.get("visualization_type", []):
                return "heatmap"
        
        return None
    
    def _suggest_visualization_type(self, intent: str, entities: Dict[str, Any]) -> str:
        """
        Suggest visualization type based on intent and entities
        """
        if "location" in entities:
            return "map"
        elif "time" in entities:
            return "chart"
        else:
            return "table"
