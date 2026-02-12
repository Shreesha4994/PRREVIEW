"""Main FastAPI application for PR Security Reviewer."""

import time
from datetime import datetime
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config.gcp_config import config
from models.schemas import (
    CodeReviewRequest,
    CodeReviewResponse,
    HealthResponse,
    VulnerabilitySeverity
)
from agents.analyzer_agent import AnalyzerAgent
from agents.remediation_agent import RemediationAgent
from agents.validator_agent import ValidatorAgent

# Initialize FastAPI app
app = FastAPI(
    title="PR Security Reviewer",
    description="AI-powered security code review system using Google ADK",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global agent instances
analyzer_agent = None
remediation_agent = None
validator_agent = None


@app.on_event("startup")
async def startup_event():
    """Initialize agents on startup."""
    global analyzer_agent, remediation_agent, validator_agent
    
    try:
        print("🚀 Initializing PR Security Reviewer...")
        print(f"📦 Project: {config.project_id}")
        print(f"🌍 Region: {config.region}")
        
        # Initialize agents
        analyzer_agent = AnalyzerAgent()
        remediation_agent = RemediationAgent()
        validator_agent = ValidatorAgent()
        
        print("✅ All agents initialized successfully!")
        
    except Exception as e:
        print(f"❌ Failed to initialize agents: {e}")
        raise


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "message": "PR Security Reviewer API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        vertex_ai_configured=analyzer_agent is not None,
        timestamp=datetime.now().isoformat()
    )


@app.post("/api/v1/review", response_model=CodeReviewResponse, tags=["Code Review"])
async def review_code(request: CodeReviewRequest):
    """
    Analyze code for security vulnerabilities and generate secure fixes.
    
    This endpoint:
    1. Analyzes the code for security vulnerabilities
    2. Generates secure code fixes
    3. Validates the fixed code
    4. Returns a comprehensive security review
    """
    start_time = time.time()
    
    try:
        if not analyzer_agent or not remediation_agent or not validator_agent:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Agents not initialized"
            )
        
        # Step 1: Analyze code for vulnerabilities
        print(f"🔍 Analyzing code ({request.language})...")
        analysis_result = analyzer_agent.analyze_code(
            code=request.code,
            language=request.language,
            filename=request.filename
        )
        
        vulnerabilities = analysis_result["vulnerabilities"]
        
        # Step 2: Generate secure code if vulnerabilities found
        secure_code = None
        suggestions = []
        validation_result = None
        
        if vulnerabilities:
            print(f"🔧 Found {len(vulnerabilities)} vulnerability(ies), generating fixes...")
            
            remediation_result = remediation_agent.generate_secure_code(
                code=request.code,
                vulnerabilities=vulnerabilities,
                language=request.language
            )
            
            secure_code = remediation_result["secure_code"]
            suggestions = remediation_result["suggestions"]
            
            # Step 3: Validate the secure code
            print("✓ Validating secure code...")
            validation = validator_agent.quick_validate(
                code=secure_code,
                language=request.language
            )
            
            validation_result = validation
        else:
            print("✅ No vulnerabilities found!")
        
        # Calculate analysis time
        analysis_time = (time.time() - start_time) * 1000  # Convert to milliseconds
        
        # Build response
        response = CodeReviewResponse(
            success=True,
            vulnerabilities_found=len(vulnerabilities),
            vulnerabilities=vulnerabilities,
            secure_code=secure_code,
            suggestions=suggestions,
            validation=validation_result,
            analysis_time_ms=round(analysis_time, 2),
            agent_details={
                "analyzer": "AnalyzerAgent (Vertex AI Gemini)",
                "remediator": "RemediationAgent (Vertex AI Gemini)",
                "validator": "ValidatorAgent (Vertex AI Gemini)",
                "model": config.vertex_ai_model
            },
            message=f"Analysis complete. Found {len(vulnerabilities)} vulnerability(ies)."
        )
        
        return response
        
    except Exception as e:
        print(f"❌ Error during code review: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error during code review: {str(e)}"
        )


@app.post("/api/v1/analyze-only", tags=["Code Review"])
async def analyze_only(request: CodeReviewRequest):
    """
    Analyze code for vulnerabilities without generating fixes.
    """
    try:
        if not analyzer_agent:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Analyzer agent not initialized"
            )
        
        print(f"🔍 Analyzing code ({request.language})...")
        analysis_result = analyzer_agent.analyze_code(
            code=request.code,
            language=request.language,
            filename=request.filename
        )
        
        return {
            "success": True,
            "vulnerabilities_found": len(analysis_result["vulnerabilities"]),
            "vulnerabilities": analysis_result["vulnerabilities"],
            "ai_insights": analysis_result.get("ai_insights", {})
        }
        
    except Exception as e:
        print(f"❌ Error during analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error during analysis: {str(e)}"
        )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    print(f"❌ Unhandled exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "message": "An unexpected error occurred",
            "detail": str(exc)
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Starting PR Security Reviewer API...")
    uvicorn.run(
        "main:app",
        host=config.api_host,
        port=config.api_port,
        reload=config.api_reload
    )