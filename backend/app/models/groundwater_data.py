"""
Groundwater data models
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry

from app.core.database import Base

class GroundwaterStation(Base):
    """Groundwater monitoring station model"""
    __tablename__ = "groundwater_stations"
    
    id = Column(Integer, primary_key=True, index=True)
    station_id = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    state = Column(String, nullable=False)
    district = Column(String, nullable=False)
    block = Column(String, nullable=True)
    village = Column(String, nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    location = Column(Geometry('POINT', srid=4326), nullable=True)
    elevation = Column(Float, nullable=True)
    station_type = Column(String, nullable=True)  # observation, piezometer, etc.
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    measurements = relationship("GroundwaterMeasurement", back_populates="station")
    
    # Indexes
    __table_args__ = (
        Index('idx_station_location', 'location'),
        Index('idx_station_state_district', 'state', 'district'),
    )

class GroundwaterMeasurement(Base):
    """Groundwater measurement data model"""
    __tablename__ = "groundwater_measurements"
    
    id = Column(Integer, primary_key=True, index=True)
    station_id = Column(Integer, ForeignKey("groundwater_stations.id"), nullable=False)
    measurement_date = Column(DateTime(timezone=True), nullable=False)
    water_level = Column(Float, nullable=True)  # meters below ground level
    water_level_quality = Column(String, nullable=True)  # good, fair, poor
    ph = Column(Float, nullable=True)
    electrical_conductivity = Column(Float, nullable=True)  # microsiemens/cm
    total_dissolved_solids = Column(Float, nullable=True)  # mg/L
    chloride = Column(Float, nullable=True)  # mg/L
    fluoride = Column(Float, nullable=True)  # mg/L
    nitrate = Column(Float, nullable=True)  # mg/L
    arsenic = Column(Float, nullable=True)  # mg/L
    iron = Column(Float, nullable=True)  # mg/L
    temperature = Column(Float, nullable=True)  # celsius
    turbidity = Column(Float, nullable=True)  # NTU
    data_source = Column(String, nullable=True)  # CGWB, State Board, etc.
    data_quality = Column(String, nullable=True)  # verified, unverified
    remarks = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    station = relationship("GroundwaterStation", back_populates="measurements")
    
    # Indexes
    __table_args__ = (
        Index('idx_measurement_date', 'measurement_date'),
        Index('idx_measurement_station_date', 'station_id', 'measurement_date'),
    )

class GroundwaterRecharge(Base):
    """Groundwater recharge data model"""
    __tablename__ = "groundwater_recharge"
    
    id = Column(Integer, primary_key=True, index=True)
    state = Column(String, nullable=False)
    district = Column(String, nullable=False)
    block = Column(String, nullable=True)
    year = Column(Integer, nullable=False)
    monsoon_recharge = Column(Float, nullable=True)  # MCM
    non_monsoon_recharge = Column(Float, nullable=True)  # MCM
    total_recharge = Column(Float, nullable=True)  # MCM
    recharge_from_rainfall = Column(Float, nullable=True)  # MCM
    recharge_from_canals = Column(Float, nullable=True)  # MCM
    recharge_from_tanks = Column(Float, nullable=True)  # MCM
    recharge_from_other_sources = Column(Float, nullable=True)  # MCM
    data_source = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Indexes
    __table_args__ = (
        Index('idx_recharge_state_district_year', 'state', 'district', 'year'),
    )

class GroundwaterExtraction(Base):
    """Groundwater extraction data model"""
    __tablename__ = "groundwater_extraction"
    
    id = Column(Integer, primary_key=True, index=True)
    state = Column(String, nullable=False)
    district = Column(String, nullable=False)
    block = Column(String, nullable=True)
    year = Column(Integer, nullable=False)
    domestic_extraction = Column(Float, nullable=True)  # MCM
    industrial_extraction = Column(Float, nullable=True)  # MCM
    irrigation_extraction = Column(Float, nullable=True)  # MCM
    total_extraction = Column(Float, nullable=True)  # MCM
    number_of_wells = Column(Integer, nullable=True)
    number_of_tubewells = Column(Integer, nullable=True)
    data_source = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Indexes
    __table_args__ = (
        Index('idx_extraction_state_district_year', 'state', 'district', 'year'),
    )
