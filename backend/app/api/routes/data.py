"""
Data API routes for groundwater data access
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, date

from app.core.database import get_db
from app.schemas.groundwater import (
    GroundwaterStationResponse, 
    GroundwaterMeasurementResponse,
    GroundwaterRechargeResponse,
    GroundwaterExtractionResponse,
    DataQueryRequest,
    DataQueryResponse
)
from app.services.data_service import DataService
from app.core.exceptions import GroundwaterDataException

router = APIRouter()

@router.get("/stations", response_model=List[GroundwaterStationResponse])
async def get_groundwater_stations(
    state: Optional[str] = Query(None, description="Filter by state"),
    district: Optional[str] = Query(None, description="Filter by district"),
    is_active: Optional[bool] = Query(True, description="Filter by active status"),
    limit: int = Query(100, ge=1, le=1000, description="Number of results to return"),
    offset: int = Query(0, ge=0, description="Number of results to skip"),
    db: Session = Depends(get_db)
):
    """
    Get groundwater monitoring stations
    """
    try:
        data_service = DataService(db)
        stations = await data_service.get_stations(
            state=state,
            district=district,
            is_active=is_active,
            limit=limit,
            offset=offset
        )
        return stations
        
    except Exception as e:
        raise GroundwaterDataException(f"Failed to get stations: {str(e)}")

@router.get("/stations/{station_id}/measurements", response_model=List[GroundwaterMeasurementResponse])
async def get_station_measurements(
    station_id: int,
    start_date: Optional[date] = Query(None, description="Start date for measurements"),
    end_date: Optional[date] = Query(None, description="End date for measurements"),
    limit: int = Query(100, ge=1, le=1000, description="Number of results to return"),
    offset: int = Query(0, ge=0, description="Number of results to skip"),
    db: Session = Depends(get_db)
):
    """
    Get measurements for a specific station
    """
    try:
        data_service = DataService(db)
        measurements = await data_service.get_station_measurements(
            station_id=station_id,
            start_date=start_date,
            end_date=end_date,
            limit=limit,
            offset=offset
        )
        return measurements
        
    except Exception as e:
        raise GroundwaterDataException(f"Failed to get measurements: {str(e)}")

@router.get("/recharge", response_model=List[GroundwaterRechargeResponse])
async def get_recharge_data(
    state: Optional[str] = Query(None, description="Filter by state"),
    district: Optional[str] = Query(None, description="Filter by district"),
    year: Optional[int] = Query(None, description="Filter by year"),
    start_year: Optional[int] = Query(None, description="Start year for range"),
    end_year: Optional[int] = Query(None, description="End year for range"),
    limit: int = Query(100, ge=1, le=1000, description="Number of results to return"),
    offset: int = Query(0, ge=0, description="Number of results to skip"),
    db: Session = Depends(get_db)
):
    """
    Get groundwater recharge data
    """
    try:
        data_service = DataService(db)
        recharge_data = await data_service.get_recharge_data(
            state=state,
            district=district,
            year=year,
            start_year=start_year,
            end_year=end_year,
            limit=limit,
            offset=offset
        )
        return recharge_data
        
    except Exception as e:
        raise GroundwaterDataException(f"Failed to get recharge data: {str(e)}")

@router.get("/extraction", response_model=List[GroundwaterExtractionResponse])
async def get_extraction_data(
    state: Optional[str] = Query(None, description="Filter by state"),
    district: Optional[str] = Query(None, description="Filter by district"),
    year: Optional[int] = Query(None, description="Filter by year"),
    start_year: Optional[int] = Query(None, description="Start year for range"),
    end_year: Optional[int] = Query(None, description="End year for range"),
    limit: int = Query(100, ge=1, le=1000, description="Number of results to return"),
    offset: int = Query(0, ge=0, description="Number of results to skip"),
    db: Session = Depends(get_db)
):
    """
    Get groundwater extraction data
    """
    try:
        data_service = DataService(db)
        extraction_data = await data_service.get_extraction_data(
            state=state,
            district=district,
            year=year,
            start_year=start_year,
            end_year=end_year,
            limit=limit,
            offset=offset
        )
        return extraction_data
        
    except Exception as e:
        raise GroundwaterDataException(f"Failed to get extraction data: {str(e)}")

@router.post("/query", response_model=DataQueryResponse)
async def query_data(
    request: DataQueryRequest,
    db: Session = Depends(get_db)
):
    """
    Execute complex data queries
    """
    try:
        data_service = DataService(db)
        result = await data_service.execute_query(request)
        return result
        
    except Exception as e:
        raise GroundwaterDataException(f"Failed to execute query: {str(e)}")

@router.get("/summary")
async def get_data_summary(
    state: Optional[str] = Query(None, description="Filter by state"),
    district: Optional[str] = Query(None, description="Filter by district"),
    year: Optional[int] = Query(None, description="Filter by year"),
    db: Session = Depends(get_db)
):
    """
    Get summary statistics for groundwater data
    """
    try:
        data_service = DataService(db)
        summary = await data_service.get_data_summary(
            state=state,
            district=district,
            year=year
        )
        return summary
        
    except Exception as e:
        raise GroundwaterDataException(f"Failed to get data summary: {str(e)}")

@router.get("/geospatial")
async def get_geospatial_data(
    bounds: Optional[str] = Query(None, description="Bounding box (min_lat,min_lng,max_lat,max_lng)"),
    zoom_level: Optional[int] = Query(6, ge=1, le=18, description="Map zoom level"),
    data_type: str = Query("stations", description="Type of data: stations, measurements, recharge, extraction"),
    db: Session = Depends(get_db)
):
    """
    Get geospatial data for mapping
    """
    try:
        data_service = DataService(db)
        geospatial_data = await data_service.get_geospatial_data(
            bounds=bounds,
            zoom_level=zoom_level,
            data_type=data_type
        )
        return geospatial_data
        
    except Exception as e:
        raise GroundwaterDataException(f"Failed to get geospatial data: {str(e)}")
