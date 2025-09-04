"""
Entity extraction service for identifying key information in user queries
"""

import re
from typing import Dict, Any, List, Optional
import logging
from datetime import datetime

class EntityExtractor:
    """Entity extraction service"""
    
    def __init__(self):
        # Indian states and union territories
        self.states = [
            "andhra pradesh", "arunachal pradesh", "assam", "bihar", "chhattisgarh",
            "goa", "gujarat", "haryana", "himachal pradesh", "jharkhand", "karnataka",
            "kerala", "madhya pradesh", "maharashtra", "manipur", "meghalaya",
            "mizoram", "nagaland", "odisha", "punjab", "rajasthan", "sikkim",
            "tamil nadu", "telangana", "tripura", "uttar pradesh", "uttarakhand",
            "west bengal", "andaman and nicobar islands", "chandigarh", "dadra and nagar haveli",
            "daman and diu", "delhi", "jammu and kashmir", "ladakh", "lakshadweep",
            "puducherry"
        ]
        
        # Common districts (sample - would be expanded with full list)
        self.districts = [
            "mumbai", "delhi", "bangalore", "hyderabad", "ahmedabad", "chennai",
            "kolkata", "pune", "jaipur", "lucknow", "kanpur", "nagpur", "indore",
            "thane", "bhopal", "visakhapatnam", "pimpri", "patna", "vadodara",
            "ludhiana", "agra", "nashik", "faridabad", "meerut", "rajkot",
            "kalyan", "vasai", "varanasi", "srinagar", "aurangabad", "noida",
            "solapur", "ranchi", "kochi", "coimbatore", "raipur", "jabalpur",
            "gwalior", "vijayawada", "jodhpur", "madurai", "guwahati", "chandigarh",
            "hubli", "tiruchirappalli", "mysore", "gurgaon", "aligarh", "jalandhar",
            "bhubaneswar", "salem", "warangal", "guntur", "bhiwandi", "amravati",
            "nanded", "kolhapur", "sangli", "malegaon", "ulhasnagar", "jalgaon",
            "latur", "ahmednagar", "chandrapur", "parbhani", "ichalkaranji",
            "jalna", "ambajogai", "bhusawal", "panvel", "satara", "beed",
            "yavatmal", "kamptee", "gondia", "barshi", "achalpur", "osmanabad",
            "nandurbar", "wardha", "udgir", "hinganghat"
        ]
        
        # Groundwater parameters
        self.parameters = [
            "water level", "groundwater level", "ph", "ph value", "tds", "total dissolved solids",
            "electrical conductivity", "chloride", "fluoride", "nitrate", "arsenic", "iron",
            "temperature", "turbidity", "hardness", "alkalinity", "sulfate", "calcium",
            "magnesium", "sodium", "potassium", "bicarbonate", "carbonate"
        ]
        
        # Visualization types
        self.visualization_types = [
            "chart", "graph", "plot", "map", "heatmap", "bar chart", "line chart",
            "pie chart", "scatter plot", "histogram", "box plot", "geographic map",
            "spatial map", "interactive map", "dashboard", "table", "data table"
        ]
        
        # Time-related patterns
        self.time_patterns = [
            r"\b(20\d{2})\b",  # Years like 2023, 2022
            r"\b(january|february|march|april|may|june|july|august|september|october|november|december)\b",
            r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\b",
            r"\b(monsoon|pre-monsoon|post-monsoon)\b",
            r"\b(last\s+\d+\s+years?)\b",
            r"\b(past\s+\d+\s+years?)\b",
            r"\b(recent|latest|current)\b"
        ]
        
        # Comparison keywords
        self.comparison_keywords = [
            "compare", "comparison", "vs", "versus", "difference", "between",
            "recharge", "extraction", "withdrawal", "usage", "consumption"
        ]
    
    async def extract_entities(self, query: str) -> Dict[str, Any]:
        """
        Extract entities from user query
        """
        try:
            query_lower = query.lower().strip()
            
            entities = {
                "state": self._extract_state(query_lower),
                "district": self._extract_district(query_lower),
                "block": self._extract_block(query_lower),
                "village": self._extract_village(query_lower),
                "year": self._extract_year(query_lower),
                "time_period": self._extract_time_period(query_lower),
                "parameter": self._extract_parameter(query_lower),
                "visualization_type": self._extract_visualization_type(query_lower),
                "comparison_type": self._extract_comparison_type(query_lower),
                "location": self._extract_location(query_lower),
                "data_type": self._extract_data_type(query_lower),
                "quality_parameter": self._extract_quality_parameter(query_lower)
            }
            
            # Remove None values
            entities = {k: v for k, v in entities.items() if v is not None}
            
            return entities
            
        except Exception as e:
            logging.error(f"Error extracting entities: {e}")
            return {}
    
    def _extract_state(self, query: str) -> Optional[str]:
        """Extract state from query"""
        for state in self.states:
            if state in query:
                return state.title()
        return None
    
    def _extract_district(self, query: str) -> Optional[str]:
        """Extract district from query"""
        for district in self.districts:
            if district in query:
                return district.title()
        return None
    
    def _extract_block(self, query: str) -> Optional[str]:
        """Extract block from query"""
        # Look for patterns like "block of", "in block", etc.
        block_patterns = [
            r"block\s+of\s+([a-zA-Z\s]+)",
            r"in\s+block\s+([a-zA-Z\s]+)",
            r"block\s+([a-zA-Z\s]+)"
        ]
        
        for pattern in block_patterns:
            match = re.search(pattern, query)
            if match:
                return match.group(1).strip().title()
        
        return None
    
    def _extract_village(self, query: str) -> Optional[str]:
        """Extract village from query"""
        # Look for patterns like "village of", "in village", etc.
        village_patterns = [
            r"village\s+of\s+([a-zA-Z\s]+)",
            r"in\s+village\s+([a-zA-Z\s]+)",
            r"village\s+([a-zA-Z\s]+)"
        ]
        
        for pattern in village_patterns:
            match = re.search(pattern, query)
            if match:
                return match.group(1).strip().title()
        
        return None
    
    def _extract_year(self, query: str) -> Optional[int]:
        """Extract year from query"""
        year_pattern = r"\b(20\d{2})\b"
        match = re.search(year_pattern, query)
        if match:
            year = int(match.group(1))
            # Validate year (reasonable range)
            if 2000 <= year <= 2030:
                return year
        return None
    
    def _extract_time_period(self, query: str) -> Optional[str]:
        """Extract time period from query"""
        for pattern in self.time_patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                return match.group(0).lower()
        
        # Check for relative time periods
        if "last" in query or "past" in query:
            return "recent"
        elif "current" in query or "latest" in query:
            return "current"
        
        return None
    
    def _extract_parameter(self, query: str) -> Optional[str]:
        """Extract groundwater parameter from query"""
        for param in self.parameters:
            if param in query:
                return param
        
        return None
    
    def _extract_visualization_type(self, query: str) -> Optional[str]:
        """Extract visualization type from query"""
        for viz_type in self.visualization_types:
            if viz_type in query:
                return viz_type
        
        return None
    
    def _extract_comparison_type(self, query: str) -> Optional[str]:
        """Extract comparison type from query"""
        for comp_type in self.comparison_keywords:
            if comp_type in query:
                return comp_type
        
        return None
    
    def _extract_location(self, query: str) -> Optional[str]:
        """Extract general location from query"""
        # Look for location patterns
        location_patterns = [
            r"in\s+([a-zA-Z\s]+)",
            r"of\s+([a-zA-Z\s]+)",
            r"from\s+([a-zA-Z\s]+)"
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, query)
            if match:
                location = match.group(1).strip()
                # Check if it's a known state or district
                if location.lower() in [s.lower() for s in self.states + self.districts]:
                    return location.title()
        
        return None
    
    def _extract_data_type(self, query: str) -> Optional[str]:
        """Extract data type from query"""
        data_types = [
            "groundwater", "water level", "quality", "recharge", "extraction",
            "monitoring", "measurement", "station", "well", "borewell"
        ]
        
        for data_type in data_types:
            if data_type in query:
                return data_type
        
        return None
    
    def _extract_quality_parameter(self, query: str) -> Optional[str]:
        """Extract water quality parameter from query"""
        quality_params = [
            "ph", "tds", "chloride", "fluoride", "nitrate", "arsenic", "iron",
            "electrical conductivity", "total dissolved solids", "hardness",
            "alkalinity", "sulfate", "calcium", "magnesium", "sodium", "potassium"
        ]
        
        for param in quality_params:
            if param in query:
                return param
        
        return None
    
    def get_entity_summary(self, entities: Dict[str, Any]) -> str:
        """
        Get a summary of extracted entities
        """
        summary_parts = []
        
        if entities.get("state"):
            summary_parts.append(f"State: {entities['state']}")
        
        if entities.get("district"):
            summary_parts.append(f"District: {entities['district']}")
        
        if entities.get("year"):
            summary_parts.append(f"Year: {entities['year']}")
        
        if entities.get("parameter"):
            summary_parts.append(f"Parameter: {entities['parameter']}")
        
        if entities.get("visualization_type"):
            summary_parts.append(f"Visualization: {entities['visualization_type']}")
        
        return ", ".join(summary_parts) if summary_parts else "No specific entities detected"
