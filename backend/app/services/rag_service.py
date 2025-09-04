"""
RAG (Retrieval Augmented Generation) service for querying groundwater data
"""

from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Dict, Any, Optional
import logging
import json
import pandas as pd
from datetime import datetime, date

from app.models.groundwater_data import (
    GroundwaterStation, 
    GroundwaterMeasurement, 
    GroundwaterRecharge, 
    GroundwaterExtraction
)
from app.core.exceptions import GroundwaterDataException

class RAGService:
    """Retrieval Augmented Generation service"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def query_data(
        self,
        query: str,
        entities: Dict[str, Any],
        conversation_history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Query groundwater data based on user query and entities
        """
        try:
            # Determine query type based on entities and query content
            query_type = self._determine_query_type(query, entities)
            
            if query_type == "stations":
                data = await self._query_stations(entities)
            elif query_type == "measurements":
                data = await self._query_measurements(entities)
            elif query_type == "recharge":
                data = await self._query_recharge_data(entities)
            elif query_type == "extraction":
                data = await self._query_extraction_data(entities)
            elif query_type == "comparison":
                data = await self._query_comparison_data(entities)
            else:
                data = await self._query_general_data(entities)
            
            return {
                "data": data,
                "query_type": query_type,
                "sources": self._get_data_sources(data),
                "metadata": self._get_data_metadata(data)
            }
            
        except Exception as e:
            logging.error(f"Error querying data: {e}")
            raise GroundwaterDataException(f"Failed to query data: {str(e)}")
    
    async def _query_stations(self, entities: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Query groundwater monitoring stations
        """
        query = self.db.query(GroundwaterStation)
        
        # Apply filters based on entities
        if "state" in entities:
            query = query.filter(GroundwaterStation.state.ilike(f"%{entities['state']}%"))
        
        if "district" in entities:
            query = query.filter(GroundwaterStation.district.ilike(f"%{entities['district']}%"))
        
        if "block" in entities:
            query = query.filter(GroundwaterStation.block.ilike(f"%{entities['block']}%"))
        
        # Only active stations by default
        query = query.filter(GroundwaterStation.is_active == True)
        
        stations = query.limit(100).all()
        
        return [
            {
                "id": station.id,
                "station_id": station.station_id,
                "name": station.name,
                "state": station.station,
                "district": station.district,
                "block": station.block,
                "village": station.village,
                "latitude": station.latitude,
                "longitude": station.longitude,
                "elevation": station.elevation,
                "station_type": station.station_type
            }
            for station in stations
        ]
    
    async def _query_measurements(self, entities: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Query groundwater measurements
        """
        query = self.db.query(GroundwaterMeasurement).join(GroundwaterStation)
        
        # Apply filters
        if "state" in entities:
            query = query.filter(GroundwaterStation.state.ilike(f"%{entities['state']}%"))
        
        if "district" in entities:
            query = query.filter(GroundwaterStation.district.ilike(f"%{entities['district']}%"))
        
        if "year" in entities:
            year = entities["year"]
            start_date = datetime(year, 1, 1)
            end_date = datetime(year, 12, 31)
            query = query.filter(
                GroundwaterMeasurement.measurement_date >= start_date,
                GroundwaterMeasurement.measurement_date <= end_date
            )
        
        if "parameter" in entities:
            param = entities["parameter"].lower()
            if param in ["water_level", "level"]:
                query = query.filter(GroundwaterMeasurement.water_level.isnot(None))
            elif param in ["ph", "ph_value"]:
                query = query.filter(GroundwaterMeasurement.ph.isnot(None))
            elif param in ["tds", "total_dissolved_solids"]:
                query = query.filter(GroundwaterMeasurement.total_dissolved_solids.isnot(None))
        
        measurements = query.order_by(GroundwaterMeasurement.measurement_date.desc()).limit(1000).all()
        
        return [
            {
                "id": measurement.id,
                "station_id": measurement.station_id,
                "measurement_date": measurement.measurement_date.isoformat(),
                "water_level": measurement.water_level,
                "water_level_quality": measurement.water_level_quality,
                "ph": measurement.ph,
                "electrical_conductivity": measurement.electrical_conductivity,
                "total_dissolved_solids": measurement.total_dissolved_solids,
                "chloride": measurement.chloride,
                "fluoride": measurement.fluoride,
                "nitrate": measurement.nitrate,
                "arsenic": measurement.arsenic,
                "iron": measurement.iron,
                "temperature": measurement.temperature,
                "turbidity": measurement.turbidity,
                "data_source": measurement.data_source,
                "data_quality": measurement.data_quality
            }
            for measurement in measurements
        ]
    
    async def _query_recharge_data(self, entities: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Query groundwater recharge data
        """
        query = self.db.query(GroundwaterRecharge)
        
        # Apply filters
        if "state" in entities:
            query = query.filter(GroundwaterRecharge.state.ilike(f"%{entities['state']}%"))
        
        if "district" in entities:
            query = query.filter(GroundwaterRecharge.district.ilike(f"%{entities['district']}%"))
        
        if "year" in entities:
            query = query.filter(GroundwaterRecharge.year == entities["year"])
        
        recharge_data = query.order_by(GroundwaterRecharge.year.desc()).limit(100).all()
        
        return [
            {
                "id": recharge.id,
                "state": recharge.state,
                "district": recharge.district,
                "block": recharge.block,
                "year": recharge.year,
                "monsoon_recharge": recharge.monsoon_recharge,
                "non_monsoon_recharge": recharge.non_monsoon_recharge,
                "total_recharge": recharge.total_recharge,
                "recharge_from_rainfall": recharge.recharge_from_rainfall,
                "recharge_from_canals": recharge.recharge_from_canals,
                "recharge_from_tanks": recharge.recharge_from_tanks,
                "recharge_from_other_sources": recharge.recharge_from_other_sources,
                "data_source": recharge.data_source
            }
            for recharge in recharge_data
        ]
    
    async def _query_extraction_data(self, entities: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Query groundwater extraction data
        """
        query = self.db.query(GroundwaterExtraction)
        
        # Apply filters
        if "state" in entities:
            query = query.filter(GroundwaterExtraction.state.ilike(f"%{entities['state']}%"))
        
        if "district" in entities:
            query = query.filter(GroundwaterExtraction.district.ilike(f"%{entities['district']}%"))
        
        if "year" in entities:
            query = query.filter(GroundwaterExtraction.year == entities["year"])
        
        extraction_data = query.order_by(GroundwaterExtraction.year.desc()).limit(100).all()
        
        return [
            {
                "id": extraction.id,
                "state": extraction.state,
                "district": extraction.district,
                "block": extraction.block,
                "year": extraction.year,
                "domestic_extraction": extraction.domestic_extraction,
                "industrial_extraction": extraction.industrial_extraction,
                "irrigation_extraction": extraction.irrigation_extraction,
                "total_extraction": extraction.total_extraction,
                "number_of_wells": extraction.number_of_wells,
                "number_of_tubewells": extraction.number_of_tubewells,
                "data_source": extraction.data_source
            }
            for extraction in extraction_data
        ]
    
    async def _query_comparison_data(self, entities: Dict[str, Any]) -> Dict[str, Any]:
        """
        Query data for comparison analysis
        """
        # Get recharge and extraction data for comparison
        recharge_data = await self._query_recharge_data(entities)
        extraction_data = await self._query_extraction_data(entities)
        
        return {
            "recharge": recharge_data,
            "extraction": extraction_data,
            "comparison_metrics": self._calculate_comparison_metrics(recharge_data, extraction_data)
        }
    
    async def _query_general_data(self, entities: Dict[str, Any]) -> Dict[str, Any]:
        """
        Query general data based on available entities
        """
        result = {}
        
        if "state" in entities or "district" in entities:
            # Get summary data
            stations = await self._query_stations(entities)
            measurements = await self._query_measurements(entities)
            
            result = {
                "stations": stations[:10],  # Limit for summary
                "recent_measurements": measurements[:20],
                "summary": self._generate_data_summary(stations, measurements)
            }
        
        return result
    
    def _determine_query_type(self, query: str, entities: Dict[str, Any]) -> str:
        """
        Determine the type of data query based on query content and entities
        """
        query_lower = query.lower()
        
        if any(word in query_lower for word in ["station", "monitoring", "well", "borewell"]):
            return "stations"
        elif any(word in query_lower for word in ["measurement", "level", "quality", "ph", "tds"]):
            return "measurements"
        elif any(word in query_lower for word in ["recharge", "replenish", "infiltration"]):
            return "recharge"
        elif any(word in query_lower for word in ["extraction", "withdrawal", "usage", "consumption"]):
            return "extraction"
        elif any(word in query_lower for word in ["compare", "comparison", "vs", "versus"]):
            return "comparison"
        else:
            return "general"
    
    def _get_data_sources(self, data: Any) -> List[str]:
        """
        Extract data sources from the queried data
        """
        sources = set()
        
        if isinstance(data, list):
            for item in data:
                if isinstance(item, dict) and "data_source" in item:
                    if item["data_source"]:
                        sources.add(item["data_source"])
        elif isinstance(data, dict):
            if "data_source" in data and data["data_source"]:
                sources.add(data["data_source"])
            
            # Check nested data
            for key, value in data.items():
                if isinstance(value, list):
                    sources.update(self._get_data_sources(value))
        
        return list(sources) if sources else ["INGRES Database"]
    
    def _get_data_metadata(self, data: Any) -> Dict[str, Any]:
        """
        Get metadata about the queried data
        """
        metadata = {
            "timestamp": datetime.utcnow().isoformat(),
            "data_type": type(data).__name__,
            "record_count": 0
        }
        
        if isinstance(data, list):
            metadata["record_count"] = len(data)
        elif isinstance(data, dict):
            if "recharge" in data and "extraction" in data:
                metadata["record_count"] = len(data.get("recharge", [])) + len(data.get("extraction", []))
            else:
                metadata["record_count"] = sum(
                    len(v) if isinstance(v, list) else 1 
                    for v in data.values()
                )
        
        return metadata
    
    def _calculate_comparison_metrics(self, recharge_data: List[Dict], extraction_data: List[Dict]) -> Dict[str, Any]:
        """
        Calculate comparison metrics between recharge and extraction
        """
        if not recharge_data or not extraction_data:
            return {}
        
        # Calculate totals
        total_recharge = sum(item.get("total_recharge", 0) or 0 for item in recharge_data)
        total_extraction = sum(item.get("total_extraction", 0) or 0 for item in extraction_data)
        
        # Calculate balance
        balance = total_recharge - total_extraction
        balance_percentage = (balance / total_recharge * 100) if total_recharge > 0 else 0
        
        return {
            "total_recharge": total_recharge,
            "total_extraction": total_extraction,
            "balance": balance,
            "balance_percentage": balance_percentage,
            "is_sustainable": balance >= 0
        }
    
    def _generate_data_summary(self, stations: List[Dict], measurements: List[Dict]) -> Dict[str, Any]:
        """
        Generate summary statistics for the data
        """
        summary = {
            "total_stations": len(stations),
            "total_measurements": len(measurements),
            "states_covered": len(set(station.get("state") for station in stations)),
            "districts_covered": len(set(station.get("district") for station in stations))
        }
        
        if measurements:
            # Calculate average water level
            water_levels = [m.get("water_level") for m in measurements if m.get("water_level")]
            if water_levels:
                summary["average_water_level"] = sum(water_levels) / len(water_levels)
            
            # Calculate average pH
            ph_values = [m.get("ph") for m in measurements if m.get("ph")]
            if ph_values:
                summary["average_ph"] = sum(ph_values) / len(ph_values)
        
        return summary
