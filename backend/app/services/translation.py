"""
Translation service for multilingual support using AI4Bharat/IndicTrans models
"""

import asyncio
import logging
from typing import Dict, Any, Optional
import requests
import json

from app.core.config import settings
from app.core.exceptions import ChatbotException

class TranslationService:
    """Translation service for multilingual support"""
    
    def __init__(self):
        self.supported_languages = {
            "en": "English",
            "hi": "Hindi",
            "bn": "Bengali", 
            "te": "Telugu",
            "mr": "Marathi",
            "ta": "Tamil",
            "gu": "Gujarati",
            "kn": "Kannada",
            "or": "Odia",
            "pa": "Punjabi"
        }
        
        # Translation API endpoints (using AI4Bharat IndicTrans2)
        self.translation_endpoints = {
            "en_to_indic": "https://api.ai4bharat.org/translate",
            "indic_to_en": "https://api.ai4bharat.org/translate"
        }
        
        # Fallback translation mappings for common groundwater terms
        self.groundwater_terms = {
            "en": {
                "groundwater": "groundwater",
                "water level": "water level",
                "quality": "quality",
                "recharge": "recharge",
                "extraction": "extraction",
                "monitoring": "monitoring",
                "station": "station",
                "well": "well",
                "borewell": "borewell",
                "ph": "ph",
                "tds": "tds",
                "chloride": "chloride",
                "fluoride": "fluoride",
                "nitrate": "nitrate",
                "arsenic": "arsenic",
                "iron": "iron"
            },
            "hi": {
                "groundwater": "भूजल",
                "water level": "जल स्तर",
                "quality": "गुणवत्ता",
                "recharge": "पुनर्भरण",
                "extraction": "निष्कर्षण",
                "monitoring": "निगरानी",
                "station": "स्टेशन",
                "well": "कुआं",
                "borewell": "बोरवेल",
                "ph": "पीएच",
                "tds": "टीडीएस",
                "chloride": "क्लोराइड",
                "fluoride": "फ्लोराइड",
                "nitrate": "नाइट्रेट",
                "arsenic": "आर्सेनिक",
                "iron": "लोहा"
            },
            "bn": {
                "groundwater": "ভূগর্ভস্থ জল",
                "water level": "জল স্তর",
                "quality": "গুণমান",
                "recharge": "রিচার্জ",
                "extraction": "নিষ্কাশন",
                "monitoring": "নিরীক্ষণ",
                "station": "স্টেশন",
                "well": "কূপ",
                "borewell": "বোরওয়েল",
                "ph": "পিএইচ",
                "tds": "টিডিএস",
                "chloride": "ক্লোরাইড",
                "fluoride": "ফ্লোরাইড",
                "nitrate": "নাইট্রেট",
                "arsenic": "আর্সেনিক",
                "iron": "লোহা"
            }
        }
    
    async def translate_to_english(self, text: str, source_language: str) -> str:
        """
        Translate text from source language to English
        """
        try:
            if source_language == "en":
                return text
            
            # Use API translation if available
            if settings.HUGGINGFACE_API_KEY:
                translated_text = await self._translate_with_api(
                    text, source_language, "en"
                )
                if translated_text:
                    return translated_text
            
            # Fallback to term-based translation
            return self._translate_terms(text, source_language, "en")
            
        except Exception as e:
            logging.error(f"Error translating to English: {e}")
            return text  # Return original text if translation fails
    
    async def translate_from_english(self, text: str, target_language: str) -> str:
        """
        Translate text from English to target language
        """
        try:
            if target_language == "en":
                return text
            
            # Use API translation if available
            if settings.HUGGINGFACE_API_KEY:
                translated_text = await self._translate_with_api(
                    text, "en", target_language
                )
                if translated_text:
                    return translated_text
            
            # Fallback to term-based translation
            return self._translate_terms(text, "en", target_language)
            
        except Exception as e:
            logging.error(f"Error translating from English: {e}")
            return text  # Return original text if translation fails
    
    async def _translate_with_api(
        self, 
        text: str, 
        source_lang: str, 
        target_lang: str
    ) -> Optional[str]:
        """
        Translate using external API
        """
        try:
            # Using HuggingFace Transformers for translation
            # This is a simplified implementation - in production, you'd use
            # a proper translation service like Google Translate API or Azure Translator
            
            # For now, return None to use fallback translation
            return None
            
        except Exception as e:
            logging.error(f"API translation failed: {e}")
            return None
    
    def _translate_terms(self, text: str, source_lang: str, target_lang: str) -> str:
        """
        Fallback term-based translation
        """
        try:
            translated_text = text
            
            # Get term mappings for source and target languages
            source_terms = self.groundwater_terms.get(source_lang, {})
            target_terms = self.groundwater_terms.get(target_lang, {})
            
            if not source_terms or not target_terms:
                return text
            
            # Translate terms
            for source_term, target_term in target_terms.items():
                if source_term in translated_text.lower():
                    translated_text = translated_text.replace(
                        source_term, target_term
                    )
            
            return translated_text
            
        except Exception as e:
            logging.error(f"Term-based translation failed: {e}")
            return text
    
    def get_supported_languages(self) -> Dict[str, str]:
        """
        Get list of supported languages
        """
        return self.supported_languages
    
    def is_language_supported(self, language_code: str) -> bool:
        """
        Check if language is supported
        """
        return language_code in self.supported_languages
    
    def get_language_name(self, language_code: str) -> Optional[str]:
        """
        Get language name from code
        """
        return self.supported_languages.get(language_code)
    
    async def detect_language(self, text: str) -> str:
        """
        Detect language of input text
        """
        try:
            # Simple language detection based on character sets
            if any('\u0900' <= char <= '\u097F' for char in text):
                return "hi"  # Hindi/Devanagari
            elif any('\u0980' <= char <= '\u09FF' for char in text):
                return "bn"  # Bengali
            elif any('\u0C00' <= char <= '\u0C7F' for char in text):
                return "te"  # Telugu
            elif any('\u0A80' <= char <= '\u0AFF' for char in text):
                return "gu"  # Gujarati
            elif any('\u0B80' <= char <= '\u0BFF' for char in text):
                return "ta"  # Tamil
            elif any('\u0C80' <= char <= '\u0CFF' for char in text):
                return "kn"  # Kannada
            elif any('\u0B00' <= char <= '\u0B7F' for char in text):
                return "or"  # Odia
            elif any('\u0A00' <= char <= '\u0A7F' for char in text):
                return "pa"  # Punjabi
            else:
                return "en"  # Default to English
                
        except Exception as e:
            logging.error(f"Language detection failed: {e}")
            return "en"
    
    def translate_groundwater_terms(self, text: str, target_language: str) -> str:
        """
        Translate groundwater-specific terms
        """
        try:
            if target_language == "en":
                return text
            
            target_terms = self.groundwater_terms.get(target_language, {})
            if not target_terms:
                return text
            
            translated_text = text
            for english_term, target_term in target_terms.items():
                if english_term in translated_text.lower():
                    translated_text = translated_text.replace(
                        english_term, target_term
                    )
            
            return translated_text
            
        except Exception as e:
            logging.error(f"Groundwater terms translation failed: {e}")
            return text
