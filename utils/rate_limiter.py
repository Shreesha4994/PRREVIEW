"""Rate limiting middleware for API protection."""

import time
from collections import defaultdict
from typing import Dict, Tuple
from fastapi import HTTPException, Request, status
from datetime import datetime, timedelta


class RateLimiter:
    """Simple in-memory rate limiter."""
    
    def __init__(self, requests_per_minute: int = 60, requests_per_hour: int = 1000):
        """
        Initialize rate limiter.
        
        Args:
            requests_per_minute: Maximum requests per minute per key
            requests_per_hour: Maximum requests per hour per key
        """
        self.requests_per_minute = requests_per_minute
        self.requests_per_hour = requests_per_hour
        
        # Store: {api_key: [(timestamp, count)]}
        self.minute_buckets: Dict[str, list] = defaultdict(list)
        self.hour_buckets: Dict[str, list] = defaultdict(list)
    
    def _clean_old_entries(self, bucket: Dict[str, list], window_seconds: int):
        """Remove entries older than window."""
        current_time = time.time()
        for key in list(bucket.keys()):
            bucket[key] = [
                (ts, count) for ts, count in bucket[key]
                if current_time - ts < window_seconds
            ]
            if not bucket[key]:
                del bucket[key]
    
    def check_rate_limit(self, api_key: str) -> Tuple[bool, str]:
        """
        Check if request is within rate limits.
        
        Args:
            api_key: API key making the request
            
        Returns:
            Tuple of (is_allowed, message)
        """
        current_time = time.time()
        
        # Clean old entries
        self._clean_old_entries(self.minute_buckets, 60)
        self._clean_old_entries(self.hour_buckets, 3600)
        
        # Check minute limit
        minute_requests = sum(count for _, count in self.minute_buckets[api_key])
        if minute_requests >= self.requests_per_minute:
            return False, f"Rate limit exceeded: {self.requests_per_minute} requests per minute"
        
        # Check hour limit
        hour_requests = sum(count for _, count in self.hour_buckets[api_key])
        if hour_requests >= self.requests_per_hour:
            return False, f"Rate limit exceeded: {self.requests_per_hour} requests per hour"
        
        # Add current request
        self.minute_buckets[api_key].append((current_time, 1))
        self.hour_buckets[api_key].append((current_time, 1))
        
        return True, "OK"
    
    def get_rate_limit_info(self, api_key: str) -> Dict[str, int]:
        """
        Get current rate limit status.
        
        Args:
            api_key: API key to check
            
        Returns:
            Dictionary with rate limit info
        """
        minute_requests = sum(count for _, count in self.minute_buckets[api_key])
        hour_requests = sum(count for _, count in self.hour_buckets[api_key])
        
        return {
            "requests_this_minute": minute_requests,
            "minute_limit": self.requests_per_minute,
            "requests_this_hour": hour_requests,
            "hour_limit": self.requests_per_hour,
            "minute_remaining": self.requests_per_minute - minute_requests,
            "hour_remaining": self.requests_per_hour - hour_requests
        }


# Global rate limiter instance
rate_limiter = RateLimiter()


async def check_rate_limit(request: Request, api_key: str):
    """
    Middleware to check rate limits.
    
    Args:
        request: FastAPI request
        api_key: Validated API key
        
    Raises:
        HTTPException: If rate limit is exceeded
    """
    allowed, message = rate_limiter.check_rate_limit(api_key)
    
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=message,
            headers={"Retry-After": "60"}
        )
    
    # Add rate limit info to response headers (will be added in middleware)
    rate_info = rate_limiter.get_rate_limit_info(api_key)
    request.state.rate_limit_info = rate_info