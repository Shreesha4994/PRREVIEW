"""Authentication and authorization middleware."""

from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader
from typing import Optional
import secrets
from config.gcp_config import config

# API Key header
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


class AuthManager:
    """Manage authentication for the API."""
    
    def __init__(self):
        """Initialize auth manager."""
        self.api_keys = self._load_api_keys()
    
    def _load_api_keys(self) -> set:
        """Load API keys from configuration."""
        keys = set()
        
        # Load from environment
        if config.api_key:
            keys.add(config.api_key)
        
        # In production, load from secure storage
        # For now, using environment variable
        return keys
    
    def validate_api_key(self, api_key: Optional[str]) -> bool:
        """
        Validate API key.
        
        Args:
            api_key: API key to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not api_key:
            return False
        
        return api_key in self.api_keys
    
    def generate_api_key(self) -> str:
        """Generate a new API key."""
        return secrets.token_urlsafe(32)


# Global auth manager
auth_manager = AuthManager()


async def verify_api_key(api_key: Optional[str] = Security(api_key_header)) -> str:
    """
    Verify API key from request header.
    
    Args:
        api_key: API key from header
        
    Returns:
        Validated API key
        
    Raises:
        HTTPException: If API key is invalid
    """
    if not auth_manager.validate_api_key(api_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
            headers={"WWW-Authenticate": "ApiKey"},
        )
    
    return api_key