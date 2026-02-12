"""Production-grade logging system."""

import logging
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict
from logging.handlers import RotatingFileHandler


class JSONFormatter(logging.Formatter):
    """Format logs as JSON for structured logging."""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Add extra fields
        if hasattr(record, "extra_data"):
            log_data["extra"] = record.extra_data
        
        return json.dumps(log_data)


class ProductionLogger:
    """Production-grade logger with file rotation and structured output."""
    
    def __init__(self, name: str = "pr-security-reviewer", log_dir: str = "logs"):
        """
        Initialize production logger.
        
        Args:
            name: Logger name
            log_dir: Directory for log files
        """
        self.name = name
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        
        # Remove existing handlers
        self.logger.handlers.clear()
        
        # Console handler with simple format
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)
        
        # File handler for all logs (JSON format)
        all_logs_file = self.log_dir / "app.log"
        all_handler = RotatingFileHandler(
            all_logs_file,
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        all_handler.setLevel(logging.DEBUG)
        all_handler.setFormatter(JSONFormatter())
        self.logger.addHandler(all_handler)
        
        # File handler for errors only
        error_logs_file = self.log_dir / "errors.log"
        error_handler = RotatingFileHandler(
            error_logs_file,
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(JSONFormatter())
        self.logger.addHandler(error_handler)
    
    def debug(self, message: str, **kwargs):
        """Log debug message."""
        extra = {"extra_data": kwargs} if kwargs else {}
        self.logger.debug(message, extra=extra)
    
    def info(self, message: str, **kwargs):
        """Log info message."""
        extra = {"extra_data": kwargs} if kwargs else {}
        self.logger.info(message, extra=extra)
    
    def warning(self, message: str, **kwargs):
        """Log warning message."""
        extra = {"extra_data": kwargs} if kwargs else {}
        self.logger.warning(message, extra=extra)
    
    def error(self, message: str, **kwargs):
        """Log error message."""
        extra = {"extra_data": kwargs} if kwargs else {}
        self.logger.error(message, extra=extra, exc_info=kwargs.get("exc_info", False))
    
    def critical(self, message: str, **kwargs):
        """Log critical message."""
        extra = {"extra_data": kwargs} if kwargs else {}
        self.logger.critical(message, extra=extra, exc_info=True)
    
    def log_request(self, method: str, path: str, status_code: int, duration_ms: float):
        """Log API request."""
        self.info(
            f"API Request: {method} {path}",
            method=method,
            path=path,
            status_code=status_code,
            duration_ms=duration_ms
        )
    
    def log_error(self, error: Exception, context: Dict[str, Any] = None):
        """Log error with context."""
        self.error(
            f"Error: {str(error)}",
            error_type=type(error).__name__,
            context=context or {},
            exc_info=True
        )


# Global logger instance
logger = ProductionLogger()