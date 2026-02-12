"""Pydantic models for API requests and responses."""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class ProgrammingLanguage(str, Enum):
    """Supported programming languages."""
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    JAVA = "java"
    TYPESCRIPT = "typescript"
    GO = "go"
    UNKNOWN = "unknown"


class VulnerabilitySeverity(str, Enum):
    """Vulnerability severity levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class VulnerabilityDetail(BaseModel):
    """Details of a detected vulnerability."""
    type: str = Field(..., description="Type of vulnerability")
    severity: VulnerabilitySeverity = Field(..., description="Severity level")
    line_number: Optional[int] = Field(None, description="Line number where vulnerability was found")
    description: str = Field(..., description="Description of the vulnerability")
    vulnerable_code: str = Field(..., description="The vulnerable code snippet")
    remediation: str = Field(..., description="How to fix the vulnerability")
    cwe_id: Optional[str] = Field(None, description="Common Weakness Enumeration ID")


class CodeReviewRequest(BaseModel):
    """Request model for code review."""
    code: str = Field(..., description="Code to analyze", min_length=1)
    language: ProgrammingLanguage = Field(
        default=ProgrammingLanguage.PYTHON,
        description="Programming language of the code"
    )
    filename: Optional[str] = Field(None, description="Name of the file being reviewed")
    context: Optional[str] = Field(None, description="Additional context about the code")


class ValidationResult(BaseModel):
    """Result of code validation."""
    is_valid: bool = Field(..., description="Whether the code is syntactically valid")
    errors: List[str] = Field(default_factory=list, description="List of validation errors")
    warnings: List[str] = Field(default_factory=list, description="List of warnings")
    can_execute: bool = Field(..., description="Whether the code can potentially execute")


class SecureCodeSuggestion(BaseModel):
    """Secure code suggestion."""
    original_code: str = Field(..., description="Original vulnerable code")
    secure_code: str = Field(..., description="Secure replacement code")
    explanation: str = Field(..., description="Explanation of the changes")
    line_start: Optional[int] = Field(None, description="Starting line number")
    line_end: Optional[int] = Field(None, description="Ending line number")


class CodeReviewResponse(BaseModel):
    """Response model for code review."""
    success: bool = Field(..., description="Whether the analysis was successful")
    vulnerabilities_found: int = Field(..., description="Number of vulnerabilities detected")
    vulnerabilities: List[VulnerabilityDetail] = Field(
        default_factory=list,
        description="List of detected vulnerabilities"
    )
    secure_code: Optional[str] = Field(None, description="Complete secure version of the code")
    suggestions: List[SecureCodeSuggestion] = Field(
        default_factory=list,
        description="Specific secure code suggestions"
    )
    validation: Optional[ValidationResult] = Field(None, description="Validation result of secure code")
    analysis_time_ms: Optional[float] = Field(None, description="Time taken for analysis in milliseconds")
    agent_details: Optional[Dict[str, Any]] = Field(
        None,
        description="Details about agent execution"
    )
    message: Optional[str] = Field(None, description="Additional message or error details")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    vertex_ai_configured: bool = Field(..., description="Whether Vertex AI is properly configured")
    timestamp: str = Field(..., description="Current timestamp")