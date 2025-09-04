"""
Visualization service for generating charts, maps, and other visualizations
"""

import json
import logging
from typing import Dict, Any, List, Optional
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, date

from app.core.exceptions import VisualizationException

class VisualizationService:
    """Visualization service for generating interactive charts and maps"""
    
    def __init__(self):
        self.chart_colors = {
            "primary": "#3b82f6",
            "secondary": "#10b981", 
            "accent": "#f59e0b",
            "danger": "#ef4444",
            "warning": "#f97316",
            "info": "#06b6d4"
        }
    
    async def generate_visualization(
        self,
        data: Any,
        visualization_type: str,
        language: str = "en"
    ) -> Dict[str, Any]:
        """
        Generate visualization based on data and type
        """
        try:
            if visualization_type == "chart":
                return await self._generate_chart(data, language)
            elif visualization_type == "map":
                return await self._generate_map(data, language)
            elif visualization_type == "table":
                return await self._generate_table(data, language)
            elif visualization_type == "heatmap":
                return await self._generate_heatmap(data, language)
            else:
                raise VisualizationException(f"Unsupported visualization type: {visualization_type}")
                
        except Exception as e:
            logging.error(f"Error generating visualization: {e}")
            raise VisualizationException(f"Failed to generate visualization: {str(e)}")
    
    async def _generate_chart(self, data: Any, language: str) -> Dict[str, Any]:
        """
        Generate chart visualization
        """
        try:
            if not data or len(data) == 0:
                return self._create_empty_visualization("No data available for chart")
            
            # Convert data to DataFrame for easier processing
            df = pd.DataFrame(data)
            
            # Determine chart type based on data
            chart_type = self._determine_chart_type(df)
            
            if chart_type == "line":
                return await self._create_line_chart(df, language)
            elif chart_type == "bar":
                return await self._create_bar_chart(df, language)
            elif chart_type == "scatter":
                return await self._create_scatter_chart(df, language)
            else:
                return await self._create_bar_chart(df, language)  # Default
                
        except Exception as e:
            logging.error(f"Error generating chart: {e}")
            return self._create_error_visualization(str(e))
    
    async def _generate_map(self, data: Any, language: str) -> Dict[str, Any]:
        """
        Generate map visualization
        """
        try:
            if not data or len(data) == 0:
                return self._create_empty_visualization("No location data available")
            
            # Extract location data
            locations = self._extract_location_data(data)
            
            if not locations:
                return self._create_empty_visualization("No valid location data found")
            
            return {
                "type": "map",
                "title": self._get_translated_title("Groundwater Monitoring Stations", language),
                "data": {
                    "center": self._calculate_map_center(locations),
                    "zoom": 6,
                    "markers": locations,
                    "geoJsonData": None  # Could be added for district/state boundaries
                },
                "config": {
                    "mapbox_token": None,  # Would be set from environment
                    "style": "openstreetmap"
                },
                "description": self._get_translated_description("Interactive map showing groundwater monitoring stations", language)
            }
            
        except Exception as e:
            logging.error(f"Error generating map: {e}")
            return self._create_error_visualization(str(e))
    
    async def _generate_table(self, data: Any, language: str) -> Dict[str, Any]:
        """
        Generate table visualization
        """
        try:
            if not data or len(data) == 0:
                return self._create_empty_visualization("No data available for table")
            
            # Convert to DataFrame
            df = pd.DataFrame(data)
            
            # Prepare columns
            columns = []
            for col in df.columns:
                columns.append({
                    "key": col,
                    "header": self._get_translated_header(col, language)
                })
            
            # Prepare rows (limit to 100 for performance)
            rows = df.head(100).to_dict('records')
            
            return {
                "type": "table",
                "title": self._get_translated_title("Groundwater Data", language),
                "data": {
                    "columns": columns,
                    "rows": rows,
                    "pagination": {
                        "total": len(data),
                        "start": 1,
                        "end": min(100, len(data)),
                        "hasNext": len(data) > 100,
                        "hasPrevious": False
                    }
                },
                "description": self._get_translated_description(f"Showing {len(rows)} records", language)
            }
            
        except Exception as e:
            logging.error(f"Error generating table: {e}")
            return self._create_error_visualization(str(e))
    
    async def _generate_heatmap(self, data: Any, language: str) -> Dict[str, Any]:
        """
        Generate heatmap visualization
        """
        try:
            if not data or len(data) == 0:
                return self._create_empty_visualization("No data available for heatmap")
            
            # Convert to DataFrame
            df = pd.DataFrame(data)
            
            # Create heatmap data
            heatmap_data = self._prepare_heatmap_data(df)
            
            return {
                "type": "heatmap",
                "title": self._get_translated_title("Groundwater Quality Heatmap", language),
                "data": {
                    "plotData": heatmap_data["data"],
                    "layout": heatmap_data["layout"]
                },
                "config": {
                    "responsive": True,
                    "displayModeBar": True
                },
                "description": self._get_translated_description("Heatmap showing groundwater quality parameters", language)
            }
            
        except Exception as e:
            logging.error(f"Error generating heatmap: {e}")
            return self._create_error_visualization(str(e))
    
    def _determine_chart_type(self, df: pd.DataFrame) -> str:
        """
        Determine appropriate chart type based on data
        """
        # Check for time series data
        time_columns = [col for col in df.columns if 'date' in col.lower() or 'time' in col.lower()]
        if time_columns:
            return "line"
        
        # Check for categorical data
        categorical_columns = df.select_dtypes(include=['object']).columns
        if len(categorical_columns) > 0:
            return "bar"
        
        # Check for numerical correlation
        numerical_columns = df.select_dtypes(include=['number']).columns
        if len(numerical_columns) >= 2:
            return "scatter"
        
        return "bar"  # Default
    
    async def _create_line_chart(self, df: pd.DataFrame, language: str) -> Dict[str, Any]:
        """
        Create line chart
        """
        # Find time column
        time_col = None
        for col in df.columns:
            if 'date' in col.lower() or 'time' in col.lower():
                time_col = col
                break
        
        if not time_col:
            # Use first column as x-axis
            time_col = df.columns[0]
        
        # Find value column
        value_col = None
        for col in df.columns:
            if col != time_col and df[col].dtype in ['int64', 'float64']:
                value_col = col
                break
        
        if not value_col:
            value_col = df.columns[1] if len(df.columns) > 1 else df.columns[0]
        
        # Create chart data
        chart_data = {
            "chartType": "line",
            "chartData": {
                "labels": df[time_col].tolist(),
                "datasets": [{
                    "label": self._get_translated_header(value_col, language),
                    "data": df[value_col].tolist(),
                    "borderColor": self.chart_colors["primary"],
                    "backgroundColor": f"{self.chart_colors['primary']}20",
                    "fill": True
                }]
            },
            "options": {
                "responsive": True,
                "plugins": {
                    "title": {
                        "display": True,
                        "text": self._get_translated_title("Groundwater Data Trend", language)
                    },
                    "legend": {
                        "display": True
                    }
                },
                "scales": {
                    "y": {
                        "beginAtZero": False,
                        "title": {
                            "display": True,
                            "text": self._get_translated_header(value_col, language)
                        }
                    }
                }
            }
        }
        
        return {
            "type": "chart",
            "title": self._get_translated_title("Groundwater Data Trend", language),
            "data": chart_data,
            "description": self._get_translated_description("Line chart showing trends over time", language)
        }
    
    async def _create_bar_chart(self, df: pd.DataFrame, language: str) -> Dict[str, Any]:
        """
        Create bar chart
        """
        # Use first two columns
        x_col = df.columns[0]
        y_col = df.columns[1] if len(df.columns) > 1 else df.columns[0]
        
        # Create chart data
        chart_data = {
            "chartType": "bar",
            "chartData": {
                "labels": df[x_col].tolist(),
                "datasets": [{
                    "label": self._get_translated_header(y_col, language),
                    "data": df[y_col].tolist(),
                    "backgroundColor": self.chart_colors["primary"],
                    "borderColor": self.chart_colors["primary"],
                    "borderWidth": 1
                }]
            },
            "options": {
                "responsive": True,
                "plugins": {
                    "title": {
                        "display": True,
                        "text": self._get_translated_title("Groundwater Data Comparison", language)
                    }
                },
                "scales": {
                    "y": {
                        "beginAtZero": True,
                        "title": {
                            "display": True,
                            "text": self._get_translated_header(y_col, language)
                        }
                    }
                }
            }
        }
        
        return {
            "type": "chart",
            "title": self._get_translated_title("Groundwater Data Comparison", language),
            "data": chart_data,
            "description": self._get_translated_description("Bar chart comparing different values", language)
        }
    
    async def _create_scatter_chart(self, df: pd.DataFrame, language: str) -> Dict[str, Any]:
        """
        Create scatter chart
        """
        # Find two numerical columns
        numerical_cols = df.select_dtypes(include=['number']).columns.tolist()
        
        if len(numerical_cols) < 2:
            return await self._create_bar_chart(df, language)
        
        x_col = numerical_cols[0]
        y_col = numerical_cols[1]
        
        # Create chart data
        chart_data = {
            "chartType": "scatter",
            "chartData": {
                "datasets": [{
                    "label": f"{x_col} vs {y_col}",
                    "data": [{"x": x, "y": y} for x, y in zip(df[x_col], df[y_col])],
                    "backgroundColor": self.chart_colors["primary"],
                    "borderColor": self.chart_colors["primary"]
                }]
            },
            "options": {
                "responsive": True,
                "plugins": {
                    "title": {
                        "display": True,
                        "text": self._get_translated_title("Groundwater Data Correlation", language)
                    }
                },
                "scales": {
                    "x": {
                        "title": {
                            "display": True,
                            "text": self._get_translated_header(x_col, language)
                        }
                    },
                    "y": {
                        "title": {
                            "display": True,
                            "text": self._get_translated_header(y_col, language)
                        }
                    }
                }
            }
        }
        
        return {
            "type": "chart",
            "title": self._get_translated_title("Groundwater Data Correlation", language),
            "data": chart_data,
            "description": self._get_translated_description("Scatter plot showing correlation between parameters", language)
        }
    
    def _extract_location_data(self, data: List[Dict]) -> List[Dict[str, Any]]:
        """
        Extract location data for mapping
        """
        locations = []
        
        for item in data:
            if isinstance(item, dict):
                lat = item.get("latitude")
                lng = item.get("longitude")
                
                if lat and lng:
                    location = {
                        "lat": float(lat),
                        "lng": float(lng),
                        "title": item.get("name", "Station"),
                        "description": f"Station: {item.get('station_id', 'N/A')}",
                        "data": {
                            "State": item.get("state", "N/A"),
                            "District": item.get("district", "N/A"),
                            "Block": item.get("block", "N/A")
                        }
                    }
                    locations.append(location)
        
        return locations
    
    def _calculate_map_center(self, locations: List[Dict]) -> List[float]:
        """
        Calculate map center from locations
        """
        if not locations:
            return [20.5937, 78.9629]  # India center
        
        lats = [loc["lat"] for loc in locations]
        lngs = [loc["lng"] for loc in locations]
        
        center_lat = sum(lats) / len(lats)
        center_lng = sum(lngs) / len(lngs)
        
        return [center_lat, center_lng]
    
    def _prepare_heatmap_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Prepare data for heatmap visualization
        """
        # Select numerical columns for heatmap
        numerical_cols = df.select_dtypes(include=['number']).columns.tolist()
        
        if len(numerical_cols) < 2:
            return {"data": [], "layout": {}}
        
        # Create correlation matrix
        corr_matrix = df[numerical_cols].corr()
        
        # Convert to plotly format
        data = [{
            "z": corr_matrix.values.tolist(),
            "x": corr_matrix.columns.tolist(),
            "y": corr_matrix.index.tolist(),
            "type": "heatmap",
            "colorscale": "RdYlBu"
        }]
        
        layout = {
            "title": "Groundwater Parameters Correlation",
            "xaxis": {"title": "Parameters"},
            "yaxis": {"title": "Parameters"}
        }
        
        return {"data": data, "layout": layout}
    
    def _get_translated_title(self, title: str, language: str) -> str:
        """
        Get translated title based on language
        """
        translations = {
            "hi": {
                "Groundwater Data": "भूजल डेटा",
                "Groundwater Monitoring Stations": "भूजल निगरानी स्टेशन",
                "Groundwater Data Trend": "भूजल डेटा रुझान",
                "Groundwater Data Comparison": "भूजल डेटा तुलना",
                "Groundwater Data Correlation": "भूजल डेटा सहसंबंध",
                "Groundwater Quality Heatmap": "भूजल गुणवत्ता हीटमैप"
            }
        }
        
        return translations.get(language, {}).get(title, title)
    
    def _get_translated_header(self, header: str, language: str) -> str:
        """
        Get translated header based on language
        """
        translations = {
            "hi": {
                "state": "राज्य",
                "district": "जिला",
                "block": "ब्लॉक",
                "village": "गाँव",
                "water_level": "जल स्तर",
                "ph": "पीएच",
                "tds": "टीडीएस",
                "year": "वर्ष",
                "measurement_date": "माप तिथि"
            }
        }
        
        return translations.get(language, {}).get(header.lower(), header)
    
    def _get_translated_description(self, description: str, language: str) -> str:
        """
        Get translated description based on language
        """
        translations = {
            "hi": {
                "No data available for chart": "चार्ट के लिए कोई डेटा उपलब्ध नहीं",
                "No location data available": "कोई स्थान डेटा उपलब्ध नहीं",
                "No valid location data found": "कोई वैध स्थान डेटा नहीं मिला",
                "No data available for table": "तालिका के लिए कोई डेटा उपलब्ध नहीं",
                "No data available for heatmap": "हीटमैप के लिए कोई डेटा उपलब्ध नहीं",
                "Interactive map showing groundwater monitoring stations": "भूजल निगरानी स्टेशन दिखाने वाला इंटरैक्टिव मानचित्र",
                "Line chart showing trends over time": "समय के साथ रुझान दिखाने वाला लाइन चार्ट",
                "Bar chart comparing different values": "विभिन्न मूल्यों की तुलना करने वाला बार चार्ट",
                "Scatter plot showing correlation between parameters": "पैरामीटर के बीच सहसंबंध दिखाने वाला स्कैटर प्लॉट",
                "Heatmap showing groundwater quality parameters": "भूजल गुणवत्ता पैरामीटर दिखाने वाला हीटमैप"
            }
        }
        
        return translations.get(language, {}).get(description, description)
    
    def _create_empty_visualization(self, message: str) -> Dict[str, Any]:
        """
        Create empty visualization with message
        """
        return {
            "type": "empty",
            "title": "No Data",
            "data": {
                "message": message
            },
            "description": message
        }
    
    def _create_error_visualization(self, error_message: str) -> Dict[str, Any]:
        """
        Create error visualization
        """
        return {
            "type": "error",
            "title": "Visualization Error",
            "data": {
                "error": error_message
            },
            "description": f"Error generating visualization: {error_message}"
        }
