"""
LLM service for generating responses using OpenAI and other language models
"""

import openai
from typing import List, Dict, Any, Optional
import logging
import json
import asyncio
from datetime import datetime

from app.core.config import settings
from app.core.exceptions import ChatbotException

class LLMService:
    """Language Model service"""
    
    def __init__(self):
        self.openai_client = openai.AsyncOpenAI(
            api_key=settings.OPENAI_API_KEY
        ) if settings.OPENAI_API_KEY else None
        
        # System prompts for different types of responses
        self.system_prompts = {
            "data_query": """You are an expert groundwater analyst assistant. Your role is to help users understand groundwater data in India. 
            When provided with data, analyze it and provide clear, accurate insights. Focus on:
            - Water level trends and patterns
            - Quality parameters and their implications
            - Regional variations and comparisons
            - Policy implications and recommendations
            Always be factual and cite specific data points when available.""",
            
            "general": """You are a helpful assistant for the INGRES Groundwater ChatBOT. You help users with questions about groundwater, water resources, and the INGRES system. 
            Be friendly, informative, and encourage users to ask specific questions about groundwater data."""
        }
    
    async def generate_response_with_data(
        self,
        message: str,
        data: Any,
        intent: str,
        entities: Dict[str, Any],
        language: str,
        conversation_history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Generate response using LLM with provided data
        """
        try:
            if not self.openai_client:
                return await self._fallback_response_with_data(message, data, intent)
            
            # Prepare context from conversation history
            context = self._prepare_context(conversation_history)
            
            # Prepare data summary
            data_summary = self._summarize_data(data)
            
            # Create prompt
            prompt = f"""
            User Query: {message}
            
            Context from conversation:
            {context}
            
            Extracted Entities: {json.dumps(entities, indent=2)}
            
            Available Data:
            {data_summary}
            
            Please provide a comprehensive response that:
            1. Directly answers the user's question
            2. References specific data points from the provided data
            3. Explains the significance of the findings
            4. Suggests relevant insights or recommendations
            5. Is written in {language} language
            
            Response should be clear, factual, and helpful.
            """
            
            response = await self.openai_client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": self.system_prompts.get(intent, self.system_prompts["general"])},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=settings.OPENAI_MAX_TOKENS,
                temperature=settings.OPENAI_TEMPERATURE
            )
            
            return {
                "text": response.choices[0].message.content,
                "confidence": 0.9,
                "model": settings.OPENAI_MODEL
            }
            
        except Exception as e:
            logging.error(f"Error generating response with data: {e}")
            return await self._fallback_response_with_data(message, data, intent)
    
    async def generate_general_response(
        self,
        message: str,
        intent: str,
        language: str,
        conversation_history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Generate general response without specific data
        """
        try:
            if not self.openai_client:
                return await self._fallback_general_response(message, intent)
            
            # Prepare context from conversation history
            context = self._prepare_context(conversation_history)
            
            prompt = f"""
            User Query: {message}
            
            Context from conversation:
            {context}
            
            Please provide a helpful response in {language} language. 
            If the user is asking about groundwater data, encourage them to be more specific about:
            - Location (state, district, block)
            - Time period
            - Type of data (levels, quality, recharge, extraction)
            - Specific parameters they're interested in
            """
            
            response = await self.openai_client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": self.system_prompts.get(intent, self.system_prompts["general"])},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=settings.OPENAI_MAX_TOKENS,
                temperature=settings.OPENAI_TEMPERATURE
            )
            
            return {
                "text": response.choices[0].message.content,
                "confidence": 0.8,
                "model": settings.OPENAI_MODEL
            }
            
        except Exception as e:
            logging.error(f"Error generating general response: {e}")
            return await self._fallback_general_response(message, intent)
    
    async def _fallback_response_with_data(
        self, 
        message: str, 
        data: Any, 
        intent: str
    ) -> Dict[str, Any]:
        """
        Fallback response when LLM is not available
        """
        data_summary = self._summarize_data(data)
        
        if intent == "data_query":
            response = f"Based on the available groundwater data:\n\n{data_summary}\n\nThis data shows important patterns in groundwater levels and quality. For more detailed analysis, please specify your location and time period of interest."
        else:
            response = f"Here's the data you requested:\n\n{data_summary}\n\nIs there anything specific you'd like to know about this data?"
        
        return {
            "text": response,
            "confidence": 0.6,
            "model": "fallback"
        }
    
    async def _fallback_general_response(
        self, 
        message: str, 
        intent: str
    ) -> Dict[str, Any]:
        """
        Fallback general response when LLM is not available
        """
        if "groundwater" in message.lower() or "water" in message.lower():
            response = "I can help you with groundwater data analysis. Please specify:\n- Location (state, district)\n- Time period\n- Type of data (levels, quality, recharge, extraction)\n\nFor example: 'Show groundwater levels in Punjab for 2023'"
        else:
            response = "Hello! I'm the INGRES Groundwater ChatBOT. I can help you analyze groundwater data across India. What would you like to know?"
        
        return {
            "text": response,
            "confidence": 0.5,
            "model": "fallback"
        }
    
    def _prepare_context(self, conversation_history: List[Dict[str, Any]]) -> str:
        """
        Prepare context from conversation history
        """
        if not conversation_history:
            return "No previous conversation context."
        
        context_parts = []
        for msg in conversation_history[-5:]:  # Last 5 messages
            role = "User" if msg.get("sender") == "user" else "Assistant"
            content = msg.get("content", "")
            context_parts.append(f"{role}: {content}")
        
        return "\n".join(context_parts)
    
    def _summarize_data(self, data: Any) -> str:
        """
        Summarize data for LLM consumption
        """
        if isinstance(data, list):
            if len(data) == 0:
                return "No data available for the specified criteria."
            
            # Summarize first few items
            summary_parts = []
            for i, item in enumerate(data[:5]):
                if isinstance(item, dict):
                    key_info = []
                    for key, value in item.items():
                        if key in ["state", "district", "year", "water_level", "ph", "total_dissolved_solids"]:
                            key_info.append(f"{key}: {value}")
                    summary_parts.append(f"Record {i+1}: {', '.join(key_info)}")
            
            if len(data) > 5:
                summary_parts.append(f"... and {len(data) - 5} more records")
            
            return "\n".join(summary_parts)
        
        elif isinstance(data, dict):
            summary_parts = []
            for key, value in data.items():
                if isinstance(value, (int, float, str)):
                    summary_parts.append(f"{key}: {value}")
            return "\n".join(summary_parts)
        
        else:
            return str(data)
