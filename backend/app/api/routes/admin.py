"""
Admin API routes for system management
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.database import get_db
from app.schemas.admin import (
    SystemStats, 
    UserManagement, 
    DataImportRequest,
    DataImportResponse,
    SystemHealth
)
from app.services.admin_service import AdminService
from app.services.auth import AuthService
from app.core.exceptions import CustomHTTPException

router = APIRouter()
security = HTTPBearer()

async def get_current_admin(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get current admin user"""
    auth_service = AuthService(db)
    user = await auth_service.get_current_user(credentials.credentials)
    
    if user.role not in ["admin", "policy_maker"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return user

@router.get("/stats", response_model=SystemStats)
async def get_system_stats(
    admin_user = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Get system statistics
    """
    try:
        admin_service = AdminService(db)
        stats = await admin_service.get_system_stats()
        return stats
        
    except Exception as e:
        raise CustomHTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.get("/health", response_model=SystemHealth)
async def get_system_health(
    admin_user = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Get system health status
    """
    try:
        admin_service = AdminService(db)
        health = await admin_service.get_system_health()
        return health
        
    except Exception as e:
        raise CustomHTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.get("/users", response_model=List[UserManagement])
async def get_users(
    role: Optional[str] = None,
    is_active: Optional[bool] = None,
    limit: int = 100,
    offset: int = 0,
    admin_user = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Get user management information
    """
    try:
        admin_service = AdminService(db)
        users = await admin_service.get_users(
            role=role,
            is_active=is_active,
            limit=limit,
            offset=offset
        )
        return users
        
    except Exception as e:
        raise CustomHTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.put("/users/{user_id}/role")
async def update_user_role(
    user_id: int,
    new_role: str,
    admin_user = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Update user role
    """
    try:
        admin_service = AdminService(db)
        await admin_service.update_user_role(user_id, new_role)
        return {"message": "User role updated successfully"}
        
    except Exception as e:
        raise CustomHTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.put("/users/{user_id}/status")
async def update_user_status(
    user_id: int,
    is_active: bool,
    admin_user = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Update user active status
    """
    try:
        admin_service = AdminService(db)
        await admin_service.update_user_status(user_id, is_active)
        return {"message": "User status updated successfully"}
        
    except Exception as e:
        raise CustomHTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/data/import", response_model=DataImportResponse)
async def import_data(
    import_request: DataImportRequest,
    admin_user = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Import groundwater data from external sources
    """
    try:
        admin_service = AdminService(db)
        result = await admin_service.import_data(import_request)
        return result
        
    except Exception as e:
        raise CustomHTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/data/export")
async def export_data(
    data_type: str,
    format: str = "csv",
    filters: Optional[dict] = None,
    admin_user = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Export groundwater data
    """
    try:
        admin_service = AdminService(db)
        export_data = await admin_service.export_data(
            data_type=data_type,
            format=format,
            filters=filters
        )
        return export_data
        
    except Exception as e:
        raise CustomHTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/system/backup")
async def create_backup(
    admin_user = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Create system backup
    """
    try:
        admin_service = AdminService(db)
        backup_info = await admin_service.create_backup()
        return backup_info
        
    except Exception as e:
        raise CustomHTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.post("/system/cleanup")
async def cleanup_system(
    cleanup_type: str = "logs",
    days_old: int = 30,
    admin_user = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Cleanup system data
    """
    try:
        admin_service = AdminService(db)
        cleanup_result = await admin_service.cleanup_system(
            cleanup_type=cleanup_type,
            days_old=days_old
        )
        return cleanup_result
        
    except Exception as e:
        raise CustomHTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
