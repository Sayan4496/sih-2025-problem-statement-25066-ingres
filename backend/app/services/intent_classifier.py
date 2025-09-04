"""
Intent classification service for understanding user queries
"""

from typing import Dict, Any, List
import re
import logging
from enum import Enum

class IntentType(str, Enum):
    """Intent types enum"""
    DATA_QUERY = "data_query"
    VISUALIZATION_REQUEST = "visualization_request"
    ANALYSIS_REQUEST = "analysis_request"
    COMPARISON_REQUEST = "comparison_request"
    GENERAL_QUESTION = "general_question"
    GREETING = "greeting"
    HELP_REQUEST = "help_request"
    UNKNOWN = "unknown"

class IntentClassifier:
    """Intent classification service"""
    
    def __init__(self):
        # Intent patterns and keywords
        self.intent_patterns = {
            IntentType.DATA_QUERY: [
                r"show.*groundwater.*data",
                r"what.*is.*groundwater.*level",
                r"groundwater.*quality",
                r"water.*level.*in",
                r"ph.*value",
                r"tds.*value",
                r"measurement.*data",
                r"monitoring.*station",
                r"borewell.*data",
                r"well.*data"
            ],
            IntentType.VISUALIZATION_REQUEST: [
                r"show.*chart",
                r"display.*graph",
                r"plot.*data",
                r"visualize",
                r"map.*of",
                r"heatmap",
                r"bar.*chart",
                r"line.*chart",
                r"pie.*chart",
                r"geographic.*map"
            ],
            IntentType.ANALYSIS_REQUEST: [
                r"analyze.*data",
                r"trend.*analysis",
                r"pattern.*in",
                r"correlation",
                r"statistical.*analysis",
                r"insights",
                r"interpretation",
                r"what.*does.*this.*mean",
                r"explain.*the.*data"
            ],
            IntentType.COMPARISON_REQUEST: [
                r"compare.*with",
                r"vs.*",
                r"versus",
                r"difference.*between",
                r"which.*is.*better",
                r"comparison.*of",
                r"recharge.*vs.*extraction",
                r"before.*and.*after"
            ],
            IntentType.GENERAL_QUESTION: [
                r"what.*is.*groundwater",
                r"how.*does.*groundwater.*work",
                r"explain.*groundwater",
                r"tell.*me.*about",
                r"information.*about"
            ],
            IntentType.GREETING: [
                r"hello",
                r"hi",
                r"hey",
                r"good.*morning",
                r"good.*afternoon",
                r"good.*evening",
                r"greetings"
            ],
            IntentType.HELP_REQUEST: [
                r"help",
                r"how.*to.*use",
                r"what.*can.*you.*do",
                r"commands",
                r"guide",
                r"tutorial"
            ]
        }
        
        # Keywords for confidence scoring
        self.keywords = {
            IntentType.DATA_QUERY: [
                "data", "level", "quality", "measurement", "station", "well", "borewell",
                "ph", "tds", "chloride", "fluoride", "nitrate", "arsenic", "iron",
                "water level", "groundwater level", "monitoring"
            ],
            IntentType.VISUALIZATION_REQUEST: [
                "chart", "graph", "plot", "map", "visualize", "display", "show",
                "bar", "line", "pie", "heatmap", "geographic", "spatial"
            ],
            IntentType.ANALYSIS_REQUEST: [
                "analyze", "analysis", "trend", "pattern", "correlation", "statistics",
                "insight", "interpret", "explain", "meaning", "significance"
            ],
            IntentType.COMPARISON_REQUEST: [
                "compare", "comparison", "vs", "versus", "difference", "better",
                "recharge", "extraction", "before", "after", "between"
            ],
            IntentType.GENERAL_QUESTION: [
                "what", "how", "why", "when", "where", "explain", "tell me",
                "information", "about", "groundwater", "water"
            ],
            IntentType.GREETING: [
                "hello", "hi", "hey", "good morning", "good afternoon", "good evening",
                "greetings", "welcome"
            ],
            IntentType.HELP_REQUEST: [
                "help", "how to", "what can", "commands", "guide", "tutorial",
                "assistance", "support"
            ]
        }
    
    async def classify_intent(self, query: str) -> Dict[str, Any]:
        """
        Classify the intent of a user query
        """
        try:
            query_lower = query.lower().strip()
            
            # Calculate scores for each intent
            intent_scores = {}
            
            for intent_type, patterns in self.intent_patterns.items():
                score = self._calculate_intent_score(query_lower, patterns, intent_type)
                intent_scores[intent_type] = score
            
            # Find the intent with highest score
            best_intent = max(intent_scores.items(), key=lambda x: x[1])
            
            # Calculate confidence based on score difference
            sorted_scores = sorted(intent_scores.values(), reverse=True)
            confidence = self._calculate_confidence(sorted_scores)
            
            return {
                "intent": best_intent[0],
                "confidence": confidence,
                "scores": intent_scores
            }
            
        except Exception as e:
            logging.error(f"Error classifying intent: {e}")
            return {
                "intent": IntentType.UNKNOWN,
                "confidence": 0.0,
                "scores": {}
            }
    
    def _calculate_intent_score(self, query: str, patterns: List[str], intent_type: IntentType) -> float:
        """
        Calculate score for a specific intent
        """
        score = 0.0
        
        # Pattern matching score
        pattern_matches = 0
        for pattern in patterns:
            if re.search(pattern, query, re.IGNORECASE):
                pattern_matches += 1
        
        if pattern_matches > 0:
            score += (pattern_matches / len(patterns)) * 0.6
        
        # Keyword matching score
        keyword_matches = 0
        for keyword in self.keywords.get(intent_type, []):
            if keyword in query:
                keyword_matches += 1
        
        if keyword_matches > 0:
            score += (keyword_matches / len(self.keywords.get(intent_type, []))) * 0.4
        
        return score
    
    def _calculate_confidence(self, sorted_scores: List[float]) -> float:
        """
        Calculate confidence based on score distribution
        """
        if len(sorted_scores) < 2:
            return sorted_scores[0] if sorted_scores else 0.0
        
        # If top score is significantly higher than second, high confidence
        top_score = sorted_scores[0]
        second_score = sorted_scores[1]
        
        if top_score == 0:
            return 0.0
        
        # Calculate relative difference
        relative_diff = (top_score - second_score) / top_score
        
        # Base confidence on top score and relative difference
        confidence = top_score * (0.5 + 0.5 * relative_diff)
        
        return min(confidence, 1.0)
    
    def get_intent_description(self, intent: IntentType) -> str:
        """
        Get human-readable description of intent
        """
        descriptions = {
            IntentType.DATA_QUERY: "User is requesting specific groundwater data",
            IntentType.VISUALIZATION_REQUEST: "User wants to see data in a visual format",
            IntentType.ANALYSIS_REQUEST: "User wants analysis or interpretation of data",
            IntentType.COMPARISON_REQUEST: "User wants to compare different data sets",
            IntentType.GENERAL_QUESTION: "User has a general question about groundwater",
            IntentType.GREETING: "User is greeting or starting a conversation",
            IntentType.HELP_REQUEST: "User is asking for help or guidance",
            IntentType.UNKNOWN: "Intent could not be determined"
        }
        
        return descriptions.get(intent, "Unknown intent")
    
    def get_suggested_actions(self, intent: IntentType) -> List[str]:
        """
        Get suggested actions for an intent
        """
        actions = {
            IntentType.DATA_QUERY: [
                "Query groundwater database",
                "Filter by location and time",
                "Return structured data"
            ],
            IntentType.VISUALIZATION_REQUEST: [
                "Generate appropriate chart/map",
                "Format data for visualization",
                "Return visualization configuration"
            ],
            IntentType.ANALYSIS_REQUEST: [
                "Perform statistical analysis",
                "Generate insights",
                "Provide interpretation"
            ],
            IntentType.COMPARISON_REQUEST: [
                "Query multiple data sets",
                "Perform comparison analysis",
                "Generate comparison visualization"
            ],
            IntentType.GENERAL_QUESTION: [
                "Provide educational response",
                "Suggest specific queries",
                "Offer guidance"
            ],
            IntentType.GREETING: [
                "Send welcome message",
                "Explain capabilities",
                "Suggest sample queries"
            ],
            IntentType.HELP_REQUEST: [
                "Provide help information",
                "Show available commands",
                "Give usage examples"
            ],
            IntentType.UNKNOWN: [
                "Ask for clarification",
                "Provide general help",
                "Suggest sample queries"
            ]
        }
        
        return actions.get(intent, [])
