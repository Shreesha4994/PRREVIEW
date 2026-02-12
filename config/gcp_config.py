"""Google Cloud Platform configuration."""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class GCPConfig(BaseSettings):
    """Google Cloud Platform configuration settings."""
    
    # Google Cloud Project
    project_id: str = os.getenv("GOOGLE_CLOUD_PROJECT", "ai-connect-sap26bk-356")
    region: str = os.getenv("GCP_REGION", "us-central1")
    credentials_path: Optional[str] = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    
    # Vertex AI Configuration
    vertex_ai_model: str = os.getenv("VERTEX_AI_MODEL", "gemini-pro")
    vertex_ai_location: str = os.getenv("VERTEX_AI_LOCATION", "us-central1")
    
    # Agent Configuration
    max_iterations: int = int(os.getenv("MAX_ITERATIONS", "5"))
    temperature: float = float(os.getenv("TEMPERATURE", "0.2"))
    max_output_tokens: int = int(os.getenv("MAX_OUTPUT_TOKENS", "2048"))
    
    # API Configuration
    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("API_PORT", "8000"))
    api_reload: bool = os.getenv("API_RELOAD", "true").lower() == "true"
    api_key: Optional[str] = os.getenv("API_KEY")
    
    @property
    def allowed_origins(self) -> list:
        """Parse allowed origins from environment variable."""
        origins_str = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:8000")
        if origins_str == "*":
            return ["*"]
        return [origin.strip() for origin in origins_str.split(",")]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global configuration instance
config = GCPConfig()