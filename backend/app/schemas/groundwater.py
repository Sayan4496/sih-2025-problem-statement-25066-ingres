"""
Pydantic schemas for groundwater data models
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal

class GroundwaterStationResponse(BaseModel):
    """Groundwater station response schema"""
    id: int
    station_id: str
    name: str
    state: str
    district: str
    block: Optional[str]
    village: Optional[str]
    latitude: float
    longitude: float
    elevation: Optional[float]
    station_type: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class GroundwaterMeasurementResponse(BaseModel):
    """Groundwater measurement response schema"""
    id: int
    station_id: int
    measurement_date: datetime
    water_level: Optional[float]
    water_level_quality: Optional[str]
    ph: Optional[float]
    electrical_conductivity: Optional[float]
    total_dissolved_solids: Optional[float]
    chloride: Optional[float]
    fluoride: Optional[float]
    nitrate: Optional[float]
    arsenic: Optional[float]
    iron: Optional[float]
    temperature: Optional[float]
    turbidity: Optional[float]
    data_source: Optional[str]
    data_quality: Optional[str]
    remarks: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class GroundwaterRechargeResponse(BaseModel):
    """Groundwater recharge response schema"""
    id: int
    state: str
    district: str
    block: Optional[str]
    year: int
    monsoon_recharge: Optional[float]
    non_monsoon_recharge: Optional[float]
    total_recharge: Optional[float]
    recharge_from_rainfall: Optional[float]
    recharge_from_canals: Optional[float]
    recharge_from_tanks: Optional[float]
    recharge_from_other_sources: Optional[float]
    data_source: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class GroundwaterExtractionResponse(BaseModel):
    """Groundwater extraction response schema"""
    id: int
    state: str
    district: str
    block: Optional[str]
    year: int
    domestic_extraction: Optional[float]
    industrial_extraction: Optional[float]
    irrigation_extraction: Optional[float]
    total_extraction: Optional[float]
    number_of_wells: Optional[int]
    number_of_tubewells: Optional[int]
    data_source: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class DataQueryRequest(BaseModel):
    """Data query request schema"""
    query_type: str = Field(..., description="Type of query")
    filters: dict = Field(default_factory=dict, description="Query filters")
    aggregation: Optional[str] = Field(None, description="Aggregation method")
    group_by: Optional[List[str]] = Field(None, description="Group by fields")
    limit: int = Field(default=100, ge=1, le=1000, description="Number of results")
    offset: int = Field(default=0, ge=0, description="Number of results to skip")

class DataQueryResponse(BaseModel):
    """Data query response schema"""
    query_type: str
    results: List[dict]
    metadata: dict

class GeospatialDataResponse(BaseModel):
    """Geospatial data response schema"""
    type: str = "FeatureCollection"
    features: List[dict]
    metadata: dict

class DataSummaryResponse(BaseModel):
    """Data summary response schema"""
    total_stations: int
    total_measurements: int
    states_covered: int
    districts_covered: int
    average_water_level: Optional[float]
    average_ph: Optional[float]
    data_quality: dict
    latest_measurement: Optional[datetime]
