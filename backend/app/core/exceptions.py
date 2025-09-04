"""
Custom exception handlers for the FastAPI application
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import logging

class CustomHTTPException(HTTPException):
    """Custom HTTP exception with additional context"""
    
    def __init__(self, status_code: int, detail: str, error_code: str = None):
        super().__init__(status_code=status_code, detail=detail)
        self.error_code = error_code

class GroundwaterDataException(Exception):
    """Exception for groundwater data related errors"""
    pass

class ChatbotException(Exception):
    """Exception for chatbot related errors"""
    pass

class VisualizationException(Exception):
    """Exception for visualization related errors"""
    pass

async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    logging.error(f"HTTP Exception: {exc.status_code} - {exc.detail}")
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.status_code,
                "message": exc.detail,
                "type": "HTTPException"
            }
        }
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation exceptions"""
    logging.error(f"Validation Error: {exc.errors()}")
    
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": 422,
                "message": "Validation Error",
                "details": exc.errors(),
                "type": "ValidationError"
            }
        }
    )

async def groundwater_data_exception_handler(request: Request, exc: GroundwaterDataException):
    """Handle groundwater data exceptions"""
    logging.error(f"Groundwater Data Exception: {str(exc)}")
    
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": 500,
                "message": str(exc),
                "type": "GroundwaterDataException"
            }
        }
    )

async def chatbot_exception_handler(request: Request, exc: ChatbotException):
    """Handle chatbot exceptions"""
    logging.error(f"Chatbot Exception: {str(exc)}")
    
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": 500,
                "message": str(exc),
                "type": "ChatbotException"
            }
        }
    )

async def visualization_exception_handler(request: Request, exc: VisualizationException):
    """Handle visualization exceptions"""
    logging.error(f"Visualization Exception: {str(exc)}")
    
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": 500,
                "message": str(exc),
                "type": "VisualizationException"
            }
        }
    )

async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logging.error(f"Unhandled Exception: {str(exc)}", exc_info=True)
    
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": 500,
                "message": "Internal Server Error",
                "type": "InternalError"
            }
        }
    )

def setup_exception_handlers(app: FastAPI):
    """Setup all exception handlers for the application"""
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(GroundwaterDataException, groundwater_data_exception_handler)
    app.add_exception_handler(ChatbotException, chatbot_exception_handler)
    app.add_exception_handler(VisualizationException, visualization_exception_handler)
    app.add_exception_handler(Exception, general_exception_handler)
