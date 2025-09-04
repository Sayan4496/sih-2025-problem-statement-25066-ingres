"""
Pydantic schemas for admin operations
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class SystemStatus(str, Enum):
    """System status enum"""
    HEALTHY = "healthy"
    WARNING = "warning"
    CRITICAL = "critical"
    DOWN = "down"

class SystemStats(BaseModel):
    """System statistics schema"""
    total_users: int
    active_sessions: int
    total_stations: int
    total_measurements: int
    api_requests_today: int
    system_uptime: str
    database_size: str
    memory_usage: float
    cpu_usage: float
    disk_usage: float

class SystemHealth(BaseModel):
    """System health schema"""
    status: SystemStatus
    database: str
    redis: str
    disk_usage: str
    memory_usage: str
    cpu_usage: str
    last_backup: Optional[datetime]
    uptime: str

class UserManagement(BaseModel):
    """User management schema"""
    id: int
    email: str
    username: str
    full_name: Optional[str]
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    last_login: Optional[datetime]
    chat_sessions_count: int

    class Config:
        from_attributes = True

class DataImportRequest(BaseModel):
    """Data import request schema"""
    import_type: str = Field(..., description="Type of data to import")
    file_name: Optional[str] = Field(None, description="Name of the file")
    data: List[Dict[str, Any]] = Field(..., description="Data to import")
    validate_only: bool = Field(default=False, description="Only validate, don't import")

class DataImportResponse(BaseModel):
    """Data import response schema"""
    import_id: int
    status: str
    records_imported: int
    records_failed: int
    import_time: datetime
    errors: Optional[List[str]] = None

class BackupInfo(BaseModel):
    """Backup information schema"""
    backup_id: str
    backup_type: str
    size: str
    created_at: datetime
    status: str
    file_path: str

class CleanupResult(BaseModel):
    """Cleanup result schema"""
    cleanup_type: str
    records_deleted: int
    space_freed: str
    cleanup_time: datetime
    status: str
