"""Production-grade error handling."""

from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from typing import Union
import traceback
from utils.logger import logger


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle request validation errors."""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": " -> ".join(str(x) for x in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    
    logger.warning(
        "Validation error",
        path=str(request.url),
        errors=errors
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": "Validation Error",
            "details": errors,
            "message": "The request data is invalid. Please check the errors and try again."
        }
    )


async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Handle HTTP exceptions."""
    logger.warning(
        f"HTTP {exc.status_code} error",
        path=str(request.url),
        detail=exc.detail
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail,
            "status_code": exc.status_code
        }
    )


async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions."""
    error_id = str(id(exc))
    
    logger.error(
        f"Unhandled exception [{error_id}]",
        error_type=type(exc).__name__,
        error_message=str(exc),
        path=str(request.url),
        traceback=traceback.format_exc()
    )
    
    # Don't expose internal error details in production
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": "Internal Server Error",
            "message": "An unexpected error occurred. Please try again later.",
            "error_id": error_id
        }
    )


class ErrorHandler:
    """Context manager for error handling."""
    
    def __init__(self, context: str = "operation"):
        """
        Initialize error handler.
        
        Args:
            context: Description of the operation
        """
        self.context = context
    
    def __enter__(self):
        """Enter context."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context and handle errors."""
        if exc_type is not None:
            logger.error(
                f"Error in {self.context}",
                error_type=exc_type.__name__,
                error_message=str(exc_val),
                exc_info=True
            )
            # Re-raise the exception
            return False
        return True


def safe_execute(func, default=None, error_message="Operation failed"):
    """
    Safely execute a function with error handling.
    
    Args:
        func: Function to execute
        default: Default value to return on error
        error_message: Error message to log
        
    Returns:
        Function result or default value
    """
    try:
        return func()
    except Exception as e:
        logger.error(
            error_message,
            error_type=type(e).__name__,
            error_message=str(e),
            exc_info=True
        )
        return default